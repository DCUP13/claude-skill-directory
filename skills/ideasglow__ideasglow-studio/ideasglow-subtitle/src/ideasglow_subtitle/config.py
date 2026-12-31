from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
from typing import Any


APP_NAME = "ideasglow-subtitle"
DEFAULT_LOCAL_MODEL = "small"
DEFAULT_API_MODEL = "whisper-1"
DEFAULT_API_BASE = "https://api.openai.com/v1"


class ConfigError(RuntimeError):
    pass


def config_dir() -> Path:
    override = os.environ.get("IDEASGLOW_SUBTITLE_HOME")
    if override:
        return Path(override).expanduser()
    if os.name == "nt":
        base = os.environ.get("APPDATA")
        return Path(base) / APP_NAME if base else Path.home() / "AppData" / "Roaming" / APP_NAME
    base = os.environ.get("XDG_CONFIG_HOME")
    if base:
        return Path(base).expanduser() / APP_NAME
    return Path.home() / ".config" / APP_NAME


def default_glossary_path() -> Path:
    return config_dir() / "glossary.json"


def default_hotwords_path() -> Path:
    return config_dir() / "hotwords.json"


def load_glossary(path: Path | None) -> list[dict[str, str]]:
    target = Path(path).expanduser() if path else default_glossary_path()
    if not target.exists():
        if path is not None:
            raise ConfigError(f"Glossary file not found: {target}")
        return []
    try:
        payload = json.loads(target.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ConfigError(f"Could not read glossary {target}: {exc}") from exc
    if not isinstance(payload, list):
        raise ConfigError(f"Glossary must be a JSON list of {{wrong, correct}} objects: {target}")
    entries: list[dict[str, str]] = []
    for index, raw in enumerate(payload):
        if not isinstance(raw, dict):
            raise ConfigError(f"Glossary entry {index} is not an object: {target}")
        wrong = raw.get("wrong")
        correct = raw.get("correct")
        if not isinstance(wrong, str) or not isinstance(correct, str):
            raise ConfigError(f"Glossary entry {index} needs string 'wrong' and 'correct': {target}")
        wrong = wrong.strip()
        correct = correct.strip()
        if not wrong or not correct:
            raise ConfigError(f"Glossary entry {index} has an empty side: {target}")
        if wrong.casefold() == correct.casefold():
            continue
        entries.append({"wrong": wrong, "correct": correct})
    return entries


def load_hotwords(path: Path | None) -> list[str]:
    target = Path(path).expanduser() if path else default_hotwords_path()
    if not target.exists():
        if path is not None:
            raise ConfigError(f"Hotwords file not found: {target}")
        return []
    try:
        payload = json.loads(target.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ConfigError(f"Could not read hotwords {target}: {exc}") from exc
    if not isinstance(payload, list):
        raise ConfigError(f"Hotwords must be a JSON list of strings or {{text}} objects: {target}")
    words: list[str] = []
    for index, raw in enumerate(payload):
        if isinstance(raw, str):
            value = raw
        elif isinstance(raw, dict) and isinstance(raw.get("text"), str):
            value = raw["text"]
        else:
            raise ConfigError(f"Hotword entry {index} must be a string or {{text}}: {target}")
        value = value.strip()
        if value and value not in words:
            words.append(value)
    return words


def content_signature(glossary: list[dict[str, str]], hotwords: list[str]) -> str:
    payload = json.dumps({"glossary": glossary, "hotwords": hotwords}, ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def asr_api_key() -> str | None:
    for name in ("IDEASGLOW_SUBTITLE_ASR_API_KEY", "OPENAI_API_KEY"):
        value = os.environ.get(name)
        if value:
            return value
    return None


def save_used_inputs(job_dir: Path, glossary: list[dict[str, str]], hotwords: list[str]) -> None:
    from .util import atomic_write_json

    inputs = job_dir / "inputs"
    inputs.mkdir(parents=True, exist_ok=True)
    atomic_write_json(inputs / "glossary.json", glossary)
    atomic_write_json(inputs / "hotwords.json", hotwords)


def read_used_inputs(job_dir: Path) -> tuple[list[dict[str, str]], list[str]]:
    from .util import read_json

    inputs = job_dir / "inputs"
    glossary = read_json(inputs / "glossary.json", default=[])
    hotwords = read_json(inputs / "hotwords.json", default=[])
    return glossary, hotwords


def summarize(glossary_path: Path | None = None, hotwords_path: Path | None = None) -> dict[str, Any]:
    return {
        "config_dir": str(config_dir()),
        "glossary_default": str(default_glossary_path()),
        "glossary_exists": default_glossary_path().exists(),
        "hotwords_default": str(default_hotwords_path()),
        "hotwords_exists": default_hotwords_path().exists(),
        "glossary_override": str(glossary_path) if glossary_path else None,
        "hotwords_override": str(hotwords_path) if hotwords_path else None,
    }
