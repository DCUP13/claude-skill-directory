"""可选的显存采样（仅 Windows，需 psutil）：用 PDH 计数器记录 ComfyUI 进程的显存与内存，只观察不限制。

由 pipeline.py 的 --monitor-gpu 开启；默认不加载本模块。
"""
import ctypes as C
from ctypes import wintypes as W
import json
import os
from pathlib import Path
import tempfile
import threading
import time
import psutil


class Value(C.Structure):
    _fields_ = [('status', W.DWORD), ('value', C.c_longlong)]


class Item(C.Structure):
    _fields_ = [('name', W.LPWSTR), ('value', Value)]


class GPUCounters:
    def __init__(self, pid):
        self.pid = pid
        self.dll = C.WinDLL('pdh')
        self.query = W.HANDLE()
        self.dll.PdhOpenQueryW.argtypes = [W.LPCWSTR, C.c_size_t, C.POINTER(W.HANDLE)]
        self.dll.PdhAddEnglishCounterW.argtypes = [W.HANDLE, W.LPCWSTR, C.c_size_t, C.POINTER(W.HANDLE)]
        self.dll.PdhCollectQueryData.argtypes = [W.HANDLE]
        self.dll.PdhGetFormattedCounterArrayW.argtypes = [W.HANDLE, W.DWORD, C.POINTER(W.DWORD), C.POINTER(W.DWORD), C.c_void_p]
        self.dll.PdhCloseQuery.argtypes = [W.HANDLE]
        self.check(self.dll.PdhOpenQueryW(None, 0, C.byref(self.query)))
        self.handles = {}
        for key, category, counter in [('process_dedicated','GPU Process Memory','Dedicated Usage'), ('process_shared','GPU Process Memory','Shared Usage'), ('adapter_dedicated','GPU Adapter Memory','Dedicated Usage'), ('adapter_shared','GPU Adapter Memory','Shared Usage')]:
            handle = W.HANDLE()
            self.check(self.dll.PdhAddEnglishCounterW(self.query, f'\\{category}(*)\\{counter}', 0, C.byref(handle)))
            self.handles[key] = handle

    @staticmethod
    def check(status):
        if status != 0:
            raise RuntimeError(f'PDH failure: {status & 0xffffffff:#x}')

    def values(self, handle):
        size, count = W.DWORD(), W.DWORD()
        status = self.dll.PdhGetFormattedCounterArrayW(handle, 0x400, C.byref(size), C.byref(count), None)
        if status & 0xffffffff != 0x800007d2:
            self.check(status)
        buffer = C.create_string_buffer(size.value)
        self.check(self.dll.PdhGetFormattedCounterArrayW(handle, 0x400, C.byref(size), C.byref(count), buffer))
        items = C.cast(buffer, C.POINTER(Item))
        return {items[i].name: items[i].value.value for i in range(count.value) if items[i].value.status in (0,1)}

    def sample(self):
        self.check(self.dll.PdhCollectQueryData(self.query))
        values = {key:self.values(handle) for key,handle in self.handles.items()}
        process = {name:value for name,value in values['process_dedicated'].items() if name.startswith(f'pid_{self.pid}_')}
        if not process:
            raise RuntimeError('ComfyUI GPU process counters unavailable; cannot verify no-spill budget')
        name = max(process, key=process.get)
        adapter = name.split('_',2)[2]
        if adapter not in values['adapter_dedicated']:
            raise RuntimeError('GPU adapter counter missing')
        result = {key: rows.get(name if key.startswith('process') else adapter, 0) for key,rows in values.items()}
        result.update(adapter=adapter, comfy_pid=self.pid,
                      comfy_ram=psutil.Process(self.pid).memory_info().rss,
                      worker_ram=psutil.Process(os.getpid()).memory_info().rss,
                      system_ram_used=psutil.virtual_memory().used)
        return result

    def close(self):
        self.dll.PdhCloseQuery(self.query)


class Metrics:
    def __init__(self, work, stage, config, base, request):
        from urllib.parse import urlparse
        parsed = urlparse(base)
        if parsed.hostname not in ('127.0.0.1', 'localhost'):
            raise ValueError('GPU monitoring requires the local ComfyUI service')
        port = parsed.port or 80
        matches = {c.pid for c in psutil.net_connections('tcp') if c.status == psutil.CONN_LISTEN and c.laddr.port == port}
        if len(matches) != 1:
            raise RuntimeError('Cannot identify local ComfyUI process')
        self.counter = GPUCounters(matches.pop())
        self.config, self.request, self.base = config, request, base
        self.current, self.start = stage, time.perf_counter()
        self.started = self.start
        self.stages, self.rows = {}, []
        self.lock = threading.Lock()
        self.failure = None
        self.warning_reported = False
        self.stop = threading.Event()
        self.path = Path(work)/f'metrics_{stage}_{time.time_ns()}.json'
        self.baseline = self.counter.sample()
        self.sample()
        self.gpu_lock = None
        if stage == 'infer':
            import msvcrt
            lock_path = Path(tempfile.gettempdir())/'birefnet_hr_gpu.lock'
            self.gpu_lock = lock_path.open('a+b')
            if lock_path.stat().st_size == 0:
                self.gpu_lock.write(b'0'); self.gpu_lock.flush()
            self.gpu_lock.seek(0)
            try:
                msvcrt.locking(self.gpu_lock.fileno(), msvcrt.LK_NBLCK, 1)
            except OSError:
                self.gpu_lock.close(); self.counter.close()
                raise RuntimeError('Another monitored RMBG inference owns the GPU lock')
        self.thread = threading.Thread(target=self.loop, daemon=True)
        self.thread.start()

    def sample(self):
        with self.lock:
            sample = self.counter.sample()
            sample.update(stage=self.current, elapsed_s=time.perf_counter()-self.started)
            self.rows.append(sample)
        return sample

    def loop(self):
        while not self.stop.wait(self.config['sample_interval_s']):
            try:
                self.sample()
            except Exception as exc:
                self.failure = str(exc)
                break

    def check(self):
        if self.failure and not self.warning_reported:
            print('GPU measurement unavailable: '+self.failure+'; processing continues, memory result is unverified.',flush=True)
            self.warning_reported = True

    def preflight(self, process_res, allowed_prompts=()):
        self.check()
        queue = self.request(self.base, '/queue')
        if any(item[1] not in allowed_prompts for item in queue['queue_running']+queue['queue_pending']):
            raise RuntimeError('ComfyUI queue is busy; resume when idle, do not add concurrent GPU jobs')

    def stage(self, name):
        self.check()
        with self.lock:
            now = time.perf_counter()
            self.stages[self.current] = self.stages.get(self.current,0) + now-self.start
            self.current, self.start = name, now

    def close(self):
        self.stop.set(); self.thread.join(timeout=5)
        now = time.perf_counter()
        self.stages[self.current] = self.stages.get(self.current,0)+now-self.start
        self.counter.close()
        if self.gpu_lock:
            self.gpu_lock.close()
        report = dict(baseline=self.baseline, config=self.config, failure=self.failure, duration_s=now-self.started, stages={}, samples=self.rows,
                      measurement='Windows PDH sampled counters; normal shared driver buffers included; not an OS-wide allocation cap')
        for stage, seconds in self.stages.items():
            rows = [row for row in self.rows if row['stage']==stage]
            report['stages'][stage] = dict(seconds=seconds, samples=len(rows), peak_bytes={key:max(row[key] for row in rows) for key in ['adapter_dedicated','adapter_shared','process_dedicated','process_shared','comfy_ram','worker_ram','system_ram_used']} if rows else None)
        self.path.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')


class NoMetrics:
    def stage(self, name): pass
    def check(self): pass
    def preflight(self, process_res, allowed_prompts=()): pass
