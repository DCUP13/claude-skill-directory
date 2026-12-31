#!/usr/bin/env python3
"""Zero-dependency trending & lab heavyweight paper discovery radar for paper-reading.

Combines free, zero-API-key sources using Python 3 stdlib only:
  1. Hugging Face Daily Papers API (real-time upvotes, comments, GitHub stars, organization)
  2. OpenAlex Works API (authoritative institutional affiliations + citation counts)
  3. arXiv HTML author-block / HF paper API affiliation check (Lead vs Collab verification)
  4. Local library scan (annotates already_read / local_status against configured paper library)

Strictly respects anti-bot / rate-limit boundaries: never retries or bypasses HTTP 401/403/429
or CAPTCHA/Cloudflare gates. Exits with code 3 (`blocked_by_bot_protection`) if all sources
are blocked, or degrades gracefully with explicit source_status warnings if a single source fails.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import datetime as dt
import html
import json
import os
import re
import sys
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any


DEFAULT_CONFIG_PATH = Path.home() / ".paper-reading" / "config.json"
USER_AGENT = "PaperReadingSkill/1.0 (https://arxiv.org; local-study-helper)"


def resolve_library_root(
    cli_root: str | None = None,
    config_path: str | Path | None = None,
) -> tuple[Path, str, bool]:
    """Resolve paper library root via --library-root > PAPER_LIBRARY_DIR > config.json > default."""
    cfg_path = Path(config_path).expanduser() if config_path else DEFAULT_CONFIG_PATH
    cfg: dict[str, Any] = {}
    if cfg_path.is_file():
        try:
            loaded = json.loads(cfg_path.read_text(encoding="utf-8"))
            if isinstance(loaded, dict):
                cfg = loaded
        except Exception:
            pass
    initialized = bool(cfg.get("initialized"))
    if cli_root:
        return Path(cli_root).expanduser().resolve(), "cli", True
    env_dir = os.environ.get("PAPER_LIBRARY_DIR", "").strip()
    if env_dir:
        return Path(env_dir).expanduser().resolve(), "env", True
    cfg_root = str(cfg.get("library_root") or "").strip()
    if cfg_root:
        return Path(cfg_root).expanduser().resolve(), "config", initialized
    return (Path.home() / "Documents" / "paper-reading").resolve(), "default", initialized


_BCP47_RE = re.compile(r"^[A-Za-z]{2,3}(?:-[A-Za-z0-9]{2,8})*$")

_LANG_ALIASES: dict[str, str] = {
    "auto": "auto",
    "default": "auto",
    "zh": "zh-CN",
    "zh-cn": "zh-CN",
    "zh-hans": "zh-CN",
    "zh_cn": "zh-CN",
    "cn": "zh-CN",
    "chinese": "zh-CN",
    "simplified chinese": "zh-CN",
    "中文": "zh-CN",
    "简体中文": "zh-CN",
    "zh-tw": "zh-TW",
    "zh-hant": "zh-TW",
    "zh_tw": "zh-TW",
    "traditional chinese": "zh-TW",
    "繁体中文": "zh-TW",
    "繁體中文": "zh-TW",
    "zh-hk": "zh-HK",
    "en": "en",
    "en-us": "en",
    "en_us": "en",
    "en-gb": "en-GB",
    "english": "en",
    "英文": "en",
    "英语": "en",
    "ja": "ja",
    "jp": "ja",
    "ja-jp": "ja",
    "japanese": "ja",
    "日本語": "ja",
    "日语": "ja",
    "ko": "ko",
    "kr": "ko",
    "ko-kr": "ko",
    "korean": "ko",
    "한국어": "ko",
    "韩语": "ko",
    "es": "es",
    "spanish": "es",
    "español": "es",
    "fr": "fr",
    "french": "fr",
    "français": "fr",
    "de": "de",
    "german": "de",
    "deutsch": "de",
    "pt": "pt",
    "pt-br": "pt-BR",
    "portuguese": "pt",
    "ru": "ru",
    "russian": "ru",
    "it": "it",
    "italian": "it",
    "vi": "vi",
    "vietnamese": "vi",
}


def normalize_language(val: str | None) -> str:
    """Normalize friendly aliases or BCP-47 tags identically to archive_manager.py."""
    if not val:
        return "auto"
    s = val.strip().strip('"').strip("'")
    if not s:
        return "auto"
    key = s.lower().replace("_", "-")
    if key in _LANG_ALIASES:
        return _LANG_ALIASES[key]
    if s.lower() in _LANG_ALIASES:
        return _LANG_ALIASES[s.lower()]
    if _BCP47_RE.match(s):
        parts = s.split("-")
        out_parts = [parts[0].lower()]
        for p in parts[1:]:
            if len(p) == 2 and p.isalpha():
                out_parts.append(p.upper())
            elif len(p) == 4 and p.isalpha():
                out_parts.append(p.capitalize())
            else:
                out_parts.append(p.lower())
        return "-".join(out_parts)
    return s


def resolve_target_language(config_path: str | Path | None = None) -> tuple[str, str]:
    """Resolve default target reading language via PAPER_TARGET_LANG > config.json > auto."""
    env_lang = os.environ.get("PAPER_TARGET_LANG", "").strip()
    if env_lang:
        return normalize_language(env_lang), "env"
    cfg_path = Path(config_path).expanduser() if config_path else DEFAULT_CONFIG_PATH
    if cfg_path.is_file():
        try:
            loaded = json.loads(cfg_path.read_text(encoding="utf-8"))
            if isinstance(loaded, dict):
                cfg_lang = str(loaded.get("target_language") or "").strip()
                if cfg_lang:
                    return normalize_language(cfg_lang), "config"
        except Exception:
            pass
    return "auto", "default"

BOT_BLOCK_PATTERNS = [
    re.compile(r"cf-turnstile|challenges\.cloudflare\.com", re.I),
    re.compile(r"Just a moment\.\.\.|Attention Required!\s*\|\s*Cloudflare", re.I),
    re.compile(r"Verify you are human|Checking if the site connection is secure", re.I),
    re.compile(r"g-recaptcha|h-captcha|arkoselabs|funcaptcha|datadome", re.I),
    re.compile(r"Enable JavaScript and cookies to continue", re.I),
]

ARXIV_ID_RE = re.compile(r"(?:arxiv\.org/(?:abs|pdf|html)/|10\.48550/arXiv\.|arXiv:)(\d{4}\.\d{4,5})(?:v\d+)?", re.I)

# Verified OpenAlex institution IDs, org/email regexes, and official research domains.
LAB_PROFILES: dict[str, dict[str, Any]] = {
    "openai": {
        "display": "OpenAI",
        "openalex_ids": ["I4210161460"],
        "org_re": re.compile(r"\bopenai\b", re.I),
        "email_re": re.compile(r"@openai\.com\b", re.I),
        "blog_domains": ["openai.com/index", "openai.com/research"],
    },
    "deepmind": {
        "display": "Google DeepMind",
        "openalex_ids": ["I4210090411"],
        "org_re": re.compile(r"\bdeepmind\b|google\s+deepmind", re.I),
        "email_re": re.compile(r"@(?:google|deepmind)\.com\b", re.I),
        "blog_domains": ["deepmind.google"],
    },
    "google": {
        "display": "Google / DeepMind",
        "openalex_ids": ["I1291425158", "I4210090411"],
        "org_re": re.compile(r"\bgoogle\b|\bdeepmind\b", re.I),
        "email_re": re.compile(r"@(?:google|deepmind)\.com\b", re.I),
        "blog_domains": ["deepmind.google", "research.google"],
    },
    "anthropic": {
        "display": "Anthropic",
        "openalex_ids": ["I4387930290"],
        "org_re": re.compile(r"\banthropic\b", re.I),
        "email_re": re.compile(r"@anthropic\.com\b", re.I),
        "blog_domains": ["anthropic.com/research", "anthropic.com/engineering"],
    },
    "meta": {
        "display": "Meta / FAIR",
        "openalex_ids": ["I4210114444"],
        "org_re": re.compile(r"\bmeta\b|meta\s+ai|\bfair\b|facebook\s+ai", re.I),
        "email_re": re.compile(r"@(?:meta|fb)\.com\b", re.I),
        "blog_domains": ["ai.meta.com/research"],
    },
    "deepseek": {
        "display": "DeepSeek",
        "openalex_ids": ["I4405257960"],
        "org_re": re.compile(r"\bdeepseek\b", re.I),
        "email_re": re.compile(r"@deepseek\.com\b", re.I),
        "blog_domains": ["github.com/deepseek-ai"],
    },
    "qwen": {
        "display": "Alibaba / Qwen",
        "openalex_ids": ["I45928872"],
        "org_re": re.compile(r"\bqwen\b|\balibaba\b|tongyi", re.I),
        "email_re": re.compile(r"@alibaba-inc\.com\b", re.I),
        "blog_domains": ["qwenlm.github.io"],
    },
    "alibaba": {
        "display": "Alibaba / Qwen",
        "openalex_ids": ["I45928872"],
        "org_re": re.compile(r"\bqwen\b|\balibaba\b|tongyi", re.I),
        "email_re": re.compile(r"@alibaba-inc\.com\b", re.I),
        "blog_domains": ["qwenlm.github.io"],
    },
    "bytedance": {
        "display": "ByteDance / Seed",
        "openalex_ids": ["I4405256866"],
        "org_re": re.compile(r"bytedance|doubao|bytedance\s*seed", re.I),
        "email_re": re.compile(r"@bytedance\.com\b", re.I),
        "blog_domains": ["seed.bytedance.com"],
    },
    "microsoft": {
        "display": "Microsoft",
        "openalex_ids": ["I1290206253"],
        "org_re": re.compile(r"\bmicrosoft\b", re.I),
        "email_re": re.compile(r"@microsoft\.com\b", re.I),
        "blog_domains": ["microsoft.com/en-us/research"],
    },
    "nvidia": {
        "display": "NVIDIA",
        "openalex_ids": ["I4210127875"],
        "org_re": re.compile(r"\bnvidia\b", re.I),
        "email_re": re.compile(r"@nvidia\.com\b", re.I),
        "blog_domains": ["research.nvidia.com"],
    },
    "apple": {
        "display": "Apple",
        "openalex_ids": ["I4210153776"],
        "org_re": re.compile(r"\bapple\b", re.I),
        "email_re": re.compile(r"@apple\.com\b", re.I),
        "blog_domains": ["machinelearning.apple.com"],
    },
    "tencent": {
        "display": "Tencent",
        "openalex_ids": ["I2250653659"],
        "org_re": re.compile(r"\btencent\b|hunyuan", re.I),
        "email_re": re.compile(r"@tencent\.com\b", re.I),
        "blog_domains": ["ai.tencent.com"],
    },
    "mistral": {
        "display": "Mistral AI",
        "openalex_ids": ["I4390039361"],
        "org_re": re.compile(r"\bmistral\b", re.I),
        "email_re": re.compile(r"@mistral\.ai\b", re.I),
        "blog_domains": ["mistral.ai/news"],
    },
    "xai": {
        "display": "xAI",
        "openalex_ids": ["I4401726768"],
        "org_re": re.compile(r"\bxai\b|x\.ai\b", re.I),
        "email_re": re.compile(r"@x\.ai\b", re.I),
        "blog_domains": ["x.ai/blog"],
    },
    "stanford": {
        "display": "Stanford",
        "openalex_ids": ["I97018004"],
        "org_re": re.compile(r"\bstanford\b", re.I),
        "email_re": re.compile(r"@stanford\.edu\b", re.I),
        "blog_domains": ["hai.stanford.edu"],
    },
    "mit": {
        "display": "MIT",
        "openalex_ids": ["I63966007"],
        "org_re": re.compile(r"\bmit\b|massachusetts institute of technology", re.I),
        "email_re": re.compile(r"@(?:csail\.)?mit\.edu\b", re.I),
        "blog_domains": ["csail.mit.edu"],
    },
    "berkeley": {
        "display": "UC Berkeley",
        "openalex_ids": ["I95457486"],
        "org_re": re.compile(r"uc\s*berkeley|university of california,?\s*berkeley|\bbair\b", re.I),
        "email_re": re.compile(r"@berkeley\.edu\b", re.I),
        "blog_domains": ["bair.berkeley.edu"],
    },
    "cmu": {
        "display": "CMU",
        "openalex_ids": ["I74973139"],
        "org_re": re.compile(r"carnegie mellon|\bcmu\b", re.I),
        "email_re": re.compile(r"@(?:cs\.)?cmu\.edu\b", re.I),
        "blog_domains": ["ml.cmu.edu"],
    },
    "tsinghua": {
        "display": "Tsinghua",
        "openalex_ids": ["I99065089"],
        "org_re": re.compile(r"\btsinghua\b", re.I),
        "email_re": re.compile(r"@(?:mails\.)?tsinghua\.edu\.cn\b", re.I),
        "blog_domains": [],
    },
    "pku": {
        "display": "Peking University",
        "openalex_ids": ["I20231570"],
        "org_re": re.compile(r"peking university|\bpku\b", re.I),
        "email_re": re.compile(r"@pku\.edu\.cn\b", re.I),
        "blog_domains": [],
    },
}


class BotProtectionError(RuntimeError):
    def __init__(self, url: str, http_status: int, reason: str) -> None:
        super().__init__(f"Blocked by bot protection ({reason}) at {url}")
        self.url = url
        self.http_status = http_status
        self.reason = reason


def detect_bot_protection(status: int, text: str) -> str | None:
    if status in {401, 403, 429}:
        return f"HTTP {status}"
    sample = text[:20000]
    for pat in BOT_BLOCK_PATTERNS:
        if pat.search(sample):
            return f"matched anti-bot/CAPTCHA signature: {pat.pattern}"
    return None


def http_get_text(url: str, timeout: int = 15, max_bytes: int | None = None) -> tuple[int, str]:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            status = getattr(resp, "status", 200)
            raw = resp.read(max_bytes) if max_bytes else resp.read()
            text = raw.decode("utf-8", errors="replace")
    except urllib.error.HTTPError as err:
        status = err.code
        try:
            raw = err.read(4096)
        except Exception:
            raw = b""
        text = raw.decode("utf-8", errors="replace")
    block = detect_bot_protection(status, text)
    if block:
        raise BotProtectionError(url, status, block)
    return status, text


def normalize_arxiv_id(raw: str | None) -> str | None:
    if not raw:
        return None
    s = str(raw).strip().strip('"').strip("'")
    m = ARXIV_ID_RE.search(s)
    if m:
        return m.group(1)
    s = re.sub(r"^arXiv\s*:\s*", "", s, flags=re.I)
    s = re.sub(r"v\d+$", "", s)
    if re.match(r"^\d{4}\.\d{4,5}$", s):
        return s
    return None


def arxiv_preprint_ym(arxiv_id: str | None) -> tuple[int, int] | None:
    ax = normalize_arxiv_id(arxiv_id)
    if not ax:
        return None
    yy, mm = int(ax[:2]), int(ax[2:4])
    if 1 <= mm <= 12:
        return (2000 + yy, mm)
    return None


def is_old_reprint(paper: dict[str, Any], cutoff: dt.date, grace_days: int = 90) -> bool:
    """Detect older arXiv preprints (e.g. 2023) that only recently appeared in a print journal."""
    ym = arxiv_preprint_ym(paper.get("arxiv_id"))
    if not ym:
        return False
    preprint_end = dt.date(ym[0], ym[1], 28)
    return preprint_end < (cutoff - dt.timedelta(days=grace_days))


def normalize_title_key(title: str | None) -> str:
    if not title:
        return ""
    norm = unicodedata.normalize("NFKC", str(title)).casefold()
    return "".join(ch for ch in norm if ch.isalnum())


def _find_note_in_dir(paper_dir: Path) -> tuple[Path | None, dict[str, str]]:
    """Locate a reading note inside a paper folder (v2 *_reading-notes.md, v1 *_双语精读笔记.md, or generic frontmatter note)."""
    for pattern in ("*_reading-notes.md", "*_双语精读笔记.md"):
        notes = sorted(paper_dir.glob(pattern))
        if notes:
            try:
                text = notes[0].read_text(encoding="utf-8", errors="ignore")
                return notes[0], _parse_minimal_frontmatter(text)
            except Exception:
                return notes[0], {}
    for md in sorted(paper_dir.glob("*.md")):
        if md.name.lower() == "readme.md":
            continue
        try:
            text = md.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue
        meta = _parse_minimal_frontmatter(text)
        if meta.get("title") or meta.get("arxiv"):
            return md, meta
    return None, {}


def scan_local_library(library_root: Path) -> dict[str, dict[str, Any]]:
    """Read-only scan of the configured paper library for already-read annotation."""
    by_arxiv: dict[str, dict[str, Any]] = {}
    by_title: dict[str, dict[str, Any]] = {}
    if not library_root.is_dir():
        return {"by_arxiv": by_arxiv, "by_title": by_title}

    for child in sorted(library_root.iterdir()):
        if not child.is_dir() or child.name.startswith("."):
            continue
        note, meta = _find_note_in_dir(child)
        if note is None:
            continue
        info = {
            "local_slug": child.name,
            "local_status": meta.get("status") or "read",
            "local_note": str(note),
            "title": meta.get("title"),
            "arxiv": normalize_arxiv_id(meta.get("arxiv")),
        }
        if info["arxiv"]:
            by_arxiv[info["arxiv"]] = info
        tk = normalize_title_key(info["title"])
        if tk:
            by_title[tk] = info
    return {"by_arxiv": by_arxiv, "by_title": by_title}


def _strip_yaml_inline_comment(raw: str) -> str:
    """Strip YAML `# comment` outside quotes when preceded by whitespace (preserves `#` inside quoted titles and URLs)."""
    in_single = False
    in_double = False
    i = 0
    n = len(raw)
    while i < n:
        ch = raw[i]
        if in_double:
            if ch == "\\" and i + 1 < n:
                i += 2
                continue
            if ch == '"':
                in_double = False
        elif in_single:
            if ch == "'" and i + 1 < n and raw[i + 1] == "'":
                i += 2
                continue
            if ch == "'":
                in_single = False
        else:
            if ch == '"':
                in_double = True
            elif ch == "'":
                in_single = True
            elif ch == "#" and (i == 0 or raw[i - 1].isspace()):
                return raw[:i].rstrip()
        i += 1
    return raw.rstrip()


def _parse_minimal_frontmatter(text: str) -> dict[str, str]:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}
    out: dict[str, str] = {}
    for line in lines[1:80]:
        if line.strip() == "---":
            break
        m = re.match(r"^([A-Za-z_][A-Za-z0-9_-]*)\s*:\s*(.*)$", line)
        if not m:
            continue
        k = m.group(1)
        v = _strip_yaml_inline_comment(m.group(2)).strip()
        if len(v) >= 2 and v[0] == '"' and v[-1] == '"':
            v = v[1:-1].replace('\\"', '"')
        elif len(v) >= 2 and v[0] == "'" and v[-1] == "'":
            v = v[1:-1].replace("''", "'")
        if v:
            out[k] = v
    return out


def annotate_local_status(papers: list[dict[str, Any]], lib_index: dict[str, dict[str, Any]]) -> None:
    by_ax = lib_index["by_arxiv"]
    by_ti = lib_index["by_title"]
    for p in papers:
        hit = None
        ax = normalize_arxiv_id(p.get("arxiv_id"))
        if ax and ax in by_ax:
            hit = by_ax[ax]
        else:
            tk = normalize_title_key(p.get("title"))
            if tk and tk in by_ti:
                hit = by_ti[tk]
        if hit:
            p["already_read"] = True
            p["local_status"] = hit["local_status"]
            p["local_slug"] = hit["local_slug"]
            p["local_note"] = hit["local_note"]
        else:
            p["already_read"] = False
            p["local_status"] = None
            p["local_slug"] = None
            p["local_note"] = None


def resolve_lab_profile(token: str) -> dict[str, Any]:
    key = re.sub(r"[^a-z0-9]+", "", token.lower())
    if key in LAB_PROFILES:
        prof = dict(LAB_PROFILES[key])
        prof["key"] = key
        return prof
    # Fuzzy match aliases like "google deepmind" -> deepmind
    if "deepmind" in key:
        prof = dict(LAB_PROFILES["deepmind"])
        prof["key"] = "deepmind"
        return prof
    if "google" in key:
        prof = dict(LAB_PROFILES["google"])
        prof["key"] = "google"
        return prof
    # Custom lab: try live OpenAlex institution lookup once
    openalex_ids: list[str] = []
    display = token.strip()
    try:
        url = f"https://api.openalex.org/institutions?search={urllib.parse.quote(display)}&per-page=1"
        status, txt = http_get_text(url, timeout=8)
        if status == 200:
            res = json.loads(txt).get("results", [])
            if res:
                oid = str(res[0].get("id", "")).rsplit("/", 1)[-1]
                if oid.startswith("I"):
                    openalex_ids.append(oid)
                display = res[0].get("display_name") or display
    except Exception:
        pass
    escaped = re.escape(token.strip())
    return {
        "key": key or token.strip().lower(),
        "display": display,
        "openalex_ids": openalex_ids,
        "org_re": re.compile(rf"\b{escaped}\b", re.I),
        "email_re": re.compile(r"(?!x)x"),
        "blog_domains": [],
    }


def _iso_week_windows(days: int, today: dt.date) -> list[tuple[str, str]]:
    """Return HF Daily Papers query params covering [today - days, today]."""
    start = today - dt.timedelta(days=days)
    if days <= 45:
        seen: set[str] = set()
        params: list[tuple[str, str]] = []
        cur = today
        while cur >= start - dt.timedelta(days=6):
            iso = cur.isocalendar()
            wk = f"{iso.year}-W{iso.week:02d}"
            if wk not in seen:
                seen.add(wk)
                params.append(("week", wk))
            cur -= dt.timedelta(days=7)
        return params
    seen_m: set[str] = set()
    params_m: list[tuple[str, str]] = []
    y, m = today.year, today.month
    while dt.date(y, m, 1) >= dt.date(start.year, start.month, 1):
        ym = f"{y:04d}-{m:02d}"
        if ym not in seen_m:
            seen_m.add(ym)
            params_m.append(("month", ym))
        m -= 1
        if m == 0:
            m = 12
            y -= 1
    return params_m


def fetch_hf_daily_papers(days: int, today: dt.date) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Fetch and deduplicate Hugging Face Daily Papers within [today - days, today]."""
    windows = _iso_week_windows(days, today)
    cutoff = today - dt.timedelta(days=days)
    by_id: dict[str, dict[str, Any]] = {}
    errors: list[str] = []
    blocked: BotProtectionError | None = None

    for param_name, param_val in windows:
        url = f"https://huggingface.co/api/daily_papers?{param_name}={urllib.parse.quote(param_val)}&limit=100"
        try:
            status, txt = http_get_text(url, timeout=15)
            if status != 200:
                errors.append(f"HF {param_name}={param_val}: HTTP {status}")
                continue
            rows = json.loads(txt)
            if not isinstance(rows, list):
                continue
        except BotProtectionError as err:
            blocked = err
            break
        except Exception as err:
            errors.append(f"HF {param_name}={param_val}: {err}")
            continue

        for row in rows:
            if not isinstance(row, dict):
                continue
            p = row.get("paper") or {}
            ax_id = normalize_arxiv_id(p.get("id"))
            if not ax_id:
                continue
            pub_raw = str(p.get("publishedAt") or row.get("publishedAt") or "")[:10]
            try:
                pub_date = dt.date.fromisoformat(pub_raw)
                if pub_date < cutoff:
                    continue
            except ValueError:
                pass
            org_obj = row.get("organization") or p.get("organization") or {}
            org_name = ""
            if isinstance(org_obj, dict):
                org_name = (org_obj.get("fullname") or org_obj.get("name") or "").strip()

            authors_raw = p.get("authors") or []
            authors = [a.get("name", "").strip() for a in authors_raw if isinstance(a, dict) and a.get("name")]

            rec = {
                "arxiv_id": ax_id,
                "title": re.sub(r"\s+", " ", str(p.get("title") or row.get("title") or "")).strip(),
                "published_date": pub_raw or None,
                "authors": authors[:8],
                "author_count": len(authors),
                "organization": org_name or None,
                "role": None,
                "role_source": None,
                "matched_labs": [],
                "hf_upvotes": int(p.get("upvotes") or 0),
                "hf_comments": int(row.get("numComments") or 0),
                "github_stars": int(p["githubStars"]) if p.get("githubStars") is not None else None,
                "github_repo": p.get("githubRepo") or None,
                "cited_by_count": None,
                "summary": re.sub(r"\s+", " ", str(p.get("ai_summary") or row.get("summary") or p.get("summary") or "")).strip()[:320],
                "url": f"https://arxiv.org/abs/{ax_id}",
                "hf_url": f"https://huggingface.co/papers/{ax_id}",
                "sources": ["hf_daily_papers"],
            }
            if ax_id in by_id:
                old = by_id[ax_id]
                old["hf_upvotes"] = max(old["hf_upvotes"], rec["hf_upvotes"])
                old["hf_comments"] = max(old["hf_comments"], rec["hf_comments"])
                if rec["github_stars"] is not None:
                    old["github_stars"] = max(old["github_stars"] or 0, rec["github_stars"])
                if not old["organization"] and rec["organization"]:
                    old["organization"] = rec["organization"]
            else:
                by_id[ax_id] = rec

    if blocked and not by_id:
        raise blocked
    status_info = {
        "source": "hf_daily_papers",
        "ok": blocked is None and (len(by_id) > 0 or not errors),
        "fetched": len(by_id),
        "windows": [f"{k}={v}" for k, v in windows],
        "warnings": errors + ([str(blocked)] if blocked else []),
    }
    return list(by_id.values()), status_info


def _reconstruct_openalex_abstract(inv_idx: dict[str, list[int]] | None, max_chars: int = 320) -> str:
    if not isinstance(inv_idx, dict) or not inv_idx:
        return ""
    pos_words: list[tuple[int, str]] = []
    for word, positions in inv_idx.items():
        if not isinstance(positions, list):
            continue
        for pos in positions:
            if isinstance(pos, int) and pos < 90:
                pos_words.append((pos, word))
    pos_words.sort(key=lambda x: x[0])
    text = " ".join(w for _, w in pos_words)
    return re.sub(r"\s+", " ", text).strip()[:max_chars]


def _extract_openalex_arxiv(work: dict[str, Any]) -> str | None:
    ids = work.get("ids") or {}
    for val in (ids.get("doi"), work.get("doi")):
        ax = normalize_arxiv_id(val)
        if ax:
            return ax
    for loc in work.get("locations") or []:
        if not isinstance(loc, dict):
            continue
        for field in ("landing_page_url", "pdf_url"):
            ax = normalize_arxiv_id(loc.get(field))
            if ax:
                return ax
    return None


def fetch_openalex_works(
    *,
    labs: list[dict[str, Any]] | None = None,
    query: str | None = None,
    days: int = 180,
    limit: int = 25,
    today: dt.date,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Query OpenAlex Works API sorted by citation count."""
    from_date = (today - dt.timedelta(days=days)).isoformat()
    to_date = today.isoformat()
    filters = [
        f"from_publication_date:{from_date}",
        f"to_publication_date:{to_date}",
        "type:article|preprint",
    ]

    lab_ids: list[str] = []
    if labs:
        for lp in labs:
            for oid in lp.get("openalex_ids") or []:
                if oid not in lab_ids:
                    lab_ids.append(oid)
        if lab_ids:
            filters.append("authorships.institutions.id:" + "|".join(lab_ids))

    params: dict[str, str] = {
        "filter": ",".join(filters),
        "sort": "cited_by_count:desc",
        "per-page": str(min(max(limit, 10), 50)),
    }
    if query:
        # Restrict keyword match to title & abstract so giant unrelated fulltext surveys don't drown results
        safe_q = query.replace(",", " ").strip()
        filters.append(f"title_and_abstract.search:{safe_q}")
        params["filter"] = ",".join(filters)

    url = "https://api.openalex.org/works?" + urllib.parse.urlencode(params)
    status, txt = http_get_text(url, timeout=15)
    if status != 200:
        return [], {"source": "openalex", "ok": False, "fetched": 0, "warnings": [f"HTTP {status}"]}

    payload = json.loads(txt)
    works = payload.get("results") or []
    out: list[dict[str, Any]] = []
    lab_id_set = set(lab_ids)

    for w in works:
        if not isinstance(w, dict):
            continue
        title = re.sub(r"\s+", " ", str(w.get("title") or "")).strip()
        if not title:
            continue
        ax_id = _extract_openalex_arxiv(w)
        authorships = w.get("authorships") or []
        authors: list[str] = []
        matched_labs: list[str] = []
        role: str | None = None
        first_inst: str | None = None

        for idx, au in enumerate(authorships):
            if not isinstance(au, dict):
                continue
            a_name = ((au.get("author") or {}).get("display_name") or "").strip()
            if a_name:
                authors.append(a_name)
            pos = str(au.get("author_position") or "")
            is_lead_pos = pos in {"first", "last"} or idx == 0 or idx == len(authorships) - 1
            for inst in au.get("institutions") or []:
                if not isinstance(inst, dict):
                    continue
                iname = (inst.get("display_name") or "").strip()
                iid = str(inst.get("id") or "").rsplit("/", 1)[-1]
                if not first_inst and iname:
                    first_inst = iname
                if labs:
                    for lp in labs:
                        if iid in (lp.get("openalex_ids") or []) or (iname and lp["org_re"].search(iname)):
                            if lp["display"] not in matched_labs:
                                matched_labs.append(lp["display"])
                            if is_lead_pos:
                                role = "lead"
                            elif role is None:
                                role = "collab"
                elif iid in lab_id_set and is_lead_pos:
                    role = "lead"

        primary_loc = w.get("primary_location") or {}
        landing = primary_loc.get("landing_page_url") or w.get("doi") or w.get("id")
        out.append(
            {
                "arxiv_id": ax_id,
                "openalex_id": str(w.get("id") or "").rsplit("/", 1)[-1] or None,
                "title": title,
                "published_date": w.get("publication_date") or None,
                "authors": authors[:8],
                "author_count": len(authors),
                "organization": matched_labs[0] if matched_labs else first_inst,
                "role": role,
                "role_source": "openalex_authorship" if role else None,
                "matched_labs": matched_labs,
                "hf_upvotes": None,
                "hf_comments": None,
                "github_stars": None,
                "github_repo": None,
                "cited_by_count": int(w.get("cited_by_count") or 0),
                "summary": _reconstruct_openalex_abstract(w.get("abstract_inverted_index")),
                "url": f"https://arxiv.org/abs/{ax_id}" if ax_id else landing,
                "hf_url": f"https://huggingface.co/papers/{ax_id}" if ax_id else None,
                "sources": ["openalex"],
            }
        )

    return out, {"source": "openalex", "ok": True, "fetched": len(out), "warnings": []}


def verify_arxiv_affiliation(arxiv_id: str, target_labs: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    """Check arXiv HTML author header (and fallback HF paper API / arXiv abs) for lab & Lead/Collab."""
    ax_id = normalize_arxiv_id(arxiv_id) or arxiv_id.strip()
    profiles = target_labs if target_labs else list(LAB_PROFILES.values())
    result: dict[str, Any] = {
        "arxiv_id": ax_id,
        "matched_labs": [],
        "role": None,
        "role_source": None,
        "hf_upvotes": None,
        "github_stars": None,
        "github_repo": None,
        "hf_organization": None,
        "evidence": [],
    }

    # 1. Try arXiv HTML author block (first 45KB only, fast & structured)
    html_url = f"https://arxiv.org/html/{ax_id}"
    try:
        status, chunk = http_get_text(html_url, timeout=10, max_bytes=45000)
        if status == 200 and "ltx_authors" in chunk:
            m = re.search(r'<div class="ltx_authors">(.*?)</div>\s*(?:<div class="ltx_dates|<div class="ltx_abstract|<section)', chunk, re.S)
            author_html = m.group(1) if m else chunk[:15000]
            person_blocks = re.findall(r'<span class="ltx_personname">(.*?)</span>', author_html, re.S)
            full_clean = html.unescape(re.sub(r"<[^>]+>", " ", author_html))
            full_clean = re.sub(r"\s+", " ", full_clean).strip()

            # Check per-author affiliation snippets when split into individual author divs
            author_divs = re.findall(r'<span class="ltx_role_author">(.*?)</span>\s*(?:</span>)?', author_html, re.S)
            if not author_divs:
                author_divs = re.findall(r'<div class="ltx_creator[^"]*">(.*?)</div>', author_html, re.S)

            for lp in profiles:
                hit_lead = False
                hit_any = False
                if author_divs:
                    for idx, div in enumerate(author_divs):
                        clean_div = html.unescape(re.sub(r"<[^>]+>", " ", div))
                        if lp["org_re"].search(clean_div) or lp["email_re"].search(clean_div):
                            hit_any = True
                            if idx == 0 or idx == len(author_divs) - 1:
                                hit_lead = True
                if not hit_any and (lp["org_re"].search(full_clean) or lp["email_re"].search(full_clean)):
                    hit_any = True
                    # If only 1 shared affiliation block for all authors, mark lead if <= 1 distinct org matched later
                    hit_lead = len(person_blocks) <= 1

                if hit_any:
                    disp = lp["display"]
                    if disp not in result["matched_labs"]:
                        result["matched_labs"].append(disp)
                    if hit_lead:
                        result["role"] = "lead"
                        result["role_source"] = "arxiv_html"
                    elif result["role"] is None:
                        result["role"] = "collab" if author_divs else "matched"
                        result["role_source"] = "arxiv_html"
            if result["matched_labs"]:
                result["evidence"].append(f"arxiv_html: {full_clean[:180]}")
    except BotProtectionError:
        result["evidence"].append("arxiv_html: blocked_by_bot_protection")
    except Exception:
        pass

    # 2. Enrich / fallback via Hugging Face single-paper API (fast, gives upvotes + org + githubStars)
    hf_url = f"https://huggingface.co/api/papers/{ax_id}"
    try:
        status, txt = http_get_text(hf_url, timeout=8)
        if status == 200:
            data = json.loads(txt)
            if isinstance(data, dict):
                result["hf_upvotes"] = int(data.get("upvotes") or 0)
                if data.get("githubStars") is not None:
                    result["github_stars"] = int(data["githubStars"])
                if data.get("githubRepo"):
                    result["github_repo"] = data["githubRepo"]
                org_obj = data.get("organization") or {}
                if isinstance(org_obj, dict):
                    oname = (org_obj.get("fullname") or org_obj.get("name") or "").strip()
                    if oname:
                        result["hf_organization"] = oname
                        for lp in profiles:
                            if lp["org_re"].search(oname):
                                if lp["display"] not in result["matched_labs"]:
                                    result["matched_labs"].append(lp["display"])
                                if result["role"] in (None, "matched"):
                                    result["role"] = "lead"
                                    result["role_source"] = "hf_org"
                                result["evidence"].append(f"hf_org: {oname}")
    except BotProtectionError:
        result["evidence"].append("hf_paper_api: blocked_by_bot_protection")
    except Exception:
        pass

    return result


def compute_heat_score(paper: dict[str, Any]) -> float:
    """Transparent ranking heuristic; raw metrics are always returned alongside."""
    up = float(paper.get("hf_upvotes") or 0)
    cmt = float(paper.get("hf_comments") or 0)
    gh = float(paper.get("github_stars") or 0)
    cites = float(paper.get("cited_by_count") or 0)
    return round(up + 3.0 * cmt + min(gh, 5000.0) * 0.15 + min(cites, 2000.0) * 1.5, 2)


def _matches_topic(paper: dict[str, Any], topic_re: re.Pattern[str] | None) -> bool:
    if topic_re is None:
        return True
    hay = f"{paper.get('title') or ''} {paper.get('summary') or ''} {paper.get('organization') or ''}"
    return bool(topic_re.search(hay))


def _match_labs_in_hf_record(paper: dict[str, Any], lab_profiles: list[dict[str, Any]]) -> bool:
    org = paper.get("organization") or ""
    title_sum = f"{paper.get('title') or ''} {paper.get('summary') or ''}"
    matched: list[str] = []
    role = paper.get("role")
    role_src = paper.get("role_source")

    for lp in lab_profiles:
        if org and lp["org_re"].search(org):
            if lp["display"] not in matched:
                matched.append(lp["display"])
            role = "lead"
            role_src = "hf_org"
        elif lp["org_re"].search(title_sum):
            if lp["display"] not in matched:
                matched.append(lp["display"])
            if role is None:
                role = "mentioned"
                role_src = "hf_text"
    if matched:
        paper["matched_labs"] = matched
        paper["role"] = role
        paper["role_source"] = role_src
        if not paper.get("organization"):
            paper["organization"] = matched[0]
        return True
    return False


def _merge_paper_records(primary: list[dict[str, Any]], secondary: list[dict[str, Any]]) -> list[dict[str, Any]]:
    by_ax: dict[str, dict[str, Any]] = {}
    by_title: dict[str, dict[str, Any]] = {}
    merged: list[dict[str, Any]] = []

    def add_or_merge(rec: dict[str, Any]) -> None:
        ax = normalize_arxiv_id(rec.get("arxiv_id"))
        tk = normalize_title_key(rec.get("title"))
        existing = (by_ax.get(ax) if ax else None) or (by_title.get(tk) if tk else None)
        if existing is None:
            merged.append(rec)
            if ax:
                by_ax[ax] = rec
            if tk:
                by_title[tk] = rec
            return
        # Merge metrics & sources without losing non-null values
        for src in rec.get("sources") or []:
            if src not in existing["sources"]:
                existing["sources"].append(src)
        for lab in rec.get("matched_labs") or []:
            if lab not in existing["matched_labs"]:
                existing["matched_labs"].append(lab)
        if rec.get("hf_upvotes") is not None:
            existing["hf_upvotes"] = max(existing.get("hf_upvotes") or 0, rec["hf_upvotes"])
        if rec.get("hf_comments") is not None:
            existing["hf_comments"] = max(existing.get("hf_comments") or 0, rec["hf_comments"])
        if rec.get("github_stars") is not None:
            existing["github_stars"] = max(existing.get("github_stars") or 0, rec["github_stars"])
        if rec.get("github_repo") and not existing.get("github_repo"):
            existing["github_repo"] = rec["github_repo"]
        if rec.get("cited_by_count") is not None:
            existing["cited_by_count"] = max(existing.get("cited_by_count") or 0, rec["cited_by_count"])
        if rec.get("role") == "lead" and existing.get("role") != "lead":
            existing["role"] = "lead"
            existing["role_source"] = rec.get("role_source")
        elif rec.get("role") and not existing.get("role"):
            existing["role"] = rec["role"]
            existing["role_source"] = rec.get("role_source")
        if rec.get("organization") and not existing.get("organization"):
            existing["organization"] = rec["organization"]
        if rec.get("summary") and len(rec["summary"]) > len(existing.get("summary") or ""):
            existing["summary"] = rec["summary"]
        if ax and not existing.get("arxiv_id"):
            existing["arxiv_id"] = ax
            existing["url"] = f"https://arxiv.org/abs/{ax}"
            existing["hf_url"] = f"https://huggingface.co/papers/{ax}"
            by_ax[ax] = existing

    for r in primary:
        add_or_merge(r)
    for r in secondary:
        add_or_merge(r)
    return merged


def _build_official_blog_queries(lab_profiles: list[dict[str, Any]], year: int, topic: str | None) -> list[str]:
    queries: list[str] = []
    topic_part = f" {topic}" if topic else ""
    for lp in lab_profiles:
        domains = lp.get("blog_domains") or []
        if domains:
            site_clause = " OR ".join(f"site:{d}" for d in domains)
            queries.append(f"({site_clause}) paper OR research OR technical report {year}{topic_part}")
        else:
            queries.append(f'"{lp["display"]}" research paper OR technical report {year}{topic_part}')
    return queries


def _sort_papers(papers: list[dict[str, Any]], sort_by: str) -> list[dict[str, Any]]:
    for p in papers:
        p["heat_score"] = compute_heat_score(p)
    if sort_by == "upvotes":
        return sorted(papers, key=lambda x: (x.get("hf_upvotes") or -1, x["heat_score"]), reverse=True)
    if sort_by == "stars":
        return sorted(papers, key=lambda x: (x.get("github_stars") or -1, x["heat_score"]), reverse=True)
    if sort_by == "citations":
        return sorted(papers, key=lambda x: (x.get("cited_by_count") or -1, x["heat_score"]), reverse=True)
    if sort_by == "date":
        return sorted(papers, key=lambda x: (x.get("published_date") or "", x["heat_score"]), reverse=True)
    return sorted(papers, key=lambda x: (x["heat_score"], x.get("published_date") or ""), reverse=True)


def cmd_trending(args: argparse.Namespace) -> int:
    today = dt.date.today()
    lib_root, _, _ = resolve_library_root(args.library_root, args.config_path)
    lib_index = scan_local_library(lib_root)
    lab_profiles = [resolve_lab_profile(x) for x in args.labs.split(",") if x.strip()] if args.labs else []
    topic_re = re.compile(args.topic, re.I) if args.topic else None

    papers, hf_status = fetch_hf_daily_papers(args.days, today)
    papers = [p for p in papers if _matches_topic(p, topic_re)]

    if lab_profiles:
        matched: list[dict[str, Any]] = []
        untagged: list[dict[str, Any]] = []
        for p in papers:
            if _match_labs_in_hf_record(p, lab_profiles):
                matched.append(p)
            elif not p.get("organization"):
                untagged.append(p)

        # Optionally verify top untagged high-upvote candidates via arXiv HTML
        if args.verify_affiliations > 0 and untagged:
            top_check = _sort_papers(untagged, "heat")[: args.verify_affiliations]
            with concurrent.futures.ThreadPoolExecutor(max_workers=5) as ex:
                fut_map = {ex.submit(verify_arxiv_affiliation, p["arxiv_id"], lab_profiles): p for p in top_check}
                for fut in concurrent.futures.as_completed(fut_map):
                    p = fut_map[fut]
                    try:
                        v = fut.result()
                        if v["matched_labs"]:
                            p["matched_labs"] = v["matched_labs"]
                            p["organization"] = v["matched_labs"][0]
                            p["role"] = v["role"]
                            p["role_source"] = v["role_source"]
                            matched.append(p)
                    except Exception:
                        pass
        papers = matched

    papers = _sort_papers(papers, args.sort)[: args.limit]
    annotate_local_status(papers, lib_index)
    eff_lang, lang_src = resolve_target_language(args.config_path)
    out = {
        "mode": "trending",
        "window_days": args.days,
        "topic": args.topic,
        "labs": [lp["display"] for lp in lab_profiles],
        "sort": args.sort,
        "effective_target_language": eff_lang,
        "target_language_source": lang_src,
        "sources": [hf_status],
        "count": len(papers),
        "papers": papers,
    }
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


def cmd_lab(args: argparse.Namespace) -> int:
    today = dt.date.today()
    lib_root, _, _ = resolve_library_root(args.library_root, args.config_path)
    lib_index = scan_local_library(lib_root)
    lab_tokens = [x.strip() for x in args.labs.split(",") if x.strip()]
    if not lab_tokens:
        raise ValueError("At least one lab must be specified via --labs (e.g. --labs openai,google)")
    lab_profiles = [resolve_lab_profile(x) for x in lab_tokens]
    topic_re = re.compile(args.topic, re.I) if args.topic else None

    source_statuses: list[dict[str, Any]] = []
    hf_matched: list[dict[str, Any]] = []
    oa_works: list[dict[str, Any]] = []
    blocks: list[BotProtectionError] = []

    # Channel 1: HF Daily Papers (real-time community heat)
    try:
        hf_all, hf_st = fetch_hf_daily_papers(min(args.days, 120), today)
        untagged: list[dict[str, Any]] = []
        for p in hf_all:
            if not _matches_topic(p, topic_re):
                continue
            if _match_labs_in_hf_record(p, lab_profiles):
                hf_matched.append(p)
            elif not p.get("organization"):
                untagged.append(p)

        # Check top untagged high-heat papers on arXiv HTML to catch blank-org lab papers
        if args.verify_affiliations > 0 and untagged:
            top_check = _sort_papers(untagged, "heat")[: args.verify_affiliations]
            with concurrent.futures.ThreadPoolExecutor(max_workers=5) as ex:
                fut_map = {ex.submit(verify_arxiv_affiliation, p["arxiv_id"], lab_profiles): p for p in top_check}
                for fut in concurrent.futures.as_completed(fut_map):
                    p = fut_map[fut]
                    try:
                        v = fut.result()
                        if v["matched_labs"]:
                            p["matched_labs"] = v["matched_labs"]
                            p["organization"] = v["matched_labs"][0]
                            p["role"] = v["role"]
                            p["role_source"] = v["role_source"]
                            hf_matched.append(p)
                    except Exception:
                        pass
        hf_st["matched_lab_papers"] = len(hf_matched)
        source_statuses.append(hf_st)
    except BotProtectionError as err:
        blocks.append(err)
        source_statuses.append({"source": "hf_daily_papers", "ok": False, "warnings": [str(err)]})
    except Exception as err:
        source_statuses.append({"source": "hf_daily_papers", "ok": False, "warnings": [str(err)]})

    # Channel 2: OpenAlex Works queried per-lab so smaller frontier labs (OpenAI/Anthropic/DeepSeek)
    # are not drowned out by high-volume publishers (Google/Microsoft)
    oa_ok_any = False
    oa_warnings: list[str] = []
    oa_total = 0
    per_lab_limit = max(args.limit, 12)
    with concurrent.futures.ThreadPoolExecutor(max_workers=min(len(lab_profiles), 5)) as ex:
        futs = {
            ex.submit(
                fetch_openalex_works,
                labs=[lp],
                query=args.topic,
                days=args.days,
                limit=per_lab_limit,
                today=today,
            ): lp
            for lp in lab_profiles
        }
        for fut in concurrent.futures.as_completed(futs):
            lp = futs[fut]
            try:
                rows, st = fut.result()
                oa_works.extend(rows)
                oa_total += len(rows)
                if st.get("ok"):
                    oa_ok_any = True
                oa_warnings.extend(st.get("warnings") or [])
            except BotProtectionError as err:
                blocks.append(err)
                oa_warnings.append(f"{lp['display']}: {err}")
            except Exception as err:
                oa_warnings.append(f"{lp['display']}: {err}")
    source_statuses.append({"source": "openalex", "ok": oa_ok_any, "fetched": oa_total, "warnings": oa_warnings})

    if not oa_ok_any and not hf_matched and blocks:
        raise blocks[0]

    merged = _merge_paper_records(hf_matched, oa_works)

    # Filter out old arXiv preprints that only recently appeared in a print journal (unless --include-reprints)
    cutoff = today - dt.timedelta(days=args.days)
    filtered_reprints = 0
    if not args.include_reprints and args.days <= 180:
        kept: list[dict[str, Any]] = []
        for p in merged:
            if is_old_reprint(p, cutoff):
                filtered_reprints += 1
            else:
                kept.append(p)
        merged = kept

    # Enrich top OpenAlex arXiv papers that lack HF stats with single-paper HF API
    if args.enrich_hf > 0:
        need_hf = [p for p in merged if p.get("arxiv_id") and p.get("hf_upvotes") is None][: args.enrich_hf]
        if need_hf:
            with concurrent.futures.ThreadPoolExecutor(max_workers=5) as ex:
                fut_map = {ex.submit(verify_arxiv_affiliation, p["arxiv_id"], lab_profiles): p for p in need_hf}
                for fut in concurrent.futures.as_completed(fut_map):
                    p = fut_map[fut]
                    try:
                        v = fut.result()
                        if v["hf_upvotes"] is not None:
                            p["hf_upvotes"] = v["hf_upvotes"]
                            if "hf_paper_api" not in p["sources"]:
                                p["sources"].append("hf_paper_api")
                        if v["github_stars"] is not None:
                            p["github_stars"] = v["github_stars"]
                        if v["github_repo"] and not p.get("github_repo"):
                            p["github_repo"] = v["github_repo"]
                    except Exception:
                        pass

    if args.lead_only:
        merged = [p for p in merged if p.get("role") == "lead"]

    ranked = _sort_papers(merged, args.sort)
    # When multiple labs are requested, ensure balanced representation across labs before trimming to --limit
    if len(lab_profiles) > 1 and len(ranked) > args.limit:
        chosen: list[dict[str, Any]] = []
        chosen_ids: set[int] = set()
        quota = max(2, args.limit // len(lab_profiles))
        for lp in lab_profiles:
            taken = 0
            for idx, p in enumerate(ranked):
                if idx in chosen_ids:
                    continue
                if lp["display"] in (p.get("matched_labs") or []):
                    chosen.append(p)
                    chosen_ids.add(idx)
                    taken += 1
                    if taken >= quota:
                        break
        for idx, p in enumerate(ranked):
            if len(chosen) >= args.limit:
                break
            if idx not in chosen_ids:
                chosen.append(p)
                chosen_ids.add(idx)
        ranked = _sort_papers(chosen, args.sort)[: args.limit]
    else:
        ranked = ranked[: args.limit]

    annotate_local_status(ranked, lib_index)
    eff_lang, lang_src = resolve_target_language(args.config_path)
    out = {
        "mode": "lab",
        "labs": [lp["display"] for lp in lab_profiles],
        "window_days": args.days,
        "topic": args.topic,
        "lead_only": args.lead_only,
        "filtered_old_reprints": filtered_reprints,
        "sort": args.sort,
        "effective_target_language": eff_lang,
        "target_language_source": lang_src,
        "sources": source_statuses,
        "official_blog_queries": _build_official_blog_queries(lab_profiles, today.year, args.topic),
        "count": len(ranked),
        "papers": ranked,
    }
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


def cmd_citations(args: argparse.Namespace) -> int:
    today = dt.date.today()
    lib_root, _, _ = resolve_library_root(args.library_root, args.config_path)
    lib_index = scan_local_library(lib_root)
    lab_profiles = [resolve_lab_profile(x) for x in args.labs.split(",") if x.strip()] if args.labs else None
    works, oa_st = fetch_openalex_works(
        labs=lab_profiles,
        query=args.query,
        days=args.days,
        limit=args.limit,
        today=today,
    )
    ranked = _sort_papers(works, "citations")[: args.limit]
    annotate_local_status(ranked, lib_index)
    eff_lang, lang_src = resolve_target_language(args.config_path)
    out = {
        "mode": "citations",
        "query": args.query,
        "labs": [lp["display"] for lp in (lab_profiles or [])],
        "window_days": args.days,
        "effective_target_language": eff_lang,
        "target_language_source": lang_src,
        "sources": [oa_st],
        "count": len(ranked),
        "papers": ranked,
    }
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


def cmd_verify_lab(args: argparse.Namespace) -> int:
    lab_profiles = [resolve_lab_profile(x) for x in args.labs.split(",") if x.strip()] if args.labs else None
    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as ex:
        futs = [ex.submit(verify_arxiv_affiliation, aid, lab_profiles) for aid in args.arxiv_ids]
        for f in futs:
            results.append(f.result())
    print(json.dumps({"results": results}, ensure_ascii=False, indent=2))
    return 0


def cmd_labs(_args: argparse.Namespace) -> int:
    rows = [
        {
            "key": k,
            "display": v["display"],
            "openalex_ids": v["openalex_ids"],
            "blog_domains": v["blog_domains"],
        }
        for k, v in LAB_PROFILES.items()
    ]
    print(json.dumps({"labs": rows}, ensure_ascii=False, indent=2))
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Multi-source trending & AI lab heavyweight paper discovery radar.")
    sub = p.add_subparsers(dest="command", required=True)

    p_tr = sub.add_parser("trending", help="Fetch trending AI papers from Hugging Face Daily Papers.")
    p_tr.add_argument("--days", type=int, default=14, help="Lookback window in days (default: 14).")
    p_tr.add_argument("--limit", type=int, default=12, help="Max papers to return (default: 12).")
    p_tr.add_argument("--topic", default=None, help="Optional regex keyword filter on title/summary/org.")
    p_tr.add_argument("--labs", default=None, help="Optional comma-separated lab filter (e.g. openai,google).")
    p_tr.add_argument("--sort", choices=["heat", "upvotes", "stars", "date"], default="heat")
    p_tr.add_argument("--verify-affiliations", type=int, default=8, help="Max blank-org HF papers to check via arXiv HTML when --labs is set.")
    p_tr.add_argument("--library-root", default=None, help="Local paper library path (overrides PAPER_LIBRARY_DIR/config.json).")
    p_tr.add_argument("--config-path", default=None, help="Override config file path (for isolated testing).")
    p_tr.set_defaults(func=cmd_trending)

    p_lab = sub.add_parser("lab", help="Discover heavyweight papers from specific AI labs (HF + OpenAlex + arXiv HTML).")
    p_lab.add_argument("--labs", required=True, help="Comma-separated lab keys/names (e.g. openai,google,anthropic,deepseek).")
    p_lab.add_argument("--days", type=int, default=60, help="Lookback window in days (default: 60).")
    p_lab.add_argument("--limit", type=int, default=12, help="Max papers to return (default: 12).")
    p_lab.add_argument("--topic", default=None, help="Optional topic keyword filter.")
    p_lab.add_argument("--sort", choices=["heat", "upvotes", "stars", "citations", "date"], default="heat")
    p_lab.add_argument("--lead-only", action="store_true", help="Keep only papers where the lab is identified as Lead.")
    p_lab.add_argument("--include-reprints", action="store_true", help="Include older arXiv preprints recently republished in journals.")
    p_lab.add_argument("--verify-affiliations", type=int, default=8, help="Max blank-org HF papers to check via arXiv HTML.")
    p_lab.add_argument("--enrich-hf", type=int, default=8, help="Max OpenAlex arXiv papers to enrich with HF upvotes/stars.")
    p_lab.add_argument("--library-root", default=None, help="Local paper library path (overrides PAPER_LIBRARY_DIR/config.json).")
    p_lab.add_argument("--config-path", default=None, help="Override config file path (for isolated testing).")
    p_lab.set_defaults(func=cmd_lab)

    p_cit = sub.add_parser("citations", help="Search high-citation papers via OpenAlex by topic/lab.")
    p_cit.add_argument("--query", required=True, help="Topic or keywords to search.")
    p_cit.add_argument("--labs", default=None, help="Optional comma-separated lab filter.")
    p_cit.add_argument("--days", type=int, default=365, help="Lookback window in days (default: 365).")
    p_cit.add_argument("--limit", type=int, default=10, help="Max papers to return (default: 10).")
    p_cit.add_argument("--library-root", default=None, help="Local paper library path (overrides PAPER_LIBRARY_DIR/config.json).")
    p_cit.add_argument("--config-path", default=None, help="Override config file path (for isolated testing).")
    p_cit.set_defaults(func=cmd_citations)

    p_ver = sub.add_parser("verify-lab", help="Verify lab affiliation & Lead/Collab role for arXiv IDs.")
    p_ver.add_argument("arxiv_ids", nargs="+", help="One or more arXiv IDs or URLs.")
    p_ver.add_argument("--labs", default=None, help="Optional comma-separated target labs (default: all built-in labs).")
    p_ver.set_defaults(func=cmd_verify_lab)

    p_ls = sub.add_parser("labs", help="List built-in AI lab profiles and OpenAlex IDs.")
    p_ls.set_defaults(func=cmd_labs)

    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except BotProtectionError as err:
        print(
            json.dumps(
                {
                    "status": "blocked_by_bot_protection",
                    "url": err.url,
                    "http_status": err.http_status,
                    "reason": err.reason,
                },
                ensure_ascii=False,
            )
        )
        return 3
    except Exception as err:
        print(json.dumps({"status": "error", "error": str(err)}, ensure_ascii=False), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
