#!/usr/bin/env python3
"""Local HTML5 Visual Blueprint Canvas Studio for SlideForge (Mode B).

Launches a zero-dependency local web server + frosted-glass interactive slide annotator:
  - Interactive Box Select ①②③, Freehand Brush, Arrows, Eyedropper, Cover Patch, Direct Text, Image Overlay
  - Hero bottom-right "Copy Annotated Image to Clipboard" button so users can paste (Ctrl+V / Cmd+V)
    their marked-up slide directly into any AI Agent chat box (with native OS clipboard fallback!)
  - Optional in-place Visual-Guided AI Blueprint Refinement (/v1/images/edits) & 1s Direct Pixel Patch
  - Built-in Before/After comparison slider & 1-click version rollback
"""

from __future__ import annotations

import argparse
import base64
import json
import platform
import re
import socket
import subprocess
import sys
import threading
import time
import webbrowser
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Dict, List, Optional
from urllib.parse import urlparse

sys.path.insert(0, str(Path(__file__).resolve().parent))
from edit_blueprint import (  # noqa: E402
    apply_ai_edit,
    apply_direct_patch,
    build_canvas_prompt,
    do_rollback,
    list_versions,
    resolve_images_dir,
)
from generate_blueprint import read_image_dims  # noqa: E402

UI_HTML_PATH = Path(__file__).resolve().parent / "canvas_ui.html"


def _decode_data_url(data_url: str) -> bytes:
    if "," in data_url and data_url.startswith("data:"):
        data_url = data_url.split(",", 1)[1]
    return base64.b64decode(data_url)


def _copy_png_to_os_clipboard(png_path: Path) -> Dict[str, Any]:
    """Cross-platform OS clipboard image copy fallback (Windows / macOS / Linux)."""
    system = platform.system().lower()
    p_str = str(png_path.resolve())
    try:
        if system == "windows":
            ps = (
                "Add-Type -AssemblyName System.Windows.Forms; "
                "Add-Type -AssemblyName System.Drawing; "
                f"$img = [System.Drawing.Image]::FromFile('{p_str.replace(chr(39), chr(39)*2)}'); "
                "[System.Windows.Forms.Clipboard]::SetImage($img); "
                "$img.Dispose();"
            )
            r = subprocess.run(
                ["powershell", "-NoProfile", "-STA", "-Command", ps],
                capture_output=True,
                text=True,
                timeout=12,
            )
            if r.returncode != 0:
                return {"ok": False, "error": (r.stderr or r.stdout or "PowerShell clipboard failed").strip()}
            return {"ok": True, "backend": "windows-powershell"}

        if system == "darwin":
            script = f'set the clipboard to (read (POSIX file "{p_str}") as «class PNGf»)'
            r = subprocess.run(["osascript", "-e", script], capture_output=True, text=True, timeout=12)
            if r.returncode != 0:
                return {"ok": False, "error": (r.stderr or "osascript clipboard failed").strip()}
            return {"ok": True, "backend": "macos-osascript"}

        # Linux: try wl-copy (Wayland) then xclip (X11)
        for cmd in (["wl-copy", "--type", "image/png"], ["xclip", "-selection", "clipboard", "-t", "image/png", "-i"]):
            try:
                r = subprocess.run(cmd, input=png_path.read_bytes(), capture_output=True, timeout=10)
                if r.returncode == 0:
                    return {"ok": True, "backend": cmd[0]}
            except FileNotFoundError:
                continue
        return {"ok": False, "error": "No clipboard tool found (install xclip or wl-copy)"}
    except Exception as e:
        return {"ok": False, "error": str(e)}


def _discover_slides(session: Path, images_dir: Path) -> List[Dict[str, Any]]:
    titles: Dict[int, str] = {}
    for man_name in ("blueprint_manifest.json", "prompts_manifest.json"):
        man_path = session / man_name
        if man_path.is_file():
            try:
                for s in json.loads(man_path.read_text(encoding="utf-8")).get("slides") or []:
                    titles[int(s["number"])] = str(s.get("title") or "")
                break
            except Exception:
                pass

    slides: List[Dict[str, Any]] = []
    if images_dir.is_dir():
        for p in sorted(images_dir.glob("slide-*.png")):
            m = re.fullmatch(r"slide-(\d+)", p.stem)
            if not m:
                continue
            num = int(m.group(1))
            w, h = read_image_dims(p)
            slides.append({
                "number": num,
                "name": p.name,
                "title": titles.get(num) or f"第 {num} 页",
                "width": w or 1920,
                "height": h or 1080,
                "history": list_versions(session, num),
            })
    slides.sort(key=lambda x: x["number"])
    return slides


def _pick_free_port(preferred: int = 8765) -> int:
    for port in [preferred, 0]:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            try:
                s.bind(("127.0.0.1", port))
                return int(s.getsockname()[1])
            except OSError:
                continue
    return 8765


def make_handler(session: Path, images_dir: Path, initial_slide: int):
    class CanvasHandler(BaseHTTPRequestHandler):
        def log_message(self, fmt: str, *args: Any) -> None:
            sys.stderr.write(f"[slideforge-canvas] {fmt % args}\n")

        def _send_json(self, obj: Dict[str, Any], status: int = 200) -> None:
            raw = json.dumps(obj, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(raw)

        def _send_file(self, path: Path, content_type: str) -> None:
            if not path.is_file():
                self.send_error(HTTPStatus.NOT_FOUND, "File not found")
                return
            raw = path.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(raw)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(raw)

        def _read_json(self) -> Dict[str, Any]:
            length = int(self.headers.get("Content-Length", "0"))
            body = self.rfile.read(length) if length > 0 else b"{}"
            return json.loads(body.decode("utf-8"))

        def do_GET(self) -> None:
            parsed = urlparse(self.path)
            path = parsed.path

            if path == "/" or path == "/index.html":
                self._send_file(UI_HTML_PATH, "text/html; charset=utf-8")
                return

            if path == "/api/health":
                self._send_json({"ok": True, "session": str(session.resolve()), "images_dir": str(images_dir.resolve())})
                return

            if path == "/api/slides":
                slides = _discover_slides(session, images_dir)
                self._send_json({
                    "ok": True,
                    "session": str(session.resolve()),
                    "session_name": session.name,
                    "images_dir_name": images_dir.name,
                    "initial_slide": initial_slide,
                    "slides": slides,
                })
                return

            m_img = re.fullmatch(r"/api/image/(\d+)", path)
            if m_img:
                num = int(m_img.group(1))
                self._send_file(images_dir / f"slide-{num:02d}.png", "image/png")
                return

            m_bak = re.fullmatch(r"/api/backup/([A-Za-z0-9_.\-]+)", path)
            if m_bak:
                fname = m_bak.group(1)
                if "/" in fname or "\\" in fname or ".." in fname:
                    self.send_error(HTTPStatus.BAD_REQUEST, "Invalid filename")
                    return
                self._send_file(images_dir / fname, "image/png")
                return

            self.send_error(HTTPStatus.NOT_FOUND, "Not found")

        def do_POST(self) -> None:
            parsed = urlparse(self.path)
            path = parsed.path
            try:
                data = self._read_json()
            except Exception as e:
                self._send_json({"ok": False, "error": f"Invalid JSON: {e}"}, 400)
                return

            try:
                if path == "/api/copy-clipboard":
                    num = int(data["slide"])
                    raw = _decode_data_url(data["annotated_b64"])
                    annotations = data.get("annotations") or []
                    global_note = str(data.get("global_note") or "").strip()
                    need_os_clip = bool(data.get("os_clipboard", False))

                    edits_dir = session / "canvas_edits"
                    edits_dir.mkdir(parents=True, exist_ok=True)
                    ts = time.strftime("%Y%m%d_%H%M%S")
                    ann_img = edits_dir / f"slide-{num:02d}_annotated_{ts}.png"
                    ann_json = edits_dir / f"slide-{num:02d}_annotations_{ts}.json"
                    ann_img.write_bytes(raw)

                    summary_parts = [
                        f"{it.get('label', '')}: {it.get('note', '').strip()}"
                        for it in annotations
                        if (it.get("note") or "").strip()
                    ]
                    if global_note:
                        summary_parts.append(global_note)
                    summary = "；".join(summary_parts) or "画布可视化标注修改"

                    payload = {
                        "slide": num,
                        "created_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
                        "annotated_image": str(ann_img.resolve()),
                        "global_note": global_note,
                        "summary": summary,
                        "annotations": annotations,
                    }
                    ann_json.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
                    prompt_preview = build_canvas_prompt(payload)

                    clip_res = _copy_png_to_os_clipboard(ann_img) if need_os_clip else {"ok": True, "backend": "browser"}
                    self._send_json({
                        "ok": True,
                        "clipboard_ok": bool(clip_res.get("ok")),
                        "clipboard_backend": clip_res.get("backend", ""),
                        "clipboard_error": clip_res.get("error", ""),
                        "annotated_path": str(ann_img.resolve()),
                        "json_path": str(ann_json.resolve()),
                        "prompt_preview": prompt_preview,
                    })
                    return

                if path == "/api/save-direct":
                    num = int(data["slide"])
                    raw = _decode_data_url(data["image_b64"])
                    note = str(data.get("note") or "画布像素直修（零漂移）").strip()
                    edits_dir = session / "canvas_edits"
                    edits_dir.mkdir(parents=True, exist_ok=True)
                    ts = time.strftime("%Y%m%d_%H%M%S")
                    patch_path = edits_dir / f"slide-{num:02d}_patch_{ts}.png"
                    patch_path.write_bytes(raw)
                    res = apply_direct_patch(session, images_dir, num, patch_path, note)
                    res["history"] = list_versions(session, num)
                    self._send_json(res)
                    return

                if path == "/api/save-annotated":
                    num = int(data["slide"])
                    raw = _decode_data_url(data["annotated_b64"])
                    annotations = data.get("annotations") or []
                    global_note = str(data.get("global_note") or "").strip()
                    run_ai = bool(data.get("run_ai", False))

                    edits_dir = session / "canvas_edits"
                    edits_dir.mkdir(parents=True, exist_ok=True)
                    ts = time.strftime("%Y%m%d_%H%M%S")
                    ann_img = edits_dir / f"slide-{num:02d}_annotated_{ts}.png"
                    ann_json = edits_dir / f"slide-{num:02d}_annotations_{ts}.json"
                    ann_img.write_bytes(raw)

                    summary_parts = [
                        f"{it.get('label', '')}: {it.get('note', '').strip()}"
                        for it in annotations
                        if (it.get("note") or "").strip()
                    ]
                    if global_note:
                        summary_parts.append(global_note)
                    summary = "；".join(summary_parts) or "画布视觉标注精修"

                    payload = {
                        "slide": num,
                        "created_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
                        "annotated_image": str(ann_img.resolve()),
                        "global_note": global_note,
                        "summary": summary,
                        "annotations": annotations,
                    }
                    ann_json.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
                    prompt_preview = build_canvas_prompt(payload)

                    if not run_ai:
                        self._send_json({
                            "ok": True,
                            "mode": "saved_only",
                            "annotated_path": str(ann_img.resolve()),
                            "json_path": str(ann_json.resolve()),
                            "prompt_preview": prompt_preview,
                        })
                        return

                    res = apply_ai_edit(
                        session=session,
                        images_dir=images_dir,
                        num=num,
                        annotated_path=ann_img,
                        annotations_data=payload,
                    )
                    res["annotated_path"] = str(ann_img.resolve())
                    res["json_path"] = str(ann_json.resolve())
                    res["history"] = list_versions(session, num)
                    self._send_json(res)
                    return

                if path == "/api/rollback":
                    num = int(data["slide"])
                    to_ver = int(data["to_version"])
                    res = do_rollback(session, images_dir, num, to_ver)
                    res["history"] = list_versions(session, num)
                    self._send_json(res)
                    return

                self._send_json({"ok": False, "error": f"Unknown endpoint: {path}"}, 404)
            except Exception as e:
                self._send_json({"ok": False, "error": str(e)}, 500)

    return CanvasHandler


def main() -> None:
    ap = argparse.ArgumentParser(description="Launch SlideForge Visual Blueprint Canvas Studio")
    ap.add_argument("--session", required=True, help="SlideForge session directory (containing blueprints/, rendered/, or slide-*.png)")
    ap.add_argument("--dir", default=None, help="Optional image subdirectory override")
    ap.add_argument("--slide", type=int, default=1, help="Initial slide number to open")
    ap.add_argument("--port", type=int, default=8765, help="Local HTTP port (auto-fallback if busy)")
    ap.add_argument("--no-open", action="store_true", help="Do not auto-open system browser")
    args = ap.parse_args()

    session = Path(args.session).resolve()
    images_dir = resolve_images_dir(session, args.dir)
    if not UI_HTML_PATH.is_file():
        raise SystemExit(f"UI template missing: {UI_HTML_PATH}")

    port = _pick_free_port(args.port)
    server = ThreadingHTTPServer(("127.0.0.1", port), make_handler(session, images_dir, args.slide))
    url = f"http://127.0.0.1:{port}/"
    print(f"[slideforge-canvas] Running at {url}", flush=True)
    print(f"[slideforge-canvas] Session: {session}", flush=True)
    print(f"[slideforge-canvas] Images:  {images_dir}", flush=True)
    print("[slideforge-canvas] Press Ctrl+C to stop.", flush=True)

    if not args.no_open:
        threading.Timer(0.4, lambda: webbrowser.open(url)).start()

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[slideforge-canvas] Stopped.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
