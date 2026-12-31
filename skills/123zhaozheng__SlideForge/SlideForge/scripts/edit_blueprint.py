#!/usr/bin/env python3
"""Visual-Canvas-Guided & Pixel-Patch Blueprint Refinement Engine for SlideForge.

Works on Mode B full-slide blueprints (`blueprints/slide-XX.png`) or rendered slides:
  1. Visual-Guided AI Edit (--annotated <png> --annotations-json <json>):
     Sends Image 1 (original blueprint) + Image 2 (user-annotated canvas with numbered boxes/brush/arrows)
     + normalized spatial coordinates to /v1/images/edits, preserving untouched areas.
  2. Direct Pixel Patch (--direct-patch <png>):
     Backs up current blueprint and applies the full-resolution canvas-composited image directly (0% AI drift).
  3. Natural-Language Targeted Edit (--instruction "..."):
     Text-only targeted local edit.

Every edit backs up the previous image to `<img_dir>/slide-XX_bak_<ts>.png`
and records history in `blueprint_metadata.json` for 1-click rollback.
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

sys.path.insert(0, str(Path(__file__).resolve().parent))
from generate_blueprint import resolve_client  # noqa: E402


def resolve_images_dir(session: Path, custom_dir: Optional[str] = None) -> Path:
    """Auto-detect the slide image folder inside a SlideForge session."""
    if custom_dir:
        p = Path(custom_dir)
        if not p.is_absolute():
            p = session / p
        if p.is_dir():
            return p.resolve()
        raise FileNotFoundError(f"Custom image directory not found: {p}")

    for sub in ("blueprints", "rendered", "images"):
        cand = session / sub
        if cand.is_dir() and any(cand.glob("slide-*.png")):
            return cand.resolve()

    if any(session.glob("slide-*.png")):
        return session.resolve()

    # Fallback: prefer blueprints/ if it exists even before generation
    if (session / "blueprints").is_dir():
        return (session / "blueprints").resolve()
    raise FileNotFoundError(
        f"No slide images found under {session} (checked blueprints/, rendered/, images/, and root)."
    )


def _region_label(cx: float, cy: float) -> str:
    col = "左侧" if cx < 0.33 else ("中部" if cx < 0.67 else "右侧")
    row = "顶部" if cy < 0.30 else ("中部" if cy < 0.70 else "底部")
    return f"{row}{col}"


def load_meta(session: Path) -> Dict[str, Any]:
    p = session / "blueprint_metadata.json"
    if p.is_file():
        try:
            return json.loads(p.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {"slides": {}}


def save_meta(session: Path, meta: Dict[str, Any]) -> None:
    (session / "blueprint_metadata.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def backup_slide(images_dir: Path, num: int) -> Path:
    target = images_dir / f"slide-{num:02d}.png"
    if not target.is_file():
        raise FileNotFoundError(f"Slide image not found: {target}")
    ts = time.strftime("%Y%m%d_%H%M%S")
    bak = images_dir / f"slide-{num:02d}_bak_{ts}.png"
    idx = 1
    while bak.exists():
        bak = images_dir / f"slide-{num:02d}_bak_{ts}_{idx}.png"
        idx += 1
    shutil.copy2(target, bak)
    return bak


def record_edit(
    session: Path,
    images_dir: Path,
    num: int,
    mode: str,
    summary: str,
    backup_name: str,
    extra: Optional[Dict[str, Any]] = None,
) -> int:
    meta = load_meta(session)
    slide_entry = meta.setdefault("slides", {}).setdefault(str(num), {"number": num})
    edits: List[Dict[str, Any]] = slide_entry.setdefault("edits", [])
    item: Dict[str, Any] = {
        "version": len(edits) + 1,
        "mode": mode,
        "at": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "instruction": summary,
        "backup": backup_name,
    }
    if extra:
        item.update(extra)
    edits.append(item)
    slide_entry["updated_at"] = item["at"]
    slide_entry["status"] = "ok"
    slide_entry["image"] = str((images_dir / f"slide-{num:02d}.png").resolve())
    save_meta(session, meta)
    return len(edits)


def build_canvas_prompt(
    annotations_data: Optional[Dict[str, Any]],
    extra_instruction: str = "",
) -> str:
    """Synthesize a high-precision multimodal spatial edit prompt from canvas annotations."""
    lines = [
        "【参考图说明 — 双图视觉锚定精修模式】",
        "图片1（原图）：需要精修的 16:9 高清 PPT 蓝图原页，包含所有必须严格保留的正确排版、文字、配色、Logo 与母版底板。",
        "图片2（画布标注图）：用户在原图上直接圈画的修改指引（包含高对比度编号批注框 ①②③、自由画笔圈选、指引箭头或示意覆盖）。",
        "",
        "【精确空间定位修改清单 — 仅修改被标注的区域】",
    ]

    items = (annotations_data or {}).get("annotations") or []
    global_note = ((annotations_data or {}).get("global_note") or "").strip()

    if items:
        for idx, it in enumerate(items, 1):
            kind = it.get("type", "box")
            label = it.get("label") or f"#{idx}"
            note = (it.get("note") or "").strip()
            x = float(it.get("x", 0))
            y = float(it.get("y", 0))
            w = float(it.get("w", 0))
            h = float(it.get("h", 0))
            region = _region_label(x + w / 2, y + h / 2)
            coord = f"归一化位置 x:{x*100:.1f}%~{(x+w)*100:.1f}%, y:{y*100:.1f}%~{(y+h)*100:.1f}%"
            if kind == "box":
                desc = f"- 批注框 {label}（位于画面{region}，{coord}）：{note or '按画布标记优化此区域'}"
            elif kind == "arrow":
                desc = f"- 箭头指引 {label}（位于画面{region}，{coord}）：{note or '按箭头方向调整位置/流向'}"
            elif kind == "brush":
                desc = f"- 自由画笔圈选 {label}（位于画面{region}，{coord}）：{note or '优化此涂画圈选处'}"
            else:
                desc = f"- 标注 {label}（位于画面{region}，{coord}）：{note}"
            lines.append(desc)
    else:
        lines.append("- 请严格参照图片2中用户画出的可视化标注/草图示意，对图片1对应位置执行精准融合重绘。")

    if global_note:
        lines.append(f"- 补充总要求：{global_note}")
    if extra_instruction.strip():
        lines.append(f"- 额外修改说明：{extra_instruction.strip()}")

    lines.extend([
        "",
        "【最高优先级硬约束 — 违反即废稿】",
        "1. 必须彻底清除图片2中的所有辅助标注痕迹（包括批注框、编号圆点 ①②③、指引箭头、手绘涂抹线及批注标签），最终成图必须干净如成品PPT。",
        "2. 图片1中未被框选、未被标注的所有文字、数字、卡片、表格、母版底板、页眉标题与 Logo 必须 100% 保持像素级不变，严禁顺手改写或扰动其他正确内容。",
        "3. 新生成的局部内容必须与图片1原有的中文字体（清晰无衬线黑体）、字号、配色、留白与微阴影无缝融合，高清锐利无错别字。",
        "4. 输出保持 16:9 横版宽屏。",
    ])
    return "\n".join(lines)


def apply_direct_patch(
    session: Path,
    images_dir: Path,
    num: int,
    patch_path: Path,
    note: str = "画布像素直修",
) -> Dict[str, Any]:
    """Backup original and apply full-res canvas direct patch with 0% AI drift."""
    target = images_dir / f"slide-{num:02d}.png"
    bak = backup_slide(images_dir, num)
    shutil.copy2(patch_path, target)
    ver = record_edit(session, images_dir, num, "canvas_direct_patch", note, bak.name, {"patch_file": str(patch_path)})
    return {"ok": True, "version": ver, "backup": bak.name, "image": str(target)}


def apply_ai_edit(
    session: Path,
    images_dir: Path,
    num: int,
    instruction: str = "",
    annotated_path: Optional[Path] = None,
    annotations_data: Optional[Dict[str, Any]] = None,
    args: Optional[argparse.Namespace] = None,
) -> Dict[str, Any]:
    """Run visual-guided or text-only AI edit via /v1/images/edits with automatic backup."""
    target = images_dir / f"slide-{num:02d}.png"
    if not target.is_file():
        raise FileNotFoundError(f"Slide image not found: {target}")

    bak = backup_slide(images_dir, num)
    client = resolve_client(args)

    if annotated_path and annotated_path.is_file():
        prompt = build_canvas_prompt(annotations_data, instruction)
        refs = [bak, annotated_path]
        mode = "canvas_ai_edit"
        summary = (annotations_data or {}).get("summary") or instruction or "画布视觉锚定 AI 精修"
    else:
        if not instruction.strip():
            raise ValueError("需要提供 --instruction 或 --annotated 画布标注图")
        prompt = (
            "【精确局部修改指令】\n"
            "在保持整页版式、配色、字体层级、未提及文字与底板顶底/Logo装饰 100% 像素级不变的前提下，仅执行以下修改：\n"
            f"{instruction.strip()}\n\n"
            "【硬约束】\n"
            "- 严禁重画未提及区域，严禁扰动其他正确中文文字。\n"
            "- 保持 16:9 横版宽屏与高清锐利清晰度。"
        )
        refs = [bak]
        mode = "text_ai_edit"
        summary = instruction.strip()

    t0 = time.time()
    client.edit(prompt, refs, target)
    elapsed = round(time.time() - t0, 1)
    ver = record_edit(
        session,
        images_dir,
        num,
        mode,
        summary,
        bak.name,
        {
            "elapsed_sec": elapsed,
            "annotated": str(annotated_path) if annotated_path else "",
        },
    )
    return {
        "ok": True,
        "version": ver,
        "mode": mode,
        "elapsed_sec": elapsed,
        "backup": bak.name,
        "image": str(target),
        "prompt": prompt,
    }


def list_versions(session: Path, num: int) -> List[Dict[str, Any]]:
    meta = load_meta(session)
    return list(meta.get("slides", {}).get(str(num), {}).get("edits") or [])


def do_rollback(session: Path, images_dir: Path, num: int, to_version: int) -> Dict[str, Any]:
    history = list_versions(session, num)
    if not history:
        raise ValueError(f"slide-{num:02d} 暂无编辑历史，无法回滚")
    if to_version < 1 or to_version > len(history):
        raise ValueError(f"--to-version 必须在 1..{len(history)} 之间（1 = 首次编辑前的原图）")
    backup_name = history[to_version - 1]["backup"]
    backup_path = images_dir / backup_name
    if not backup_path.is_file():
        raise FileNotFoundError(f"备份文件不存在: {backup_path}")
    target = images_dir / f"slide-{num:02d}.png"
    shutil.copy2(backup_path, target)
    return {"ok": True, "restored_from": backup_name, "to_version": to_version}


def main() -> None:
    ap = argparse.ArgumentParser(description="Refine a SlideForge blueprint via Canvas Visual Guide, Direct Patch, or Text")
    ap.add_argument("--session", required=True, help="SlideForge session directory")
    ap.add_argument("--dir", default=None, help="Optional image subdirectory (defaults to blueprints/ -> rendered/ -> images/)")
    ap.add_argument("--slide", type=int, required=True, help="Slide number")
    ap.add_argument("--instruction", default="", help="Natural language edit instruction")
    ap.add_argument("--annotated", default="", help="Annotated canvas PNG path (visual-guided AI edit)")
    ap.add_argument("--annotations-json", default="", help="Structured coordinates/notes JSON from canvas")
    ap.add_argument("--direct-patch", default="", help="Direct patched PNG path (zero AI drift)")
    ap.add_argument("--list-versions", action="store_true")
    ap.add_argument("--rollback", action="store_true")
    ap.add_argument("--to-version", type=int, default=0)
    ap.add_argument("--model", default=None)
    ap.add_argument("--size", default=None)
    ap.add_argument("--timeout", type=int, default=600)
    args = ap.parse_args()

    session = Path(args.session).resolve()
    images_dir = resolve_images_dir(session, args.dir)
    num = args.slide

    if args.list_versions:
        hist = list_versions(session, num)
        if not hist:
            print(f"slide-{num:02d} 暂无编辑历史")
        else:
            for e in hist:
                print(f"  v{e['version']}  [{e.get('mode','')}]  {e.get('at','')}  {e.get('instruction','')[:60]}  bak={e.get('backup','')}")
        return

    if args.rollback:
        res = do_rollback(session, images_dir, num, args.to_version)
        print(f"[ok] slide-{num:02d} 已回滚至 v{res['to_version']} ({res['restored_from']})")
        return

    if args.direct_patch:
        res = apply_direct_patch(session, images_dir, num, Path(args.direct_patch), args.instruction or "画布像素直修")
        print(f"[ok] slide-{num:02d} 像素直修完成 (v{res['version']}, 备份 {res['backup']})")
        return

    ann_data = None
    if args.annotations_json:
        p = Path(args.annotations_json)
        if p.is_file():
            ann_data = json.loads(p.read_text(encoding="utf-8"))

    res = apply_ai_edit(
        session=session,
        images_dir=images_dir,
        num=num,
        instruction=args.instruction,
        annotated_path=Path(args.annotated) if args.annotated else None,
        annotations_data=ann_data,
        args=args,
    )
    print(f"[ok] slide-{num:02d} 精修完成 ({res['mode']}, {res['elapsed_sec']}s, v{res['version']}, 备份 {res['backup']})")


if __name__ == "__main__":
    main()
