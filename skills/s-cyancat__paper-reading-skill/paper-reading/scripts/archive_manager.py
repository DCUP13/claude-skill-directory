#!/usr/bin/env python3
"""Zero-dependency multilingual archive initializer, config manager, validator, and README indexer.

Uses Python 3 stdlib only.

Library root resolution priority:
  1. Explicit `--library-root <dir>`
  2. Environment variable `PAPER_LIBRARY_DIR`
  3. Local config file `~/.paper-reading/config.json` (managed via `config` subcommand)
  4. Default `~/Documents/paper-reading`

Target reading language resolution priority:
  1. Explicit CLI `--target-lang <bcp47>`
  2. Environment variable `PAPER_TARGET_LANG`
  3. Local config file `~/.paper-reading/config.json` (`target_language`)
  4. Default `auto` (follow the user's current conversation language)
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import shutil
import sys
import tempfile
import unicodedata
from pathlib import Path
from typing import Any


DEFAULT_CONFIG_PATH = Path.home() / ".paper-reading" / "config.json"
DEFAULT_READER_PROFILE = Path.home() / ".paper-reading" / "reader-profile.md"
BACKUP_DIR = Path(tempfile.gettempdir()) / "paper-reading-backups"

BCP47_RE = re.compile(r"^[A-Za-z]{2,3}(?:-[A-Za-z0-9]{2,8})*$")

LANG_ALIASES: dict[str, str] = {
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


def default_library_path() -> Path:
    return Path.home() / "Documents" / "paper-reading"


def normalize_language(raw: str | None, *, allow_auto: bool = True) -> str:
    """Normalize friendly aliases or BCP-47 codes into canonical form."""
    if raw is None:
        return "auto"
    s = raw.strip().strip('"').strip("'")
    if not s:
        return "auto"
    key = s.lower().replace("_", "-")
    if key in LANG_ALIASES:
        norm = LANG_ALIASES[key]
    elif s.lower() in LANG_ALIASES:
        norm = LANG_ALIASES[s.lower()]
    else:
        if not BCP47_RE.match(s):
            raise ValueError(
                f"Invalid language tag '{raw}'. Use 'auto' or a BCP-47 code such as 'en', 'zh-CN', 'ja', 'ko', 'es', 'fr', 'de'."
            )
        parts = s.split("-")
        out_parts = [parts[0].lower()]
        for p in parts[1:]:
            if len(p) == 2 and p.isalpha():
                out_parts.append(p.upper())
            elif len(p) == 4 and p.isalpha():
                out_parts.append(p.capitalize())
            else:
                out_parts.append(p.lower())
        norm = "-".join(out_parts)

    if not allow_auto and norm == "auto":
        raise ValueError("Literal 'auto' is not allowed here; specify a concrete BCP-47 language code (e.g. 'en', 'zh-CN', 'ja').")
    return norm


def _load_config(config_path: Path) -> dict[str, Any]:
    if not config_path.is_file():
        return {}
    try:
        data = json.loads(config_path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def _save_config_atomic(config_path: Path, data: dict[str, Any]) -> None:
    config_path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_path = tempfile.mkstemp(prefix=".config_", suffix=".tmp", dir=str(config_path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
            f.write("\n")
        os.replace(tmp_path, config_path)
    except Exception:
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)
        raise


def _contract_home(path: Path) -> str:
    try:
        rel = path.resolve().relative_to(Path.home().resolve())
        return f"~/{rel.as_posix()}" if str(rel) != "." else "~"
    except Exception:
        return str(path.resolve())


def resolve_library_root(
    cli_root: str | None = None,
    config_path: str | Path | None = None,
) -> tuple[Path, str, bool]:
    """Return (resolved_library_path, source, initialized)."""
    cfg_path = Path(config_path).expanduser() if config_path else DEFAULT_CONFIG_PATH
    cfg = _load_config(cfg_path)
    initialized = bool(cfg.get("initialized"))

    if cli_root:
        return Path(cli_root).expanduser().resolve(), "cli", True
    env_dir = os.environ.get("PAPER_LIBRARY_DIR", "").strip()
    if env_dir:
        return Path(env_dir).expanduser().resolve(), "env", True
    cfg_root = str(cfg.get("library_root") or "").strip()
    if cfg_root:
        return Path(cfg_root).expanduser().resolve(), "config", initialized
    return default_library_path().resolve(), "default", initialized


def resolve_target_language(
    cli_lang: str | None = None,
    config_path: str | Path | None = None,
) -> tuple[str, str]:
    """Return (effective_target_language, source)."""
    if cli_lang and cli_lang.strip():
        return normalize_language(cli_lang, allow_auto=True), "cli"
    env_lang = os.environ.get("PAPER_TARGET_LANG", "").strip()
    if env_lang:
        return normalize_language(env_lang, allow_auto=True), "env"
    cfg_path = Path(config_path).expanduser() if config_path else DEFAULT_CONFIG_PATH
    cfg = _load_config(cfg_path)
    cfg_lang = str(cfg.get("target_language") or "").strip()
    if cfg_lang:
        try:
            return normalize_language(cfg_lang, allow_auto=True), "config"
        except ValueError:
            pass
    return "auto", "default"


ORG_ALIASES: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"deepmind", re.I), "DeepMind"),
    (re.compile(r"openai", re.I), "OpenAI"),
    (re.compile(r"anthropic", re.I), "Anthropic"),
    (re.compile(r"deepseek", re.I), "DeepSeek"),
    (re.compile(r"\bmeta\b|facebook\s+ai|\bfair\b", re.I), "Meta"),
    (re.compile(r"google\s+(?:research|brain)?", re.I), "Google"),
    (re.compile(r"microsoft", re.I), "Microsoft"),
    (re.compile(r"nvidia", re.I), "NVIDIA"),
    (re.compile(r"stanford", re.I), "Stanford"),
    (re.compile(r"berkeley|ucb", re.I), "Berkeley"),
    (re.compile(r"\bmit\b|massachusetts institute", re.I), "MIT"),
    (re.compile(r"carnegie mellon|\bcmu\b", re.I), "CMU"),
    (re.compile(r"bytedance|seed", re.I), "ByteDance"),
    (re.compile(r"alibaba|qwen", re.I), "Qwen"),
    (re.compile(r"tsinghua", re.I), "Tsinghua"),
    (re.compile(r"peking university|\bpku\b", re.I), "PKU"),
]

STATUS_CANONICAL: dict[str, str] = {
    "to-read": "to-read",
    "reading": "reading",
    "read": "read",
    "reviewed": "reviewed",
    "待读": "to-read",
    "在读": "reading",
    "已读": "read",
    "精读复盘": "reviewed",
}
VALID_STATUSES = set(STATUS_CANONICAL.keys())

STATUS_BADGE_ZH = {
    "to-read": "📌 待读",
    "reading": "📖 在读",
    "read": "✅ 已读",
    "reviewed": "✅ 精读复盘",
}
STATUS_BADGE_EN = {
    "to-read": "📌 To Read",
    "reading": "📖 Reading",
    "read": "✅ Read",
    "reviewed": "🔁 Reviewed",
}

VALID_SOURCE_TYPES = {"paper", "blog"}
REQUIRED_YAML_KEYS = {"title", "authors", "affiliation", "date", "tags", "status", "read_date"}
SUPPORTED_MERMAID_TYPES = (
    "flowchart",
    "graph",
    "sequenceDiagram",
    "stateDiagram",
    "stateDiagram-v2",
    "classDiagram",
    "erDiagram",
    "xychart-beta",
)

DEFAULT_README_HEADER_EN = """# Paper Reading Library

## Directory & Naming Convention

Each paper lives in its own folder sorted chronologically by publication month:

```text
paper-reading/
├── README.md                                       # This index (auto-updated)
└── <YYYY-MM>_<Org-or-Author>_<Short-Title>/
    ├── <YYYY-MM>_<Org-or-Author>_<Short-Title>.pdf # Original PDF (papers)
    ├── <YYYY-MM>_<Org-or-Author>_<Short-Title>_reading-notes.md
    └── figures/                                    # Extracted white-backed HD PNGs
```

---

## Reading Index

| Date | Org / Authors | Title | Core Topics | Status | Links |
| :--- | :--- | :--- | :--- | :---: | :--- |
"""

DEFAULT_README_HEADER_ZH = """# 论文学习库（Paper Reading Library）

## 目录与文件命名规范

每篇论文独立建一个文件夹，方便同时存放原版 PDF、精读笔记与插图，并天然按时间排序：

```text
paper-reading/
├── README.md                                              # 本索引文件（持续更新）
└── <YYYY-MM>_<机构或一作>_<英文短标题>/
    ├── <YYYY-MM>_<机构或一作>_<英文短标题>.pdf            # 论文原版 PDF
    ├── <YYYY-MM>_<机构或一作>_<英文短标题>_reading-notes.md # 四层精读伴侣（兼容旧 *_双语精读笔记.md）
    └── figures/                                           # 从论文提取的高清原图 PNG
```

---

## 阅读索引

| 日期 | 机构 / 作者 | 论文标题 | 核心主题 | 状态 | 原文与笔记 |
| :--- | :--- | :--- | :--- | :---: | :--- |
"""


def _default_readme_for_lang(lang: str) -> str:
    if lang.lower().startswith("zh"):
        return DEFAULT_README_HEADER_ZH
    return DEFAULT_README_HEADER_EN


def normalize_arxiv_value(val: str | None) -> str | None:
    if not val:
        return None
    s = str(val).strip().strip('"').strip("'")
    s = re.sub(r"^arXiv\s*:\s*", "", s, flags=re.I)
    s = re.sub(r"v\d+$", "", s)
    return s or None


def normalize_title_key(title: str | None) -> str:
    """Unicode-aware title normalization (supports Latin accents, CJK, Kana, Hangul, Cyrillic)."""
    if not title:
        return ""
    norm = unicodedata.normalize("NFKC", str(title)).casefold()
    return "".join(ch for ch in norm if ch.isalnum())


def _to_ascii_tokens(raw: str) -> list[str]:
    decomposed = unicodedata.normalize("NFKD", raw.strip())
    ascii_only = decomposed.encode("ascii", "ignore").decode("ascii")
    return re.findall(r"[A-Za-z0-9]+", ascii_only)


def canonical_org(raw_org: str) -> str:
    s = raw_org.strip()
    for pat, alias in ORG_ALIASES:
        if pat.search(s):
            return alias
    words = _to_ascii_tokens(s)
    if not words:
        raise ValueError(
            f"Non-ASCII org/author '{raw_org}' requires an ASCII English transliteration or lab abbreviation "
            "for cross-platform slug safety (e.g. --org Tsinghua or --org DeepMind)."
        )
    return "-".join(words)


def canonical_short_title(raw_title: str) -> str:
    words = _to_ascii_tokens(raw_title)
    if not words:
        raise ValueError(
            f"Non-ASCII title '{raw_title}' requires a 2-4 word ASCII English short title "
            "for cross-platform slug safety (e.g. --title 'Scaling-Laws')."
        )
    return "-".join(words)


def make_slug(date_str: str, org: str, short_title: str) -> str:
    m = re.match(r"^(\d{4}-\d{2})(?:-\d{2})?$", date_str.strip())
    if not m:
        raise ValueError(f"Invalid --date '{date_str}'; expected YYYY-MM or YYYY-MM-DD")
    ym = m.group(1)
    return f"{ym}_{canonical_org(org)}_{canonical_short_title(short_title)}"


def parse_frontmatter(text: str) -> tuple[dict[str, Any] | None, dict[str, tuple[int, str]], list[str], int]:
    """Minimal zero-dependency YAML frontmatter parser.

    Returns (parsed_dict_or_None, raw_scalars_by_key {k: (line_no, raw_val)}, yaml_errors, body_start_line_1based).
    """
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None, {}, ["Missing YAML frontmatter opening '---' on line 1"], 1

    end_idx = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end_idx = i
            break
    if end_idx is None:
        return None, {}, ["Unclosed YAML frontmatter (missing closing '---')"], 1

    parsed: dict[str, Any] = {}
    raw_scalars: dict[str, tuple[int, str]] = {}
    errors: list[str] = []
    cur_list_key: str | None = None

    for idx in range(1, end_idx):
        line_no = idx + 1
        line = lines[idx]
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue

        # YAML list item under current key
        lm = re.match(r"^\s+-\s+(.*)$", line)
        if lm:
            if cur_list_key is None:
                errors.append(f"Line {line_no}: YAML list item without parent key")
                continue
            item = _strip_yaml_inline_comment(lm.group(1)).strip()
            item_unq = _unquote_yaml_scalar(item)
            parsed.setdefault(cur_list_key, []).append(item_unq)
            continue

        km = re.match(r"^([A-Za-z_][A-Za-z0-9_-]*)\s*:(.*)$", line)
        if not km:
            errors.append(f"Line {line_no}: Invalid YAML frontmatter syntax: {line!r}")
            continue

        key = km.group(1)
        val_raw = _strip_yaml_inline_comment(km.group(2)).strip()
        cur_list_key = None

        if val_raw == "":
            parsed[key] = []
            cur_list_key = key
            raw_scalars[key] = (line_no, "")
        elif val_raw.startswith("[") and val_raw.endswith("]"):
            inner = val_raw[1:-1].strip()
            items = [_unquote_yaml_scalar(x.strip()) for x in inner.split(",") if x.strip()]
            parsed[key] = items
            raw_scalars[key] = (line_no, val_raw)
        else:
            raw_scalars[key] = (line_no, val_raw)
            parsed[key] = _unquote_yaml_scalar(val_raw)

    return parsed, raw_scalars, errors, end_idx + 2


def _strip_yaml_inline_comment(raw: str) -> str:
    """Strip YAML `# comment` outside quotes when preceded by whitespace (preserves URL `#anchor`)."""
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


def _is_quoted(raw: str) -> bool:
    return (len(raw) >= 2 and raw[0] == '"' and raw[-1] == '"') or (
        len(raw) >= 2 and raw[0] == "'" and raw[-1] == "'"
    )


def _unquote_yaml_scalar(raw: str) -> str:
    s = raw.strip()
    if len(s) >= 2 and s[0] == '"' and s[-1] == '"':
        return s[1:-1].replace('\\"', '"')
    if len(s) >= 2 and s[0] == "'" and s[-1] == "'":
        return s[1:-1].replace("''", "'")
    return s


def _strip_inline_code(line: str) -> str:
    """Replace inline backtick code spans with spaces of equal length."""
    line = re.sub(r"``[^`\n]+``", lambda m: " " * len(m.group(0)), line)
    line = re.sub(r"`[^`\n]*`", lambda m: " " * len(m.group(0)), line)
    return line


def find_note_in_dir(paper_dir: Path) -> Path | None:
    """Locate the reading note inside a paper folder (supports v2, v1 legacy, and generic frontmatter notes)."""
    if not paper_dir.is_dir():
        return None
    for pattern in ("*_reading-notes.md", "*_双语精读笔记.md"):
        matches = sorted(paper_dir.glob(pattern))
        if matches:
            return matches[0]
    for md in sorted(paper_dir.glob("*.md")):
        if md.name.lower() == "readme.md":
            continue
        try:
            parsed, _, _, _ = parse_frontmatter(md.read_text(encoding="utf-8", errors="ignore"))
        except Exception:
            continue
        if parsed and (parsed.get("title") or parsed.get("arxiv")):
            return md
    return None


def scan_library_entries(library_root: Path) -> list[dict[str, Any]]:
    entries: list[dict[str, Any]] = []
    if not library_root.is_dir():
        return entries
    for child in sorted(library_root.iterdir()):
        if not child.is_dir() or child.name.startswith("."):
            continue
        note = find_note_in_dir(child)
        meta: dict[str, Any] = {}
        note_path: str | None = None
        if note is not None:
            note_path = str(note)
            parsed, _, _, _ = parse_frontmatter(note.read_text(encoding="utf-8", errors="ignore"))
            if parsed:
                meta = parsed
        entries.append(
            {
                "slug": child.name,
                "dir": str(child),
                "note_path": note_path,
                "arxiv": normalize_arxiv_value(meta.get("arxiv")),
                "title": meta.get("title"),
                "title_key": normalize_title_key(meta.get("title")),
            }
        )
    return entries


def find_duplicates(
    library_root: Path,
    slug: str | None = None,
    arxiv: str | None = None,
    title: str | None = None,
) -> list[dict[str, Any]]:
    norm_ax = normalize_arxiv_value(arxiv)
    norm_title = normalize_title_key(title)
    matches: list[dict[str, Any]] = []
    for entry in scan_library_entries(library_root):
        reasons: list[str] = []
        if slug and entry["slug"].lower() == slug.lower():
            reasons.append("slug")
        if norm_ax and entry["arxiv"] and entry["arxiv"].lower() == norm_ax.lower():
            reasons.append("arxiv")
        if norm_title and entry["title_key"] and entry["title_key"] == norm_title:
            reasons.append("title")
        if reasons:
            m = dict(entry)
            m["match_reasons"] = reasons
            matches.append(m)
    return matches


def cmd_slug(args: argparse.Namespace) -> int:
    slug = make_slug(args.date, args.org, args.title)
    print(json.dumps({"slug": slug}, ensure_ascii=False))
    return 0


def cmd_config(args: argparse.Namespace) -> int:
    cfg_path = Path(args.config_path).expanduser() if args.config_path else DEFAULT_CONFIG_PATH
    cfg = _load_config(cfg_path)

    modifying = bool(args.set_library or args.confirm_default or args.set_language)
    if modifying:
        new_cfg = dict(cfg)
        if args.set_library:
            target = Path(args.set_library).expanduser().resolve()
            new_cfg["library_root"] = _contract_home(target)
            new_cfg["initialized"] = True
        elif args.confirm_default:
            existing = str(cfg.get("library_root") or "").strip()
            target = Path(existing).expanduser().resolve() if existing else default_library_path().resolve()
            new_cfg["library_root"] = _contract_home(target)
            new_cfg["initialized"] = True
        else:
            existing = str(cfg.get("library_root") or "").strip()
            target = Path(existing).expanduser().resolve() if existing else default_library_path().resolve()

        if args.set_language:
            new_cfg["target_language"] = normalize_language(args.set_language, allow_auto=True)

        new_cfg["updated_at"] = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        _save_config_atomic(cfg_path, new_cfg)

        eff_lang, lang_src = resolve_target_language(None, cfg_path)
        created_dir = False
        created_readme = False
        if args.create:
            if not target.exists():
                target.mkdir(parents=True, exist_ok=True)
                created_dir = True
            readme_path = target / "README.md"
            if not readme_path.exists():
                readme_path.write_text(_default_readme_for_lang(eff_lang), encoding="utf-8")
                created_readme = True

        print(
            json.dumps(
                {
                    "status": "saved",
                    "initialized": bool(new_cfg.get("initialized")),
                    "config_path": str(cfg_path),
                    "library_root": str(target),
                    "library_root_display": new_cfg.get("library_root") or _contract_home(target),
                    "effective_target_language": eff_lang,
                    "target_language_source": lang_src,
                    "created_dir": created_dir,
                    "created_readme": created_readme,
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return 0

    eff_root, source, initialized = resolve_library_root(None, cfg_path)
    eff_lang, lang_source = resolve_target_language(None, cfg_path)
    profile_path = DEFAULT_READER_PROFILE
    print(
        json.dumps(
            {
                "initialized": initialized,
                "needs_first_run_prompt": (not initialized) and source == "default",
                "config_path": str(cfg_path),
                "effective_library_root": str(eff_root),
                "effective_library_root_display": _contract_home(eff_root),
                "source": source,
                "effective_target_language": eff_lang,
                "target_language_source": lang_source,
                "library_exists": eff_root.is_dir(),
                "reader_profile_path": str(profile_path),
                "has_reader_profile": profile_path.is_file(),
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


def cmd_check_dup(args: argparse.Namespace) -> int:
    lib_root, _, _ = resolve_library_root(args.library_root, args.config_path)
    matches = find_duplicates(lib_root, slug=args.slug, arxiv=args.arxiv, title=args.title)
    print(json.dumps({"library_root": str(lib_root), "duplicate": bool(matches), "matches": matches}, ensure_ascii=False, indent=2))
    return 0


def cmd_init(args: argparse.Namespace) -> int:
    lib_root, _, _ = resolve_library_root(args.library_root, args.config_path)
    if args.slug:
        slug = args.slug
    else:
        missing = [flag for flag, val in [("--date", args.date), ("--org", args.org), ("--title", args.title)] if not val]
        if missing:
            print(
                f"ERROR: Missing required arguments when --slug is not provided: {', '.join(missing)}",
                file=sys.stderr,
            )
            return 1
        slug = make_slug(args.date, args.org, args.title)
    lib_root.mkdir(parents=True, exist_ok=True)

    dups = find_duplicates(lib_root, slug=slug, arxiv=args.arxiv, title=args.full_title)
    if dups and not args.force:
        print(
            json.dumps(
                {
                    "status": "duplicate_exists",
                    "slug": slug,
                    "matches": dups,
                    "advice": (
                        "Existing archive detected. Do NOT silently overwrite user notes. "
                        "Use edit_file for incremental updates, or re-run with --force only if the user explicitly asks to redo."
                    ),
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return 2

    backup_paths: list[str] = []
    if dups and args.force:
        BACKUP_DIR.mkdir(parents=True, exist_ok=True)
        ts = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
        for m in dups:
            np = m.get("note_path")
            if np and os.path.isfile(np):
                bak = BACKUP_DIR / f"{m['slug']}_{ts}.md.bak"
                shutil.copy2(np, bak)
                backup_paths.append(str(bak))

    paper_dir = lib_root / slug
    figures_dir = paper_dir / "figures"
    figures_dir.mkdir(parents=True, exist_ok=True)

    result = {
        "status": "ok",
        "slug": slug,
        "dir": str(paper_dir),
        "figures_dir": str(figures_dir),
        "pdf_path": str(paper_dir / f"{slug}.pdf"),
        "note_path": str(paper_dir / f"{slug}_reading-notes.md"),
        "backups": backup_paths,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


def validate_note(note_path: Path, strict: bool = False) -> dict[str, Any]:
    text = note_path.read_text(encoding="utf-8")
    errors: list[str] = []
    warnings: list[str] = []

    parsed, raw_scalars, yaml_errs, body_start = parse_frontmatter(text)
    errors.extend(yaml_errs)

    if parsed is not None:
        # Required keys (title_zh is no longer mandatory; title_local / title_zh both supported)
        missing = sorted(k for k in REQUIRED_YAML_KEYS if k not in parsed or parsed[k] in ("", []))
        if missing:
            errors.append(f"YAML missing required keys: {', '.join(missing)}")

        # arxiv MUST be quoted string to prevent YAML float trailing-zero loss
        if "arxiv" in raw_scalars:
            line_no, raw_v = raw_scalars["arxiv"]
            if raw_v and raw_v.lower() not in {"null", "~", '""', "''"} and not _is_quoted(raw_v):
                errors.append(
                    f"Line {line_no}: YAML 'arxiv' must be double-quoted string (e.g. arxiv: \"{raw_v}\") to prevent float truncation"
                )

        # Unquoted ': ' inside scalar values breaks Obsidian Properties YAML
        for k, (line_no, raw_v) in raw_scalars.items():
            if not raw_v or raw_v.startswith("[") or _is_quoted(raw_v):
                continue
            check_v = re.sub(r"https?://", "", raw_v)
            if ": " in check_v:
                errors.append(
                    f"Line {line_no}: YAML key '{k}' contains unquoted ': ' which breaks Obsidian YAML parsing; wrap value in double quotes"
                )

        # Enum checks (supports both English and legacy Chinese statuses)
        st = parsed.get("status")
        if st and st not in VALID_STATUSES:
            errors.append(
                f"YAML 'status'='{st}' invalid; expected one of ['to-read', 'reading', 'read', 'reviewed'] (or legacy Chinese equivalents)"
            )

        stype = parsed.get("source_type")
        if stype and stype not in VALID_SOURCE_TYPES:
            errors.append(f"YAML 'source_type'='{stype}' invalid; expected one of {sorted(VALID_SOURCE_TYPES)}")

        # Language fields must be concrete BCP-47 tags, never literal 'auto'
        for lang_k in ("source_lang", "target_lang"):
            lv = parsed.get(lang_k)
            if isinstance(lv, str) and lv.strip():
                lv_s = lv.strip()
                if lv_s.lower() == "auto":
                    errors.append(
                        f"YAML '{lang_k}' cannot be literal 'auto'; write the resolved concrete BCP-47 code (e.g. 'en', 'zh-CN', 'ja')"
                    )
                elif not BCP47_RE.match(lv_s):
                    errors.append(f"YAML '{lang_k}'='{lv_s}' is not a valid BCP-47 language code")

        if strict:
            for opt_k in ("domain", "source_type"):
                if not parsed.get(opt_k):
                    warnings.append(f"YAML missing recommended property '{opt_k}'")

        # Check pdf path in YAML
        pdf_val = parsed.get("pdf")
        if isinstance(pdf_val, str) and pdf_val.strip():
            pv = pdf_val.strip()
            if pv.startswith(("/", "file://", "~")):
                errors.append(f"YAML 'pdf' must be a relative path (e.g. ./<slug>.pdf), got: {pv}")
            else:
                if not (note_path.parent / pv).is_file():
                    errors.append(f"YAML 'pdf' target not found: {pv}")

    # Split body and strip fenced code blocks while collecting mermaid blocks
    all_lines = text.splitlines()
    body_lines = all_lines[body_start - 1 :]

    in_fence = False
    fence_char = ""
    fence_len = 0
    fence_lang = ""
    mermaid_blocks: list[tuple[int, list[tuple[int, str]]]] = []
    cur_mermaid: list[tuple[int, str]] = []
    cur_mermaid_start = 0

    non_code_lines: list[tuple[int, str]] = []

    for offset, line in enumerate(body_lines):
        line_no = body_start + offset
        fm = re.match(r"^\s*(`{3,}|~{3,})(.*)$", line)
        if not in_fence:
            if fm:
                in_fence = True
                fence_char = fm.group(1)[0]
                fence_len = len(fm.group(1))
                fence_lang = fm.group(2).strip().split()[0].lower() if fm.group(2).strip() else ""
                if fence_lang == "mermaid":
                    cur_mermaid = []
                    cur_mermaid_start = line_no
                continue
            non_code_lines.append((line_no, _strip_inline_code(line)))
        else:
            close_m = re.match(rf"^\s*{re.escape(fence_char)}{{{fence_len},}}\s*$", line)
            if close_m:
                if fence_lang == "mermaid":
                    mermaid_blocks.append((cur_mermaid_start, cur_mermaid))
                in_fence = False
                fence_lang = ""
                continue
            if fence_lang == "mermaid":
                cur_mermaid.append((line_no, line))

    if in_fence:
        errors.append("Unclosed fenced code block in document body")

    # 1. Absolute local path leaks & image asset checks
    referenced_figs: set[Path] = set()
    for line_no, stripped in non_code_lines:
        if re.search(r"(?:/Users/|/home/|/tmp/|file://|[A-Za-z]:\\)", stripped):
            errors.append(
                f"Line {line_no}: Leaked local absolute path (/Users/, /home/, /tmp/, file://, or Windows drive) in note body"
            )

        for im in re.finditer(r"!\[[^\]]*\]\(([^)]+)\)", stripped):
            target = im.group(1).strip().split()[0].strip("<>")
            if re.match(r"^https?://", target, re.I):
                warnings.append(f"Line {line_no}: External image URL '{target}' (prefer localizing to ./figures/)")
                continue
            if target.startswith(("/", "~", "file://")):
                errors.append(f"Line {line_no}: Image uses absolute path instead of relative ./figures/: {target}")
                continue
            resolved = (note_path.parent / target).resolve()
            if not resolved.is_file():
                errors.append(f"Line {line_no}: Broken relative image link: {target}")
            else:
                referenced_figs.add(resolved)

        for wm in re.finditer(r"!\[\[([^\]|#]+)", stripped):
            target = wm.group(1).strip()
            if target.startswith(("/", "~")):
                errors.append(f"Line {line_no}: Wikilink image uses absolute path: {target}")
                continue
            cands = [note_path.parent / target, note_path.parent / "figures" / target]
            found = next((c.resolve() for c in cands if c.is_file()), None)
            if found is None:
                errors.append(f"Line {line_no}: Broken Obsidian image embed: ![[{target}]]")
            else:
                referenced_figs.add(found)

    figs_dir = note_path.parent / "figures"
    if figs_dir.is_dir():
        for f in sorted(figs_dir.iterdir()):
            if f.is_file() and f.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp", ".svg"}:
                if f.resolve() not in referenced_figs:
                    warnings.append(f"Orphan image in ./figures/ not referenced by note: figures/{f.name}")

    # 2. Math & KaTeX hygiene (multi-line $$ blocks + inline $)
    def _is_visually_blank(txt: str) -> bool:
        return re.sub(r"^\s*(?:>\s*)*", "", txt).strip() == ""

    in_display_math = False
    display_start_line = 0
    for idx_nc, (line_no, stripped) in enumerate(non_code_lines):
        no_esc = re.sub(r"\\\$", "  ", stripped)

        if in_display_math:
            _check_math_macros(line_no, no_esc, errors)
            if "$$" in no_esc:
                in_display_math = False
                if strict and idx_nc + 1 < len(non_code_lines):
                    next_ln, next_txt = non_code_lines[idx_nc + 1]
                    if next_ln == line_no + 1 and not _is_visually_blank(next_txt):
                        warnings.append(f"Line {line_no}: Multi-line $$ block missing trailing blank line")
            continue

        dd_positions = [m.start() for m in re.finditer(r"\$\$", no_esc)]
        if len(dd_positions) == 1:
            in_display_math = True
            display_start_line = line_no
            if strict and idx_nc > 0:
                prev_ln, prev_txt = non_code_lines[idx_nc - 1]
                if prev_ln == line_no - 1 and not _is_visually_blank(prev_txt):
                    warnings.append(f"Line {line_no}: Multi-line $$ block missing leading blank line")
            _check_math_macros(line_no, no_esc[dd_positions[0] + 2 :], errors)
            continue
        elif len(dd_positions) >= 2 and len(dd_positions) % 2 == 0:
            def _mask_display(m: re.Match[str]) -> str:
                _check_math_macros(line_no, m.group(1), errors)
                return " " * len(m.group(0))

            no_esc = re.sub(r"\$\$(.+?)\$\$", _mask_display, no_esc)
        elif len(dd_positions) % 2 == 1:
            errors.append(f"Line {line_no}: Unbalanced '$$' display math delimiters")
            continue

        single_dollars = [m.start() for m in re.finditer(r"\$", no_esc)]
        if not single_dollars:
            continue
        if len(single_dollars) % 2 == 1:
            errors.append(
                f"Line {line_no}: Unmatched '$' delimiter (possible unescaped currency like $100; escape as \\$100)"
            )
            continue
        for i in range(0, len(single_dollars), 2):
            a, b = single_dollars[i], single_dollars[i + 1]
            inner = no_esc[a + 1 : b]
            _check_math_macros(line_no, inner, errors)
            inner_no_text = re.sub(r"\\(?:text|mathrm|textbf|operatorname|substack)\{[^{}]*\}", "", inner)
            # Detect currency collision across English, Chinese, Japanese, Korean:
            # e.g. "$100 million ... $200", "$100, and $200", "$100，成本$200", "$100円と$200", "$100원 및 $200"
            if inner and (inner[0].isspace() or inner[-1].isspace()):
                if re.search(r"^\d|[\u4e00-\u9fff\u3040-\u30ff\uac00-\ud7af]", inner.strip()):
                    errors.append(
                        f"Line {line_no}: Suspicious inline '$...$' span (likely unescaped currency '$' collision): ${inner}$"
                    )
                else:
                    warnings.append(
                        f"Line {line_no}: Inline math '$...$' has leading/trailing space (may not render in Obsidian): ${inner}$"
                    )
            elif re.match(
                r"^\d+(?:,\d{3})*(?:\.\d+)?(?:,\s*[A-Za-z\u4e00-\u9fff\u3040-\u30ff\uac00-\ud7af]|\s+(?:[A-Za-z]{2,}|[\u4e00-\u9fff\u3040-\u30ff\uac00-\ud7af])|[\u4e00-\u9fff\u3040-\u30ff\uac00-\ud7af，。；：、！？])",
                inner_no_text,
            ):
                errors.append(
                    f"Line {line_no}: Currency '$' collision with inline math: ${inner}$ (escape currency as \\$)"
                )

    if in_display_math:
        errors.append(f"Line {display_start_line}: Unclosed multi-line '$$' display math block")

    # 3. Markdown table column consistency
    line_map = {ln: txt for ln, txt in non_code_lines}
    sorted_lns = sorted(line_map.keys())
    i = 0
    while i < len(sorted_lns):
        ln = sorted_lns[i]
        row = line_map[ln].strip()
        if row.startswith("|") and row.endswith("|") and i + 1 < len(sorted_lns):
            next_ln = sorted_lns[i + 1]
            sep = line_map[next_ln].strip()
            if next_ln == ln + 1 and re.match(r"^\|[\s:\-|]+\|$", sep) and "-" in sep:
                header_cols = _count_table_cols(row)
                sep_cols = _count_table_cols(sep)
                if sep_cols != header_cols:
                    errors.append(f"Line {next_ln}: Table separator column count ({sep_cols}) != header ({header_cols})")
                j = i + 2
                while j < len(sorted_lns):
                    r_ln = sorted_lns[j]
                    if r_ln != sorted_lns[j - 1] + 1:
                        break
                    r_txt = line_map[r_ln].strip()
                    if not (r_txt.startswith("|") and r_txt.endswith("|")):
                        break
                    c = _count_table_cols(r_txt)
                    if c != header_cols:
                        errors.append(
                            f"Line {r_ln}: Table row has {c} columns, expected {header_cols} (check unescaped '|' inside cells or wikilinks)"
                        )
                    j += 1
                i = j
                continue
        i += 1

    # 4. Mermaid syntax hygiene
    for start_ln, m_lines in mermaid_blocks:
        first_stmt = next((t.strip() for _, t in m_lines if t.strip() and not t.strip().startswith("%%")), "")
        if first_stmt and not any(first_stmt.startswith(t) for t in SUPPORTED_MERMAID_TYPES):
            errors.append(f"Line {start_ln}: Unsupported or unrecognized Mermaid diagram type: {first_stmt!r}")
        for m_ln, m_txt in m_lines:
            for nm in re.finditer(r"(?<![\[(\"])\b[A-Za-z0-9_]+\[([^\"\[\]\n][^\[\]\n]*)\]", m_txt):
                label = nm.group(1)
                if label.startswith("(") and label.endswith(")"):
                    cyl_inner = label[1:-1]
                    if (cyl_inner.startswith('"') and cyl_inner.endswith('"')) or (
                        "(" not in cyl_inner and ")" not in cyl_inner
                    ):
                        continue
                if "(" in label or ")" in label:
                    errors.append(
                        f"Line {m_ln}: Mermaid node label contains parentheses without quotes: [{label}] -> wrap in [\"{label}\"]"
                    )

    return {
        "file": str(note_path),
        "valid": len(errors) == 0,
        "error_count": len(errors),
        "warning_count": len(warnings),
        "errors": errors,
        "warnings": warnings,
    }


def _check_math_macros(line_no: int, math_fragment: str, errors: list[str]) -> None:
    if re.search(r"\\bm(?![A-Za-z])", math_fragment):
        msg = f"Line {line_no}: KaTeX-incompatible macro '\\bm' found (replace with '\\boldsymbol' or '\\mathbf')"
        if msg not in errors:
            errors.append(msg)
    if re.search(r"\\mbox(?![A-Za-z])", math_fragment):
        msg = f"Line {line_no}: Prefer '\\text{{...}}' over '\\mbox{{...}}' for KaTeX compatibility"
        if msg not in errors:
            errors.append(msg)


def _count_table_cols(row: str) -> int:
    cleaned = re.sub(r"\\\|", "  ", row)
    inner = cleaned.strip()[1:-1]
    return inner.count("|") + 1


def cmd_validate(args: argparse.Namespace) -> int:
    note_path = Path(args.note).expanduser().resolve()
    if not note_path.is_file():
        print(json.dumps({"error": f"Note not found: {note_path}"}, ensure_ascii=False), file=sys.stderr)
        return 1
    report = validate_note(note_path, strict=args.strict)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["valid"] else 1


def _extract_slug_from_row(row_line: str) -> str | None:
    m = re.search(r"\(\./([^/)]+)/", row_line)
    return m.group(1) if m else None


def _extract_ym_from_row(row_line: str) -> str:
    cols = [c.strip() for c in re.sub(r"\\\|", "\x00", row_line.strip())[1:-1].split("|")]
    if cols and re.match(r"^\d{4}-\d{2}", cols[0]):
        return cols[0][:7]
    slug = _extract_slug_from_row(row_line)
    if slug and re.match(r"^\d{4}-\d{2}", slug):
        return slug[:7]
    return "0000-00"


def _escape_cell(text: str) -> str:
    return text.replace("\n", " ").replace("|", r"\|").strip()


def _format_status(status: str, table_lang: str) -> str:
    s = status.strip()
    canon = STATUS_CANONICAL.get(s) or STATUS_CANONICAL.get(s.lower())
    if canon:
        return STATUS_BADGE_ZH[canon] if table_lang == "zh" else STATUS_BADGE_EN[canon]
    return s


def _detect_index_table(lines: list[str]) -> tuple[int | None, int | None, str | None]:
    """Return (header_idx, sep_idx, table_lang 'zh'|'en') if an index table exists."""
    for idx, line in enumerate(lines):
        s = line.strip()
        if not (s.startswith("|") and idx + 1 < len(lines)):
            continue
        nxt = lines[idx + 1].strip()
        if not (re.match(r"^\|[\s:\-|]+\|$", nxt) and "-" in nxt):
            continue
        if "论文标题" in s:
            return idx, idx + 1, "zh"
        if re.search(r"\|\s*Title\s*\|", s, re.I):
            return idx, idx + 1, "en"
    return None, None, None


def cmd_index(args: argparse.Namespace) -> int:
    lib_root, _, _ = resolve_library_root(args.library_root, args.config_path)
    lib_root.mkdir(parents=True, exist_ok=True)
    readme_path = lib_root / "README.md"
    eff_lang, _ = resolve_target_language(args.target_lang, args.config_path)

    # Determine README content and table language BEFORE formatting cells so row style matches table header!
    if readme_path.is_file():
        content = readme_path.read_text(encoding="utf-8")
        lines = content.splitlines()
        table_start, sep_idx, detected_lang = _detect_index_table(lines)
        table_lang = detected_lang or ("zh" if eff_lang.lower().startswith("zh") else "en")
    else:
        table_lang = "zh" if eff_lang.lower().startswith("zh") else "en"
        content = DEFAULT_README_HEADER_ZH if table_lang == "zh" else DEFAULT_README_HEADER_EN
        lines = content.splitlines()
        table_start, sep_idx, _ = _detect_index_table(lines)

    slug = args.slug
    ym = args.date
    org = args.org
    title_cell = args.title
    topics = args.topics
    status = args.status
    url = args.url
    pdf_rel = args.pdf
    note_rel = args.note

    if args.from_note:
        note_path = Path(args.from_note).expanduser().resolve()
        if not note_path.is_file():
            print(f"Note not found: {note_path}", file=sys.stderr)
            return 1
        parsed, _, _, _ = parse_frontmatter(note_path.read_text(encoding="utf-8"))
        if not parsed:
            print(f"Invalid YAML frontmatter in {note_path}", file=sys.stderr)
            return 1
        slug = slug or note_path.parent.name
        ym = ym or str(parsed.get("date", ""))[:7]
        aff = str(parsed.get("affiliation", "")).strip()
        authors = parsed.get("authors") or []
        if not org:
            if aff and authors:
                last_names = [a.split()[-1] for a in authors[:3] if isinstance(a, str) and a.split()]
                suffix = f" ({', '.join(last_names)})" if last_names else ""
                org = f"{aff}{suffix}"
            else:
                org = aff or (", ".join(authors[:2]) if authors else slug)
        if not title_cell:
            t_orig = str(parsed.get("title", "")).strip()
            t_loc = str(parsed.get("title_local") or parsed.get("title_zh") or "").strip()
            if t_orig and t_loc and normalize_title_key(t_loc) != normalize_title_key(t_orig):
                title_cell = f"*{t_orig}*（{t_loc}）" if table_lang == "zh" else f"*{t_orig}* ({t_loc})"
            else:
                title_cell = f"*{t_orig}*" if t_orig else (t_loc or slug)
        if not topics:
            tags = parsed.get("tags") or []
            sep = "、" if table_lang == "zh" else ", "
            topics = sep.join(str(t) for t in tags[:5]) if tags else str(parsed.get("domain", ""))
        status = status or str(parsed.get("status", "read"))
        url = url or str(parsed.get("url", "")).strip() or None
        source_type = str(parsed.get("source_type", "paper")).strip()
        if not pdf_rel and source_type != "blog":
            pdf_yaml = str(parsed.get("pdf", "")).strip()
            if pdf_yaml:
                cand = note_path.parent / pdf_yaml
                if cand.is_file():
                    pdf_rel = f"./{slug}/{Path(pdf_yaml).name}"
        if not note_rel:
            note_rel = f"./{slug}/{note_path.name}"

    if not all([slug, ym, org, title_cell, topics, status]):
        print("Missing required fields (provide --from-note or --slug --date --org --title --topics --status)", file=sys.stderr)
        return 1

    if not re.match(r"^\d{4}-\d{2}$", ym):
        ym = ym[:7]
    if not note_rel:
        existing_note = find_note_in_dir(lib_root / slug)
        note_name = existing_note.name if existing_note else f"{slug}_reading-notes.md"
        note_rel = f"./{slug}/{note_name}"

    if not pdf_rel and not url:
        default_pdf = lib_root / slug / f"{slug}.pdf"
        if default_pdf.is_file():
            pdf_rel = f"./{slug}/{slug}.pdf"

    links_parts = []
    if table_lang == "zh":
        if pdf_rel:
            links_parts.append(f"[原版 PDF]({pdf_rel})")
        elif url:
            links_parts.append(f"[原文链接]({url})")
        links_parts.append(f"[双语精读笔记]({note_rel})")
        links_cell = " ｜ ".join(links_parts)
    else:
        if pdf_rel:
            links_parts.append(f"[PDF]({pdf_rel})")
        elif url:
            links_parts.append(f"[Source]({url})")
        links_parts.append(f"[Reading Notes]({note_rel})")
        links_cell = " · ".join(links_parts)

    new_row = (
        f"| {_escape_cell(ym)} | {_escape_cell(org)} | {_escape_cell(title_cell)} "
        f"| {_escape_cell(topics)} | {_escape_cell(_format_status(status, table_lang))} | {links_cell} |"
    )

    if table_start is None or sep_idx is None:
        if lines and lines[-1].strip() != "":
            lines.append("")
        if table_lang == "zh":
            lines.extend(
                [
                    "## 阅读索引",
                    "",
                    "| 日期 | 机构 / 作者 | 论文标题 | 核心主题 | 状态 | 原文与笔记 |",
                    "| :--- | :--- | :--- | :--- | :---: | :--- |",
                ]
            )
        else:
            lines.extend(
                [
                    "## Reading Index",
                    "",
                    "| Date | Org / Authors | Title | Core Topics | Status | Links |",
                    "| :--- | :--- | :--- | :--- | :---: | :--- |",
                ]
            )
        sep_idx = len(lines) - 1

    data_end = sep_idx + 1
    existing_rows: list[str] = []
    while data_end < len(lines):
        s = lines[data_end].strip()
        if s.startswith("|") and s.endswith("|"):
            existing_rows.append(lines[data_end])
            data_end += 1
        else:
            break

    updated = False
    merged_rows: list[str] = []
    for r in existing_rows:
        r_slug = _extract_slug_from_row(r)
        if r_slug and r_slug.lower() == slug.lower():
            merged_rows.append(new_row)
            updated = True
        else:
            merged_rows.append(r)
    if not updated:
        merged_rows.append(new_row)

    def sort_key(r: str) -> tuple[int, int, str]:
        row_ym = _extract_ym_from_row(r)
        m = re.match(r"^(\d{4})-(\d{2})$", row_ym)
        y_num, m_num = (int(m.group(1)), int(m.group(2))) if m else (0, 0)
        row_slug = (_extract_slug_from_row(r) or r).lower()
        return (-y_num, -m_num, row_slug)

    merged_rows.sort(key=sort_key)

    final_lines = lines[: sep_idx + 1] + merged_rows + lines[data_end:]
    final_text = "\n".join(final_lines) + "\n"

    fd, tmp_path = tempfile.mkstemp(prefix=".README_", suffix=".tmp", dir=str(lib_root))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(final_text)
        os.replace(tmp_path, readme_path)
    except Exception:
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)
        raise

    print(
        json.dumps(
            {
                "status": "updated" if updated else "inserted",
                "readme": str(readme_path),
                "table_lang": table_lang,
                "slug": slug,
                "row_count": len(merged_rows),
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="archive_manager.py",
        description="Multilingual paper library config, slug/dedup initializer, Markdown/YAML/KaTeX validator, and atomic README indexer.",
    )
    sub = p.add_subparsers(dest="command", required=True)

    p_cfg = sub.add_parser(
        "config",
        help="Show or configure the local paper library directory and target reading language (~/.paper-reading/config.json).",
    )
    p_cfg.add_argument("--show", action="store_true", help="Print current config, language, and first-run status (default action)")
    p_cfg.add_argument("--set-library", help="Save a custom library directory path and mark initialized")
    p_cfg.add_argument("--confirm-default", action="store_true", help="Confirm keeping the default library directory")
    p_cfg.add_argument(
        "--set-language",
        help="Set default target reading language ('auto' or BCP-47 like 'en', 'zh-CN', 'ja', 'ko', 'es')",
    )
    p_cfg.add_argument("--create", action="store_true", help="Create the library directory and README.md if missing")
    p_cfg.add_argument("--config-path", help="Override config file path (for isolated testing)")
    p_cfg.set_defaults(func=cmd_config)

    p_slug = sub.add_parser("slug", help="Generate canonical ASCII <YYYY-MM>_<Org>_<Short-Title> slug.")
    p_slug.add_argument("--date", required=True, help="Publication date YYYY-MM or YYYY-MM-DD")
    p_slug.add_argument("--org", required=True, help="ASCII lab abbreviation or first author surname")
    p_slug.add_argument("--title", required=True, help="2-4 word ASCII English short title")
    p_slug.set_defaults(func=cmd_slug)

    p_dup = sub.add_parser("check-dup", help="Check if a paper is already archived in the library.")
    p_dup.add_argument("--library-root", default=None, help="Paper library directory (overrides env/config)")
    p_dup.add_argument("--config-path", help="Override config file path (for isolated testing)")
    p_dup.add_argument("--slug", help="Candidate folder slug")
    p_dup.add_argument("--arxiv", help="arXiv ID (with or without vN)")
    p_dup.add_argument("--title", help="Paper title")
    p_dup.set_defaults(func=cmd_check_dup)

    p_init = sub.add_parser("init", help="Create paper archive folder & figures/ with duplicate protection.")
    p_init.add_argument("--library-root", default=None, help="Paper library directory (overrides env/config)")
    p_init.add_argument("--config-path", help="Override config file path (for isolated testing)")
    p_init.add_argument("--slug", help="Explicit folder slug (overrides --date/--org/--title)")
    p_init.add_argument("--date", help="Publication date YYYY-MM or YYYY-MM-DD")
    p_init.add_argument("--org", help="ASCII lab abbreviation or first author surname")
    p_init.add_argument("--title", help="ASCII English short title for slug")
    p_init.add_argument("--arxiv", help="arXiv ID for duplicate check")
    p_init.add_argument("--full-title", help="Full paper title for duplicate check")
    p_init.add_argument(
        "--force",
        action="store_true",
        help="Allow re-initializing existing archive (backs up old note to system temp dir)",
    )
    p_init.set_defaults(func=cmd_init)

    p_val = sub.add_parser("validate", help="Validate note YAML, relative assets, KaTeX math, tables, and Mermaid.")
    p_val.add_argument("note", help="Path to *_reading-notes.md (or legacy *_双语精读笔记.md)")
    p_val.add_argument("--strict", action="store_true", help="Enable extra style warnings (domain/source_type/$$ spacing)")
    p_val.set_defaults(func=cmd_validate)

    p_idx = sub.add_parser("index", help="Atomically insert or update a row in library README.md (sorted YYYY-MM desc).")
    p_idx.add_argument("--library-root", default=None, help="Paper library directory (overrides env/config)")
    p_idx.add_argument("--config-path", help="Override config file path (for isolated testing)")
    p_idx.add_argument("--target-lang", help="Language hint when creating a brand-new README.md (overrides env/config)")
    p_idx.add_argument("--from-note", help="Read metadata directly from an archived reading note")
    p_idx.add_argument("--slug", help="Folder slug")
    p_idx.add_argument("--date", help="YYYY-MM")
    p_idx.add_argument("--org", help="Display org / authors")
    p_idx.add_argument("--title", help="Display title")
    p_idx.add_argument("--topics", help="Core topics summary")
    p_idx.add_argument("--status", help="Status (to-read/reading/read/reviewed or legacy Chinese equivalents)")
    p_idx.add_argument("--pdf", help="Relative PDF link (e.g. ./<slug>/<slug>.pdf)")
    p_idx.add_argument("--url", help="External source URL (used when no PDF, e.g. tech blogs)")
    p_idx.add_argument("--note", help="Relative note link")
    p_idx.set_defaults(func=cmd_index)

    return p


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    try:
        return args.func(args)
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
