#!/usr/bin/env python3
"""convert_check.py -- nothing-lost check for a CHECKPOINT.md converted to the now-format.

Compares the pre-conversion copy with the converted project (see convert-to-now-file.md):
  * every non-blank line of the old file's `## Open threads` and `## Files that matter`
    sections (trailing whitespace stripped) must equal a line of the new CHECKPOINT.md,
    FILES.md or THREADS.md;
  * every `### ` entry in the old `## Harness changelog` must match a record in changelog.jsonl
    on `heading` and on `body` (whitespace-normalized; the `Older entries` pointer line is not body).
The two bold sub-headers the sorter regenerates are exempt.

Usage (Python 3.8+, standard library only):
  python convert_check.py --old <archive copy> --project <project dir>
  python convert_check.py --self-test
Exit codes: 0 nothing lost, 1 lines lost (each printed), 2 usage error.
"""
import argparse
import json
import os
import sys
import tempfile

EXEMPT = {"**Owner-gated**", "**Agent-side**"}
SECTIONS = ("## Open threads", "## Files that matter")


def read_lines(path):
    with open(path, "rb") as f:
        return f.read().decode("utf-8-sig").replace("\r\n", "\n").split("\n")


def section(lines, name):
    out, inside = [], False
    for ln in lines:
        if ln.startswith("## "):
            inside = ln.startswith(name)
            continue
        if inside:
            out.append(ln)
    return out


def squash(text):
    return " ".join(text.split())


def changelog_entries(lines):
    """(heading, whitespace-normalized body) per `### ` entry; the `Older entries` pointer line is not body."""
    out = []
    for ln in lines:
        if ln.startswith("### "):
            out.append([ln.rstrip(), []])
        elif out and not ln.startswith("Older entries"):
            out[-1][1].append(ln)
    return [(h, squash("\n".join(b))) for h, b in out]


def check(old_path, project):
    old = read_lines(old_path)
    have = set()
    for name in ("CHECKPOINT.md", "FILES.md", "THREADS.md"):
        p = os.path.join(project, name)
        if os.path.isfile(p):
            have.update(l.rstrip() for l in read_lines(p))
    lost = []
    for name in SECTIONS:
        for ln in section(old, name):
            s = ln.rstrip()
            if not s.strip() or s.strip() in EXEMPT:
                continue
            if s not in have:
                lost.append((name, s))
    entries = changelog_entries(section(old, "## Harness changelog"))
    if entries:
        jl = os.path.join(project, "changelog.jsonl")
        recorded = {}
        if os.path.isfile(jl):
            for ln in read_lines(jl):
                if ln.strip():
                    try:
                        rec = json.loads(ln)
                    except ValueError:
                        continue
                    recorded.setdefault(str(rec.get("heading", "")).rstrip(), []).append(squash(str(rec.get("body", ""))))
        for h, body in entries:
            if h not in recorded:
                lost.append(("## Harness changelog", h))
            elif body not in recorded[h]:
                lost.append(("## Harness changelog", h + " (body differs from changelog.jsonl)"))
    return lost


def self_test():
    with tempfile.TemporaryDirectory() as d:
        old = os.path.join(d, "old.md")
        long_thread = "- A long thread " + "x" * 220 + " [agent] [low]"
        with open(old, "w", encoding="utf-8", newline="\n") as f:
            f.write("Last updated: x\n## Open threads\n**Agent-side**\n- short thread [agent] [low]\n" + long_thread +
                    "\n  - its sub-bullet\n## Files that matter\n- `./a.md` -- why a\n- `./b.md` -- why b\n"
                    "## Harness changelog\n### 2026-01-01 -- first\n- body\n## Next step\nPick.\n")
        proj = os.path.join(d, "proj")
        os.mkdir(proj)

        def w(name, text):
            with open(os.path.join(proj, name), "w", encoding="utf-8", newline="\n") as f:
                f.write(text)

        def record(body):
            w("changelog.jsonl", json.dumps({"date": "2026-01-01", "title": "first", "author": "", "body": body,
                                             "heading": "### 2026-01-01 -- first", "origin": "checkpoint"}) + "\n")

        files_all = "# proj -- files that matter\n- `./a.md` -- why a\n- `./b.md` -- why b\n"
        w("CHECKPOINT.md", "Last updated: x\n<!-- checkpoint-format: now -->\n## Open threads\n**Agent-side**\n"
                           "- short thread [agent] [low]\n- A long thread: THREADS.md \"A long thread\". [agent] [low]\n"
                           "## Files that matter\nIndex: FILES.md (read on demand).\n"
                           "## Harness changelog\n### 2026-01-01 -- first\nOlder entries: changelog.jsonl\n## Next step\nPick.\n")
        w("FILES.md", files_all)
        w("THREADS.md", "# proj -- open thread detail\n## A long thread\n" + long_thread + "\n  - its sub-bullet\n")
        record("- body\n\n")
        ok = True

        def expect(name, want):
            nonlocal ok
            got = check(old, proj)
            if got != want:
                print("SELF-TEST FAIL: %s: %s" % (name, got))
                ok = False

        expect("a complete conversion", [])
        w("FILES.md", "# proj -- files that matter\n- `./a.md` -- why a\n")
        expect("a deleted FILES.md line", [("## Files that matter", "- `./b.md` -- why b")])
        w("FILES.md", files_all)
        w("changelog.jsonl", "")
        expect("a heading missing from changelog.jsonl", [("## Harness changelog", "### 2026-01-01 -- first")])
        record("")
        expect("an empty changelog body",
               [("## Harness changelog", "### 2026-01-01 -- first (body differs from changelog.jsonl)")])
        record("-   body\n\n")
        expect("a body differing only in whitespace", [])
    print("SELF-TEST " + ("PASS (5 checks)" if ok else "FAILED"))
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser(description="Nothing-lost check for a CHECKPOINT now-format conversion")
    ap.add_argument("--old")
    ap.add_argument("--project")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()
    if a.self_test:
        return self_test()
    if not a.old or not a.project:
        ap.print_usage()
        return 2
    if not os.path.isfile(a.old) or not os.path.isdir(a.project):
        print("[convert-check] not found: " + (a.old if not os.path.isfile(a.old) else a.project))
        return 2
    lost = check(a.old, a.project)
    if lost:
        print("[convert-check] LOST %d line(s) -- each must exist verbatim in CHECKPOINT.md, FILES.md or THREADS.md "
              "(changelog entries: in changelog.jsonl):" % len(lost))
        sys.stdout.flush()
        for sec, ln in lost:
            sys.stdout.buffer.write(("  [%s] %s\n" % (sec, ln)).encode("utf-8"))
        return 1
    print("[convert-check] nothing lost: every Open-threads and Files-that-matter line and every changelog entry is accounted for")
    return 0


if __name__ == "__main__":
    sys.exit(main())
