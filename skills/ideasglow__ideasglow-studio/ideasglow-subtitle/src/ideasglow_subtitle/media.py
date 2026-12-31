from __future__ import annotations

import functools
import os
import shutil
import subprocess
import wave
from pathlib import Path
from typing import Callable, Iterable


class MediaError(RuntimeError):
    pass


@functools.lru_cache(maxsize=1)
def _imageio_ffmpeg() -> str | None:
    try:
        import imageio_ffmpeg

        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return None


def _candidate_ffmpegs() -> list[str]:
    candidates: list[str] = []
    env = os.environ.get("IDEASGLOW_SUBTITLE_FFMPEG")
    if env:
        candidates.append(env)
    found = shutil.which("ffmpeg")
    if found:
        candidates.append(found)
    bundled = _imageio_ffmpeg()
    if bundled:
        candidates.append(bundled)
    unique: list[str] = []
    for item in candidates:
        if item and item not in unique:
            unique.append(item)
    return unique


def _works(binary: str) -> bool:
    try:
        result = subprocess.run(
            [binary, "-hide_banner", "-version"],
            capture_output=True,
            text=True,
            timeout=20,
        )
        return result.returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


@functools.lru_cache(maxsize=32)
def _filter_set(binary: str) -> str:
    try:
        result = subprocess.run(
            [binary, "-hide_banner", "-filters"],
            capture_output=True,
            text=True,
            timeout=20,
        )
        return result.stdout.lower() if result.returncode == 0 else ""
    except (OSError, subprocess.SubprocessError):
        return ""


def has_libass(binary: str) -> bool:
    filters = _filter_set(binary)
    return " subtitles " in filters or " ass " in filters


def find_ffmpeg(require_libass: bool = False) -> str:
    for binary in _candidate_ffmpegs():
        if not _works(binary):
            continue
        if require_libass and not has_libass(binary):
            continue
        return binary
    if require_libass:
        raise MediaError(
            "No ffmpeg with libass (the 'subtitles' filter) was found. "
            "Install ffmpeg with libass, or set IDEASGLOW_SUBTITLE_FFMPEG to a suitable binary."
        )
    raise MediaError("ffmpeg was not found. Install ffmpeg or the imageio-ffmpeg package.")


def ffmpeg_version(binary: str) -> str:
    try:
        result = subprocess.run(
            [binary, "-hide_banner", "-version"], capture_output=True, text=True, timeout=20
        )
        first = (result.stdout or "").splitlines()
        return first[0].strip() if first else "unknown"
    except (OSError, subprocess.SubprocessError):
        return "unknown"


def _run(command: list[str], *, cwd: Path | None = None, timeout: int | None = None) -> subprocess.CompletedProcess:
    try:
        return subprocess.run(
            command,
            cwd=str(cwd) if cwd else None,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
    except subprocess.TimeoutExpired as exc:
        raise MediaError(f"ffmpeg timed out after {timeout}s") from exc
    except OSError as exc:
        raise MediaError(f"Could not run ffmpeg: {exc}") from exc


def extract_audio(video: Path, audio_wav: Path) -> None:
    video = Path(video)
    audio_wav = Path(audio_wav)
    if not video.is_file():
        raise MediaError(f"Video not found: {video}")
    audio_wav.parent.mkdir(parents=True, exist_ok=True)
    binary = find_ffmpeg()
    result = _run(
        [
            binary,
            "-y",
            "-hide_banner",
            "-loglevel",
            "error",
            "-nostdin",
            "-i",
            str(video),
            "-vn",
            "-sn",
            "-dn",
            "-ac",
            "1",
            "-ar",
            "16000",
            "-c:a",
            "pcm_s16le",
            str(audio_wav),
        ]
    )
    if result.returncode != 0 or not audio_wav.exists() or audio_wav.stat().st_size <= 44:
        detail = (result.stderr or result.stdout or "unknown ffmpeg error").strip()
        raise MediaError(f"Could not extract audio with ffmpeg: {detail[-1000:]}")


def wave_duration(path: Path) -> float:
    try:
        with wave.open(str(path), "rb") as handle:
            rate = handle.getframerate()
            return handle.getnframes() / float(rate) if rate else 0.0
    except (OSError, wave.Error) as exc:
        raise MediaError(f"Could not read WAV file {path}: {exc}") from exc


def build_chunks(
    audio_wav: Path,
    chunk_dir: Path,
    *,
    chunk_seconds: float,
    pad_seconds: float = 1.0,
) -> list[dict]:
    """Split a 16 kHz mono WAV into overlapping chunks with a core interval.

    Each chunk covers [core_start, core_end) and is read from [cut_start, cut_end)
    so words near a boundary can be transcribed from either side. A short file
    is returned as a single chunk pointing at the original WAV.
    """
    if chunk_seconds <= 0:
        raise MediaError("chunk_seconds must be positive")
    audio_wav = Path(audio_wav)
    chunk_dir = Path(chunk_dir)
    try:
        with wave.open(str(audio_wav), "rb") as reader:
            rate = reader.getframerate()
            channels = reader.getnchannels()
            width = reader.getsampwidth()
            frames = reader.getnframes()
            if rate <= 0 or channels != 1 or width != 2:
                raise MediaError("Expected a 16 kHz mono 16-bit WAV recording")
            duration = frames / float(rate)
            chunk_count = max(1, int((duration + chunk_seconds - 1e-9) // chunk_seconds))
            if chunk_count == 1:
                return [
                    {
                        "index": 0,
                        "core_start": 0.0,
                        "core_end": duration,
                        "cut_start": 0.0,
                        "cut_end": duration,
                        "path": audio_wav,
                        "duration": duration,
                    }
                ]
            chunk_dir.mkdir(parents=True, exist_ok=True)
            chunks: list[dict] = []
            for index in range(chunk_count):
                core_start = index * chunk_seconds
                core_end = min(duration, (index + 1) * chunk_seconds)
                cut_start = max(0.0, core_start - pad_seconds)
                cut_end = min(duration, core_end + pad_seconds)
                start_frame = int(round(cut_start * rate))
                end_frame = min(frames, int(round(cut_end * rate)))
                target = chunk_dir / f"chunk-{index:04d}.wav"
                if not target.exists():
                    reader.setpos(start_frame)
                    data = reader.readframes(max(0, end_frame - start_frame))
                    with wave.open(str(target), "wb") as writer:
                        writer.setnchannels(channels)
                        writer.setsampwidth(width)
                        writer.setframerate(rate)
                        writer.writeframes(data)
                chunks.append(
                    {
                        "index": index,
                        "core_start": core_start,
                        "core_end": core_end,
                        "cut_start": start_frame / float(rate),
                        "cut_end": end_frame / float(rate),
                        "path": target,
                        "duration": core_end - core_start,
                    }
                )
            return chunks
    except (OSError, wave.Error) as exc:
        raise MediaError(f"Could not split WAV file {audio_wav}: {exc}") from exc


def probe_duration(video: Path) -> float | None:
    binary = find_ffmpeg()
    result = _run([binary, "-hide_banner", "-i", str(video)])
    text = result.stderr or ""
    for line in text.splitlines():
        line = line.strip()
        if line.startswith("Duration:"):
            raw = line.split("Duration:", 1)[1].strip().split(",", 1)[0]
            try:
                hours, minutes, seconds = raw.split(":")
                return int(hours) * 3600 + int(minutes) * 60 + float(seconds)
            except (ValueError, IndexError):
                return None
    return None


def extract_frames(
    video: Path,
    times: Iterable[float],
    destination: Path,
    *,
    prefix: str,
    width: int = 1024,
) -> list[dict]:
    binary = find_ffmpeg()
    destination = Path(destination)
    destination.mkdir(parents=True, exist_ok=True)
    frames: list[dict] = []
    for index, timestamp in enumerate(times, start=1):
        moment = max(0.0, float(timestamp))
        target = destination / f"{prefix}-{index}.jpg"
        result = _run(
            [
                binary,
                "-y",
                "-hide_banner",
                "-loglevel",
                "error",
                "-nostdin",
                "-ss",
                f"{moment:.3f}",
                "-i",
                str(video),
                "-frames:v",
                "1",
                "-vf",
                f"scale='min({int(width)},iw)':-2",
                "-q:v",
                "3",
                str(target),
            ],
            timeout=120,
        )
        if result.returncode != 0 or not target.exists():
            detail = (result.stderr or result.stdout or "unknown ffmpeg error").strip()
            raise MediaError(f"Could not extract a frame at {moment:.3f}s: {detail[-500:]}")
        frames.append({"time": round(moment, 3), "path": str(target)})
    return frames


def burn_subtitles(
    video: Path,
    srt_path: Path,
    output_path: Path,
    work_dir: Path,
    *,
    overwrite: bool = False,
    progress: Callable[[float | None], None] | None = None,
) -> None:
    binary = find_ffmpeg(require_libass=True)
    video = Path(video).resolve()
    output_path = Path(output_path)
    if output_path.exists() and not overwrite:
        raise MediaError(f"Output already exists: {output_path} (use --overwrite to replace it)")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    work_dir = Path(work_dir)
    safe_srt = work_dir / "burn.srt"
    shutil.copyfile(srt_path, safe_srt)
    style = (
        "FontName=Arial,FontSize=18,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,"
        "BorderStyle=1,Outline=1,Shadow=0,Alignment=2,MarginV=20"
    )
    vf = f"subtitles=burn.srt:force_style='{style}'"
    command = [
        binary,
        "-y",
        "-hide_banner",
        "-loglevel",
        "error",
        "-nostdin",
        "-i",
        str(video),
        "-map",
        "0:v:0",
        "-map",
        "0:a:0?",
        "-vf",
        vf,
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-crf",
        "20",
        "-pix_fmt",
        "yuv420p",
        "-c:a",
        "aac",
        "-b:a",
        "160k",
        "-movflags",
        "+faststart",
        "-progress",
        "pipe:1",
        "-nostats",
        str(output_path.resolve()),
    ]
    duration = probe_duration(video)
    try:
        process = subprocess.Popen(
            command,
            cwd=str(work_dir),
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
        )
    except OSError as exc:
        raise MediaError(f"Could not run ffmpeg: {exc}") from exc
    errors: list[str] = []
    assert process.stdout is not None
    for raw_line in process.stdout:
        line = raw_line.strip()
        if line.startswith("out_time_us=") or line.startswith("out_time_ms="):
            try:
                microseconds = float(line.split("=", 1)[1])
                if duration and progress and microseconds >= 0:
                    progress(min(1.0, microseconds / 1_000_000.0 / duration))
            except ValueError:
                pass
        elif line and not line.startswith(("frame=", "fps=", "stream_0_", "bitrate=", "total_size=", "out_time=", "dup_frames=", "drop_frames=", "speed=", "progress=")):
            errors.append(line)
    return_code = process.wait()
    if return_code != 0 or not output_path.exists() or output_path.stat().st_size == 0:
        detail = "\n".join(errors[-12:]) or "unknown ffmpeg error"
        raise MediaError(f"ffmpeg could not burn subtitles: {detail}")
    if progress:
        progress(1.0)
