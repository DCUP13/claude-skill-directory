#!/usr/bin/env python3
"""Zero-dependency paper & blog fetcher + LaTeX source inspector for paper-reading.

Uses Python 3 stdlib only. Strictly respects anti-bot / CAPTCHA / paywall boundaries:
if HTTP 401/403/429 or CAPTCHA/Cloudflare markers are detected, exits immediately
with code 3 (`blocked_by_bot_protection`) without retrying or attempting bypass.
"""

from __future__ import annotations

import argparse
import gzip
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
import zipfile
from html.parser import HTMLParser
from pathlib import Path
from typing import Any


USER_AGENT = "PaperReadingSkill/1.0 (https://arxiv.org; local-study-helper)"

ARXIV_URL_PATTERNS = [
    re.compile(r"arxiv\.org/(?:abs|pdf|html|e-print)/([a-z\-]+(?:\.[A-Z]{2})?/\d{7}(?:v\d+)?|\d{4}\.\d{4,5}(?:v\d+)?)", re.I),
    re.compile(r"^(?:arXiv:)?([a-z\-]+(?:\.[A-Z]{2})?/\d{7}(?:v\d+)?|\d{4}\.\d{4,5}(?:v\d+)?)$", re.I),
]

BOT_BLOCK_PATTERNS = [
    re.compile(r"cf-turnstile|challenges\.cloudflare\.com", re.I),
    re.compile(r"Just a moment\.\.\.|Attention Required!\s*\|\s*Cloudflare", re.I),
    re.compile(r"Verify you are human|Checking if the site connection is secure", re.I),
    re.compile(r"g-recaptcha|h-captcha|arkoselabs|funcaptcha|datadome", re.I),
    re.compile(r"Enable JavaScript and cookies to continue", re.I),
]

IMG_EXT_PRIORITY = [".pdf", ".png", ".jpg", ".jpeg", ".svg", ".eps", ".ps"]


class BotProtectionError(RuntimeError):
    """Raised when a remote endpoint returns HTTP 401/403/429 or CAPTCHA/anti-bot content."""

    def __init__(self, url: str, http_status: int, reason: str) -> None:
        super().__init__(f"Blocked by bot protection ({reason}) at {url}")
        self.url = url
        self.http_status = http_status
        self.reason = reason


def normalize_arxiv_id(raw: str) -> tuple[str, str]:
    """Return (full_id_with_optional_version, base_id_without_version)."""
    s = raw.strip()
    s = re.sub(r"\.pdf$", "", s, flags=re.I)
    for pat in ARXIV_URL_PATTERNS:
        m = pat.search(s)
        if m:
            full_id = m.group(1)
            base_id = re.sub(r"v\d+$", "", full_id)
            return full_id, base_id
    raise ValueError(f"Unrecognized arXiv ID or URL: {raw}")


def http_get_bytes(url: str, timeout: int = 45) -> tuple[int, dict[str, str], bytes]:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            status = getattr(resp, "status", 200)
            headers = {k.lower(): v for k, v in resp.headers.items()}
            return status, headers, resp.read()
    except urllib.error.HTTPError as err:
        body = b""
        try:
            body = err.read()
        except Exception:
            pass
        headers = {k.lower(): v for k, v in (err.headers.items() if err.headers else [])}
        return err.code, headers, body


def detect_bot_protection(status: int, text: str) -> str | None:
    if status in {401, 403, 429}:
        return f"HTTP {status}"
    sample = text[:25000]
    for pat in BOT_BLOCK_PATTERNS:
        if pat.search(sample):
            return f"matched anti-bot/CAPTCHA signature: {pat.pattern}"
    return None


def fetch_arxiv_metadata(arxiv_id: str) -> dict[str, Any]:
    api_url = f"https://export.arxiv.org/api/query?id_list={urllib.parse.quote(arxiv_id)}"
    status, _, raw = http_get_bytes(api_url, timeout=30)
    block = detect_bot_protection(status, raw[:4096].decode("utf-8", errors="ignore"))
    if block:
        raise BotProtectionError(api_url, status, block)
    if status != 200:
        raise RuntimeError(f"arXiv API returned HTTP {status} for {arxiv_id}")

    ns = {
        "atom": "http://www.w3.org/2005/Atom",
        "arxiv": "http://arxiv.org/schemas/atom",
    }
    root = ET.fromstring(raw)
    entry = root.find("atom:entry", ns)
    if entry is None:
        raise RuntimeError(f"No arXiv entry found for {arxiv_id}")

    def txt(elem: ET.Element | None) -> str:
        if elem is None or elem.text is None:
            return ""
        return re.sub(r"\s+", " ", elem.text).strip()

    title = txt(entry.find("atom:title", ns))
    if not title or title.lower() == "error":
        raise RuntimeError(f"arXiv API error for {arxiv_id}: {txt(entry.find('atom:summary', ns))}")

    authors = [txt(a.find("atom:name", ns)) for a in entry.findall("atom:author", ns)]
    authors = [a for a in authors if a]
    published = txt(entry.find("atom:published", ns))
    updated = txt(entry.find("atom:updated", ns))
    summary = txt(entry.find("atom:summary", ns))
    entry_id = txt(entry.find("atom:id", ns))
    primary_cat_el = entry.find("arxiv:primary_category", ns)
    primary_category = primary_cat_el.attrib.get("term", "") if primary_cat_el is not None else ""
    categories = [c.attrib.get("term", "") for c in entry.findall("atom:category", ns) if c.attrib.get("term")]
    doi = txt(entry.find("arxiv:doi", ns))
    comment = txt(entry.find("arxiv:comment", ns))

    _, base_id = normalize_arxiv_id(arxiv_id)
    date_iso = published[:10] if len(published) >= 10 else ""
    return {
        "arxiv_id": base_id,
        "requested_id": arxiv_id,
        "title": title,
        "authors": authors,
        "published": published,
        "updated": updated,
        "date": date_iso,
        "year_month": date_iso[:7] if len(date_iso) >= 7 else "",
        "summary": summary,
        "primary_category": primary_category,
        "categories": categories,
        "doi": doi or None,
        "comment": comment or None,
        "abs_url": entry_id or f"https://arxiv.org/abs/{base_id}",
        "pdf_url": f"https://arxiv.org/pdf/{arxiv_id}.pdf",
    }


def _ensure_within(base: Path, target: Path) -> None:
    base_res = base.resolve()
    target_res = target.resolve()
    try:
        target_res.relative_to(base_res)
    except ValueError as exc:
        raise RuntimeError(f"Blocked unsafe archive path traversal: {target}") from exc


def safe_extract_tar(tar_path: Path, dest_dir: Path) -> list[str]:
    extracted: list[str] = []
    dest_dir.mkdir(parents=True, exist_ok=True)
    with tarfile.open(tar_path, "r:*") as tf:
        for member in tf.getmembers():
            name = member.name
            if not name or name.startswith("/") or ".." in Path(name).parts:
                raise RuntimeError(f"Blocked unsafe tar entry: {name}")
            if member.issym() or member.islnk():
                link_target = (dest_dir / Path(name).parent / member.linkname).resolve()
                _ensure_within(dest_dir, link_target)
                continue
            if not (member.isfile() or member.isdir()):
                continue
            out_path = dest_dir / name
            _ensure_within(dest_dir, out_path)
            if member.isdir():
                out_path.mkdir(parents=True, exist_ok=True)
            else:
                out_path.parent.mkdir(parents=True, exist_ok=True)
                src_f = tf.extractfile(member)
                if src_f is not None:
                    with src_f, open(out_path, "wb") as dst_f:
                        shutil.copyfileobj(src_f, dst_f)
                    extracted.append(name)
    return extracted


def safe_extract_zip(zip_path: Path, dest_dir: Path) -> list[str]:
    extracted: list[str] = []
    dest_dir.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path, "r") as zf:
        for info in zf.infolist():
            name = info.filename
            if not name or name.startswith("/") or ".." in Path(name).parts:
                raise RuntimeError(f"Blocked unsafe zip entry: {name}")
            out_path = dest_dir / name
            _ensure_within(dest_dir, out_path)
            if info.is_dir():
                out_path.mkdir(parents=True, exist_ok=True)
            else:
                out_path.parent.mkdir(parents=True, exist_ok=True)
                with zf.open(info, "r") as src_f, open(out_path, "wb") as dst_f:
                    shutil.copyfileobj(src_f, dst_f)
                extracted.append(name)
    return extracted


def unpack_eprint_blob(blob: bytes, source_dir: Path) -> dict[str, Any]:
    """Inspect magic bytes of arXiv e-print payload and unpack safely."""
    source_dir.mkdir(parents=True, exist_ok=True)
    if blob.startswith(b"%PDF-"):
        return {"source_kind": "pdf_only", "files": []}

    raw_file = source_dir / "_eprint_payload.bin"
    raw_file.write_bytes(blob)
    try:
        # ZIP magic bytes
        if blob.startswith(b"PK\x03\x04"):
            files = safe_extract_zip(raw_file, source_dir)
            return {"source_kind": "zip", "files": files}

        # GZIP magic bytes: tar.gz OR single gzipped .tex
        if blob.startswith(b"\x1f\x8b"):
            try:
                files = safe_extract_tar(raw_file, source_dir)
                return {"source_kind": "tar.gz", "files": files}
            except tarfile.ReadError:
                decompressed = gzip.decompress(blob)
                if decompressed.startswith(b"%PDF-"):
                    return {"source_kind": "pdf_only", "files": []}
                tex_out = source_dir / "main.tex"
                tex_out.write_bytes(decompressed)
                return {"source_kind": "single_tex_gz", "files": ["main.tex"]}

        # Uncompressed tar (ustar header at offset 257)
        if len(blob) > 265 and blob[257:262] == b"ustar":
            files = safe_extract_tar(raw_file, source_dir)
            return {"source_kind": "tar", "files": files}

        # Plain text TeX
        head_txt = blob[:4096].decode("utf-8", errors="ignore")
        if "\\documentclass" in head_txt or "\\begin{document}" in head_txt or "\\section" in head_txt:
            tex_out = source_dir / "main.tex"
            tex_out.write_bytes(blob)
            return {"source_kind": "plain_tex", "files": ["main.tex"]}

        return {"source_kind": "unknown", "files": []}
    finally:
        if raw_file.exists():
            raw_file.unlink()


def strip_tex_comments(text: str) -> str:
    out_lines = []
    for line in text.splitlines():
        # Strip unescaped % comment
        m = re.search(r"(?<!\\)%", line)
        out_lines.append(line[: m.start()] if m else line)
    return "\n".join(out_lines)


def _extract_braced(text: str, start_idx: int) -> tuple[str, int]:
    """Given index pointing at '{', return (inner_content, index_after_closing_brace)."""
    if start_idx >= len(text) or text[start_idx] != "{":
        return "", start_idx
    depth = 0
    i = start_idx
    while i < len(text):
        ch = text[i]
        if ch == "\\" and i + 1 < len(text):
            i += 2
            continue
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return text[start_idx + 1 : i], i + 1
        i += 1
    return text[start_idx + 1 :], len(text)


def find_main_tex(source_dir: Path) -> Path | None:
    tex_files = sorted(source_dir.rglob("*.tex"))
    if not tex_files:
        return None
    candidates: list[tuple[int, int, Path]] = []
    for tf in tex_files:
        try:
            content = tf.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue
        score = 0
        if "\\documentclass" in content:
            score += 10
        if "\\begin{document}" in content:
            score += 10
        if tf.parent == source_dir:
            score += 5
        if tf.name.lower() in {"main.tex", "ms.tex", "paper.tex"}:
            score += 3
        candidates.append((score, len(content), tf))
    if not candidates:
        return tex_files[0]
    candidates.sort(key=lambda x: (x[0], x[1]), reverse=True)
    return candidates[0][2]


def _resolve_tex_include(base_dir: Path, cur_file: Path, ref: str) -> Path | None:
    ref = ref.strip()
    if not ref:
        return None
    for parent in (cur_file.parent, base_dir):
        for cand_name in (ref, f"{ref}.tex"):
            cand = (parent / cand_name).resolve()
            try:
                cand.relative_to(base_dir.resolve())
            except ValueError:
                continue
            if cand.is_file():
                return cand
    return None


def _resolve_graphic_path(
    source_dir: Path,
    tex_file: Path,
    raw_ref: str,
    graphics_paths: list[str],
) -> Path | None:
    ref = raw_ref.strip().strip('"').strip("'")
    if not ref:
        return None
    search_roots = [tex_file.parent, source_dir]
    for gp in graphics_paths:
        search_roots.append(source_dir / gp)
        search_roots.append(tex_file.parent / gp)

    has_ext = Path(ref).suffix.lower() in set(IMG_EXT_PRIORITY)
    for root in search_roots:
        if has_ext:
            cand = (root / ref).resolve()
            try:
                cand.relative_to(source_dir.resolve())
            except ValueError:
                continue
            if cand.is_file():
                return cand
        else:
            for ext in IMG_EXT_PRIORITY:
                cand = (root / f"{ref}{ext}").resolve()
                try:
                    cand.relative_to(source_dir.resolve())
                except ValueError:
                    continue
                if cand.is_file():
                    return cand
    return None


def inspect_tex_dir(source_dir: Path) -> dict[str, Any]:
    source_dir = source_dir.resolve()
    main_tex = find_main_tex(source_dir)
    if main_tex is None:
        all_imgs = [
            str(p.relative_to(source_dir))
            for p in sorted(source_dir.rglob("*"))
            if p.is_file() and p.suffix.lower() in set(IMG_EXT_PRIORITY)
        ]
        return {
            "source_dir": str(source_dir),
            "main_tex": None,
            "sections": [],
            "graphics_paths": [],
            "figures": [],
            "custom_macros": [],
            "all_image_files": all_imgs,
        }

    ordered_files: list[Path] = []
    graphics_paths: list[str] = []
    sections: list[dict[str, Any]] = []
    figures: list[dict[str, Any]] = []
    custom_macros: list[str] = []
    seen_macros: set[str] = set()
    seen_fig_keys: set[tuple[str, str]] = set()
    cleaned_cache: dict[Path, str] = {}

    def get_cleaned(tf: Path) -> str:
        if tf not in cleaned_cache:
            raw = tf.read_text(encoding="utf-8", errors="ignore")
            cleaned_cache[tf] = strip_tex_comments(raw)
        return cleaned_cache[tf]

    # Pass 1: collect global declarations (\graphicspath, custom macros) in document order
    # so graphics paths defined in included preambles are available before resolving any figure.
    visited_pass1: set[Path] = set()

    def collect_globals(tf: Path) -> None:
        tf_res = tf.resolve()
        if tf_res in visited_pass1:
            return
        visited_pass1.add(tf_res)
        cleaned = get_cleaned(tf_res)

        for m in re.finditer(r"\\graphicspath\s*\{", cleaned):
            inner, _ = _extract_braced(cleaned, m.end() - 1)
            for gp in re.findall(r"\{([^{}]+)\}", inner):
                gp_clean = gp.strip()
                if gp_clean and gp_clean not in graphics_paths:
                    graphics_paths.append(gp_clean)

        for line in cleaned.splitlines():
            s = line.strip()
            if re.match(r"\\(?:re)?newcommand\*?\s*\{?\\[A-Za-z@]+|\\DeclareMathOperator\*?\s*\{|\\def\\[A-Za-z@]+", s):
                if s not in seen_macros and len(custom_macros) < 120:
                    seen_macros.add(s)
                    custom_macros.append(s[:220])

        for im in re.finditer(r"\\(?:input|include)\s*\{([^}]+)\}", cleaned):
            child = _resolve_tex_include(source_dir, tf_res, im.group(1))
            if child is not None:
                collect_globals(child)

    collect_globals(main_tex)

    # Pass 2: walk document strictly in appearance order, expanding \input/\include inline
    # so sections and figures follow true compiled paper order.
    visited_pass2: set[Path] = set()

    def walk_in_order(tf: Path) -> None:
        tf_res = tf.resolve()
        if tf_res in visited_pass2:
            return
        visited_pass2.add(tf_res)
        ordered_files.append(tf_res)
        cleaned = get_cleaned(tf_res)

        events: list[tuple[int, str, re.Match[str]]] = []
        figure_spans: list[tuple[int, int]] = []

        for fm in re.finditer(r"\\begin\{figure\*?\}(.*?)\\end\{figure\*?\}", cleaned, re.S):
            figure_spans.append(fm.span())
            events.append((fm.start(), "figure", fm))

        for gm in re.finditer(r"\\includegraphics(?:\[[^\]]*\])?\s*\{([^}]+)\}", cleaned):
            pos = gm.start()
            if not any(a <= pos <= b for a, b in figure_spans):
                events.append((pos, "includegraphics", gm))

        for sm in re.finditer(r"\\(section|subsection)\*?\s*\{", cleaned):
            events.append((sm.start(), "section", sm))

        for im in re.finditer(r"\\(?:input|include)\s*\{([^}]+)\}", cleaned):
            events.append((im.start(), "include", im))

        events.sort(key=lambda item: item[0])

        for pos, kind, match in events:
            if kind == "include":
                child = _resolve_tex_include(source_dir, tf_res, match.group(1))
                if child is not None:
                    walk_in_order(child)
            elif kind == "section":
                title, _ = _extract_braced(cleaned, match.end() - 1)
                line_no = cleaned.count("\n", 0, pos) + 1
                sections.append(
                    {
                        "level": match.group(1),
                        "title": re.sub(r"\s+", " ", title).strip(),
                        "file": str(tf_res.relative_to(source_dir)),
                        "line": line_no,
                    }
                )
            elif kind == "figure":
                block = match.group(1)
                caption = ""
                cm = re.search(r"\\caption(?:\[[^\]]*\])?\s*\{", block)
                if cm:
                    cap_inner, _ = _extract_braced(block, cm.end() - 1)
                    caption = re.sub(r"\s+", " ", cap_inner).strip()
                lm = re.search(r"\\label\s*\{([^}]+)\}", block)
                label = lm.group(1).strip() if lm else None

                imgs_in_block = re.findall(r"\\includegraphics(?:\[[^\]]*\])?\s*\{([^}]+)\}", block)
                for ref in imgs_in_block:
                    resolved = _resolve_graphic_path(source_dir, tf_res, ref, graphics_paths)
                    ext = resolved.suffix.lower() if resolved else Path(ref).suffix.lower()
                    needs_crop = (resolved is None) or (ext in {".eps", ".ps"})
                    rel_res = str(resolved.relative_to(source_dir)) if resolved else None
                    key = (rel_res or ref, label or "")
                    if key in seen_fig_keys:
                        continue
                    seen_fig_keys.add(key)
                    figures.append(
                        {
                            "raw_ref": ref.strip(),
                            "resolved_path": rel_res,
                            "ext": ext or None,
                            "label": label,
                            "caption": caption[:400],
                            "track": "B" if needs_crop else "A",
                            "needs_pdf_crop": needs_crop,
                            "tex_file": str(tf_res.relative_to(source_dir)),
                        }
                    )
            elif kind == "includegraphics":
                ref = match.group(1).strip()
                resolved = _resolve_graphic_path(source_dir, tf_res, ref, graphics_paths)
                ext = resolved.suffix.lower() if resolved else Path(ref).suffix.lower()
                needs_crop = (resolved is None) or (ext in {".eps", ".ps"})
                rel_res = str(resolved.relative_to(source_dir)) if resolved else None
                key = (rel_res or ref, "")
                if key in seen_fig_keys:
                    continue
                seen_fig_keys.add(key)
                figures.append(
                    {
                        "raw_ref": ref,
                        "resolved_path": rel_res,
                        "ext": ext or None,
                        "label": None,
                        "caption": "",
                        "track": "B" if needs_crop else "A",
                        "needs_pdf_crop": needs_crop,
                        "tex_file": str(tf_res.relative_to(source_dir)),
                    }
                )

    walk_in_order(main_tex)

    all_imgs = [
        str(p.relative_to(source_dir))
        for p in sorted(source_dir.rglob("*"))
        if p.is_file() and p.suffix.lower() in set(IMG_EXT_PRIORITY)
    ]

    return {
        "source_dir": str(source_dir),
        "main_tex": str(main_tex.relative_to(source_dir)),
        "tex_files_parsed": [str(p.relative_to(source_dir)) for p in ordered_files],
        "sections": sections,
        "graphics_paths": graphics_paths,
        "figures": figures,
        "custom_macros": custom_macros,
        "all_image_files": all_imgs,
    }


def cmd_arxiv(args: argparse.Namespace) -> int:
    full_id, base_id = normalize_arxiv_id(args.id_or_url)
    out_dir = Path(args.out_dir).expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    meta = fetch_arxiv_metadata(full_id)
    result: dict[str, Any] = {
        "status": "ok",
        "arxiv_id": base_id,
        "metadata": meta,
        "pdf_path": None,
        "source": None,
        "tex_inspection": None,
    }

    if not args.no_pdf:
        pdf_url = f"https://arxiv.org/pdf/{full_id}.pdf"
        status, _, pdf_bytes = http_get_bytes(pdf_url, timeout=90)
        block = detect_bot_protection(status, pdf_bytes[:4096].decode("utf-8", errors="ignore"))
        if block:
            print(json.dumps({"status": "blocked_by_bot_protection", "url": pdf_url, "reason": block}, ensure_ascii=False))
            return 3
        if status != 200 or not pdf_bytes.startswith(b"%PDF-"):
            raise RuntimeError(f"Failed to download valid PDF from {pdf_url} (HTTP {status})")
        pdf_path = out_dir / f"{base_id.replace('/', '_')}.pdf"
        pdf_path.write_bytes(pdf_bytes)
        result["pdf_path"] = str(pdf_path)

    if not args.no_source:
        src_url = f"https://arxiv.org/e-print/{full_id}"
        status, _, blob = http_get_bytes(src_url, timeout=90)
        block = detect_bot_protection(status, blob[:4096].decode("utf-8", errors="ignore"))
        if block:
            print(json.dumps({"status": "blocked_by_bot_protection", "url": src_url, "reason": block}, ensure_ascii=False))
            return 3
        if status == 200 and blob:
            src_dir = out_dir / "source"
            unpack_info = unpack_eprint_blob(blob, src_dir)
            result["source"] = {
                "source_dir": str(src_dir),
                "source_kind": unpack_info["source_kind"],
                "file_count": len(unpack_info["files"]),
            }
            if unpack_info["source_kind"] not in {"pdf_only", "unknown"}:
                result["tex_inspection"] = inspect_tex_dir(src_dir)
        else:
            result["source"] = {"source_kind": f"unavailable_http_{status}", "file_count": 0}

    manifest_path = out_dir / "manifest.json"
    manifest_path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    result["manifest_path"] = str(manifest_path)

    # Print concise summary (avoid dumping huge file lists)
    tex_info = result.get("tex_inspection") or {}
    summary = {
        "status": "ok",
        "arxiv_id": base_id,
        "title": meta["title"],
        "authors": meta["authors"],
        "date": meta["date"],
        "pdf_path": result["pdf_path"],
        "source_kind": (result["source"] or {}).get("source_kind"),
        "main_tex": tex_info.get("main_tex"),
        "section_count": len(tex_info.get("sections", [])),
        "figure_count": len(tex_info.get("figures", [])),
        "eps_or_crop_figures": sum(1 for f in tex_info.get("figures", []) if f.get("needs_pdf_crop")),
        "manifest_path": str(manifest_path),
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


def cmd_inspect_tex(args: argparse.Namespace) -> int:
    src_dir = Path(args.source_dir).expanduser().resolve()
    if not src_dir.is_dir():
        print(f"Source directory not found: {src_dir}", file=sys.stderr)
        return 1
    report = inspect_tex_dir(src_dir)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


class SimpleArticleHTMLParser(HTMLParser):
    """Lightweight stdlib HTML -> Markdown extractor for engineering blogs."""

    SKIP_TAGS = {"script", "style", "noscript", "svg", "nav", "footer", "aside", "form", "button"}

    def __init__(self, base_url: str) -> None:
        super().__init__(convert_charrefs=True)
        self.base_url = base_url
        self.skip_depth = 0
        self.in_title = False
        self.in_pre = False
        self.in_code = False
        self.title = ""
        self.meta: dict[str, str] = {}
        self.images: list[dict[str, str]] = []
        self.chunks: list[str] = []
        self._link_href: str | None = None
        self._link_text: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        tag = tag.lower()
        attr_map = {k.lower(): (v or "") for k, v in attrs}

        if tag == "meta":
            key = (attr_map.get("property") or attr_map.get("name") or "").lower()
            val = attr_map.get("content", "").strip()
            if key and val and key not in self.meta:
                self.meta[key] = val
            return

        if tag in self.SKIP_TAGS:
            self.skip_depth += 1
            return
        if self.skip_depth > 0:
            return

        if tag == "title":
            self.in_title = True
        elif tag in {"h1", "h2", "h3", "h4"}:
            level = int(tag[1])
            self.chunks.append(f"\n\n{'#' * level} ")
        elif tag in {"p", "div", "article", "section"}:
            self.chunks.append("\n\n")
        elif tag == "br":
            self.chunks.append("\n")
        elif tag == "li":
            self.chunks.append("\n- ")
        elif tag == "blockquote":
            self.chunks.append("\n\n> ")
        elif tag == "pre":
            self.in_pre = True
            self.chunks.append("\n\n```\n")
        elif tag == "code" and not self.in_pre:
            self.in_code = True
            self.chunks.append("`")
        elif tag == "a":
            href = attr_map.get("href", "").strip()
            if href and not href.startswith(("#", "javascript:")):
                self._link_href = urllib.parse.urljoin(self.base_url, href)
                self._link_text = []
        elif tag == "img":
            src = (attr_map.get("src") or attr_map.get("data-src") or "").strip()
            alt = attr_map.get("alt", "").strip()
            if src and not src.startswith("data:"):
                abs_url = urllib.parse.urljoin(self.base_url, src)
                self.images.append({"url": abs_url, "alt": alt})
                self.chunks.append(f"\n\n![{alt}]({abs_url})\n\n")

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        if tag in self.SKIP_TAGS:
            if self.skip_depth > 0:
                self.skip_depth -= 1
            return
        if self.skip_depth > 0:
            return

        if tag == "title":
            self.in_title = False
        elif tag in {"h1", "h2", "h3", "h4"}:
            self.chunks.append("\n\n")
        elif tag == "pre":
            self.in_pre = False
            self.chunks.append("\n```\n\n")
        elif tag == "code" and self.in_code:
            self.in_code = False
            self.chunks.append("`")
        elif tag == "a" and self._link_href is not None:
            txt = "".join(self._link_text).strip()
            if txt:
                self.chunks.append(f"[{txt}]({self._link_href})")
            self._link_href = None
            self._link_text = []

    def handle_data(self, data: str) -> None:
        if self.skip_depth > 0:
            return
        if self.in_title:
            self.title += data
            return
        if self.in_pre:
            self.chunks.append(data)
            return
        cleaned = re.sub(r"\s+", " ", data)
        if not cleaned.strip():
            return
        if self._link_href is not None:
            self._link_text.append(cleaned)
        else:
            self.chunks.append(cleaned)

    def markdown(self) -> str:
        raw = "".join(self.chunks)
        raw = html.unescape(raw)
        raw = re.sub(r"\n{3,}", "\n\n", raw)
        return raw.strip() + "\n"


def cmd_web(args: argparse.Namespace) -> int:
    url = args.url.strip()
    out_dir = Path(args.out_dir).expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    article_md = out_dir / "article.md"

    # Prefer installed defuddle CLI (obsidian plugin integration) when available
    if not args.no_defuddle and shutil.which("defuddle"):
        proc = subprocess.run(
            ["defuddle", "parse", url, "--md", "-o", str(article_md)],
            capture_output=True,
            text=True,
            check=False,
        )
        if proc.returncode == 0 and article_md.is_file():
            content = article_md.read_text(encoding="utf-8", errors="ignore")
            block = detect_bot_protection(200, content)
            if block:
                article_md.unlink(missing_ok=True)
                print(
                    json.dumps(
                        {
                            "status": "blocked_by_bot_protection",
                            "url": url,
                            "extractor": "defuddle",
                            "reason": block,
                        },
                        ensure_ascii=False,
                    )
                )
                return 3
            if len(content.strip()) > 200:
                print(
                    json.dumps(
                        {
                            "status": "ok",
                            "extractor": "defuddle",
                            "url": url,
                            "article_path": str(article_md),
                            "chars": len(content),
                        },
                        ensure_ascii=False,
                        indent=2,
                    )
                )
                return 0

    status, headers, raw_bytes = http_get_bytes(url, timeout=30)
    text = raw_bytes.decode("utf-8", errors="replace")
    block = detect_bot_protection(status, text)
    if block:
        print(
            json.dumps(
                {
                    "status": "blocked_by_bot_protection",
                    "url": url,
                    "http_status": status,
                    "reason": block,
                    "advice": "Target is gated by paywall/anti-bot/CAPTCHA. Stop and ask the user to provide a local PDF or pasted text.",
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return 3
    if status != 200:
        raise RuntimeError(f"Failed to fetch {url}: HTTP {status}")

    ctype = headers.get("content-type", "").lower()
    if "application/pdf" in ctype or raw_bytes.startswith(b"%PDF-"):
        pdf_path = out_dir / "downloaded.pdf"
        pdf_path.write_bytes(raw_bytes)
        print(
            json.dumps(
                {
                    "status": "ok",
                    "extractor": "direct_pdf",
                    "url": url,
                    "pdf_path": str(pdf_path),
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return 0

    parser = SimpleArticleHTMLParser(url)
    parser.feed(text)
    md = parser.markdown()
    article_md.write_text(md, encoding="utf-8")

    title = parser.meta.get("og:title") or parser.title.strip()
    author = parser.meta.get("author") or parser.meta.get("article:author") or ""
    date = (
        parser.meta.get("article:published_time")
        or parser.meta.get("date")
        or parser.meta.get("pubdate")
        or ""
    )[:10]

    manifest = {
        "status": "ok",
        "extractor": "stdlib_html_fallback",
        "defuddle_available": bool(shutil.which("defuddle")),
        "url": url,
        "title": title,
        "author": author,
        "date": date,
        "article_path": str(article_md),
        "chars": len(md),
        "images": parser.images[:50],
    }
    manifest_path = out_dir / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(manifest, ensure_ascii=False, indent=2))
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="fetch_paper.py",
        description="Zero-dependency arXiv/LaTeX/blog fetcher with ZipSlip & anti-bot guardrails.",
    )
    sub = p.add_subparsers(dest="command", required=True)

    p_ax = sub.add_parser("arxiv", help="Fetch arXiv metadata, PDF, and safely unpack e-print LaTeX source.")
    p_ax.add_argument("id_or_url", help="arXiv ID (e.g. 2611.05417) or URL")
    p_ax.add_argument("--out-dir", required=True, help="Scratch directory to store downloaded PDF/source/manifest")
    p_ax.add_argument("--no-pdf", action="store_true", help="Skip PDF download")
    p_ax.add_argument("--no-source", action="store_true", help="Skip e-print source download")
    p_ax.set_defaults(func=cmd_arxiv)

    p_tex = sub.add_parser("inspect-tex", help="Inspect an unpacked LaTeX source directory for sections, figures, macros.")
    p_tex.add_argument("source_dir", help="Path to unpacked LaTeX source directory")
    p_tex.set_defaults(func=cmd_inspect_tex)

    p_web = sub.add_parser("web", help="Extract clean Markdown from a technical blog URL (defuddle if present, else stdlib fallback).")
    p_web.add_argument("url", help="Article or blog URL")
    p_web.add_argument("--out-dir", required=True, help="Scratch directory for article.md and manifest.json")
    p_web.add_argument("--no-defuddle", action="store_true", help="Force stdlib HTML fallback even if defuddle is installed")
    p_web.set_defaults(func=cmd_web)

    return p


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    try:
        return args.func(args)
    except BotProtectionError as exc:
        print(
            json.dumps(
                {
                    "status": "blocked_by_bot_protection",
                    "url": exc.url,
                    "http_status": exc.http_status,
                    "reason": exc.reason,
                    "advice": "Target is gated by paywall/anti-bot/CAPTCHA. Stop and ask the user to provide a local PDF or pasted text.",
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return 3
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
