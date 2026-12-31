"""Offline exercise lookup, filming briefs and reviewed scene plans. Python 3.11+, no network."""
import argparse
from functools import cache
import json
from pathlib import Path
import re
import sys
import unicodedata

ASSETS = Path(__file__).resolve().parents[1] / "assets" / "movekit"
VERSION = "2.0.0"
FIELDS = {"primaryMuscles": "muscles", "secondaryMuscles": "muscles",
          "equipment": "equipment", "movementPattern": "movementPatterns"}


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


@cache
def catalog():
    return read(ASSETS / "catalog.json")


@cache
def filming():
    return read(ASSETS / "filming.json")


@cache
def index():
    return {key: row for row in catalog()["exercises"] for key in (row["id"], row["slug"])}


def lookup(key):
    row = index().get(str(key).strip())
    if not row:
        raise ValueError("Select an exact MoveKit ID or slug from search results")
    return row


def normalize(s):
    return re.sub(r"[\s\-_’']+", "", unicodedata.normalize("NFKC", s).casefold())


def labels(row):
    tax = catalog()["labels"]
    result = {key: [tax[group][v] for v in row[key]] for key, group in FIELDS.items()}
    result["difficulty"] = tax["difficulties"][row["difficulty"]]
    return result


def describe(row):
    tags = labels(row)
    return " · ".join([f'#{row["id"]} {row["zh"]} ({row["name"]})',
                       "、".join(tags["equipment"]), "、".join(tags["primaryMuscles"]),
                       "、".join(tags["movementPattern"]), tags["difficulty"],
                       "有单侧标签" if row["isUnilateral"] else "无单侧标签"])


def credit(row=None):
    meta = catalog()["metadata"]
    detail = " https://movekit.com/exercises/" + row["slug"] if row else ""
    return f'{meta["attribution"]} {meta["license"]} EN/ZH metadata adapted from {meta["source"]}{detail}'


def keywords(row):
    return filming()["keywords"].get(row["id"], [])


def search(query="", *, equipment=(), muscle=None, pattern=None, difficulty=None, unilateral=None):
    """Match names or aliases. Observed filters are strict, even for an exact name."""
    tax = catalog()["labels"]

    def translate(group, value):
        for key, zh in tax[group].items():
            if normalize(value) in (normalize(key), normalize(zh)):
                return key
        raise ValueError(f'Unknown {group} filter {value!r}. Choices: {", ".join(tax[group].values())}')

    required = {translate("equipment", v) for v in equipment}
    primary = translate("muscles", muscle) if muscle else None
    move = translate("movementPatterns", pattern) if pattern else None
    level = translate("difficulties", difficulty) if difficulty else None
    terms = [normalize(token) for token in query.split()]
    whole = normalize(query)
    ranked = []
    for row in catalog()["exercises"]:
        if (not required.issubset(row["equipment"]) or primary and primary not in row["primaryMuscles"]
                or move and move not in row["movementPattern"] or level and level != row["difficulty"]
                or unilateral is not None and unilateral != row["isUnilateral"]):
            continue
        names = [normalize(s) for s in (row["zh"], row["name"], row["slug"])]
        aliases = list(map(normalize, row["aliases"]))
        all_terms = names + aliases + list(map(normalize, keywords(row)))
        if whole.isdecimal():
            if whole != row["id"]:
                continue
        elif not all(any(term in s for s in all_terms) for term in terms):
            continue
        rank = (0 if whole in names else 1 if whole in aliases else 2 if whole in all_terms
                else 3 if any(whole in s for s in names) else 4)
        ranked.append(((rank, row["id"] not in filming()["exercises"], len(row["zh"]), int(row["id"])), row))
    return [row for _, row in sorted(ranked)]


def brief(row):
    custom = filming()["exercises"].get(row["id"])
    if custom:
        return dict(custom, template="专用拍摄提纲")
    tags = labels(row)
    pattern = tags["movementPattern"][0]
    guide = filming()["patterns"][pattern]
    similar = [other for other in catalog()["exercises"] if other["id"] != row["id"]
               and set(other["primaryMuscles"]).intersection(row["primaryMuscles"])
               and set(other["movementPattern"]).intersection(row["movementPattern"])]
    similar.sort(key=lambda other: not set(other["equipment"]).intersection(row["equipment"]))
    verify = "先核对器械、支撑方式和运动方向。"
    if row["isUnilateral"]:
        verify += "核实是单侧、交替还是分腿站姿，分别记录工作侧。"
    return dict(title=row["zh"] + "｜" + guide["hook"], verify=verify, camera=guide["camera"],
                review=guide["review"], retest="同机位复拍，对照一个能看清的变化。",
                note="按「" + pattern + "」编写的通用提纲，只保留适合当前变式的镜头和指标。",
                related=[other["id"] for other in similar[:3]], template="动作模式模板")


def outline(row, guide):
    return [guide["title"], guide["verify"], "00–04 秒　用一个有辨识度的动作片段开场。",
            "04–12 秒　" + guide["camera"], "12–32 秒　" + guide["review"],
            "32–45 秒　" + guide["retest"], guide["note"]]


def prompt(row, guide):
    return ["$fitness-form-video 请用我附上的训练视频制作中文动作纠正 MP4。",
            f'候选动作 #{row["id"]} {row["zh"]}（{row["slug"]}）。' + guide["verify"],
            "核对实拍后再选动作卡。查阅匹配变式的专业资料，讲清主练肌群、协同作用和注意事项，附依据链接。",
            guide["review"], guide["retest"],
            "分开标注实拍观察与训练建议。把肌群示意、关键帧、可核实的统计和中文口令剪进 1080p 视频。"
            "保留原速示范，另附章节页。已有独立授权时可用 MiniMax 男声，语速 1.10 倍。"]


def compare(first, second):
    if first["id"] == second["id"]:
        raise ValueError("Choose two different exercises")
    pair = "/".join(sorted([first["id"], second["id"]]))
    focus = filming()["comparisons"].get(pair, filming()["defaultComparison"])
    return [f'{first["zh"]} vs {second["zh"]}，一眼看懂差别',
            *(line.replace("{focus}", focus) for line in filming()["comparisonOutline"]),
            "", *(f'{r["zh"]}　{brief(r)["camera"]}' for r in (first, second))]


def reviewed(plan):
    """Accept an explicit, visually reviewed binding only. Legacy plans remain unbound."""
    if "movekit" not in plan:
        if any(sc.get("mode") == "exercise" for sc in plan.get("scenes", [])):
            raise ValueError("An exercise scene requires a reviewed movekit binding")
        return None
    binding = plan["movekit"]
    if not isinstance(binding, dict):
        raise ValueError("Expected movekit with id and evidence")
    row = lookup(binding.get("id"))
    note = binding.get("evidence")
    if (not isinstance(note, str) or not note.strip() or len(note) > 26
            or any(not c.isprintable() and c != "　" for c in note)):
        raise ValueError("Supply a visible distinguishing feature in evidence (one line, 1–26 characters)")
    if binding.get("revision", catalog()["metadata"]["revision"]) != catalog()["metadata"]["revision"]:
        raise ValueError("Catalogue snapshot changed. Review the variant before rebinding")
    return row


def bind(plan, row, evidence, frames):
    if "movekit" in plan or any(sc.get("mode") == "exercise" for sc in plan.get("scenes", [])):
        raise ValueError("Plan already bound. Use the original plan")
    if not 0 <= frames[0] <= frames[1]:
        raise ValueError("Use non-negative start and end frames in order")
    if not plan.get("title") or not isinstance(plan.get("scenes"), list):
        raise ValueError("Expected a scene plan with title and scenes")
    binding = dict(id=row["id"], evidence=evidence, revision=catalog()["metadata"]["revision"])
    scene = dict(mode="exercise", title="动作辨认与主练部位", frames=frames, seconds=6,
                 say=f'这组是{row["zh"]}，重点看{"、".join(labels(row)["primaryMuscles"])}。')
    result = dict(plan, movekit=binding, scenes=[scene, *plan["scenes"]])
    reviewed(result)
    return result


def comment(plan, row):
    original = plan.get("comment", "")
    if row is None:
        return original
    return (original + " | " if original else "") + f'FFV-MoveKit/{row["id"]} ' + credit(row)


def studio():
    rows = []
    for row in catalog()["exercises"]:
        guide = brief(row)
        # Share the actual prompts and shot lists between the browser and CLI.
        rows.append(dict(id=row["id"], slug=row["slug"], zh=row["zh"], name=row["name"],
                         aliases=row["aliases"], keywords=keywords(row), single=row["isUnilateral"],
                         **labels(row), verify=guide["verify"], note=guide["note"], camera=guide["camera"],
                         related=guide["related"],
                         custom=row["id"] in filming()["exercises"],
                         film=outline(row, guide), skill=prompt(row, guide)))
    data = dict(rows=rows, metadata=catalog()["metadata"], comparisons=filming()["comparisons"],
                fallback=filming()["defaultComparison"], comparison=filming()["comparisonOutline"], version=VERSION)
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")
    return (ASSETS / "studio.html.in").read_text(encoding="utf-8").replace("__DATA__", payload)


def save(path, text):
    with path.open("x", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print(path.resolve())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", action="version", version=VERSION)
    sub = parser.add_subparsers(dest="cmd", required=True)
    find = sub.add_parser("search", help="List candidates, never automatically confirm a variant")
    find.add_argument("query", nargs="?", default="")
    find.add_argument("--equipment", action="append", default=[], help="Repeat to require all listed items")
    for key in ("muscle", "pattern", "difficulty"):
        find.add_argument("--" + key)
    find.add_argument("--unilateral", choices=["yes", "no"], help="Match the database flag only")
    find.add_argument("--limit", type=int, default=10)
    info = sub.add_parser("brief", help="45-second shooting outline and review prompt")
    pair = sub.add_parser("compare", help="Side-by-side topic with two separate recordings")
    attach = sub.add_parser("bind", help="Prepend a reviewed exercise scene to a new copy of a plan")
    for cmd in (find, info, pair):
        cmd.add_argument("--json", action="store_true")
        cmd.add_argument("--out", type=Path)
    for cmd in (info, pair, attach):
        cmd.add_argument("exercise", help="Exact ID or slug")
    pair.add_argument("other", help="Exact ID or slug")
    attach.add_argument("plan", type=Path)
    attach.add_argument("output", type=Path)
    attach.add_argument("--frames", type=int, nargs=2, required=True, metavar=("START", "END"))
    attach.add_argument("--evidence", required=True, help="Short distinguishing feature visible in this clip")
    page = sub.add_parser("studio", help="Build a self-contained offline topic picker")
    page.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        if args.cmd == "studio":
            if args.output.suffix.lower() != ".html":
                raise ValueError("Choose a new .html file")
            return save(args.output, studio())
        if args.cmd == "bind":
            info = args.plan.with_name("info.json")
            if info.is_file() and args.frames[-1] >= read(info)["n"]:
                raise ValueError("Frame outside extracted window. Check info.json next to the plan")
            plan = bind(read(args.plan), lookup(args.exercise), args.evidence, args.frames)
            return save(args.output, json.dumps(plan, ensure_ascii=False, indent=2) + "\n")
        result = dict(metadata=catalog()["metadata"])
        if args.cmd == "search":
            if args.limit < 1:
                raise ValueError("--limit must be positive")
            hits = search(args.query, equipment=args.equipment, muscle=args.muscle, pattern=args.pattern,
                          difficulty=args.difficulty, unilateral={None: None, "yes": True, "no": False}[args.unilateral])
            rows = hits[:args.limit]
            result.update(total=len(hits), status="candidates", results=[dict(r, labels=labels(r)) for r in rows])
            lines = [f"共 {len(hits)} 个候选。请对照实拍核实器械、支撑、方向与工作侧。"]
            for r in rows:
                lines.append(describe(r))
                if r["id"] in filming()["exercises"]:
                    lines.append("  " + brief(r)["verify"])
        elif args.cmd == "brief":
            row = lookup(args.exercise)
            guide = brief(row)
            tags = labels(row)
            result.update(exercise=row, labels=tags, guide=guide, outline=outline(row, guide), prompt=prompt(row, guide))
            lines = [describe(row), "协同标签　" + ("、".join(tags["secondaryMuscles"]) or "未标注"),
                     guide["template"], *result["outline"], "", *result["prompt"],
                     "", *[describe(lookup(k)) for k in guide["related"]]]
        else:
            rows = [lookup(args.exercise), lookup(args.other)]
            result.update(exercises=[dict(r, labels=labels(r)) for r in rows], outline=compare(*rows))
            lines = [describe(r) for r in rows] + result["outline"]
        text = json.dumps(result, ensure_ascii=False, indent=2) if args.json else "\n".join([*lines, "", credit()])
        if args.out:
            save(args.out, text + "\n")
        else:
            print(text)
    except (OSError, ValueError, KeyError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    main()
