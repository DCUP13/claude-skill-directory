from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from .util import now_iso


LATIN_TOKEN = re.compile(r"[A-Za-z][A-Za-z0-9._+-]*")
VERSION_TOKEN = re.compile(r"\b\d+(?:\.\d+)+\b")
SENTENCE_PUNCTUATION = "，。！？、,.!?;:；：…\"'“”‘’()[]{}（）【】《》<>—~`"


def build_glossary_patterns(entries: list[dict[str, str]]) -> list[tuple[re.Pattern, str]]:
    patterns: list[tuple[re.Pattern, str]] = []
    for entry in entries:
        wrong = str(entry.get("wrong") or "").strip()
        correct = str(entry.get("correct") or "").strip()
        if not wrong or not correct:
            continue
        parts = [re.escape(char) for char in wrong if not char.isspace()]
        if not parts:
            continue
        patterns.append((re.compile(r"\s*".join(parts), re.IGNORECASE), correct))
    return patterns


def apply_glossary(transcript: dict, entries: list[dict[str, str]]) -> tuple[dict, int]:
    patterns = build_glossary_patterns(entries)
    if not patterns:
        return transcript, 0
    changed = 0
    segments: list[dict] = []
    for segment in transcript.get("segments") or []:
        original = str(segment.get("text") or "")
        text = original
        for pattern, correct in patterns:
            text = pattern.sub(correct, text)
        if text != original:
            changed += 1
            segments.append({**segment, "text": text, "edited": True})
        else:
            segments.append(segment)
    return {**transcript, "segments": segments}, changed


def _technical_reasons(token: str) -> list[str]:
    reasons: list[str] = []
    if len(token) < 2:
        return reasons
    if any(char.isdigit() for char in token):
        reasons.append("contains digits")
    if any(char.isupper() for char in token[1:]) and token != token.upper():
        reasons.append("mixed case")
    if token.isupper() and len(token) >= 2:
        reasons.append("all caps")
    if any(char in token for char in "._+-"):
        reasons.append("contains symbol")
    if VERSION_TOKEN.search(token):
        reasons.append("version-like")
    return reasons


def _candidate(
    *,
    segment_id: int,
    segment: dict,
    original: str,
    reasons: list[str],
) -> dict | None:
    original = original.strip()
    if not original:
        return None
    text = str(segment.get("text") or "")
    if original not in text:
        return None
    return {
        "segment_id": segment_id,
        "start": round(float(segment.get("start", 0.0)), 3),
        "end": round(float(segment.get("end", segment.get("start", 0.0))), 3),
        "original": original,
        "unique": text.count(original) == 1,
        "reasons": reasons,
        "segment_text": text,
        "status": "pending",
    }


def make_candidates(transcript: dict, *, low_confidence: float = 0.55) -> list[dict]:
    candidates: list[dict] = []
    for segment_id, segment in enumerate(transcript.get("segments") or []):
        text = str(segment.get("text") or "")
        found: list[dict] = []
        seen: set[str] = set()

        def add(original: str, reasons: list[str]) -> None:
            key = original.casefold()
            if not original or key in seen:
                return
            seen.add(key)
            candidate = _candidate(
                segment_id=segment_id,
                segment=segment,
                original=original,
                reasons=reasons,
            )
            if candidate:
                found.append(candidate)

        for match in LATIN_TOKEN.finditer(text):
            token = match.group(0).strip("._+-")
            reasons = _technical_reasons(token)
            if reasons:
                add(token, reasons)
        for match in VERSION_TOKEN.finditer(text):
            token = match.group(0)
            if token not in seen:
                add(token, ["version-like"])
        for word in segment.get("words") or []:
            probability = word.get("probability")
            token = str(word.get("word") or "").strip(SENTENCE_PUNCTUATION + " \t\r\n")
            if not token or len(token) < 2:
                continue
            if isinstance(probability, (int, float)) and probability < low_confidence:
                reasons = [f"low ASR confidence ({probability:.2f})"]
                reasons.extend(_technical_reasons(token))
                add(token, reasons)
        found.sort(key=lambda item: text.find(item["original"]))
        candidates.extend(found)
    for index, candidate in enumerate(candidates, start=1):
        candidate["id"] = f"c{index:04d}"
    return candidates


def build_review(transcript: dict, *, low_confidence: float = 0.55) -> dict:
    candidates = make_candidates(transcript, low_confidence=low_confidence)
    return {
        "schema": 1,
        "generated_at": now_iso(),
        "low_confidence_threshold": low_confidence,
        "total": len(candidates),
        "candidates": candidates,
    }


def report_page(
    review: dict,
    *,
    offset: int = 0,
    limit: int = 40,
    unresolved_only: bool = False,
) -> dict:
    all_candidates = list(review.get("candidates") or [])
    if unresolved_only:
        all_candidates = [item for item in all_candidates if item.get("status") == "pending"]
    offset = max(0, int(offset))
    limit = max(1, min(int(limit), 200))
    return {
        "total": len(all_candidates),
        "offset": offset,
        "limit": limit,
        "candidates": all_candidates[offset : offset + limit],
    }


def transcript_page(
    transcript: dict,
    *,
    offset: int = 0,
    limit: int = 80,
    with_words: bool = False,
) -> dict:
    segments = list(transcript.get("segments") or [])
    offset = max(0, int(offset))
    limit = max(1, min(int(limit), 200))
    page: list[dict] = []
    for index, segment in enumerate(segments[offset : offset + limit], start=offset):
        item = {
            "id": index,
            "start": round(float(segment.get("start", 0.0)), 3),
            "end": round(float(segment.get("end", segment.get("start", 0.0))), 3),
            "text": str(segment.get("text") or ""),
            "edited": bool(segment.get("edited")),
        }
        if with_words:
            item["words"] = segment.get("words") or []
        page.append(item)
    return {
        "language": transcript.get("language"),
        "duration": transcript.get("duration"),
        "total": len(segments),
        "offset": offset,
        "limit": limit,
        "segments": page,
    }


def _decision_items(payload: Any) -> list[dict]:
    if isinstance(payload, dict):
        raw = payload.get("decisions")
    else:
        raw = payload
    if not isinstance(raw, list):
        raise ValueError("Decisions must be a JSON list or an object with a 'decisions' list")
    items = [item for item in raw if isinstance(item, dict)]
    return items


def _has_clean_token_boundaries(text: str, original: str) -> bool:
    """Avoid replacing a Latin fragment inside a longer English token."""
    if not original:
        return False
    start = text.find(original)
    if start < 0 or text.count(original) != 1:
        return False
    before = text[start - 1] if start > 0 else ""
    after_index = start + len(original)
    after = text[after_index] if after_index < len(text) else ""
    first = original[0]
    last = original[-1]
    if first.isascii() and first.isalnum() and before and before.isascii() and before.isalnum():
        return False
    if last.isascii() and last.isalnum() and after and after.isascii() and after.isalnum():
        return False
    return True


def apply_decisions(transcript: dict, review: dict, payload: Any) -> tuple[dict, dict, dict]:
    items = _decision_items(payload)
    segments = [dict(segment) for segment in (transcript.get("segments") or [])]
    candidates = [dict(candidate) for candidate in (review.get("candidates") or [])]
    by_id = {str(candidate.get("id")): candidate for candidate in candidates}
    applied: list[dict] = []
    verified: list[dict] = []
    rejected: list[dict] = []

    for index, item in enumerate(items):
        action = str(item.get("action") or "replace").strip().lower()
        candidate_id = item.get("id") or item.get("candidate_id")
        candidate = by_id.get(str(candidate_id)) if candidate_id is not None else None
        if action in {"keep", "verify", "verified", "dismiss", "ignore"}:
            if not candidate:
                rejected.append({"index": index, "reason": "Unknown candidate id", "decision": item})
                continue
            candidate["status"] = "verified" if action in {"keep", "verify", "verified"} else "dismissed"
            verified.append({"id": candidate["id"], "action": action})
            continue
        if action not in {"replace"}:
            rejected.append({"index": index, "reason": f"Unsupported action: {action}", "decision": item})
            continue

        suggested = item.get("suggested")
        if candidate is not None:
            segment_id = int(candidate.get("segment_id", -1))
            original = str(candidate.get("original") or "")
            if candidate.get("status") == "applied":
                rejected.append(
                    {"index": index, "reason": "Candidate was already applied", "decision": item}
                )
                continue
        else:
            try:
                segment_id = int(item.get("segment_id"))
            except (TypeError, ValueError):
                rejected.append({"index": index, "reason": "Missing candidate id or segment_id", "decision": item})
                continue
            original = item.get("original")
            original = str(original) if original is not None else ""
        if not isinstance(suggested, str) or not suggested.strip():
            rejected.append({"index": index, "reason": "suggested is required and must be non-empty", "decision": item})
            continue
        suggested = suggested.strip()
        original = original.strip()
        if not original or original == suggested:
            rejected.append({"index": index, "reason": "original must be non-empty and differ from suggested", "decision": item})
            continue
        if segment_id < 0 or segment_id >= len(segments):
            rejected.append({"index": index, "reason": "segment_id is out of range", "decision": item})
            continue
        text = str(segments[segment_id].get("text") or "")
        occurrences = text.count(original)
        if occurrences != 1:
            rejected.append(
                {
                    "index": index,
                    "reason": (
                        "original must occur exactly once in the segment "
                        f"(found {occurrences}); use a longer surrounding substring"
                    ),
                    "decision": item,
                }
            )
            continue
        if not _has_clean_token_boundaries(text, original):
            rejected.append(
                {
                    "index": index,
                    "reason": (
                        "original is part of a longer token; use a longer substring "
                        "that includes the surrounding word(s)"
                    ),
                    "decision": item,
                }
            )
            continue
        segments[segment_id]["text"] = text.replace(original, suggested, 1)
        segments[segment_id]["edited"] = True
        applied.append(
            {
                "segment_id": segment_id,
                "original": original,
                "suggested": suggested,
                "candidate_id": candidate.get("id") if candidate else None,
            }
        )
        if candidate is not None:
            candidate["status"] = "applied"
            candidate["suggested"] = suggested

    updated_transcript = {**transcript, "segments": segments}
    updated_review = {**review, "candidates": candidates}
    summary = {
        "decisions": len(items),
        "applied": applied,
        "verified": verified,
        "rejected": rejected,
    }
    return updated_transcript, updated_review, summary


def candidate_by_id(review: dict, candidate_id: str) -> dict | None:
    for candidate in review.get("candidates") or []:
        if str(candidate.get("id")) == str(candidate_id):
            return candidate
    return None


def frames_for_candidate(candidate: dict, transcript: dict) -> dict:
    segment_id = int(candidate.get("segment_id", 0))
    return frames_for_segment(transcript, segment_id)


def frames_for_segment(transcript: dict, segment_id: int) -> dict:
    segments = transcript.get("segments") or []
    if segment_id < 0 or segment_id >= len(segments):
        raise ValueError(f"segment_id out of range: {segment_id}")
    segment = segments[segment_id]
    return {
        "segment_id": segment_id,
        "start": float(segment.get("start", 0.0)),
        "end": float(segment.get("end", segment.get("start", 0.0))),
        "text": str(segment.get("text") or ""),
    }
