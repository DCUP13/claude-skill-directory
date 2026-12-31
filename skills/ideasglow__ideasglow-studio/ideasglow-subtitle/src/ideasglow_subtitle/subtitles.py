from __future__ import annotations

import re
import textwrap
from pathlib import Path
from typing import Any

from .util import atomic_write_text


SENTENCE_END = ".!?。！？…"
TRAILING_CLOSERS = "\"'”’」』）)]}"


def _ends_sentence(text: str) -> bool:
    value = str(text or "").rstrip()
    while value and value[-1] in TRAILING_CLOSERS:
        value = value[:-1].rstrip()
    return bool(value) and value[-1] in SENTENCE_END


def default_max_chars(language: str | None) -> int:
    lang = (language or "").lower().replace("_", "-")
    if lang.startswith(("zh", "ja", "ko")) or lang in {"chinese", "mandarin", "cantonese", "japanese", "korean"}:
        return 16
    return 42


def _word_text(words: list[dict]) -> str:
    return "".join(str(word.get("word") or "") for word in words).strip()


def _is_cjk_language(language: str | None) -> bool:
    lang = (language or "").lower().replace("_", "-")
    return lang.startswith(("zh", "ja", "ko")) or lang in {
        "chinese",
        "mandarin",
        "cantonese",
        "japanese",
        "korean",
    }


def is_chinese_language(language: str | None) -> bool:
    lang = (language or "").lower().replace("_", "-")
    return lang.startswith("zh") or lang in {"chinese", "mandarin", "cantonese"}


_CJK_SPACE = re.compile(r"(?<=[\u3400-\u4dbf\u4e00-\u9fff])\s+(?=[\u3400-\u4dbf\u4e00-\u9fff])")


def normalize_cjk_spaces(text: str) -> str:
    """Chinese subtitles do not normally put spaces between Chinese characters."""
    return "\n".join(_CJK_SPACE.sub("", line) for line in str(text or "").split("\n"))


def merge_cjk_words(words: list[dict], text: str) -> list[dict] | None:
    """Merge character-level Chinese tokens into jieba words for nicer line breaks.

    Whisper often emits one-character word tokens for Chinese. Breaking subtitles
    at those tokens splits ordinary words (内/容, 学/习). Jieba gives display word
    boundaries; timings are taken from the first and last word token covered by
    each jieba token. Returns None if the tokens cannot be aligned with the text.
    """
    if not words or not text:
        return None
    try:
        import jieba
    except Exception:
        return None
    try:
        jieba.setLogLevel(30)
    except Exception:
        pass

    word_chars: list[tuple[str, int]] = []
    for word_index, word in enumerate(words):
        for char in str(word.get("word") or ""):
            if not char.isspace():
                word_chars.append((char, word_index))
    text_chars = [char for char in text if not char.isspace()]
    if "".join(char for char, _ in word_chars) != "".join(text_chars):
        return None
    normalized_index_by_original: dict[int, int] = {}
    normalized_index = 0
    for original_index, char in enumerate(text):
        if char.isspace():
            continue
        normalized_index_by_original[original_index] = normalized_index
        normalized_index += 1

    merged: list[dict] = []
    pending = ""
    for token, start, end in jieba.tokenize(text):
        if not token.strip():
            pending += token
            continue
        token_text = pending + token
        pending = ""
        first_word: int | None = None
        last_word: int | None = None
        for offset, char in enumerate(token):
            if char.isspace():
                continue
            normalized = normalized_index_by_original.get(start + offset)
            if normalized is None or normalized >= len(word_chars):
                return None
            word_index = word_chars[normalized][1]
            if first_word is None:
                first_word = word_index
            last_word = word_index
        if first_word is None or last_word is None:
            continue
        first = words[first_word]
        last = words[last_word]
        probabilities = [
            candidate.get("probability")
            for candidate in words[first_word : last_word + 1]
            if isinstance(candidate.get("probability"), (int, float))
        ]
        merged.append(
            {
                "word": token_text,
                "start": first.get("start", 0.0),
                "end": last.get("end", first.get("start", 0.0)),
                "probability": min(probabilities) if probabilities else None,
            }
        )
    if pending and merged:
        merged[-1]["word"] = str(merged[-1]["word"]) + pending
    compact: list[dict] = []
    index = 0
    while index < len(merged):
        current = dict(merged[index])
        if (
            re.fullmatch(r"\d+(?:[.,]\d+)*", str(current.get("word") or "").strip())
            and index + 1 < len(merged)
            and not str(merged[index + 1].get("word") or "")[:1].isspace()
            and re.match(r"[\u3400-\u4dbf\u4e00-\u9fff]", str(merged[index + 1].get("word") or ""))
        ):
            following = merged[index + 1]
            current["word"] = str(current.get("word") or "") + str(following.get("word") or "")
            current["end"] = max(
                float(current.get("end", 0.0)),
                float(following.get("end", current.get("end", 0.0))),
            )
            probabilities = [
                value
                for value in (current.get("probability"), following.get("probability"))
                if isinstance(value, (int, float))
            ]
            if probabilities:
                current["probability"] = min(probabilities)
            index += 2
            compact.append(current)
            continue
        compact.append(current)
        index += 1
    return compact or None


def _cues_from_words(
    words: list[dict],
    *,
    max_chars: int,
    max_lines: int,
    max_duration: float,
    max_gap: float,
) -> list[dict]:
    cues: list[dict] = []
    cue_words: list[dict] = []
    lines: list[list[dict]] = []
    current_line: list[dict] = []

    def balance_lines() -> None:
        nonlocal lines
        if len(lines) != 2:
            return
        tokens = lines[0] + lines[1]
        if len(tokens) < 2:
            return
        original_first = _word_text(lines[0])
        original_second = _word_text(lines[1])
        best: tuple[int, list[dict], list[dict]] | None = None
        if (
            original_first
            and original_second
            and len(original_first) <= max_chars
            and len(original_second) <= max_chars
        ):
            best = (
                abs(len(original_first) - len(original_second)),
                lines[0],
                lines[1],
            )
        for split in range(1, len(tokens)):
            first_text = _word_text(tokens[:split])
            second_text = _word_text(tokens[split:])
            if not first_text or not second_text:
                continue
            if len(first_text) > max_chars or len(second_text) > max_chars:
                continue
            score = abs(len(first_text) - len(second_text))
            if best is None or score < best[0]:
                best = (score, tokens[:split], tokens[split:])
        if best is not None:
            lines = [best[1], best[2]]

    def flush_cue() -> None:
        nonlocal cue_words, lines, current_line
        if current_line:
            lines.append(current_line)
            current_line = []
        balance_lines()
        if cue_words and lines:
            text_lines = [_word_text(line) for line in lines]
            text_lines = [line for line in text_lines if line]
            if text_lines:
                cues.append(
                    {
                        "start": round(float(cue_words[0]["start"]), 3),
                        "end": round(float(cue_words[-1]["end"]), 3),
                        "text": "\n".join(text_lines),
                    }
                )
        cue_words = []
        lines = []
        current_line = []

    for raw_word in words:
        text = str(raw_word.get("word") or "")
        if not text.strip():
            continue
        start = float(raw_word.get("start", 0.0))
        end = float(raw_word.get("end", start))
        word = dict(raw_word, start=start, end=end)

        if cue_words:
            previous = cue_words[-1]
            gap = start - float(previous["end"])
            if gap > max_gap or _ends_sentence(previous.get("word", "")):
                flush_cue()
            elif end - float(cue_words[0]["start"]) > max_duration:
                flush_cue()
        if not cue_words and not current_line and not lines:
            pass
        if current_line:
            if len((_word_text(current_line) + text).strip()) > max_chars:
                lines.append(current_line)
                current_line = []
                if len(lines) >= max_lines:
                    flush_cue()
        if not current_line and len(lines) >= max_lines:
            flush_cue()
        current_line.append(word)
        cue_words.append(word)
    flush_cue()
    return cues


def _wrap_lines(text: str, max_chars: int, *, chinese: bool = False) -> list[str]:
    normalized = re.sub(r"[ \t]+", " ", str(text or "")).strip()
    if not normalized:
        return []
    if chinese:
        normalized = normalize_cjk_spaces(normalized)
        try:
            import jieba

            jieba.setLogLevel(30)
            tokens = [token for token in jieba.cut(normalized, cut_all=False) if token]
        except Exception:
            tokens = None
        if tokens:
            lines: list[str] = []
            current = ""
            for token in tokens:
                if token.isspace():
                    if current and not current.endswith(" "):
                        current += " "
                    continue
                if current and len((current + token).rstrip()) > max_chars:
                    lines.append(current.rstrip())
                    current = ""
                if len(token) > max_chars:
                    while len(token) > max_chars:
                        lines.append(token[:max_chars])
                        token = token[max_chars:]
                current += token
            if current.strip():
                lines.append(current.rstrip())
            return lines
    return textwrap.wrap(
        normalized,
        width=max(1, int(max_chars)),
        break_long_words=True,
        break_on_hyphens=False,
        replace_whitespace=True,
        drop_whitespace=True,
    )


def _cues_from_text(
    start: float,
    end: float,
    text: str,
    *,
    max_chars: int,
    max_lines: int,
    chinese: bool = False,
) -> list[dict]:
    lines = _wrap_lines(text, max_chars, chinese=chinese)
    if not lines:
        return []
    groups: list[list[str]] = []
    for index in range(0, len(lines), max_lines):
        groups.append(lines[index : index + max_lines])
    total_chars = sum(len("".join(group)) for group in groups) or 1
    duration = max(0.0, end - start)
    cues: list[dict] = []
    cursor = start
    for group in groups:
        group_chars = len("".join(group)) or 1
        share = duration * group_chars / total_chars
        cue_end = min(end, cursor + share)
        if cues:
            cursor = max(cursor, cues[-1]["end"])
        if cue_end <= cursor:
            cue_end = cursor + 0.4
        cues.append(
            {
                "start": round(cursor, 3),
                "end": round(cue_end, 3),
                "text": "\n".join(group),
            }
        )
        cursor = cue_end
    return cues


def build_cues(
    transcript: dict,
    *,
    max_line_chars: int | None = None,
    max_lines: int = 2,
    max_duration: float = 6.0,
    max_gap: float = 1.5,
) -> list[dict]:
    language = str(transcript.get("language") or "")
    max_chars = int(max_line_chars or default_max_chars(language))
    max_lines = max(1, int(max_lines))
    chinese = is_chinese_language(language)
    cues: list[dict] = []
    for segment in transcript.get("segments") or []:
        start = float(segment.get("start", 0.0))
        end = float(segment.get("end", start))
        text = str(segment.get("text") or "").strip()
        if not text:
            continue
        words = segment.get("words") or []
        if words and not segment.get("edited"):
            if is_chinese_language(language):
                jieba_words = merge_cjk_words(words, text)
                if jieba_words:
                    words = jieba_words
            cues.extend(
                _cues_from_words(
                    words,
                    max_chars=max_chars,
                    max_lines=max_lines,
                    max_duration=max_duration,
                    max_gap=max_gap,
                )
            )
        else:
            cues.extend(
                _cues_from_text(
                    start,
                    end,
                    text,
                    max_chars=max_chars,
                    max_lines=max_lines,
                    chinese=chinese,
                )
            )
    cues.sort(key=lambda cue: (cue["start"], cue["end"]))
    for index in range(len(cues) - 1):
        current = cues[index]
        following = cues[index + 1]
        if following["start"] > current["start"] and current["end"] > following["start"] - 0.01:
            current["end"] = max(current["start"] + 0.05, following["start"] - 0.01)
    cleaned: list[dict] = []
    for cue in cues:
        start = max(0.0, float(cue["start"]))
        end = max(start + 0.05, float(cue["end"]))
        text = str(cue["text"]).strip()
        if chinese:
            text = normalize_cjk_spaces(text)
        if text:
            cleaned.append({"start": start, "end": end, "text": text})
    return cleaned


def _timestamp(seconds: float, *, separator: str) -> str:
    milliseconds = int(round(max(0.0, float(seconds)) * 1000))
    hours, remainder = divmod(milliseconds, 3_600_000)
    minutes, remainder = divmod(remainder, 60_000)
    secs, millis = divmod(remainder, 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d}{separator}{millis:03d}"


def srt_time(seconds: float) -> str:
    return _timestamp(seconds, separator=",")


def vtt_time(seconds: float) -> str:
    return _timestamp(seconds, separator=".")


def cues_to_srt(cues: list[dict]) -> str:
    blocks: list[str] = []
    for index, cue in enumerate(cues, start=1):
        blocks.append(
            f"{index}\n{srt_time(cue['start'])} --> {srt_time(cue['end'])}\n{cue['text']}\n"
        )
    return "\n".join(blocks)


def cues_to_vtt(cues: list[dict]) -> str:
    blocks = ["WEBVTT\n"]
    for cue in cues:
        blocks.append(f"\n{vtt_time(cue['start'])} --> {vtt_time(cue['end'])}\n{cue['text']}\n")
    return "".join(blocks)


def write_srt(cues: list[dict], path: Path) -> None:
    atomic_write_text(Path(path), cues_to_srt(cues))


def write_vtt(cues: list[dict], path: Path) -> None:
    atomic_write_text(Path(path), cues_to_vtt(cues))
