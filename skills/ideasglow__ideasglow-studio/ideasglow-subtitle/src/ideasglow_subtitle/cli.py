from __future__ import annotations

import argparse
import importlib
import json
import platform
import sys
from pathlib import Path

from . import __version__, asr, config, jobs, media, review
from .util import read_json


def _print_json(payload) -> None:
    print(json.dumps(payload, ensure_ascii=False, indent=2))


def _error(message: str, code: int = 2) -> int:
    print(json.dumps({"error": message}, ensure_ascii=False), file=sys.stderr)
    return code


def _doctor() -> int:
    result = {
        "ok": True,
        "version": __version__,
        "python": {
            "version": platform.python_version(),
            "required": ">=3.9",
            "ok": sys.version_info >= (3, 9),
        },
        "dependencies": {},
        "ffmpeg": {},
        "asr": {},
        "config": config.summarize(),
        "suggestions": [],
    }
    if not result["python"]["ok"]:
        result["ok"] = False
        result["suggestions"].append("Use Python 3.9 or newer.")
    for module, key in (("faster_whisper", "faster_whisper"), ("imageio_ffmpeg", "imageio_ffmpeg")):
        try:
            imported = importlib.import_module(module)
            result["dependencies"][key] = getattr(imported, "__version__", "installed")
        except Exception as exc:
            result["dependencies"][key] = None
            result["ok"] = False
            result["suggestions"].append(f"Install the missing dependency: {module} ({exc})")
    try:
        binary = media.find_ffmpeg()
        result["ffmpeg"] = {
            "path": binary,
            "version": media.ffmpeg_version(binary),
            "libass": media.has_libass(binary),
        }
        if not result["ffmpeg"]["libass"]:
            result["suggestions"].append(
                "A libass-enabled ffmpeg was not found; subtitle files still work, but --burn needs a system ffmpeg with libass or IDEASGLOW_SUBTITLE_FFMPEG."
            )
    except media.MediaError as exc:
        result["ffmpeg"] = {"path": None, "libass": False, "error": str(exc)}
        result["ok"] = False
        result["suggestions"].append(str(exc))
    result["asr"] = {
        "default_backend": "local",
        "local_model_default": config.DEFAULT_LOCAL_MODEL,
        "api_key_present": bool(config.asr_api_key()),
        "api_key_envs": ["IDEASGLOW_SUBTITLE_ASR_API_KEY", "OPENAI_API_KEY"],
    }
    try:
        import ctranslate2

        result["asr"]["cuda_devices"] = int(ctranslate2.get_cuda_device_count())
    except Exception:
        result["asr"]["cuda_devices"] = 0
    if not result.get("dependencies", {}).get("faster_whisper"):
        result["asr"]["local_note"] = "Local ASR requires faster-whisper; the model downloads on first use."
    _print_json(result)
    return 0 if result["ok"] else 1


def _active_worker(job_dir: Path) -> dict | None:
    status = jobs.status_for(job_dir)
    if status.get("active"):
        return status
    return None


def _cmd_run(args) -> int:
    work_dir, job = jobs.create_or_resume_job(args)
    if args.detach:
        active = _active_worker(work_dir)
        if active:
            _print_json(active)
            return 0
        try:
            jobs.spawn_worker(work_dir, "run")
        except Exception as exc:
            raise jobs.JobError(f"Could not start the background worker: {exc}") from exc
        status = jobs.status_for(work_dir)
        status["detached"] = True
        _print_json(status)
        return 0
    with jobs.JobLock(work_dir):
        status = jobs.execute_run(work_dir)
    _print_json(status)
    return 0


def _cmd_status(args) -> int:
    job_dir = jobs.resolve_job_dir(args.job)
    _print_json(jobs.status_for(job_dir))
    return 0


def _cmd_report(args) -> int:
    job_dir = jobs.resolve_job_dir(args.job)
    review_path = Path(jobs.JobStore(job_dir).data["paths"]["review"])
    if not review_path.exists():
        raise jobs.JobError("No review report yet. Run the job until it reaches review_ready first.")
    _print_json(
        review.report_page(
            read_json(review_path),
            offset=args.offset,
            limit=args.limit,
            unresolved_only=args.unresolved_only,
        )
    )
    return 0


def _cmd_transcript(args) -> int:
    job_dir = jobs.resolve_job_dir(args.job)
    transcript_path = Path(jobs.JobStore(job_dir).data["paths"]["transcript"])
    if not transcript_path.exists():
        raise jobs.JobError("No transcript yet. Run the job first.")
    _print_json(
        review.transcript_page(
            read_json(transcript_path),
            offset=args.offset,
            limit=args.limit,
            with_words=args.with_words,
        )
    )
    return 0


def _cmd_frames(args) -> int:
    job_dir = jobs.resolve_job_dir(args.job)
    payload = jobs.execute_frames(
        job_dir,
        segment_id=args.segment,
        candidate_id=args.candidate,
        before=args.before,
        after=args.after,
        width=args.width,
    )
    _print_json(payload)
    return 0


def _cmd_apply(args) -> int:
    job_dir = jobs.resolve_job_dir(args.job)
    active = _active_worker(job_dir)
    if active:
        raise jobs.JobError(
            f"Job is still running (stage={active.get('stage')}). Wait for review_ready before applying decisions."
        )
    with jobs.JobLock(job_dir):
        summary = jobs.execute_apply(job_dir, args.decisions)
    _print_json({"job_dir": str(job_dir), "result": summary})
    return 0


def _cmd_export(args) -> int:
    job_dir = jobs.resolve_job_dir(args.job)
    active = _active_worker(job_dir)
    if active:
        raise jobs.JobError(
            f"Job is still running (stage={active.get('stage')}). Wait for it to finish before exporting."
        )
    if args.detach:
        store = jobs.JobStore(job_dir)
        previous = {
            "stage": store.data.get("stage"),
            "progress": store.data.get("progress"),
            "message": store.data.get("message"),
        }
        store.set(stage="exporting", message="export queued", error=None)
        try:
            jobs.spawn_worker(
                job_dir,
                "export",
                burn=args.burn,
                overwrite=args.overwrite,
                fmt=args.format,
            )
        except Exception as exc:
            store.set(**previous)
            raise jobs.JobError(f"Could not start the background export: {exc}") from exc
        status = jobs.status_for(job_dir)
        status["detached"] = True
        _print_json(status)
        return 0
    try:
        with jobs.JobLock(job_dir):
            status = jobs.execute_export(
                job_dir,
                burn=args.burn,
                overwrite=args.overwrite,
                fmt=args.format,
            )
    except (jobs.JobBusy, jobs.JobError):
        raise
    except Exception as exc:
        try:
            jobs.JobStore(job_dir).set(stage="failed", error=str(exc), message="export failed")
        except Exception:
            pass
        raise
    _print_json(status)
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ideasglow-subtitle",
        description="Local-first subtitle generation for video files, designed for AI agents.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    subparsers = parser.add_subparsers(dest="command", required=True)

    doctor = subparsers.add_parser("doctor", help="Check the local environment")
    doctor.set_defaults(func=lambda _args: _doctor())

    run = subparsers.add_parser("run", help="Extract audio, transcribe, and prepare the review report")
    run.add_argument("video")
    run.add_argument("--lang", default="auto", help="Language code (en, zh, ...) or auto")
    run.add_argument("--asr", choices=["local", "openai"], default="local", help="ASR backend")
    run.add_argument("--model", default=config.DEFAULT_LOCAL_MODEL, help="Local Whisper model name or path")
    run.add_argument("--asr-model", default=config.DEFAULT_API_MODEL, help="OpenAI-compatible transcription model")
    run.add_argument("--asr-api-base", default=config.DEFAULT_API_BASE, help="OpenAI-compatible API base URL")
    run.add_argument("--device", default="auto", help="auto, cpu, or cuda")
    run.add_argument("--compute-type", default="auto", help="auto, int8, float16, ...")
    run.add_argument("--chunk-seconds", type=float, default=None, help="Robustness chunk size in seconds")
    run.add_argument("--vad", action=argparse.BooleanOptionalAction, default=True, help="Use VAD in local transcription")
    run.add_argument("--low-confidence", type=float, default=0.55, help="Flag words below this ASR confidence")
    run.add_argument("--glossary", default=None, help="JSON file with wrong/correct term pairs")
    run.add_argument("--hotwords", default=None, help="JSON file with product/technical terms")
    run.add_argument("--work-dir", default=None, help="Directory for job artifacts")
    run.add_argument("--output-dir", default=None, help="Directory for final subtitle files")
    run.add_argument("--format", default="srt,vtt", help="Final formats: srt,vtt")
    run.add_argument("--max-line-chars", type=int, default=None, help="Max characters per subtitle line")
    run.add_argument("--max-lines", type=int, default=2, help="Max lines per subtitle cue")
    run.add_argument("--auto", action="store_true", help="Export immediately without waiting for agent review")
    run.add_argument("--burn", action="store_true", help="With --auto: also burn subtitles into the video")
    run.add_argument("--overwrite", action="store_true", help="Allow replacing existing output files")
    run.add_argument("--detach", action="store_true", help="Run in the background and return a job directory")
    run.set_defaults(func=_cmd_run)

    status = subparsers.add_parser("status", help="Show job status")
    status.add_argument("job", help="Job work directory or video path")
    status.set_defaults(func=_cmd_status)

    report = subparsers.add_parser("report", help="Show subtitle review candidates (paged)")
    report.add_argument("job", help="Job work directory")
    report.add_argument("--offset", type=int, default=0)
    report.add_argument("--limit", type=int, default=40)
    report.add_argument("--unresolved-only", action="store_true")
    report.set_defaults(func=_cmd_report)

    transcript = subparsers.add_parser("transcript", help="Show transcript segments (paged, for agent review)")
    transcript.add_argument("job", help="Job work directory")
    transcript.add_argument("--offset", type=int, default=0)
    transcript.add_argument("--limit", type=int, default=80)
    transcript.add_argument("--with-words", action="store_true")
    transcript.set_defaults(func=_cmd_transcript)

    frames = subparsers.add_parser("frames", help="Extract 3 frames around a segment or candidate")
    frames.add_argument("job", help="Job work directory")
    group = frames.add_mutually_exclusive_group(required=True)
    group.add_argument("--segment", type=int, help="Transcript segment id")
    group.add_argument("--candidate", help="Candidate id from the review report")
    frames.add_argument("--before", type=float, default=0.6)
    frames.add_argument("--after", type=float, default=0.6)
    frames.add_argument("--width", type=int, default=1024)
    frames.set_defaults(func=_cmd_frames)

    apply = subparsers.add_parser("apply", help="Apply review decisions to the transcript")
    apply.add_argument("job", help="Job work directory")
    apply.add_argument("decisions", help="Path to a decisions JSON file")
    apply.set_defaults(func=_cmd_apply)

    export = subparsers.add_parser("export", help="Write SRT/VTT and optionally burn subtitles into the video")
    export.add_argument("job", help="Job work directory")
    export.add_argument("--burn", action="store_true", help="Burn subtitles into an MP4")
    export.add_argument("--overwrite", action="store_true", help="Allow replacing existing outputs")
    export.add_argument("--format", default=None, help="Output formats: srt,vtt")
    export.add_argument("--detach", action="store_true", help="Burn in the background")
    export.set_defaults(func=_cmd_export)

    worker = subparsers.add_parser("_worker", help=argparse.SUPPRESS)
    worker.add_argument("job", help="Job work directory")
    worker.add_argument("mode", choices=["run", "export"])
    worker.add_argument("--burn", action="store_true")
    worker.add_argument("--overwrite", action="store_true")
    worker.add_argument("--format", default=None)
    worker.set_defaults(func=None)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        if args.command == "_worker":
            return jobs.worker_main(
                Path(args.job),
                args.mode,
                burn=args.burn,
                overwrite=args.overwrite,
                fmt=args.format,
            )
        return int(args.func(args))
    except (jobs.JobError, media.MediaError, asr.ASRError, config.ConfigError, FileNotFoundError, ValueError) as exc:
        return _error(str(exc))
    except KeyboardInterrupt:
        return _error("Interrupted", code=130)


if __name__ == "__main__":
    raise SystemExit(main())
