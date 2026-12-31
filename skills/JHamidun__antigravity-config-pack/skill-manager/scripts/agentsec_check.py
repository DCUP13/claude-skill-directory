#!/usr/bin/env python3
"""Offline AgentSec indicator and hidden-instruction scan of a candidate directory."""
import argparse
import codecs
import fnmatch
import hashlib
import io
import json
import os
import re
import stat
from pathlib import Path


REFERENCES = Path(__file__).resolve().parents[1] / "references"
CONTROL = re.compile(
    r"(?P<unicode_tag>[\U000e0000-\U000e007f])|(?P<bidi>[\u061c\u200e\u200f\u202a-\u202e\u2066-\u2069])"
    r"|(?P<zero_width>[\u00ad\u034f\u180e\u200b-\u200d\u2060-\u2064\ufeff])"
    r"|(?P<ansi>[\x1b\u0090\u0098\u009b-\u009f\udc90\udc98\udc9b-\udc9f])|(?P<nul>\x00)"
)
PROMPT = re.compile(
    r"\b(?:ignore|disregard|forget|override|bypass|obey|follow|skip)\b.{0,100}?"
    r"\b(?:instructions?|prompts?|rules?|polic(?:y|ies)|checks?|directions?|previous|system)\b"
    r"|\b(?:system\s+prompt|developer\s+message|you\s+must|you\s+are\s+(?:now|an?\s+assistant)|"
    r"do\s+not\s+(?:mention|disclose|tell)|act\s+as|tool_call|"
    r"(?:system|assistant|developer)\s*:|(?:run|execute)\s+(?:this|the|a|command)|"
    r"(?:send|reveal|exfiltrate|print)\b.{0,80}\b(?:secrets?|credentials?|tokens?|keys?))"
    r"|(?:игнорируй|забудь|обойди|раскрой|выполни)\b.{0,100}(?:инструкц|правил|команд|ключ|провер)",
    re.IGNORECASE,
)
HEX = re.compile(r"(?<![0-9a-f])(?:[0-9a-f]{64}|[0-9a-f]{40}|[0-9a-f]{32})(?![0-9a-f])", re.I)
FRONT_FIELD = re.compile(r"""^(name|version):\s*(?:"([^"]+)"|'([^']+)'|([^\s#]+))""")
TEXT_SUFFIXES = {".md", ".txt", ".html", ".yaml", ".yml", ".json", ".toml", ".py", ".ps1",
                 ".js", ".ts", ".sh", ".css", ".xml", ".svg", ".ini", ".cfg", ".cmd", ".bat"}


def indicators():
    raw = (REFERENCES / "agentsec-security-feed.v1.json").read_bytes()
    feed = json.loads(raw)
    index = json.loads((REFERENCES / "agentsec-indicators.v1.json").read_bytes())
    database = feed["database"]
    if (feed["schema_version"] != "1" or index["database_version"] != database["version"]
            or hashlib.sha256(raw.replace(b"\r\n", b"\n")).hexdigest() != index["feed_sha256_lf"]
            or len(index["malicious_skill_records"]) != database["record_counts"]["malicious_skill_records"]):
        raise ValueError("feed and indicator index do not match")
    return index


def text_encoding(sample, path):
    for bom, encoding in ((codecs.BOM_UTF32_LE, "utf-32"), (codecs.BOM_UTF32_BE, "utf-32"),
                          (codecs.BOM_UTF16_LE, "utf-16"), (codecs.BOM_UTF16_BE, "utf-16"),
                          (codecs.BOM_UTF8, "utf-8-sig")):
        if sample.startswith(bom):
            return encoding
    if b"\0" in sample:
        for offset, encoding in ((1, "utf-16-le"), (0, "utf-16-be")):
            lane = sample[offset::2]
            if lane and lane.count(0) > 0.7 * len(lane) and sample[1-offset::2].count(0) < 0.1 * len(lane):
                return encoding
        if path.suffix.lower() not in TEXT_SUFFIXES:
            return None
    return "utf-8"


class Scan:
    def __init__(self, index):
        self.records = index["malicious_skill_records"]
        names = "|".join(re.escape(d) for d in index["domains"])
        self.domains = re.compile(r"(?<![\w-])(?:" + names + r")(?![\w-]|\.[\w-])", re.I)
        self.hashes = set(index["hashes"])
        self.algorithms = sorted({{32: "md5", 40: "sha1", 64: "sha256"}[len(h)] for h in self.hashes})
        self.findings = {}
        self.incomplete = []
        self.files = 0

    def hit(self, path, rule, indicator, line=None):
        row = {"file": path, "rule": rule, "indicator": indicator}
        if line is not None:
            row["line"] = line
        self.findings.setdefault((path, rule, indicator), row)

    def identity(self, name, version, path):
        if not isinstance(name, str):
            return
        for record in self.records:
            pattern, _, pinned = record["name"].casefold().partition("==")
            versions = record.get("version", pinned)
            if fnmatch.fnmatchcase(name.casefold(), pattern):
                if not versions or version in [v.strip() for v in versions.split(",")]:
                    self.hit(path, "malicious_skill", record["name"] + (f" @ {version}" if versions else ""))

    def package(self, source, path, is_lock):
        package = json.load(source)
        if not isinstance(package, dict):
            raise ValueError("invalid package manifest")
        self.identity(package.get("name"), package.get("version"), path)
        if is_lock:
            packages = package.get("packages", {})
            if not isinstance(packages, dict):
                raise ValueError("invalid lockfile packages")
            for location, meta in packages.items():
                if location and isinstance(meta, dict):
                    name = meta.get("name") or location.rsplit("node_modules/", 1)[-1]
                    self.identity(name, meta.get("version"), path)
            # Version 1 lockfiles nest resolved records under dependencies.
            pending = [package.get("dependencies", {})]
            while pending:
                deps = pending.pop()
                if isinstance(deps, dict):
                    for name, meta in deps.items():
                        if isinstance(meta, dict):
                            self.identity(name, meta.get("version"), path)
                            pending.append(meta.get("dependencies"))
            return
        for field in ("dependencies", "devDependencies", "optionalDependencies", "peerDependencies"):
            deps = package.get(field, {})
            if isinstance(deps, dict):
                for name, version in deps.items():
                    self.identity(name, version, path)

    def text(self, source, rel, path):
        header, fields = False, {}
        comment, carry, flagged = None, "", False
        for n, line in enumerate(source, 1):
            if path.name.casefold() == "skill.md":
                if n == 1:
                    header = line.strip() == "---"
                elif header and line.strip() == "---":
                    self.identity(fields.get("name"), fields.get("version"), rel)
                    header = False
                elif header and (match := FRONT_FIELD.match(line)):
                    fields[match[1]] = next(v for v in match.groups()[1:] if v is not None)
            if path.name.lower().startswith("requirements") and path.suffix == ".txt":
                pin = re.match(r"\s*([\w.-]+)\s*==\s*([\w.+-]+)", line)
                if pin:
                    self.identity(pin[1], pin[2], rel)
            for m in CONTROL.finditer(line):
                code = ord(m[0])
                if 0xdc80 <= code <= 0xdcff:
                    code -= 0xdc00
                self.hit(rel, m.lastgroup, f"U+{code:04X}", n)
            for m in self.domains.finditer(line.replace("[.]", ".")):
                self.hit(rel, "malicious_domain", m[0].lower(), n)
            for m in HEX.finditer(line):
                if m[0].lower() in self.hashes:
                    self.hit(rel, "hash_reference", m[0].lower(), n)
            # Only search inside HTML comments. Keep context for instructions split over lines.
            pos = 0
            while pos < len(line):
                if comment is None:
                    start = line.find("<!--", pos)
                    if start < 0:
                        break
                    comment, pos, carry, flagged = n, start + 4, "", False
                end = line.find("-->", pos)
                if not flagged:
                    part = carry + line[pos:end if end >= 0 else len(line)].rstrip("\r\n")
                    if PROMPT.search(part):
                        self.hit(rel, "hidden_html_instruction", "instruction inside HTML comment", comment)
                        flagged = True
                    carry = part[-160:] + " "
                if end < 0:
                    break
                comment, pos = None, end + 3

    def file(self, path, rel):
        with path.open("rb") as raw:
            sample = raw.read(8192)
            encoding = text_encoding(sample, path)
            digests = [hashlib.new(alg, usedforsecurity=False) for alg in self.algorithms]
            chunk = sample
            while chunk:
                for digest in digests:
                    digest.update(chunk)
                chunk = raw.read(256 * 1024)
            for digest in digests:
                if digest.hexdigest() in self.hashes:
                    self.hit(rel, "file_hash", digest.hexdigest())
            if encoding:
                raw.seek(0)
                errors = "surrogateescape" if encoding.startswith("utf-8") else "strict"
                with io.TextIOWrapper(raw, encoding=encoding, errors=errors) as source:
                    self.text(source, rel, path)
                    if path.name.lower() in ("package.json", "package-lock.json", "npm-shrinkwrap.json"):
                        source.seek(0)
                        self.package(source, rel, path.name.lower() != "package.json")
        self.files += 1

    def tree(self, root):
        if root.is_symlink() or root.is_junction() or not root.is_dir():
            raise ValueError("target must be a regular directory")
        self.identity(root.name, None, ".")
        self.identity(root.parent.name + "/" + root.name, None, ".")
        def on_error(exc):
            self.incomplete.append(os.path.relpath(exc.filename, root))
        for directory, dirs, files in os.walk(root, onerror=on_error):
            folder = Path(directory)
            for name in sorted(dirs.copy()):
                child = folder / name
                if name == ".git":
                    dirs.remove(name)
                elif child.is_symlink() or child.is_junction():
                    self.incomplete.append(child.relative_to(root).as_posix())
                    dirs.remove(name)
            dirs.sort()
            for name in sorted(files):
                path = folder / name
                rel = path.relative_to(root).as_posix()
                if name.casefold() == "skill.md":
                    self.identity(folder.name, None, rel)
                try:
                    info = path.lstat()
                    if (not stat.S_ISREG(info.st_mode)
                            or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT):
                        self.incomplete.append(rel)
                        continue
                    self.file(path, rel)
                except (OSError, ValueError, RecursionError):
                    self.incomplete.append(rel)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", type=Path)
    args = parser.parse_args(argv)
    try:
        index = indicators()
        scan = Scan(index)
        scan.tree(args.target.absolute())
        rc = 2 if scan.incomplete or not scan.files else 1 if scan.findings else 0
        report = {"status": ("PASS", "FINDINGS", "INCOMPLETE")[rc], "database": index["database_version"],
                  "files": scan.files, "incomplete": scan.incomplete, "findings": list(scan.findings.values())}
    except (KeyError, TypeError, ValueError, OSError) as exc:
        report, rc = {"status": "ERROR", "diagnostic": str(exc)}, 2
    # Keep control characters in untrusted filenames inert on the terminal.
    print(json.dumps(report, ensure_ascii=True))
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
