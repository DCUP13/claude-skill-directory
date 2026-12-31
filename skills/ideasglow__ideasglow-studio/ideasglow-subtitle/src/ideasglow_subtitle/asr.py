from __future__ import annotations

import json
import re
import time
import urllib.error
import urllib.request
import uuid
from pathlib import Path
from typing import Callable, Iterable

from . import config, media, subtitles
from .util import atomic_write_json, read_json


class ASRError(RuntimeError):
    pass


ProgressCallback = Callable[[float, str], None]


def _r(value: float) -> float:
    return round(float(value), 3)


def _noop_progress(fraction: float, message: str) -> None:
    return None


def resolve_device(device: str | None, compute_type: str | None) -> tuple[str, str]:
    if not device or device == "auto":
        try:
            import ctranslate2

            device = "cuda" if ctranslate2.get_cuda_device_count() > 0 else "cpu"
        except Exception:
            device = "cpu"
    if not compute_type or compute_type == "auto":
        compute_type = "float16" if str(device).startswith("cuda") else "int8"
    return str(device), str(compute_type)


def _normalize_whisper_word(word, offset: float) -> dict | None:
    text = getattr(word, "word", None)
    if text is None:
        text = getattr(word, "text", None)
    start = getattr(word, "start", None)
    end = getattr(word, "end", None)
    if not text or start is None or end is None:
        return None
    probability = getattr(word, "probability", None)
    return {
        "word": str(text),
        "start": _r(float(start) + offset),
        "end": _r(float(end) + offset),
        "probability": _r(probability) if isinstance(probability, (int, float)) else None,
    }


def _normalize_api_word(word: dict, offset: float) -> dict | None:
    if not isinstance(word, dict):
        return None
    text = word.get("word") or word.get("text")
    start = word.get("start")
    end = word.get("end")
    if not text or start is None or end is None:
        return None
    probability = word.get("probability")
    return {
        "word": str(text),
        "start": _r(float(start) + offset),
        "end": _r(float(end) + offset),
        "probability": _r(probability) if isinstance(probability, (int, float)) else None,
    }


def build_segments_from_words(
    words: Iterable[dict],
    *,
    max_duration: float = 12.0,
    max_gap: float = 1.5,
) -> list[dict]:
    """Group word tokens into sentence-ish segments without losing word timings."""
    ordered = sorted(
        (dict(word) for word in words if str(word.get("word") or "").strip()),
        key=lambda item: (float(item.get("start", 0)), float(item.get("end", 0))),
    )
    segments: list[dict] = []
    current: list[dict] = []

    def flush() -> None:
        if not current:
            return
        text = "".join(str(item["word"]) for item in current).strip()
        if text:
            segments.append(
                {
                    "start": current[0]["start"],
                    "end": current[-1]["end"],
                    "text": text,
                    "words": list(current),
                }
            )
        current.clear()

    for word in ordered:
        if current:
            previous = current[-1]
            ended = str(previous["word"]).rstrip().endswith((".", "!", "?", "。", "！", "？", "…"))
            if (
                float(word["start"]) - float(previous["end"]) > max_gap
                or float(word["end"]) - float(current[0]["start"]) > max_duration
                or ended
            ):
                flush()
        current.append(word)
    flush()
    return segments


def merge_ascii_fragments(words: list[dict]) -> list[dict]:
    """Join tokenizer fragments such as ``sk`` + ``ill`` or ``4.`` + ``6``.

    Whisper word timestamps occasionally split an ASCII word into pieces even
    though the segment text is intact. Tokens that start with whitespace are
    genuinely new words, so only fragments without leading whitespace are joined.
    """
    merged: list[dict] = []
    for word in words:
        text = str(word.get("word") or "")
        if not text.strip():
            continue
        if (
            merged
            and text[:1] and not text[:1].isspace()
            and all(ord(char) < 128 for char in text)
            and all(ord(char) < 128 for char in str(merged[-1].get("word") or ""))
            and str(merged[-1].get("word") or "").strip()
        ):
            previous = merged[-1]
            previous["word"] = str(previous.get("word") or "") + text
            previous["end"] = max(float(previous.get("end", 0.0)), float(word.get("end", previous.get("end", 0.0))))
            probabilities = [
                value
                for value in (previous.get("probability"), word.get("probability"))
                if isinstance(value, (int, float))
            ]
            if probabilities:
                previous["probability"] = round(min(probabilities), 3)
            continue
        merged.append(dict(word))
    return merged


def _chunk_cache_dir(work_dir: Path, provider: str) -> Path:
    target = Path(work_dir) / "asr-chunks" / provider
    target.mkdir(parents=True, exist_ok=True)
    return target


def _chunk_cache_path(work_dir: Path, provider: str, index: int) -> Path:
    return _chunk_cache_dir(work_dir, provider) / f"chunk-{index:04d}.json"


def _finish_chunks(
    payloads: list[dict],
    *,
    audio_wav: Path,
    language: str,
    duration: float,
    provider: str,
    model: str,
) -> dict:
    if len(payloads) == 1:
        segments = payloads[0].get("segments") or []
        detected = payloads[0].get("language") or language
        return {
            "schema": 1,
            "provider": provider,
            "model": model,
            "language": detected or "und",
            "duration": _r(duration),
            "segments": [
                {
                    "start": _r(segment.get("start", 0.0)),
                    "end": _r(segment.get("end", segment.get("start", 0.0))),
                    "text": str(segment.get("text") or "").strip(),
                    "words": merge_ascii_fragments(segment.get("words") or []),
                }
                for segment in segments
                if str(segment.get("text") or "").strip()
            ],
        }
    # Multi-chunk: every useful segment has word timings, so merge at word level.
    all_words: list[dict] = []
    every_segment_has_words = True
    normalized_cache: dict[str, str] = {}

    def normalized(word: dict) -> str:
        raw = str(word.get("word") or "")
        if raw not in normalized_cache:
            normalized_cache[raw] = re.sub(r"[^\w]+", "", raw.casefold())
        return normalized_cache[raw]

    def is_duplicate(word: dict, chunk_index: int) -> bool:
        token = normalized(word)
        if not token:
            return False
        start = float(word.get("start", 0.0))
        end = float(word.get("end", start))
        for previous in reversed(all_words[-16:]):
            if previous.get("_chunk") == chunk_index:
                continue
            if normalized(previous) != token:
                continue
            previous_start = float(previous.get("start", 0.0))
            previous_end = float(previous.get("end", previous_start))
            overlap = min(end, previous_end) - max(start, previous_start)
            shorter = max(0.001, min(end - start, previous_end - previous_start))
            if overlap / shorter >= 0.5 or (
                abs(start - previous_start) <= 0.25 and abs(end - previous_end) <= 0.25
            ):
                return True
        return False

    for chunk_index, payload in enumerate(payloads):
        core_start = float(payload.get("core_start", 0.0))
        core_end = float(payload.get("core_end", core_start))
        chunk_words: list[dict] = []
        for segment in payload.get("segments") or []:
            words = merge_ascii_fragments(segment.get("words") or [])
            if not words and str(segment.get("text") or "").strip():
                every_segment_has_words = False
            for word in words:
                midpoint = (float(word.get("start", 0.0)) + float(word.get("end", 0.0))) / 2.0
                if core_start <= midpoint < core_end:
                    chunk_words.append({**word, "_chunk": chunk_index})
        chunk_words.sort(key=lambda item: (float(item.get("start", 0.0)), float(item.get("end", 0.0))))
        for word in chunk_words:
            if not is_duplicate(word, chunk_index):
                all_words.append(word)
    if every_segment_has_words and all_words:
        detected = payloads[0].get("language") or language
        plain_words = [
            {key: value for key, value in word.items() if key != "_chunk"}
            for word in all_words
        ]
        if subtitles.is_chinese_language(detected):
            merged_text = "".join(str(word.get("word") or "") for word in plain_words).strip()
            merged_words = subtitles.merge_cjk_words(plain_words, merged_text)
            if merged_words:
                plain_words = merged_words
        segments = build_segments_from_words(plain_words)
        return {
            "schema": 1,
            "provider": provider,
            "model": model,
            "language": detected or "und",
            "duration": _r(duration),
            "segments": segments,
        }
    # Segment-only providers: keep segments whose midpoint belongs to the core.
    merged: list[dict] = []
    for payload in payloads:
        core_start = float(payload.get("core_start", 0.0))
        core_end = float(payload.get("core_end", core_start))
        for segment in payload.get("segments") or []:
            midpoint = (float(segment.get("start", 0.0)) + float(segment.get("end", 0.0))) / 2.0
            if core_start <= midpoint < core_end:
                merged.append(
                    {
                        "start": _r(segment.get("start", 0.0)),
                        "end": _r(segment.get("end", segment.get("start", 0.0))),
                        "text": str(segment.get("text") or "").strip(),
                        "words": segment.get("words") or [],
                    }
                )
    merged.sort(key=lambda item: (item["start"], item["end"]))
    detected = payloads[0].get("language") or language
    return {
        "schema": 1,
        "provider": provider,
        "model": model,
        "language": detected or "und",
        "duration": _r(duration),
        "segments": merged,
    }


def transcribe_local(
    audio_wav: Path,
    work_dir: Path,
    *,
    language: str | None,
    model: str = config.DEFAULT_LOCAL_MODEL,
    chunk_seconds: float = 1200.0,
    vad: bool = True,
    hotwords: list[str] | None = None,
    device: str = "auto",
    compute_type: str = "auto",
    progress: ProgressCallback | None = None,
    **_,
) -> dict:
    progress = progress or _noop_progress
    from faster_whisper import WhisperModel

    duration = media.wave_duration(audio_wav)
    chunks = media.build_chunks(
        audio_wav,
        Path(work_dir) / "audio-chunks",
        chunk_seconds=float(chunk_seconds),
        pad_seconds=1.0,
    )
    resolved_device, resolved_compute = resolve_device(device, compute_type)
    progress(0.02, f"loading local Whisper model ({model}, {resolved_device}/{resolved_compute})")
    try:
        whisper = WhisperModel(str(model), device=resolved_device, compute_type=resolved_compute)
    except Exception as exc:
        raise ASRError(f"Could not load local Whisper model '{model}': {exc}") from exc
    progress(0.06, "model loaded")
    hotword_text = ", ".join(hotwords or []) or None
    if hotword_text and len(hotword_text) > 1200:
        hotword_text = hotword_text[:1200]
    current_language = language
    info_language = language or ""
    payloads: list[dict] = []
    total = len(chunks)
    for index, chunk in enumerate(chunks):
        cache_path = _chunk_cache_path(work_dir, "local", index)
        if cache_path.exists():
            payload = read_json(cache_path)
            if payload.get("language") and not current_language:
                current_language = payload["language"]
            if payload.get("language") and not info_language:
                info_language = payload["language"]
            payloads.append(payload)
            progress(0.06 + 0.88 * (index + 1) / total, f"chunk {index + 1}/{total} loaded from cache")
            chunk_path = Path(chunk["path"])
            if chunk_path != Path(audio_wav) and chunk_path.exists():
                try:
                    chunk_path.unlink()
                except OSError:
                    pass
            continue
        progress(0.06 + 0.88 * index / total, f"transcribing chunk {index + 1}/{total}")
        try:
            segments_iter, info = whisper.transcribe(
                str(chunk["path"]),
                language=current_language,
                task="transcribe",
                beam_size=5,
                word_timestamps=True,
                vad_filter=bool(vad),
                hotwords=hotword_text,
            )
        except Exception as exc:
            raise ASRError(f"Local transcription failed for chunk {index + 1}: {exc}") from exc
        detected = getattr(info, "language", None)
        if detected and not current_language:
            current_language = detected
        if detected and not info_language:
            info_language = detected
        cut_start = float(chunk["cut_start"])
        cut_duration = max(0.001, float(chunk["cut_end"]) - cut_start)
        chunk_segments: list[dict] = []
        for segment in segments_iter:
            words = []
            for raw_word in segment.words or []:
                word = _normalize_whisper_word(raw_word, cut_start)
                if word:
                    words.append(word)
            text = str(segment.text or "").strip()
            if text:
                chunk_segments.append(
                    {
                        "start": _r(float(segment.start) + cut_start),
                        "end": _r(float(segment.end) + cut_start),
                        "text": text,
                        "words": words,
                    }
                )
            relative_end = min(1.0, max(0.0, float(segment.end) / cut_duration))
            progress(
                0.06 + 0.88 * ((index + relative_end) / total),
                f"transcribing chunk {index + 1}/{total}",
            )
        payload = {
            "index": index,
            "core_start": chunk["core_start"],
            "core_end": chunk["core_end"],
            "cut_start": chunk["cut_start"],
            "cut_end": chunk["cut_end"],
            "language": current_language or info_language or language or "",
            "segments": chunk_segments,
        }
        atomic_write_json(cache_path, payload)
        payloads.append(payload)
        chunk_path = Path(chunk["path"])
        if chunk_path != Path(audio_wav) and chunk_path.exists():
            try:
                chunk_path.unlink()
            except OSError:
                pass
        progress(0.06 + 0.88 * (index + 1) / total, f"chunk {index + 1}/{total} done")
    result = _finish_chunks(
        payloads,
        audio_wav=Path(audio_wav),
        language=info_language or language or "",
        duration=duration,
        provider="local",
        model=str(model),
    )
    progress(0.96, "transcription complete")
    return result


def _multipart(fields: list[tuple[str, str]], file_name: str, file_bytes: bytes) -> tuple[str, bytes]:
    boundary = f"----ideasglow{uuid.uuid4().hex}"
    pieces: list[bytes] = []
    for name, value in fields:
        pieces.append(f"--{boundary}\r\n".encode("utf-8"))
        pieces.append(f'Content-Disposition: form-data; name="{name}"\r\n\r\n'.encode("utf-8"))
        pieces.append(str(value).encode("utf-8"))
        pieces.append(b"\r\n")
    pieces.append(f"--{boundary}\r\n".encode("utf-8"))
    pieces.append(
        f'Content-Disposition: form-data; name="file"; filename="{file_name}"\r\n'.encode("utf-8")
    )
    pieces.append(b"Content-Type: audio/wav\r\n\r\n")
    pieces.append(file_bytes)
    pieces.append(b"\r\n")
    pieces.append(f"--{boundary}--\r\n".encode("utf-8"))
    return boundary, b"".join(pieces)


def _api_request(
    *,
    api_base: str,
    api_key: str,
    model: str,
    audio_path: Path,
    language: str | None,
    hotwords: list[str] | None,
    include_word_timestamps: bool,
) -> dict:
    fields = [
        ("model", model),
        ("response_format", "verbose_json"),
    ]
    if language:
        fields.append(("language", language))
    if include_word_timestamps:
        fields.append(("timestamp_granularities[]", "word"))
    if hotwords:
        prompt = "Proper nouns, product names and technical terms: " + ", ".join(hotwords)
        fields.append(("prompt", prompt[:900]))
    boundary, body = _multipart(fields, audio_path.name, audio_path.read_bytes())
    url = api_base.rstrip("/") + "/audio/transcriptions"
    request = urllib.request.Request(
        url,
        data=body,
        method="POST",
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": f"multipart/form-data; boundary={boundary}",
            "Accept": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=1800) as response:
            raw = response.read()
    except urllib.error.HTTPError as exc:
        detail = ""
        try:
            detail = exc.read().decode("utf-8", errors="replace")[:800]
        except Exception:
            pass
        raise ASRError(f"ASR API returned HTTP {exc.code}: {detail}") from exc
    except urllib.error.URLError as exc:
        raise ASRError(f"Could not reach ASR API: {exc.reason}") from exc
    try:
        return json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ASRError(f"ASR API returned invalid JSON: {exc}") from exc


def transcribe_openai(
    audio_wav: Path,
    work_dir: Path,
    *,
    language: str | None,
    model: str = config.DEFAULT_API_MODEL,
    api_base: str = config.DEFAULT_API_BASE,
    api_key: str | None = None,
    chunk_seconds: float = 600.0,
    hotwords: list[str] | None = None,
    progress: ProgressCallback | None = None,
    **_,
) -> dict:
    progress = progress or _noop_progress
    api_key = api_key or config.asr_api_key()
    if not api_key:
        raise ASRError(
            "No ASR API key is configured. Set IDEASGLOW_SUBTITLE_ASR_API_KEY or OPENAI_API_KEY, "
            "or use the local ASR backend (--asr local)."
        )
    duration = media.wave_duration(audio_wav)
    chunks = media.build_chunks(
        audio_wav,
        Path(work_dir) / "audio-chunks",
        chunk_seconds=float(chunk_seconds),
        pad_seconds=0.75,
    )
    for chunk in chunks:
        path = Path(chunk["path"])
        if path.stat().st_size > 24 * 1024 * 1024:
            raise ASRError(
                f"Audio chunk {path.name} is larger than 24 MB. "
                "Use a smaller --chunk-seconds value (600 is a good default) or the local backend."
            )
    current_language = language
    info_language = language or ""
    payloads: list[dict] = []
    total = len(chunks)
    for index, chunk in enumerate(chunks):
        cache_path = _chunk_cache_path(work_dir, "openai", index)
        if cache_path.exists():
            payload = read_json(cache_path)
            if payload.get("language") and not current_language:
                current_language = payload["language"]
            if payload.get("language") and not info_language:
                info_language = payload["language"]
            payloads.append(payload)
            progress(0.06 + 0.88 * (index + 1) / total, f"chunk {index + 1}/{total} loaded from cache")
            path = Path(chunk["path"])
            if path != Path(audio_wav) and path.exists():
                try:
                    path.unlink()
                except OSError:
                    pass
            continue
        progress(0.06 + 0.88 * index / total, f"uploading chunk {index + 1}/{total} to ASR API")
        try:
            result = _api_request(
                api_base=api_base,
                api_key=api_key,
                model=model,
                audio_path=Path(chunk["path"]),
                language=current_language,
                hotwords=hotwords,
                include_word_timestamps=True,
            )
        except ASRError:
            # Not every OpenAI-compatible provider accepts word timestamp granularities.
            try:
                result = _api_request(
                    api_base=api_base,
                    api_key=api_key,
                    model=model,
                    audio_path=Path(chunk["path"]),
                    language=current_language,
                    hotwords=hotwords,
                    include_word_timestamps=False,
                )
            except ASRError as exc:
                raise ASRError(f"ASR API transcription failed for chunk {index + 1}: {exc}") from exc
        detected = result.get("language")
        if detected and not current_language:
            current_language = str(detected)
        if detected and not info_language:
            info_language = str(detected)
        cut_start = float(chunk["cut_start"])
        top_words = result.get("words") if isinstance(result.get("words"), list) else []
        chunk_segments: list[dict] = []
        for raw_segment in result.get("segments") or []:
            if not isinstance(raw_segment, dict):
                continue
            seg_start = raw_segment.get("start")
            seg_end = raw_segment.get("end")
            text = str(raw_segment.get("text") or "").strip()
            if seg_start is None or seg_end is None or not text:
                continue
            raw_words = raw_segment.get("words")
            if not isinstance(raw_words, list) or not raw_words:
                if top_words:
                    raw_words = [
                        item
                        for item in top_words
                        if isinstance(item, dict)
                        and item.get("start") is not None
                        and item.get("end") is not None
                        and float(item["start"]) >= float(seg_start)
                        and float(item["start"]) < float(seg_end)
                    ]
                else:
                    raw_words = []
            words = []
            for item in raw_words:
                if isinstance(item, dict):
                    word = _normalize_api_word(item, cut_start)
                    if word:
                        words.append(word)
            chunk_segments.append(
                {
                    "start": _r(float(seg_start) + cut_start),
                    "end": _r(float(seg_end) + cut_start),
                    "text": text,
                    "words": words,
                }
            )
        if not chunk_segments:
            raise ASRError(
                "ASR API response had no timestamped segments. "
                "Use a transcription model that supports verbose_json segments/word timestamps."
            )
        payload = {
            "index": index,
            "core_start": chunk["core_start"],
            "core_end": chunk["core_end"],
            "cut_start": chunk["cut_start"],
            "cut_end": chunk["cut_end"],
            "language": current_language or info_language or language or "",
            "segments": chunk_segments,
        }
        atomic_write_json(cache_path, payload)
        payloads.append(payload)
        path = Path(chunk["path"])
        if path != Path(audio_wav) and path.exists():
            try:
                path.unlink()
            except OSError:
                pass
        progress(0.06 + 0.88 * (index + 1) / total, f"chunk {index + 1}/{total} done")
    result = _finish_chunks(
        payloads,
        audio_wav=Path(audio_wav),
        language=info_language or language or "",
        duration=duration,
        provider="openai",
        model=str(model),
    )
    progress(0.96, "transcription complete")
    return result


def transcribe(
    audio_wav: Path,
    work_dir: Path,
    *,
    asr: str,
    options: dict,
    progress: ProgressCallback | None = None,
) -> dict:
    if asr == "local":
        return transcribe_local(audio_wav, work_dir, progress=progress, **options)
    if asr in {"openai", "api"}:
        return transcribe_openai(audio_wav, work_dir, progress=progress, **options)
    raise ASRError(f"Unknown ASR backend: {asr}")
