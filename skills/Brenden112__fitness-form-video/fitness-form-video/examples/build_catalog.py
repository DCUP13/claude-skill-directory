"""Rebuild the offline, metadata-only catalogue from a pinned MoveKit git object."""
import argparse
import json
from pathlib import Path
import re
import subprocess

REVISION = "7f99e1753c4540e8e43ebab8c0b3aabbd4750247"
OUTPUT = Path(__file__).resolve().parents[1] / "assets" / "movekit" / "catalog.json"
LICENSE_URL = "https://creativecommons.org/licenses/by/4.0/"


def build(checkout):
    def read(name):
        return json.loads(subprocess.check_output(
            ["git", "-C", checkout, "show", f"{REVISION}:data/{name}.json"]))

    raw = read("exercises")
    zh = read("i18n/zh-CN")
    if raw["license"]["url"] != LICENSE_URL or zh["license"] != "CC BY 4.0":
        raise ValueError("Review upstream licensing before updating")
    items = []
    for row in raw["exercises"]:
        local = zh["exercises"][row["slug"]]
        if not re.fullmatch("[0-9]+", row["id"]) or not re.fullmatch("[a-z0-9-]+", row["slug"]):
            raise ValueError("Unexpected ID or slug")
        # Explicit allowlist. No URLs, media, coaching text, METs or clip durations.
        item = {k: row[k] for k in ("id", "slug", "name", "primaryMuscles", "secondaryMuscles",
                                    "equipment", "movementPattern", "difficulty", "isUnilateral")}
        item["zh"] = local["name"]
        names = dict.fromkeys(row["aliases"] + local["aliases"])
        item["aliases"] = [s for s in names if s not in (item["zh"], item["name"])]
        items.append(item)
    if not (len(items) == raw["count"] == len({x["id"] for x in items})
            == len({x["slug"] for x in items}) == len(zh["exercises"])):
        raise ValueError("Count, uniqueness or translation mismatch")
    meta = dict(attribution="Exercise data by MoveKit (https://movekit.com), CC BY 4.0.",
                license=LICENSE_URL, revision=REVISION,
                source=f"https://github.com/movekit-dev/exercise-database/tree/{REVISION}/data",
                changes="Selected fields, joined English and Simplified Chinese data, deduplicated aliases.",
                count=len(items))
    labels = {k: zh[k] for k in ("muscles", "equipment", "movementPatterns", "difficulties")}
    # One record per line to keep upstream diffs reviewable.
    def line(obj):
        return json.dumps(obj, ensure_ascii=False, separators=(",", ":"))

    return ('{\n"metadata":' + line(meta) + ',\n"labels":' + line(labels)
            + ',\n"exercises":[\n' + ',\n'.join(map(line, items)) + '\n]\n}\n')


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkout", type=Path)
    parser.add_argument("--check", action="store_true", help="Compare without writing")
    args = parser.parse_args()
    data = build(args.checkout)
    if args.check:
        if OUTPUT.read_text(encoding="utf-8") != data:
            parser.error("Catalogue differs from the pinned input")
    else:
        OUTPUT.parent.mkdir(exist_ok=True, parents=True)
        OUTPUT.write_text(data, encoding="utf-8", newline="\n")
    print(REVISION, OUTPUT)
