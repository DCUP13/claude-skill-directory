"""Observe Windows GPU/RSS use and stage time; never enforce memory budgets.

Usage::

    with ResourceMonitor(work / "resources.json", comfy_base="http://127.0.0.1:8188") as monitor:
        with monitor.stage("sam_inference"):
            run_sam()
        with monitor.stage("local_matting"):
            run_matting()

Missing counters are JSON null (unavailable), never a measured zero. GPU process
memory is summed across that PID's reported adapter instances; adapter totals are
summed across physical adapter instances, excluding synthetic _Total entries.
"""
from contextlib import contextmanager
import ctypes as C
from ctypes import wintypes as W
import json
import os
from pathlib import Path
import threading
import time
from urllib.parse import urlparse

import psutil


class _Value(C.Structure):
    _fields_ = [("status", W.DWORD), ("value", C.c_longlong)]


class _Item(C.Structure):
    _fields_ = [("name", W.LPWSTR), ("value", _Value)]


class _PDHCounters:
    COUNTERS = {
        "process_dedicated": r"\GPU Process Memory(*)\Dedicated Usage",
        "process_shared": r"\GPU Process Memory(*)\Shared Usage",
        "adapter_dedicated": r"\GPU Adapter Memory(*)\Dedicated Usage",
        "adapter_shared": r"\GPU Adapter Memory(*)\Shared Usage",
    }

    def __init__(self):
        self.query = W.HANDLE()
        self.handles = {}
        self.unavailable = {}
        self.closed = False
        self.dll = None
        try:
            self.dll = C.WinDLL("pdh")
            signatures = {
                "PdhOpenQueryW": [W.LPCWSTR, C.c_size_t, C.POINTER(W.HANDLE)],
                "PdhAddEnglishCounterW": [W.HANDLE, W.LPCWSTR, C.c_size_t, C.POINTER(W.HANDLE)],
                "PdhCollectQueryData": [W.HANDLE],
                "PdhGetFormattedCounterArrayW": [W.HANDLE, W.DWORD, C.POINTER(W.DWORD), C.POINTER(W.DWORD), C.c_void_p],
                "PdhCloseQuery": [W.HANDLE],
            }
            for name, arguments in signatures.items():
                function = getattr(self.dll, name)
                function.argtypes = arguments
                function.restype = W.LONG
            status = self.dll.PdhOpenQueryW(None, 0, C.byref(self.query))
            if status:
                raise RuntimeError(f"PdhOpenQueryW: {status & 0xffffffff:#x}")
            for key, path in self.COUNTERS.items():
                handle = W.HANDLE()
                status = self.dll.PdhAddEnglishCounterW(self.query, path, 0, C.byref(handle))
                if status:
                    self.unavailable[key] = f"PdhAddEnglishCounterW: {status & 0xffffffff:#x}"
                else:
                    self.handles[key] = handle
        except Exception as exception:
            self.unavailable.update({key: str(exception) for key in self.COUNTERS})

    def _array(self, handle):
        size, count = W.DWORD(), W.DWORD()
        status = self.dll.PdhGetFormattedCounterArrayW(handle, 0x400, C.byref(size), C.byref(count), None)
        if status & 0xffffffff not in (0, 0x800007d2):
            raise RuntimeError(f"PDH array size: {status & 0xffffffff:#x}")
        if not size.value:
            return {}
        buffer = C.create_string_buffer(size.value)
        status = self.dll.PdhGetFormattedCounterArrayW(handle, 0x400, C.byref(size), C.byref(count), buffer)
        if status:
            raise RuntimeError(f"PDH array values: {status & 0xffffffff:#x}")
        items = C.cast(buffer, C.POINTER(_Item))
        return {items[index].name: int(items[index].value.value)
                for index in range(count.value)
                if items[index].value.status in (0, 1) and items[index].value.value >= 0}

    def sample(self):
        unavailable = dict(self.unavailable)
        rows = {}
        if not self.dll or not self.query:
            return rows, unavailable
        status = self.dll.PdhCollectQueryData(self.query)
        if status:
            return {}, {key: f"PdhCollectQueryData: {status & 0xffffffff:#x}" for key in self.COUNTERS}
        for key, handle in self.handles.items():
            try:
                rows[key] = self._array(handle)
                if not rows[key]:
                    unavailable[key] = "No valid counter instances"
            except Exception as exception:
                unavailable[key] = str(exception)
        return rows, unavailable

    def close(self):
        if self.closed:
            return
        self.closed = True
        if self.dll and self.query:
            self.dll.PdhCloseQuery(self.query)


def _local_service_pid(base):
    parsed = urlparse(base)
    if parsed.hostname not in {"127.0.0.1", "localhost", "::1"}:
        raise ValueError("ComfyUI process discovery requires a local URL")
    port = parsed.port or (443 if parsed.scheme == "https" else 80)
    matches = {connection.pid for connection in psutil.net_connections("tcp")
               if connection.status == psutil.CONN_LISTEN and connection.laddr.port == port and connection.pid is not None}
    if len(matches) != 1:
        raise RuntimeError(f"Expected one listener PID at port {port}; got {sorted(matches)}")
    return matches.pop()


class ResourceMonitor:
    """0.2-second sampling with reusable named stages and JSON peak receipts.

    Explicit worker_pid/comfy_pid override automatic current-worker/service PID
    discovery. Call start()/close(), use the outer with block, or call set_stage()
    (which starts automatically). stage(name) temporarily selects a named stage
    and restores its parent stage. A closed monitor cannot be started again.
    """
    FIELDS = ("worker_dedicated", "worker_shared", "comfy_dedicated", "comfy_shared",
              "adapter_dedicated", "adapter_shared", "worker_ram", "comfy_ram", "system_ram_used")

    def __init__(self, output_path, *, worker_pid=None, comfy_pid=None,
                 comfy_base="http://127.0.0.1:8188", interval_s=0.2):
        if not isinstance(interval_s, (int, float)) or interval_s <= 0:
            raise ValueError("Sampling interval must be positive")
        self.output_path = Path(output_path)
        if not self.output_path.parent.is_dir():
            raise ValueError("Output parent directory must already exist")
        self.worker_pid = os.getpid() if worker_pid is None else int(worker_pid)
        if self.worker_pid <= 0:
            raise ValueError("Worker PID must be positive")
        self.comfy_pid = None
        self.discovery_error = None
        try:
            self.comfy_pid = int(comfy_pid) if comfy_pid is not None else _local_service_pid(comfy_base)
            if self.comfy_pid <= 0:
                raise ValueError("ComfyUI PID must be positive")
        except Exception as exception:
            self.discovery_error = str(exception)
        self.interval_s = float(interval_s)
        self.comfy_base = comfy_base
        self.rows = []
        self.stages = {}
        self.stage_errors = []
        self.measurement_errors = []
        self.current_stage = "unassigned"
        self.started = None
        self.stage_started = None
        self.started_utc = None
        self.counter = None
        self.thread = None
        self.closed = False
        self.stop_event = threading.Event()
        self.lock = threading.RLock()

    def start(self):
        with self.lock:
            if self.closed:
                raise RuntimeError("ResourceMonitor is already closed")
            if self.started is not None:
                return self
            self.counter = _PDHCounters()
            self.started = self.stage_started = time.perf_counter()
            self.started_utc = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
            self.sample()
            self.thread = threading.Thread(target=self._loop, daemon=True, name="cutout-resource-monitor")
            self.thread.start()
        return self

    def _loop(self):
        while not self.stop_event.wait(self.interval_s):
            try:
                self.sample()
            except Exception as exception:
                with self.lock:
                    self.measurement_errors.append(str(exception))

    def sample(self):
        with self.lock:
            if self.started is None:
                raise RuntimeError("Start ResourceMonitor before sampling")
            if self.closed:
                raise RuntimeError("Cannot sample a closed ResourceMonitor")
            counter_rows, counter_errors = self.counter.sample()
            row = {"stage": self.current_stage, "elapsed_s": time.perf_counter() - self.started,
                   "unavailable": {}, "gpu_instances": {}}
            for label, pid in (("worker", self.worker_pid), ("comfy", self.comfy_pid)):
                for kind in ("dedicated", "shared"):
                    field = f"{label}_{kind}"
                    category = f"process_{kind}"
                    values = {name: value for name, value in counter_rows.get(category, {}).items()
                              if pid is not None and name.startswith(f"pid_{pid}_")}
                    row[field] = sum(values.values()) if values else None
                    row["gpu_instances"][field] = values
                    if not values:
                        row["unavailable"][field] = (self.discovery_error if pid is None else
                            counter_errors.get(category, "PID has no valid GPU memory instance"))
                field = f"{label}_ram"
                try:
                    if pid is None:
                        raise RuntimeError(self.discovery_error or "PID unavailable")
                    row[field] = int(psutil.Process(pid).memory_info().rss)
                except Exception as exception:
                    row[field] = None
                    row["unavailable"][field] = str(exception)
            for kind in ("dedicated", "shared"):
                field = f"adapter_{kind}"
                values = {name: value for name, value in counter_rows.get(field, {}).items()
                          if name and name.lower() != "_total"}
                row[field] = sum(values.values()) if values else None
                row["gpu_instances"][field] = values
                if not values:
                    row["unavailable"][field] = counter_errors.get(field, "No valid physical adapter instances")
            try:
                row["system_ram_used"] = int(psutil.virtual_memory().used)
            except Exception as exception:
                row["system_ram_used"] = None
                row["unavailable"]["system_ram_used"] = str(exception)
            self.rows.append(row)
            return row

    def _account_stage(self, now):
        self.stages[self.current_stage] = self.stages.get(self.current_stage, 0.0) + now - self.stage_started
        self.stage_started = now

    def set_stage(self, name):
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Stage name must be a nonempty string")
        self.start()
        with self.lock:
            self.sample()
            self._account_stage(time.perf_counter())
            self.current_stage = name.strip()
            self.sample()

    @contextmanager
    def stage(self, name):
        previous = self.current_stage
        self.set_stage(name)
        try:
            yield self
        except BaseException as exception:
            with self.lock:
                self.stage_errors.append({"stage": self.current_stage, "type": type(exception).__name__,
                                          "message": str(exception)})
            raise
        finally:
            if not self.closed:
                self.set_stage(previous)

    def report(self):
        with self.lock:
            stage_report = {}
            for name, seconds in self.stages.items():
                rows = [row for row in self.rows if row["stage"] == name]
                peaks = {}
                unavailable = {}
                available = {}
                for field in self.FIELDS:
                    values = [row[field] for row in rows if row[field] is not None]
                    peaks[field] = max(values) if values else None
                    available[field] = len(values)
                    unavailable[field] = len(rows) - len(values)
                stage_report[name] = {"seconds": seconds, "samples": len(rows), "peak_bytes": peaks,
                                      "available_samples": available, "unavailable_samples": unavailable}
            total_peaks = {field: max((row[field] for row in self.rows if row[field] is not None), default=None)
                           for field in self.FIELDS}
            return {"schema_version": 1, "started_utc": self.started_utc,
                    "worker_pid": self.worker_pid, "comfy_pid": self.comfy_pid,
                    "comfy_discovery_error": self.discovery_error, "sample_interval_s": self.interval_s,
                    "duration_s": sum(self.stages.values()), "stages": stage_report,
                    "peak_bytes": total_peaks, "measurement_errors": list(self.measurement_errors),
                    "stage_errors": list(self.stage_errors), "samples": list(self.rows),
                    "measurement": "Windows PDH GPU memory gauges and psutil process RSS; unavailable=null; sampled peaks, not exact allocation maxima; shared memory includes normal driver buffers; adapter totals include other processes; observation only"}

    def close(self):
        if self.closed:
            return self.report()
        self.start()
        self.stop_event.set()
        if self.thread is not threading.current_thread():
            self.thread.join(timeout=5)
        with self.lock:
            self.sample()
            self._account_stage(time.perf_counter())
            self.counter.close()
            self.closed = True
            report = self.report()
            temporary = self.output_path.with_suffix(self.output_path.suffix + ".tmp")
            temporary.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
            temporary.replace(self.output_path)
            return report

    def __enter__(self):
        return self.start()

    def __exit__(self, exception_type, exception, traceback):
        self.close()
        return False
