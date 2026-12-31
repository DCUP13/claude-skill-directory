#!/usr/bin/env python3
"""End-to-end smoke test for ideasglow-subtitle.

Run from the project root with:

    uv run --project . python scripts/smoke_test.py --video /path/to/clean.mp4 --burn

The input should be a video with no existing subtitles (neither a subtitle stream
nor burned-in captions). The script launches a real detached job, polls it, and
validates SRT/VTT parsing, cue ordering, optional frames, and optional burn output.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from ideasglow_subtitle import media


def _cli(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, "-m", "ideasglow_subtitle", *args],
        capture_output=True,
        text=True,
    )


def _json_from(proc: subprocess.CompletedProcess):
    if proc.returncode != 0:
        raise RuntimeError((proc.stderr or proc.stdout or "command failed").strip())
    return json.loads(proc.stdout)


def _parse_srt(path: Path) -> list[dict]:
    text = path.read_text(encoding="utf-8").strip()
    if not text:
        return []
    blocks = re.split(r"\n\s*\n", text)
    cues = []
    for block in blocks:
        lines = block.splitlines()
        if len(lines) < 3:
            raise ValueError(f"Malformed SRT block: {block[:120]!r}")
        match = re.fullmatch(
            r"(\d{2}):(\d{2}):(\d{2}),(\d{3}) --> (\d{2}):(\d{2}):(\d{2}),(\d{3})",
            lines[1].strip(),
        )
        if not match:
            raise ValueError(f"Malformed SRT timestamp: {lines[1]!r}")
        values = [int(value) for value in match.groups()]
        start = values[0] * 3600 + values[1] * 60 + values[2] + values[3] / 1000
        end = values[4] * 3600 + values[5] * 60 + values[6] + values[7] / 1000
        cues.append({"start": start, "end": end, "lines": lines[2:]})
    return cues


def _validate_subtitles(srt: Path, vtt: Path, duration: float) -> list[str]:
    errors: list[str] = []
    cues = _parse_srt(srt)
    if not cues:
        errors.append("SRT has no cues")
        return errors
    previous_end = -1.0
    for index, cue in enumerate(cues, start=1):
        if not (cue["start"] < cue["end"]):
            errors.append(f"cue {index}: start is not before end")
        if cue["start"] + 0.02 < previous_end:
            errors.append(
                f"cue {index}: overlaps previous cue ({cue['start']:.3f} < {previous_end:.3f})"
            )
        if cue["end"] > duration + 1.5:
            errors.append(f"cue {index}: ends after the media duration ({cue['end']:.3f})")
        if not any(line.strip() for line in cue["lines"]):
            errors.append(f"cue {index}: empty text")
        if len(cue["lines"]) > 2:
            errors.append(f"cue {index}: more than 2 lines")
        previous_end = max(previous_end, cue["end"])
    vtt_text = vtt.read_text(encoding="utf-8")
    if not vtt_text.startswith("WEBVTT"):
        errors.append("VTT does not start with WEBVTT")
    vtt_cues = len(re.findall(r"^\d{2}:\d{2}:\d{2}\.\d{3} --> ", vtt_text, re.MULTILINE))
    if vtt_cues != len(cues):
        errors.append(f"VTT cue count ({vtt_cues}) != SRT cue count ({len(cues)})")
    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--video", required=True, help="Video with no existing subtitles")
    parser.add_argument("--model", default="small", help="Local Whisper model or model path")
    parser.add_argument("--lang", default="auto", help="Language code or auto")
    parser.add_argument("--burn", action="store_true", help="Also burn subtitles and validate duration")
    parser.add_argument("--timeout", type=float, default=3600.0, help="Timeout in seconds")
    parser.add_argument("--work-dir", default=None, help="Optional fresh work directory")
    parser.add_argument("--output-dir", default=None, help="Optional output directory")
    args = parser.parse_args(argv)

    video = Path(args.video).expanduser().resolve()
    if not video.is_file():
        print(f"Video not found: {video}", file=sys.stderr)
        return 2
    temp_root = None
    if args.work_dir:
        work_dir = Path(args.work_dir).expanduser().resolve()
    else:
        temp_root = Path(tempfile.mkdtemp(prefix="ideasglow-smoke-"))
        work_dir = temp_root / "work"
    output_dir = (
        Path(args.output_dir).expanduser().resolve()
        if args.output_dir
        else (temp_root or work_dir.parent) / "out"
    )

    print(f"video: {video}")
    print(f"work_dir: {work_dir}")
    print(f"output_dir: {output_dir}")
    try:
        doctor = _json_from(_cli("doctor"))
        if not doctor.get("ok"):
            raise RuntimeError(f"doctor failed: {doctor}")
        print("doctor: ok")

        params = [
            "run",
            str(video),
            "--lang",
            args.lang,
            "--model",
            args.model,
            "--auto",
            "--detach",
            "--work-dir",
            str(work_dir),
            "--output-dir",
            str(output_dir),
        ]
        if args.burn:
            params.append("--burn")
        start = _json_from(_cli(*params))
        job_dir = start["job_dir"]
        print(f"job: {job_dir} ({start.get('job_id')})")
        deadline = time.monotonic() + args.timeout
        last_progress = -1.0
        while time.monotonic() < deadline:
            status = _json_from(_cli("status", job_dir))
            progress = float(status.get("progress") or 0.0)
            if progress != last_progress:
                print(f"  {status.get('stage')} {progress:.0%} {status.get('message') or ''}".rstrip())
                last_progress = progress
            stage = status.get("stage")
            if stage == "failed":
                raise RuntimeError(f"job failed: {status.get('error')}\n" + "\n".join(status.get("log_tail") or []))
            if stage == "complete":
                break
            time.sleep(1.0)
        else:
            raise RuntimeError(f"job did not finish within {args.timeout}s")

        transcript = json.loads(Path(status["paths"]["transcript"]).read_text(encoding="utf-8"))
        duration = float(transcript.get("duration") or 0.0)
        errors = _validate_subtitles(
            Path(status["paths"]["srt"]),
            Path(status["paths"]["vtt"]),
            duration,
        )
        print(
            f"transcript: language={transcript.get('language')} segments={len(transcript.get('segments', []))} "
            f"duration={duration:.2f}s"
        )
        print(f"cues: {len(_parse_srt(Path(status['paths']['srt'])))}")

        frames = _json_from(_cli("frames", job_dir, "--segment", "0", "--width", "512"))
        if not frames.get("frames"):
            errors.append("frames command returned no frames")
        if args.burn:
            burned = Path(status["paths"]["burned"])
            if not burned.is_file() or burned.stat().st_size == 0:
                errors.append("burned MP4 is missing or empty")
            else:
                source_duration = media.probe_duration(video)
                output_duration = media.probe_duration(burned)
                if source_duration is not None and output_duration is not None:
                    if abs(source_duration - output_duration) > 2.0:
                        errors.append(
                            f"burned duration {output_duration:.2f}s != source {source_duration:.2f}s"
                        )

        if errors:
            print("SMOKE TEST FAILED", file=sys.stderr)
            for error in errors:
                print(f"  - {error}", file=sys.stderr)
            return 1
        print("SMOKE TEST PASSED")
        if temp_root:
            print(f"artifacts kept at: {temp_root}")
        return 0
    except Exception as exc:
        print("SMOKE TEST FAILED", file=sys.stderr)
        print(f"  - {exc}", file=sys.stderr)
        if temp_root:
            print(f"artifacts kept at: {temp_root}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
