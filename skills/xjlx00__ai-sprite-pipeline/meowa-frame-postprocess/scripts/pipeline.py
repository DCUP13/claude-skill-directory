"""旧流程：显式视觉审阅后另存试标候选，复用帧图工具既有后处理；不做自动视觉识别，不确认正式资产。"""
from __future__ import annotations

import argparse
import base64
import hashlib
import io
import json
import sys
from pathlib import Path
from urllib.parse import urlparse
from urllib.request import urlopen
from uuid import uuid4

from PIL import Image, ImageDraw, ImageFont

# 本文件位于 <仓库>/skills/meowa-frame-postprocess/scripts/，帧图工具在 <仓库>/frame_tool/。
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "frame_tool"))
from auto_tune import action_defaults, load_frames, settings_fingerprint, tune_package
from library import Library, library_root, validate_markers

EVENT_ACTIONS = {"attack": {"swing", "contact", "release"}, "cast": {"release"}, "faint": {"landing"}}
LABELS = {"swing": "挥击", "contact": "命中", "release": "释放", "landing": "落地"}
ACTION_LABELS = {"idle": "待命", "hit": "受击", "attack": "攻击", "cast": "施法", "faint": "昏迷"}


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def write(path, value):
    path = Path(path)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")
    temporary.replace(path)


def contained(path, base=None):
    """解析为绝对路径；给了 base 时要求落在 base 之内。"""
    path = Path(path).resolve()
    if base is not None and not path.is_relative_to(Path(base).resolve()):
        raise ValueError(f"目录必须在 {base} 内：{path}")
    return path


def library(args):
    """--pending／--official 优先；否则用 --library、环境变量 FRAME_TOOL_LIBRARY 或仓库下的 library/。"""
    root = library_root(getattr(args, "library", None))
    pending = contained(args.pending) if getattr(args, "pending", None) else root / "pending"
    official = contained(args.official) if getattr(args, "official", None) else root / "official"
    return Library(pending, official)


def board_font(size):
    """图板用的中文字体：依次试 Windows、macOS、Linux 常见字体，都没有就用 Pillow 自带字体（中文可能显示为方框）。"""
    for candidate in ("C:/Windows/Fonts/msyh.ttc", "C:/Windows/Fonts/simhei.ttf",
                      "/System/Library/Fonts/PingFang.ttc", "/System/Library/Fonts/Hiragino Sans GB.ttc",
                      "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
                      "/usr/share/fonts/noto-cjk/NotoSansCJK-Regular.ttc",
                      "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc"):
        try:
            return ImageFont.truetype(candidate, size)
        except OSError:
            continue
    try:
        return ImageFont.load_default(size)
    except TypeError:  # Pillow 10.0 没有 size 参数
        return ImageFont.load_default()


def done_evidence(data):
    processing = data.get("processing") or {}
    while isinstance(processing, dict):
        if processing.get("algorithm"):
            return "既有去泛白／抽帧算法回执"
        if processing.get("preprocessing_skipped") is True:
            return "既有补标记回执已记录跳过整理"
        processing = processing.get("source_processing")
    if "_调整版" in data["name"]:
        return "名称保留调整版历史线索（需核对）"
    return ""


def inventory(lib, species=None):
    packages, errors = lib.scan_packages()
    rows = []
    for folder, data in packages:
        if species and int(data["creature_id"]) not in species:
            continue
        rows.append({"id": data["id"], "name": data["name"], "species": data["creature_id"],
                     "action": data["action"], "frame_count": data["frame_count"],
                     "duration_ms": data["duration_ms"], "markers": data.get("markers", {}),
                     "source_id": data.get("source_id"), "processed_evidence": done_evidence(data)})
    return {"targets": rows, "errors": errors}


def source_snapshot(lib, target):
    folder, data = lib.checked_source(target["id"], target["revision"], target["fingerprint"])
    if (target["name"] != data["name"] or target["species"] != data["creature_id"]
            or target["action"] != data["action"] or target["markers"] != data.get("markers", {})
            or target["processed_evidence"] != done_evidence(data)):
        raise ValueError("计划中的来源身份／原标记／处理记录被修改，请重新准备。")
    return folder, data


def draw_sequence(out, target, rows):
    folder = out / ("asset_" + hashlib.sha256(target["id"].encode()).hexdigest()[:16])
    folder.mkdir()
    font = board_font(17)
    images = [Image.open(io.BytesIO(png)).convert("RGBA") for png, _, _ in rows]
    boxes = [image.getchannel("A").getbbox() for image in images]
    boxes = [box for box in boxes if box]
    bbox = (min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes)) if boxes else (0, 0, *images[0].size)
    pages = []
    for start in range(0, len(rows), 16):
        count = min(16, len(rows) - start)
        board = Image.new("RGB", (1920, ((count + 7) // 8) * 220 + 65), "#353535")
        draw = ImageDraw.Draw(board)
        draw.text((8, 5), target["name"], font=font, fill="white")
        draw.text((8, 29), f"id={target['id']} / 已有标记(0基)={target['markers']}", font=font, fill="white")
        for number in range(start, start + count):
            image = images[number]
            (folder / f"frame_{number + 1:03}.png").write_bytes(rows[number][0])
            crop = image.crop(bbox)
            crop.thumbnail((228, 180))
            x = (number - start) % 8 * 240
            y = (number - start) // 8 * 220 + 65
            board.paste(crop, (x + (240 - crop.width) // 2, y + (183 - crop.height) // 2), crop)
            draw.text((x + 5, y + 190), f"F{number+1} src{rows[number][2]} {rows[number][1]}ms", font=font, fill="#ffffb0")
            draw.rectangle((x, y, x+239, y+219), outline="#666666")
        file = folder / f"sequence_{start//16+1:02}.jpg"
        board.save(file, quality=95)
        pages.append(str(file.relative_to(out)))
    return pages


def prepare(lib, ids, out):
    out = contained(out)
    if (out / "plan.json").exists() or (out / "review.json").exists():
        raise ValueError("工作目录已有计划／审阅，未覆盖；请复用计划或使用新的任务目录。")
    if len(ids) != len(set(ids)):
        raise ValueError("资产ID重复。")
    defaults, floors = action_defaults()
    targets = []
    # 全部身份先校验，不能默默跳过找不到的ID。
    with lib.lock:
        for asset_id in ids:
            folder, data = lib.find(asset_id)
            evidence = done_evidence(data)
            suffix = "_事件帧试标" if evidence else "_调整版_事件帧试标"
            name = data["name"] + suffix
            if len(name) > 80:
                name = data["name"][:80-len(suffix)-9] + suffix + "_" + asset_id[:8]
            lib.validate_name(data["creature_id"], data["action"], name, allow_existing=True)
            targets.append({"id": data["id"], "name": data["name"], "species": data["creature_id"],
                            "action": data["action"], "revision": lib.revision(data),
                            "fingerprint": lib.fingerprint(folder, data), "markers": data.get("markers", {}),
                            "processed_evidence": evidence, "output_name": name})
    out.mkdir(parents=True, exist_ok=True)
    for target in targets:
        with lib.lock:
            folder, data = source_snapshot(lib, target)
            rows = load_frames(folder, data)
            source_snapshot(lib, target)
        target["frames"] = [{"frame": i+1, "source_number": source, "duration_ms": ms}
                            for i, (_, ms, source) in enumerate(rows)]
        target["review_pages"] = draw_sequence(out, target, rows)
    plan = {"schema": 1, "plan_id": uuid4().hex, "pending": str(lib.pending.resolve()),
            "official": str(lib.official.resolve()), "settings": settings_fingerprint(defaults),
            "defaults": defaults, "floors": floors, "targets": targets}
    write(out / "plan.json", plan)
    review = {"schema": 1, "plan_id": plan["plan_id"], "targets": []}
    for target in targets:
        event = target["action"] in EVENT_ACTIONS
        review["targets"].append({"id": target["id"], "status": "pending" if event else "no_event",
                                  "preprocessing": "skip" if target["processed_evidence"] else "run",
                                  "reason": "" if event else "待命／受击不新增本轮攻击／倒地事件",
                                  "markers": {}})
    write(out / "review.json", review)
    return {"plan": str(out / "plan.json"), "review": str(out / "review.json"), "count": len(targets)}


def load_plan(lib, path):
    path = contained(path)
    plan = read(path)
    if plan.get("schema") != 1 or not plan.get("plan_id") or not plan.get("targets"):
        raise ValueError("计划格式不完整。")
    if plan["pending"] != str(lib.pending.resolve()) or plan["official"] != str(lib.official.resolve()):
        raise ValueError("计划来自另一资产库，未执行。")
    if len({t["id"] for t in plan["targets"]}) != len(plan["targets"]):
        raise ValueError("计划资产ID重复。")
    return plan, path.parent


def reviewed(target, entry):
    if entry.get("status") not in {"ready", "needs_review", "no_event", "preserve"} or not isinstance(entry.get("reason"), str) or not entry["reason"].strip():
        raise ValueError("请实际看图，填审阅状态及理由；pending不可执行。")
    mode = entry.get("preprocessing")
    if mode not in {"run", "skip"} or (target["processed_evidence"] and mode != "skip"):
        raise ValueError("整理阶段无效，或要求重复整理已处理的动画。")
    count = len(target["frames"])
    proposal = entry.get("markers")
    if not isinstance(proposal, dict) or any(type(n) is not int or not 1 <= n <= count for n in proposal.values()):
        raise ValueError("审阅帧号须为准备序列中从1开始的有效整数。")
    markers = dict(target["markers"])
    for key, number in proposal.items():
        index = number - 1
        if key in markers and markers[key] != index:
            raise ValueError("不能覆盖已有人工标记。")
        if key not in markers and key not in EVENT_ACTIONS.get(target["action"], set()):
            raise ValueError("该动作不能新增此事件。")
        markers[key] = index
    markers = validate_markers(markers, count, target["action"])
    if entry["status"] in {"no_event", "preserve"} and markers != target["markers"]:
        raise ValueError("无事件／保留状态不能新增标记。")
    return {"status": entry["status"], "reason": entry["reason"], "preprocessing": mode, "markers": markers}


def mark_only(lib, target, decision):
    with lib.lock:
        folder, data = source_snapshot(lib, target)
        rows = load_frames(folder, data)
        source_snapshot(lib, target)
    if any(decision["markers"].get(key) != index for key, index in data.get("markers", {}).items()):
        raise ValueError("不能覆盖已有人工标记。")
    payload = [{"png": base64.b64encode(png).decode(), "duration_ms": ms, "source_number": source} for png, ms, source in rows]
    return lib.save_as(target["id"], target["output_name"], payload, markers=decision["markers"],
                       expected_revision=target["revision"], expected_fingerprint=target["fingerprint"],
                       processing={"type": "visual-event-review-v1", "preprocessing_skipped": True,
                                   "skip_evidence": target["processed_evidence"] or decision["reason"],
                                   "source_processing": data.get("processing"), "source_indices": list(range(len(rows))),
                                   "event_review": decision})


def matches_output(lib, target, decision, data, settings):
    if data.get("source_id") != target["id"] or data.get("source_revision") != target["revision"] or data.get("source_fingerprint") != target["fingerprint"]:
        return False
    processing = data.get("processing") or {}
    indices = processing.get("source_indices")
    if not isinstance(indices, list) or len(indices) != data["frame_count"]:
        return False
    folder, _ = lib.find(data["id"])
    if any(hashlib.sha256(lib.package_file(folder, name).read_bytes()).hexdigest() != digest
           for name, digest in data["files_sha256"].items()):
        return False
    if decision["preprocessing"] == "run" and processing.get("algorithm") != settings:
        return False
    expected = {key: indices.index(index) for key, index in decision["markers"].items() if index in indices}
    return len(expected) == len(decision["markers"]) and data.get("markers", {}) == expected and bool(processing.get("preprocessing_skipped")) == (decision["preprocessing"] == "skip")


def apply(lib, path, review_path):
    plan, out = load_plan(lib, path)
    review = read(contained(review_path))
    if review.get("schema") != 1 or review.get("plan_id") != plan["plan_id"]:
        raise ValueError("审阅与准备计划不匹配。")
    entries = review.get("targets", [])
    by_id = {e["id"]: e for e in entries}
    if len(entries) != len(by_id) or set(by_id) != {t["id"] for t in plan["targets"]}:
        raise ValueError("审阅范围与计划不一致。")
    defaults, floors = action_defaults()
    if plan["settings"] != settings_fingerprint(defaults) or plan["defaults"] != defaults or plan["floors"] != floors:
        raise ValueError("整理算法或参数已变化，请重新准备。")
    decisions = {t["id"]: reviewed(t, by_id[t["id"]]) for t in plan["targets"]}
    results = []
    with lib.batch():
        with lib.lock:
            for target in plan["targets"]:
                source_snapshot(lib, target)
        for target in plan["targets"]:
            decision = decisions[target["id"]]
            result = {"source_id": target["id"], "decision": decision}
            try:
                folder, data = source_snapshot(lib, target)
                if decision["preprocessing"] == "skip" and decision["markers"] == target["markers"]:
                    output = data
                    result["status"] = "retained"
                else:
                    current = next((d for _, d in lib.packages() if d["name"] == target["output_name"]), None)
                    if current:
                        if not matches_output(lib, target, decision, current, plan["settings"]):
                            raise ValueError("同名结果的来源／标记／处理步骤不同，未覆盖。")
                        output = current
                        result["status"] = "reused"
                    elif decision["preprocessing"] == "skip":
                        output = mark_only(lib, target, decision)
                        result["status"] = "saved"
                    else:
                        answer = tune_package(lib, folder, data, defaults, floors=floors,
                                              target_record={"revision": target["revision"], "fingerprint": target["fingerprint"], "output_name": target["output_name"]},
                                              reviewed_markers=decision["markers"])
                        _, output = lib.find(answer["id"])
                        result.update(status="saved", white_dropped=answer["white_dropped"], warnings=answer["warnings"])
                result.update(id=output["id"], name=output["name"], frame_count=output["frame_count"],
                              duration_ms=output["duration_ms"], output_revision=lib.revision(output),
                              output_fingerprint=lib.fingerprint(lib.find(output["id"])[0], output), markers=output.get("markers", {}))
            except (ValueError, OSError, KeyError, TypeError) as error:
                result.update(status="failed", error=str(error))
            results.append(result)
            write(out / "results.json", {"schema": 1, "plan_id": plan["plan_id"], "targets": results})
            print(f"{target['name']}：{result['status']}", file=sys.stderr, flush=True)
    return {"count": len(results), "failed": sum(r["status"] == "failed" for r in results), "results": str(out / "results.json")}


def verify(lib, path, url=None):
    plan, out = load_plan(lib, path)
    write(out / "verification.json", {"passed": False, "state": "checking"})
    receipt = read(out / "results.json")
    if receipt.get("plan_id") != plan["plan_id"]:
        raise ValueError("结果与计划不匹配。")
    by_id = {r["source_id"]: r for r in receipt["targets"]}
    if len(by_id) != len(receipt["targets"]) or set(by_id) != {t["id"] for t in plan["targets"]}:
        raise ValueError("结果未覆盖完整计划。")
    visible = None
    if url:
        parsed = urlparse(url)
        if parsed.scheme != "http" or parsed.hostname not in {"127.0.0.1", "localhost"}:
            raise ValueError("仅核对本机回环HTTP服务。")
        visible = {r["id"]: r for r in json.load(urlopen(url.rstrip("/") + "/animations.json", timeout=10))}
    checks = 0
    report = ["# 帧动画后处理回执", "", "成品帧从1开始，时间为帧开始播放时刻。待复核候选不等于人工验收。", "",
              "| 动画 | 处理 | 帧／时长 | 事件帧（来源／毫秒） | 判断／复核 |", "|---|---|---|---|---|"]
    for target in plan["targets"]:
        result = by_id[target["id"]]
        if result["status"] == "failed":
            raise ValueError(result["error"])
        folder, data = source_snapshot(lib, target)
        original = load_frames(folder, data)
        dest, output = lib.checked_source(result["id"], result["output_revision"], result["output_fingerprint"])
        rows = load_frames(dest, output)
        decision = result["decision"]
        indices = list(range(len(rows))) if result["status"] == "retained" else output["processing"]["source_indices"]
        if len(indices) != len(rows) or any(type(i) is not int or not 0 <= i < len(original) for i in indices):
            raise ValueError("输出来源索引无效。")
        if any((png, src) != (original[i][0], original[i][2]) for i, (png, _, src) in zip(indices, rows)):
            raise ValueError("输出图片或来源号不一致。")
        if decision["preprocessing"] == "skip" and rows != original:
            raise ValueError("跳过整理的帧或时长被改变。")
        if decision["preprocessing"] == "run":
            if output["duration_ms"] != plan["defaults"][output["action"]] or len(rows) < min(plan["floors"][output["action"]], len(original)-len(result.get("white_dropped", []))):
                raise ValueError("整理时长／下限不一致。")
        expected = {key: indices.index(index) for key, index in decision["markers"].items()}
        if validate_markers(output.get("markers", {}), len(rows), output["action"]) != expected:
            raise ValueError("事件标记映射不一致。")
        for name, digest in output["files_sha256"].items():
            if hashlib.sha256(lib.package_file(dest, name).read_bytes()).hexdigest() != digest:
                raise ValueError("输出包文件校验不一致。")
            checks += 1
        if result["status"] != "retained" and output.get("confirmed_at"):
            raise ValueError("新候选不应自动确认为正式资产。")
        if visible is not None:
            if output["id"] not in visible:
                raise ValueError("帧图工具列表里看不到输出动画。")
            if result["status"] != "retained":
                for index in {0, len(rows)-1}:
                    file = output["frames"][index]["file"]
                    raw = urlopen(f"{url.rstrip('/')}/files/{output['id']}/{file}", timeout=10).read()
                    if raw != rows[index][0]:
                        raise ValueError("帧图工具读到的帧图与保存的输出不一致。")
        events = []
        for key, index in sorted(expected.items(), key=lambda pair: pair[1]):
            elapsed = sum(ms for _, ms, _ in rows[:index])
            events.append(f"{LABELS[key]}F{index+1}（源{rows[index][2]}／{elapsed}ms）")
        reason = decision["reason"].replace("|", "／").replace("\n", " ")
        if decision["status"] in {"needs_review", "no_event"}:
            reason = "**待复核／无事件**：" + reason
        report.append(f"| {output['name']} | {decision['preprocessing']}／{result['status']} | {len(rows)}帧／{output['duration_ms']}ms | {'；'.join(events) or '未新增事件'} | {reason} |")
        checks += 5
    write(out / "verification.json", {"passed": True, "checks": checks, "count": len(by_id), "http_checked": visible is not None})
    (out / "report.md").write_text("\n".join(report)+"\n", encoding="utf-8")
    return {"passed": True, "checks": checks, "report": str(out / "report.md")}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("inventory", "prepare", "apply", "verify"):
        child = sub.add_parser(name)
        child.add_argument("--library", help="动画库根目录；默认环境变量 FRAME_TOOL_LIBRARY，再默认仓库下的 library/")
        child.add_argument("--pending")
        child.add_argument("--official")
        if name == "inventory":
            child.add_argument("--species", nargs="+", type=int)
        elif name == "prepare":
            child.add_argument("--ids", nargs="+", required=True)
            child.add_argument("--out", required=True)
        else:
            child.add_argument("--plan", required=True)
            child.add_argument("--review", required=True) if name == "apply" else child.add_argument("--url")
    args = parser.parse_args(argv)
    try:
        lib = library(args)
        if args.command == "inventory":
            result = inventory(lib, args.species)
        elif args.command == "prepare":
            result = prepare(lib, args.ids, args.out)
        elif args.command == "apply":
            result = apply(lib, args.plan, args.review)
        else:
            result = verify(lib, args.plan, args.url)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 1 if result.get("failed") else 0
    except (ValueError, OSError, KeyError, TypeError) as error:
        print(f"[FAIL] {error}", file=sys.stderr)
        if args.command in {"apply", "verify"}:
            try:
                out = contained(args.plan).parent
                write(out / "last_failure.json", {"command": args.command, "error": str(error)})
            except (ValueError, OSError):
                pass
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
