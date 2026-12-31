#!/usr/bin/env python3
"""Repro-Audit static scanner: checks ML repos for secrets, leakage hints, hardcoded paths, and hygiene."""

import argparse
import json
import re
from pathlib import Path
from typing import Any, Dict, List

SECRET_PATTERNS = [
    ("openai_or_key", re.compile(r"""(?:sk-|gsk_|hf_|ghp_|AIza)[A-Za-z0-9_\-]{12,}""")),
    ("hardcoded_api_assign", re.compile(r"""api_key\s*=\s*["'][A-Za-z0-9_\-]{16,}["']""")),
]
ABS_PATH_RE = re.compile(r"""(?:[A-Za-z]:\\Users\\|/home/[A-Za-z0-9_.-]+/|/Users/[A-Za-z0-9_.-]+/)""")
FIT_CALL_RE = re.compile(r"""\.fit(?:_transform)?\s*\(""")
SPLIT_RE = re.compile(r"""train_test_split|KFold|StratifiedKFold|GroupKFold""")
SEED_RE = re.compile(r"""manual_seed|random\.seed|np\.random\.seed|seed_everything""")


def scan_repo(repo_path: Path) -> Dict[str, Any]:
    if not repo_path.exists():
        raise FileNotFoundError(f"Repository path not found: {repo_path}")

    findings: List[Dict[str, str]] = []
    py_files: List[Path] = []
    has_seed = False
    has_readme = any((repo_path / name).exists() for name in ("README.md", "readme.md"))
    has_deps = any((repo_path / name).exists() for name in ("requirements.txt", "pyproject.toml", "environment.yml", "setup.py"))

    for p in repo_path.rglob("*"):
        if ".git" in p.parts or "__pycache__" in p.parts:
            continue
        if not p.is_file():
            continue

        rel = str(p.relative_to(repo_path)).replace("\\", "/")
        if p.name == ".env":
            findings.append({"severity": "CRITICAL", "file": rel, "issue": "Committed .env file found; remove and use .env.example."})

        if p.stat().st_size > 10 * 1024 * 1024:
            findings.append({"severity": "WARN", "file": rel, "issue": f"Large file ({p.stat().st_size // (1024*1024)} MB) committed in repo."})

        if p.suffix.lower() not in (".py", ".ipynb", ".md", ".txt", ".yml", ".yaml", ".json"):
            continue

        text = p.read_text(encoding="utf-8", errors="replace")
        for s_name, pat in SECRET_PATTERNS:
            if pat.search(text):
                findings.append({"severity": "CRITICAL", "file": rel, "issue": f"Potential hardcoded secret ({s_name})."})

        if p.suffix.lower() == ".py":
            py_files.append(p)
            if ABS_PATH_RE.search(text):
                findings.append({"severity": "WARN", "file": rel, "issue": "Hardcoded machine-specific absolute path detected."})
            if SEED_RE.search(text):
                has_seed = True
            fit_m = FIT_CALL_RE.search(text)
            split_m = SPLIT_RE.search(text)
            if fit_m and split_m and fit_m.start() < split_m.start():
                findings.append({"severity": "WARN", "file": rel, "issue": "Possible fit/fit_transform() appears before split; verify no train-test leakage."})

    if not has_readme:
        findings.append({"severity": "WARN", "file": "(root)", "issue": "Missing README.md."})
    if not has_deps:
        findings.append({"severity": "WARN", "file": "(root)", "issue": "Missing requirements.txt / pyproject.toml / environment.yml."})
    if py_files and not has_seed:
        findings.append({"severity": "INFO", "file": "(codebase)", "issue": "No explicit random seed setter detected in Python files (verify if stochastic training/eval is used)."})

    criticals = sum(1 for f in findings if f["severity"] == "CRITICAL")
    warns = sum(1 for f in findings if f["severity"] == "WARN")
    return {
        "repo": str(repo_path),
        "python_files_scanned": len(py_files),
        "has_readme": has_readme,
        "has_dependency_manifest": has_deps,
        "critical_count": criticals,
        "warning_count": warns,
        "status": "FAIL" if criticals > 0 else ("PASS_WITH_WARNINGS" if warns > 0 else "PASS"),
        "findings": findings,
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="Repro-Audit: Static ML repository hygiene & leakage scanner")
    ap.add_argument("--repo", required=True, help="Path to repository root")
    ap.add_argument("--out", default="", help="Optional JSON output file")
    args = ap.parse_args()

    res = scan_repo(Path(args.repo))
    out_str = json.dumps(res, indent=2)
    if args.out:
        Path(args.out).write_text(out_str, encoding="utf-8")
    print(out_str)


if __name__ == "__main__":
    main()
