from __future__ import annotations

import json
import os
import subprocess
import sys
import time
import traceback
import uuid
from pathlib import Path
from typing import Any

from . import asr, config, media, review, subtitles
from .util import (
    atomic_write_json,
    elapsed_seconds,
    now_iso,
    pid_alive,
    read_json,
    sha256_text,
)


ACTIVE_STAGES = {"extracting_audio", "transcribing", "preparing_review", "exporting"}


class JobError(RuntimeError):
    pass


class JobBusy(JobError):
    pass


def default_work_dir(video: Path) -> Path:
    return Path(video).parent / f"{Path(video).stem}.subtitle-work"


def video_identity(video: Path) -> dict:
    video = Path(video).resolve()
    stat = video.stat()
    return {
        "path": str(video),
        "size": int(stat.st_size),
        "mtime_ns": int(stat.st_mtime_ns),
    }


def normalize_format(value: Any) -> list[str]:
    if value is None:
        value = "srt,vtt"
    if isinstance(value, str):
        parts = [part.strip().lower() for part in value.split(",")]
    else:
        parts = [str(part).strip().lower() for part in value]
    formats = [part for part in parts if part]
    for part in formats:
        if part not in {"srt", "vtt"}:
            raise JobError("Supported formats are srt and vtt")
    if not formats:
        raise JobError("At least one subtitle format is required")
    return list(dict.fromkeys(formats))


class JobStore:
    def __init__(self, job_dir: Path):
        self.job_dir = Path(job_dir)
        self.path = self.job_dir / "job.json"
        self.data = read_json(self.path)

    def set(self, **fields: Any) -> None:
        self.data.update(fields)
        self.data["updated_at"] = now_iso()
        atomic_write_json(self.path, self.data)

    def save(self) -> None:
        self.data["updated_at"] = now_iso()
        atomic_write_json(self.path, self.data)


class JobLock:
    def __init__(self, job_dir: Path):
        self.job_dir = Path(job_dir)
        self.path = self.job_dir / "job.lock"
        self.pid = os.getpid()
        self.acquired = False

    def __enter__(self):
        for _ in range(2):
            try:
                fd = os.open(str(self.path), os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
                with os.fdopen(fd, "w", encoding="utf-8") as handle:
                    handle.write(f"{self.pid}\n")
                self.acquired = True
                return self
            except FileExistsError:
                try:
                    owner_text = self.path.read_text(encoding="utf-8").strip()
                    owner = int(owner_text.splitlines()[0]) if owner_text else -1
                except (OSError, ValueError):
                    owner = -1
                if owner > 0 and pid_alive(owner):
                    raise JobBusy(
                        f"Job is busy (pid {owner}). Wait for it to finish or check its status first."
                    )
                try:
                    self.path.unlink()
                except OSError as exc:
                    raise JobError(f"Could not clear stale job lock: {exc}") from exc
        raise JobError("Could not acquire the job lock")

    def __exit__(self, exc_type, exc, tb):
        if self.acquired:
            try:
                contents = self.path.read_text(encoding="utf-8").strip()
                if contents == str(self.pid):
                    self.path.unlink()
            except OSError:
                pass
            self.acquired = False
        return False


def _input_options(args) -> tuple[dict, dict, str, list, list]:
    video = Path(args.video).expanduser().resolve()
    if not video.is_file():
        raise JobError(f"Video not found: {video}")
    if not hasattr(args, "output_dir"):
        args.output_dir = None
    if not hasattr(args, "work_dir"):
        args.work_dir = None
    output_dir = Path(args.output_dir).expanduser().resolve() if args.output_dir else video.parent
    work_dir = Path(args.work_dir).expanduser().resolve() if args.work_dir else default_work_dir(video)
    language = None if str(args.lang or "auto").lower() in {"auto", ""} else str(args.lang)
    asr_backend = str(args.asr or "local").lower()
    if asr_backend == "api":
        asr_backend = "openai"
    if asr_backend not in {"local", "openai"}:
        raise JobError("--asr must be local or openai")
    chunk_seconds = args.chunk_seconds
    if chunk_seconds is None:
        chunk_seconds = 1200.0 if asr_backend == "local" else 600.0
    options = {
        "language": language,
        "asr": asr_backend,
        "local_model": getattr(args, "model", None) or config.DEFAULT_LOCAL_MODEL,
        "api_model": getattr(args, "asr_model", None) or config.DEFAULT_API_MODEL,
        "api_base": getattr(args, "asr_api_base", None) or config.DEFAULT_API_BASE,
        "device": getattr(args, "device", "auto") or "auto",
        "compute_type": getattr(args, "compute_type", "auto") or "auto",
        "chunk_seconds": float(chunk_seconds),
        "vad": bool(getattr(args, "vad", True)),
        "low_confidence": float(getattr(args, "low_confidence", 0.55)),
        "max_line_chars": getattr(args, "max_line_chars", None),
        "max_lines": int(getattr(args, "max_lines", 2) or 2),
        "format": normalize_format(getattr(args, "format", None)),
        "auto": bool(getattr(args, "auto", False)),
        "burn": bool(getattr(args, "burn", False)),
        "overwrite": bool(getattr(args, "overwrite", False)),
        "output_dir": str(output_dir),
        "work_dir": str(work_dir),
        "glossary_source": str(Path(args.glossary).expanduser().resolve()) if getattr(args, "glossary", None) else None,
        "hotwords_source": str(Path(args.hotwords).expanduser().resolve()) if getattr(args, "hotwords", None) else None,
    }
    signature_payload = dict(options)
    signature_payload.pop("auto", None)
    signature_payload.pop("burn", None)
    signature_payload.pop("overwrite", None)
    glossary = config.load_glossary(
        Path(args.glossary).expanduser() if getattr(args, "glossary", None) else None
    )
    hotwords = config.load_hotwords(
        Path(args.hotwords).expanduser() if getattr(args, "hotwords", None) else None
    )
    signature_payload["video"] = video_identity(video)
    signature_payload["inputs"] = config.content_signature(glossary, hotwords)
    signature = sha256_text(json.dumps(signature_payload, ensure_ascii=False, sort_keys=True))
    return options, video_identity(video), signature, glossary, hotwords


def _paths(video: Path, work_dir: Path, output_dir: Path) -> dict:
    stem = video.stem
    return {
        "video": str(video),
        "work_dir": str(work_dir),
        "output_dir": str(output_dir),
        "audio": str(work_dir / "audio.wav"),
        "raw_transcript": str(work_dir / "raw_transcript.json"),
        "transcript": str(work_dir / "transcript.json"),
        "review": str(work_dir / "review.json"),
        "frames": str(work_dir / "frames"),
        "worker_log": str(work_dir / "worker.log"),
        "srt": str(output_dir / f"{stem}.srt"),
        "vtt": str(output_dir / f"{stem}.vtt"),
        "burned": str(output_dir / f"{stem}.subtitled.mp4"),
    }


def create_or_resume_job(args) -> tuple[Path, dict]:
    options, identity, signature, glossary, hotwords = _input_options(args)
    video = Path(identity["path"])
    work_dir = Path(options["work_dir"])
    output_dir = Path(options["output_dir"])
    work_dir.mkdir(parents=True, exist_ok=True)
    job_path = work_dir / "job.json"
    if job_path.exists():
        job = read_json(job_path)
        old_identity = job.get("video") or {}
        if (
            old_identity.get("path") != identity["path"]
            or int(old_identity.get("size", -1)) != identity["size"]
            or int(old_identity.get("mtime_ns", -1)) != identity["mtime_ns"]
        ):
            raise JobError(
                "This work directory belongs to a different or changed video. "
                "Use a new --work-dir (or a new output name) for this video."
            )
        if job.get("run_signature") != signature:
            old_options = job.get("options") or {}
            differing = sorted(
                key
                for key in set(old_options) | set(options)
                if key not in {"auto", "burn", "overwrite"} and old_options.get(key) != options.get(key)
            )
            detail = ", ".join(differing) if differing else "glossary/hotwords content"
            raise JobError(
                "This job already exists with different run options ("
                + detail
                + "). Use a new --work-dir to change models, language, glossary, or other run settings."
            )
        job["options"]["auto"] = options["auto"]
        job["options"]["burn"] = options["burn"]
        job["options"]["overwrite"] = options["overwrite"]
        atomic_write_json(job_path, job)
        job["paths"] = job.get("paths") or _paths(video, work_dir, output_dir)
        return work_dir, job
    config.save_used_inputs(work_dir, glossary, hotwords)
    paths = _paths(video, work_dir, output_dir)
    job = {
        "schema": 1,
        "job_id": uuid.uuid4().hex[:8],
        "created_at": now_iso(),
        "updated_at": now_iso(),
        "video": identity,
        "options": options,
        "run_signature": signature,
        "stage": "created",
        "progress": 0.0,
        "message": "job created",
        "error": None,
        "worker_pid": None,
        "paths": paths,
    }
    atomic_write_json(job_path, job)
    return work_dir, job


def resolve_job_dir(value: str | Path) -> Path:
    path = Path(value).expanduser()
    if path.is_dir() and (path / "job.json").is_file():
        return path.resolve()
    if path.is_file():
        candidate = (path.parent / f"{path.stem}.subtitle-work").resolve()
        if (candidate / "job.json").is_file():
            return candidate
    raise JobError(f"Not a subtitle job: {value}. Pass the work directory reported by 'run' or the video path.")


def status_for(job_dir: Path) -> dict:
    store = JobStore(job_dir)
    data = dict(store.data)
    data["job_dir"] = str(Path(job_dir).resolve())
    worker_pid = data.get("worker_pid")
    stage = str(data.get("stage") or "")
    data["worker_alive"] = bool(worker_pid and pid_alive(int(worker_pid))) if worker_pid else False
    lock_alive = False
    try:
        lock_owner = int((Path(job_dir) / "job.lock").read_text(encoding="utf-8").strip().splitlines()[0])
        lock_alive = pid_alive(lock_owner)
    except (OSError, ValueError, IndexError):
        lock_alive = False
    data["locked"] = lock_alive
    terminal = {"complete", "review_ready", "reviewed", "failed"}
    data["stalled"] = bool(
        stage in ACTIVE_STAGES and not data["worker_alive"] and not lock_alive
    )
    data["active"] = bool(
        not data["stalled"]
        and (stage in ACTIVE_STAGES or data["worker_alive"] or lock_alive)
    )
    data["seconds_since_update"] = elapsed_seconds(data.get("updated_at"))
    if data.get("error"):
        log_path = Path((data.get("paths") or {}).get("worker_log") or (Path(job_dir) / "worker.log"))
        try:
            lines = log_path.read_text(encoding="utf-8", errors="replace").splitlines()
            data["log_tail"] = lines[-20:]
        except OSError:
            data["log_tail"] = []
    return data


def _emit(store: JobStore, fraction: float, message: str) -> None:
    store.set(progress=max(0.0, min(1.0, round(float(fraction), 4))), message=str(message), error=None)


def _make_progress(store: JobStore):
    last_write = {"at": 0.0}

    def callback(fraction: float, message: str) -> None:
        now = time.monotonic()
        if now - last_write["at"] >= 1.0 or fraction >= 0.999:
            last_write["at"] = now
            _emit(store, fraction, message)

    return callback


def _asr_options(job: dict, hotwords: list[str]) -> tuple[str, dict]:
    options = job["options"]
    backend = options["asr"]
    language = options.get("language")
    if backend == "local":
        return backend, {
            "language": language,
            "model": options.get("local_model") or config.DEFAULT_LOCAL_MODEL,
            "chunk_seconds": float(options.get("chunk_seconds") or 1200.0),
            "vad": bool(options.get("vad", True)),
            "hotwords": hotwords,
            "device": options.get("device") or "auto",
            "compute_type": options.get("compute_type") or "auto",
        }
    return backend, {
        "language": language,
        "model": options.get("api_model") or config.DEFAULT_API_MODEL,
        "api_base": options.get("api_base") or config.DEFAULT_API_BASE,
        "chunk_seconds": float(options.get("chunk_seconds") or 600.0),
        "hotwords": hotwords,
    }


def execute_run(job_dir: Path) -> dict:
    store = JobStore(job_dir)
    job = store.data
    paths = job["paths"]
    options = job["options"]
    stage_before = str(store.data.get("stage") or "")
    derived_ready = all(
        Path(paths[key]).exists()
        for key in ("audio", "raw_transcript", "transcript", "review")
    )
    if derived_ready and stage_before == "complete" and not (
        options.get("auto") and options.get("overwrite")
    ):
        return status_for(job_dir)
    if derived_ready and stage_before in {"review_ready", "reviewed"} and not options.get("auto"):
        return status_for(job_dir)
    try:
        audio_path = Path(paths["audio"])
        if not audio_path.exists() or audio_path.stat().st_size <= 44:
            store.set(stage="extracting_audio", progress=0.01, message="extracting audio", error=None)
            media.extract_audio(Path(job["video"]["path"]), audio_path)
        store.set(progress=0.05, message="audio ready", error=None)

        raw_path = Path(paths["raw_transcript"])
        if not raw_path.exists():
            store.set(stage="transcribing", progress=0.06, message="transcribing", error=None)
            _, hotwords = config.read_used_inputs(job_dir)
            backend, asr_options = _asr_options(job, hotwords)
            progress = _make_progress(store)

            def asr_progress(fraction: float, message: str) -> None:
                progress(0.06 + 0.84 * max(0.0, min(1.0, fraction)), message)

            result = asr.transcribe(
                audio_path,
                job_dir,
                asr=backend,
                options=asr_options,
                progress=asr_progress,
            )
            result["created_at"] = now_iso()
            atomic_write_json(raw_path, result)
        store.set(progress=0.91, message="transcript ready", error=None)

        transcript_path = Path(paths["transcript"])
        review_path = Path(paths["review"])
        if not transcript_path.exists() or not review_path.exists():
            store.set(stage="preparing_review", progress=0.92, message="building review report", error=None)
        if not transcript_path.exists():
            raw = read_json(raw_path)
            glossary, _ = config.read_used_inputs(job_dir)
            transcript, changed = review.apply_glossary(raw, glossary)
            transcript["glossary_changes"] = changed
            atomic_write_json(transcript_path, transcript)
        if not review_path.exists():
            transcript = read_json(transcript_path)
            report = review.build_review(
                transcript,
                low_confidence=float(options.get("low_confidence", 0.55)),
            )
            atomic_write_json(review_path, report)
        if options.get("auto"):
            execute_export(
                job_dir,
                burn=bool(options.get("burn")),
                overwrite=bool(options.get("overwrite")),
                fmt=options.get("format"),
                store=store,
            )
        else:
            store.set(
                stage="review_ready",
                progress=1.0,
                message="ready for review: read the report, apply decisions, then export",
                error=None,
            )
        return status_for(job_dir)
    except Exception as exc:
        store.set(stage="failed", error=str(exc), message="failed")
        raise


def _format_paths(paths: dict, formats: list[str]) -> dict[str, str]:
    mapping = {"srt": paths["srt"], "vtt": paths["vtt"]}
    return {fmt: mapping[fmt] for fmt in formats}


def execute_export(
    job_dir: Path,
    *,
    burn: bool,
    overwrite: bool,
    fmt: Any,
    store: JobStore | None = None,
) -> dict:
    store = store or JobStore(job_dir)
    job = store.data
    paths = job["paths"]
    options = job["options"]
    transcript_path = Path(paths["transcript"])
    if not transcript_path.exists():
        raise JobError("No transcript yet. Run the job until it reaches review_ready first.")
    formats = normalize_format(fmt if fmt is not None else options.get("format"))
    output_paths = _format_paths(paths, formats)
    if burn:
        output_paths["burned"] = paths["burned"]
    existing = [path for path in output_paths.values() if Path(path).exists()]
    if existing and not overwrite:
        raise JobError(
            "Refusing to overwrite existing output(s): "
            + ", ".join(existing)
            + ". Use --overwrite when you mean to replace them."
        )
    if burn:
        try:
            media.find_ffmpeg(require_libass=True)
        except media.MediaError as exc:
            raise JobError(str(exc)) from exc
    transcript = read_json(transcript_path)
    cues = subtitles.build_cues(
        transcript,
        max_line_chars=options.get("max_line_chars"),
        max_lines=int(options.get("max_lines") or 2),
    )
    store.set(stage="exporting", progress=0.92, message="writing subtitles", error=None)
    Path(paths["output_dir"]).mkdir(parents=True, exist_ok=True)
    for fmt_name, target in output_paths.items():
        if fmt_name == "srt":
            subtitles.write_srt(cues, Path(target))
        elif fmt_name == "vtt":
            subtitles.write_vtt(cues, Path(target))
    burn_progress = _make_progress(store)
    if burn:
        if "srt" in formats:
            srt_source = Path(paths["srt"])
        else:
            srt_source = Path(paths["work_dir"]) / "burn-source.srt"
            subtitles.write_srt(cues, srt_source)
        store.set(progress=0.95, message="burning subtitles into the video", error=None)

        def report_burn(fraction: float | None) -> None:
            if fraction is not None:
                burn_progress(0.95 + 0.05 * max(0.0, min(1.0, fraction)), "burning subtitles into the video")

        media.burn_subtitles(
            Path(job["video"]["path"]),
            srt_source,
            Path(paths["burned"]),
            Path(paths["work_dir"]),
            overwrite=overwrite,
            progress=report_burn,
        )
    files = [str(Path(target)) for target in output_paths.values()]
    store.set(
        stage="complete",
        progress=1.0,
        message="exported: " + ", ".join(files),
        error=None,
        last_export={"files": files, "at": now_iso()},
    )
    return status_for(job_dir)


def execute_apply(job_dir: Path, decisions_path: str | Path) -> dict:
    store = JobStore(job_dir)
    job = store.data
    transcript_path = Path(job["paths"]["transcript"])
    review_path = Path(job["paths"]["review"])
    if not transcript_path.exists():
        raise JobError("No transcript yet. Run the job first.")
    if not review_path.exists():
        raise JobError("No review report yet. Run the job first.")
    decisions_file = Path(decisions_path).expanduser()
    if not decisions_file.is_file():
        raise JobError(f"Decisions file not found: {decisions_file}")
    payload = read_json(decisions_file)
    transcript = read_json(transcript_path)
    report = read_json(review_path)
    updated_transcript, updated_report, summary = review.apply_decisions(transcript, report, payload)
    atomic_write_json(transcript_path, updated_transcript)
    atomic_write_json(review_path, updated_report)
    log_path = Path(job["paths"]["work_dir"]) / "decisions-log.json"
    logs = read_json(log_path, default=[])
    if not isinstance(logs, list):
        logs = []
    logs.append({"applied_at": now_iso(), "summary": summary})
    atomic_write_json(log_path, logs)
    message = (
        f"applied {len(summary['applied'])} replacement(s), "
        f"verified/dismissed {len(summary['verified'])}, "
        f"rejected {len(summary['rejected'])}"
    )
    store.set(stage="reviewed", progress=1.0, message=message, error=None, last_apply=summary)
    return summary


def execute_frames(
    job_dir: Path,
    *,
    segment_id: int | None,
    candidate_id: str | None,
    before: float = 0.6,
    after: float = 0.6,
    width: int = 1024,
) -> dict:
    job = JobStore(job_dir).data
    transcript_path = Path(job["paths"]["transcript"])
    if not transcript_path.exists():
        raise JobError("No transcript yet. Run the job first.")
    transcript = read_json(transcript_path)
    candidate = None
    if candidate_id:
        report_path = Path(job["paths"]["review"])
        report = read_json(report_path) if report_path.exists() else {}
        candidate = review.candidate_by_id(report, candidate_id)
        if not candidate:
            raise JobError(f"Unknown candidate id: {candidate_id}")
        target = review.frames_for_candidate(candidate, transcript)
        segment_id = int(target["segment_id"])
    elif segment_id is None:
        raise JobError("Provide --segment or --candidate")
    else:
        target = review.frames_for_segment(transcript, int(segment_id))
    start = float(target["start"])
    end = float(target["end"])
    duration = transcript.get("duration")
    midpoint = (start + end) / 2.0
    times = [
        max(0.0, start - before),
        midpoint,
        end + after,
    ]
    if isinstance(duration, (int, float)) and duration > 0:
        times = [min(max(0.0, moment), max(0.0, float(duration) - 0.05)) for moment in times]
    deduped: list[float] = []
    for moment in times:
        if not any(abs(moment - existing) < 0.05 for existing in deduped):
            deduped.append(round(moment, 3))
    frames_root = Path(job["paths"]["frames"])
    prefix = f"segment-{int(segment_id):04d}"
    frames = media.extract_frames(
        Path(job["video"]["path"]),
        deduped,
        frames_root,
        prefix=prefix,
        width=width,
    )
    return {
        "segment_id": int(segment_id),
        "candidate_id": candidate.get("id") if candidate else None,
        "text": target.get("text") or "",
        "start": round(start, 3),
        "end": round(end, 3),
        "frames": frames,
    }


def spawn_worker(
    job_dir: Path,
    mode: str,
    *,
    burn: bool = False,
    overwrite: bool = False,
    fmt: str | None = None,
) -> int:
    job_dir = Path(job_dir)
    log_path = job_dir / "worker.log"
    command = [sys.executable, "-m", "ideasglow_subtitle", "_worker", str(job_dir), mode]
    if burn:
        command.append("--burn")
    if overwrite:
        command.append("--overwrite")
    if fmt:
        command.extend(["--format", fmt])
    creationflags = 0
    start_new_session = False
    if os.name == "nt":
        creationflags = getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0) | getattr(
            subprocess, "DETACHED_PROCESS", 0
        )
    else:
        start_new_session = True
    with open(log_path, "a", encoding="utf-8") as log_handle:
        process = subprocess.Popen(
            command,
            stdin=subprocess.DEVNULL,
            stdout=log_handle,
            stderr=subprocess.STDOUT,
            cwd=str(job_dir),
            env=os.environ.copy(),
            creationflags=creationflags,
            start_new_session=start_new_session,
            close_fds=True,
        )
    store = JobStore(job_dir)
    store.set(worker_pid=process.pid)
    return process.pid


def worker_main(job_dir: Path, mode: str, *, burn: bool, overwrite: bool, fmt: str | None) -> int:
    job_dir = Path(job_dir).resolve()
    try:
        with JobLock(job_dir):
            if mode == "run":
                execute_run(job_dir)
            elif mode == "export":
                store = JobStore(job_dir)
                options = store.data["options"]
                execute_export(
                    job_dir,
                    burn=burn,
                    overwrite=overwrite,
                    fmt=fmt if fmt is not None else options.get("format"),
                )
            else:
                raise JobError(f"Unknown worker mode: {mode}")
        return 0
    except JobBusy as exc:
        print(str(exc), flush=True)
        return 1
    except Exception as exc:
        try:
            store = JobStore(job_dir)
            store.set(stage="failed", error=str(exc), message="failed")
        except Exception:
            pass
        print(traceback.format_exc(), flush=True)
        return 1
