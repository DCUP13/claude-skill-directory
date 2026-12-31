#!/usr/bin/env python3
"""Lit-Matrix CLI: Compile verified paper JSON records into Markdown matrix, CSV, and BibTeX."""

import argparse
import csv
import json
from pathlib import Path
from typing import Any, Dict, List

COLUMNS = [
    ("cite_id", "Paper"),
    ("core_claim", "Core Claim"),
    ("assumptions", "Key Assumptions"),
    ("datasets_and_splits", "Datasets & Splits"),
    ("baselines_and_compute", "Baselines / Compute"),
    ("reported_results", "Key Results"),
    ("failure_modes", "Limitations / Failure Modes"),
]


def compile_matrix(papers: List[Dict[str, Any]], out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)

    # 1. Markdown Matrix
    md_lines = [
        "# Literature Comparison Matrix",
        "",
        "| " + " | ".join(label for _, label in COLUMNS) + " |",
        "| " + " | ".join(":---" for _ in COLUMNS) + " |",
    ]
    for p in papers:
        vals = [str(p.get(k, "[UNVERIFIED]")).replace("\n", " ").replace("|", "/") for k, _ in COLUMNS]
        md_lines.append("| " + " | ".join(vals) + " |")
    (out_dir / "literature_matrix.md").write_text("\n".join(md_lines) + "\n", encoding="utf-8")

    # 2. CSV
    all_fields = ["cite_id", "title", "authors", "year", "venue", "core_claim", "mechanism", "assumptions", "datasets_and_splits", "baselines_and_compute", "reported_results", "failure_modes"]
    with (out_dir / "literature_matrix.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=all_fields)
        w.writeheader()
        for p in papers:
            w.writerow({k: p.get(k, "") for k in all_fields})

    # 3. BibTeX
    bib_blocks = []
    for p in papers:
        cite = p.get("cite_id", "unknown2026")
        title = p.get("title", "[UNVERIFIED TITLE]")
        authors = p.get("authors", "[UNVERIFIED AUTHORS]")
        venue = p.get("venue", "[UNVERIFIED VENUE]")
        year = p.get("year", "2026")
        bib_blocks.append(
            f"@article{{{cite},\n"
            f"  title={{{title}}},\n"
            f"  author={{{authors}}},\n"
            f"  journal={{{venue}}},\n"
            f"  year={{{year}}}\n"
            f"}}"
        )
    (out_dir / "references.bib").write_text("\n\n".join(bib_blocks) + "\n", encoding="utf-8")
    print(f"Generated matrix ({len(papers)} papers) in {out_dir}")


def main() -> None:
    ap = argparse.ArgumentParser(description="Lit-Matrix: Compile structured paper JSON into MD, CSV, and BibTeX")
    ap.add_argument("--input", required=True, help="Path to JSON array of paper records")
    ap.add_argument("--out_dir", required=True, help="Output directory")
    args = ap.parse_args()

    papers = json.loads(Path(args.input).read_text(encoding="utf-8"))
    if not isinstance(papers, list) or not papers:
        raise ValueError("Input JSON must be a non-empty array of paper objects.")
    compile_matrix(papers, Path(args.out_dir))


if __name__ == "__main__":
    main()
