#!/usr/bin/env python3
"""Zero-dependency macOS PDF & figure toolkit for the paper-reading skill.

Uses native macOS PDFKit / AppKit / CoreGraphics via JXA (`osascript -l JavaScript`)
and `sips` (for SVG -> PNG). Never invokes `sips` or `qlmanage` on `.eps` files
because macOS 14+ removed PostScript support (causing errors or hangs).
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any


JXA_INFO_AND_EXTRACT = r"""
ObjC.import("Foundation");
ObjC.import("PDFKit");

function run(argv) {
  var mode = argv[0];
  var pdfPath = argv[1];
  var pageSpec = argv.length > 2 ? argv[2] : "";

  var url = $.NSURL.fileURLWithPath(pdfPath);
  var doc = $.PDFDocument.alloc.initWithURL(url);
  if (!doc || doc.isNil()) {
    throw new Error("Failed to open PDF: " + pdfPath);
  }

  var pageCount = Number(doc.pageCount);

  if (mode === "info") {
    var attrs = {};
    var rawAttrs = doc.documentAttributes;
    if (rawAttrs && !rawAttrs.isNil()) {
      var unwrapped = ObjC.deepUnwrap(rawAttrs);
      for (var k in unwrapped) {
        if (Object.prototype.hasOwnProperty.call(unwrapped, k)) {
          var v = unwrapped[k];
          if (v !== null && v !== undefined) {
            attrs[k] = String(v);
          }
        }
      }
    }

    var outline = [];
    function walkOutline(node, depth) {
      if (!node || node.isNil() || depth > 3) return;
      var n = Number(node.numberOfChildren);
      for (var i = 0; i < n; i++) {
        var child = node.childAtIndex(i);
        var label = child.label && !child.label.isNil() ? ObjC.unwrap(child.label) : "";
        var pg = null;
        var dest = child.destination;
        if (dest && !dest.isNil() && dest.page && !dest.page.isNil()) {
          pg = Number(doc.indexForPage(dest.page)) + 1;
        }
        if (label) {
          outline.push({ title: label, page: pg, depth: depth });
        }
        if (Number(child.numberOfChildren) > 0 && outline.length < 150) {
          walkOutline(child, depth + 1);
        }
      }
    }
    var root = doc.outlineRoot;
    if (root && !root.isNil()) {
      walkOutline(root, 0);
    }

    var headText = "";
    var headPages = Math.min(2, pageCount);
    for (var p = 0; p < headPages; p++) {
      var pgObj = doc.pageAtIndex(p);
      if (pgObj && !pgObj.isNil()) {
        var s = pgObj.string;
        if (s && !s.isNil()) {
          headText += "\n" + ObjC.unwrap(s);
        }
      }
    }

    return JSON.stringify({
      path: pdfPath,
      page_count: pageCount,
      metadata: attrs,
      outline: outline,
      head_text: headText.slice(0, 8000)
    });
  }

  if (mode === "extract") {
    var indices = JSON.parse(pageSpec);
    var pages = [];
    for (var i = 0; i < indices.length; i++) {
      var pNum = indices[i];
      if (pNum < 1 || pNum > pageCount) continue;
      var page = doc.pageAtIndex(pNum - 1);
      var text = "";
      if (page && !page.isNil()) {
        var ps = page.string;
        if (ps && !ps.isNil()) {
          text = ObjC.unwrap(ps);
        }
      }
      pages.push({ page: pNum, text: text });
    }
    return JSON.stringify({ page_count: pageCount, pages: pages });
  }

  throw new Error("Unknown mode: " + mode);
}
"""


JXA_RENDER_AND_CROP = r"""
ObjC.import("Foundation");
ObjC.import("PDFKit");
ObjC.import("AppKit");
ObjC.import("CoreGraphics");

function renderUprightWhitePage(pdfPath, pageNum, maxDim) {
  var url = $.NSURL.fileURLWithPath(pdfPath);
  var doc = $.PDFDocument.alloc.initWithURL(url);
  if (!doc || doc.isNil()) {
    throw new Error("Failed to open PDF: " + pdfPath);
  }
  var count = Number(doc.pageCount);
  if (pageNum < 1 || pageNum > count) {
    throw new Error("Page " + pageNum + " out of range (1.." + count + ")");
  }
  var page = doc.pageAtIndex(pageNum - 1);
  var box = $.kPDFDisplayBoxCropBox;
  var bounds = page.boundsForBox(box);
  if (bounds.size.width <= 0 || bounds.size.height <= 0) {
    box = $.kPDFDisplayBoxMediaBox;
    bounds = page.boundsForBox(box);
  }
  var rot = ((Number(page.rotation) % 360) + 360) % 360;
  var effW = (rot === 90 || rot === 270) ? bounds.size.height : bounds.size.width;
  var effH = (rot === 90 || rot === 270) ? bounds.size.width : bounds.size.height;

  var scale = maxDim / Math.max(effW, effH);
  var targetW = Math.max(1, Math.round(effW * scale));
  var targetH = Math.max(1, Math.round(effH * scale));

  // PDFPage.thumbnailOfSizeForBox applies page.rotation cleanly and renders upright vector PDF.
  var thumb = page.thumbnailOfSizeForBox($.NSMakeSize(targetW, targetH), box);
  return flattenImageToWhiteBitmap(thumb, targetW, targetH);
}

function flattenImageToWhiteBitmap(nsImg, targetW, targetH) {
  var w = targetW || Math.max(1, Math.round(nsImg.size.width));
  var h = targetH || Math.max(1, Math.round(nsImg.size.height));

  var rep = $.NSBitmapImageRep.alloc.initWithBitmapDataPlanesPixelsWidePixelsHighBitsPerSampleSamplesPerPixelHasAlphaIsPlanarColorSpaceNameBytesPerRowBitsPerPixel(
    null, w, h, 8, 4, true, false, $.NSCalibratedRGBColorSpace, 0, 0
  );
  rep.size = $.NSMakeSize(w, h);

  var ctx = $.NSGraphicsContext.graphicsContextWithBitmapImageRep(rep);
  $.NSGraphicsContext.saveGraphicsState;
  $.NSGraphicsContext.setCurrentContext(ctx);
  ctx.imageInterpolation = $.NSImageInterpolationHigh;

  // Fill opaque pure white background so transparent dark-text figures stay legible in dark themes.
  $.NSColor.whiteColor.setFill;
  $.NSRectFill($.NSMakeRect(0, 0, w, h));

  nsImg.drawInRectFromRectOperationFraction(
    $.NSMakeRect(0, 0, w, h),
    $.NSZeroRect,
    $.NSCompositingOperationSourceOver,
    1.0
  );

  $.NSGraphicsContext.restoreGraphicsState;
  return rep;
}

function drawTopLeftGrid(rep) {
  var w = Number(rep.pixelsWide);
  var h = Number(rep.pixelsHigh);
  var ctx = $.NSGraphicsContext.graphicsContextWithBitmapImageRep(rep);
  $.NSGraphicsContext.saveGraphicsState;
  $.NSGraphicsContext.setCurrentContext(ctx);

  var majorColor = $.NSColor.colorWithCalibratedRedGreenBlueAlpha(0.88, 0.12, 0.12, 0.65);
  var minorColor = $.NSColor.colorWithCalibratedRedGreenBlueAlpha(0.10, 0.40, 0.85, 0.35);
  var bgColor = $.NSColor.colorWithCalibratedRedGreenBlueAlpha(1.0, 1.0, 1.0, 0.85);
  var fontSize = Math.max(14, Math.round(Math.min(w, h) * 0.015));
  var font = $.NSFont.boldSystemFontOfSize(fontSize);
  var textAttrs = $.NSDictionary.dictionaryWithObjectsForKeys(
    $([font, $.NSColor.colorWithCalibratedRedGreenBlueAlpha(0.85, 0.05, 0.05, 0.95)]),
    $([$.NSFontAttributeName, $.NSForegroundColorAttributeName])
  );

  // Note: NSBitmapImageRep NSGraphicsContext has bottom-left origin (y=0 at bottom).
  // We explicitly map top-left normalized y_tl in [0,1] -> y_ns = h * (1 - y_tl)
  // so every label matches top-left CGImageCreateWithImageInRect coordinates identically!
  for (var i = 1; i <= 9; i++) {
    var frac = i / 10.0;
    var label = frac.toFixed(1);
    var isHalf = (i === 5);

    // Vertical line at x = frac * w
    var x = Math.round(frac * w) + 0.5;
    (isHalf ? majorColor : minorColor).setStroke;
    var vPath = $.NSBezierPath.bezierPath;
    vPath.lineWidth = isHalf ? 2.5 : 1.5;
    vPath.moveToPoint($.NSMakePoint(x, 0));
    vPath.lineToPoint($.NSMakePoint(x, h));
    vPath.stroke;

    // Horizontal line at y_tl = frac -> y_ns = h * (1 - frac)
    var yNs = Math.round(h * (1.0 - frac)) + 0.5;
    (isHalf ? majorColor : minorColor).setStroke;
    var hPath = $.NSBezierPath.bezierPath;
    hPath.lineWidth = isHalf ? 2.5 : 1.5;
    hPath.moveToPoint($.NSMakePoint(0, yNs));
    hPath.lineToPoint($.NSMakePoint(w, yNs));
    hPath.stroke;

    // Draw X labels near top & bottom
    var xStr = $(label);
    var xSz = xStr.sizeWithAttributes(textAttrs);
    var topY = h - xSz.height - 6;
    bgColor.setFill;
    $.NSRectFill($.NSMakeRect(x - xSz.width / 2 - 2, topY - 1, xSz.width + 4, xSz.height + 2));
    xStr.drawAtPointWithAttributes($.NSMakePoint(x - xSz.width / 2, topY), textAttrs);

    bgColor.setFill;
    $.NSRectFill($.NSMakeRect(x - xSz.width / 2 - 2, 5, xSz.width + 4, xSz.height + 2));
    xStr.drawAtPointWithAttributes($.NSMakePoint(x - xSz.width / 2, 6), textAttrs);

    // Draw Y (top-left) labels near left & right
    var yStr = $(label);
    var ySz = yStr.sizeWithAttributes(textAttrs);
    bgColor.setFill;
    $.NSRectFill($.NSMakeRect(4, yNs - ySz.height / 2 - 1, ySz.width + 4, ySz.height + 2));
    yStr.drawAtPointWithAttributes($.NSMakePoint(6, yNs - ySz.height / 2), textAttrs);

    bgColor.setFill;
    $.NSRectFill($.NSMakeRect(w - ySz.width - 8, yNs - ySz.height / 2 - 1, ySz.width + 4, ySz.height + 2));
    yStr.drawAtPointWithAttributes($.NSMakePoint(w - ySz.width - 6, yNs - ySz.height / 2), textAttrs);
  }

  $.NSGraphicsContext.restoreGraphicsState;
}

function cropTopLeft(rep, x1, y1, x2, y2) {
  var w = Number(rep.pixelsWide);
  var h = Number(rep.pixelsHigh);
  var px1 = Math.max(0, Math.min(w - 1, Math.round(x1 * w)));
  var py1 = Math.max(0, Math.min(h - 1, Math.round(y1 * h)));
  var px2 = Math.max(px1 + 1, Math.min(w, Math.round(x2 * w)));
  var py2 = Math.max(py1 + 1, Math.min(h, Math.round(y2 * h)));
  var cw = px2 - px1;
  var ch = py2 - py1;

  // CGImageCreateWithImageInRect ALWAYS uses top-left origin (y=0 at top row of pixels).
  var cg = rep.CGImage;
  var rect = $.CGRectMake(px1, py1, cw, ch);
  var croppedCg = $.CGImageCreateWithImageInRect(cg, rect);
  if (!croppedCg) {
    throw new Error("CGImageCreateWithImageInRect returned null");
  }
  return $.NSBitmapImageRep.alloc.initWithCGImage(croppedCg);
}

function writePng(rep, outPath) {
  var png = rep.representationUsingTypeProperties($.NSBitmapImageFileTypePNG, $({}));
  if (!png || png.isNil()) {
    throw new Error("Failed to encode PNG");
  }
  var ok = png.writeToFileAtomically(outPath, true);
  if (!ok) {
    throw new Error("Failed to write PNG: " + outPath);
  }
  return { width: Number(rep.pixelsWide), height: Number(rep.pixelsHigh), out: outPath };
}

function loadBitmapFromImage(imgPath, maxDim) {
  var data = $.NSData.dataWithContentsOfFile(imgPath);
  if (!data || data.isNil()) {
    throw new Error("Failed to read image: " + imgPath);
  }
  var srcRep = $.NSBitmapImageRep.imageRepWithData(data);
  var nsImg = $.NSImage.alloc.initWithData(data);
  if (!nsImg || nsImg.isNil()) {
    throw new Error("Failed to decode image: " + imgPath);
  }
  var w = srcRep && !srcRep.isNil() ? Number(srcRep.pixelsWide) : Math.round(nsImg.size.width);
  var h = srcRep && !srcRep.isNil() ? Number(srcRep.pixelsHigh) : Math.round(nsImg.size.height);
  if (maxDim > 0 && Math.max(w, h) > maxDim) {
    var scale = maxDim / Math.max(w, h);
    w = Math.max(1, Math.round(w * scale));
    h = Math.max(1, Math.round(h * scale));
  }
  return flattenImageToWhiteBitmap(nsImg, w, h);
}

function run(argv) {
  var mode = argv[0];

  if (mode === "render_pdf") {
    var pdfPath = argv[1];
    var pageNum = parseInt(argv[2], 10);
    var maxDim = parseInt(argv[3], 10);
    var withGrid = argv[4] === "1";
    var outPath = argv[5];

    var rep = renderUprightWhitePage(pdfPath, pageNum, maxDim);
    if (withGrid) {
      drawTopLeftGrid(rep);
    }
    var res = writePng(rep, outPath);
    res.page = pageNum;
    res.grid = withGrid;
    return JSON.stringify(res);
  }

  if (mode === "crop_pdf") {
    var pdfPath = argv[1];
    var pageNum = parseInt(argv[2], 10);
    var maxDim = parseInt(argv[3], 10);
    var x1 = parseFloat(argv[4]);
    var y1 = parseFloat(argv[5]);
    var x2 = parseFloat(argv[6]);
    var y2 = parseFloat(argv[7]);
    var outPath = argv[8];

    var rep = renderUprightWhitePage(pdfPath, pageNum, maxDim);
    var cropped = cropTopLeft(rep, x1, y1, x2, y2);
    var res = writePng(cropped, outPath);
    res.page = pageNum;
    res.box = [x1, y1, x2, y2];
    return JSON.stringify(res);
  }

  if (mode === "crop_image") {
    var imgPath = argv[1];
    var x1 = parseFloat(argv[2]);
    var y1 = parseFloat(argv[3]);
    var x2 = parseFloat(argv[4]);
    var y2 = parseFloat(argv[5]);
    var outPath = argv[6];

    var rep = loadBitmapFromImage(imgPath, 0);
    var cropped = cropTopLeft(rep, x1, y1, x2, y2);
    var res = writePng(cropped, outPath);
    res.box = [x1, y1, x2, y2];
    return JSON.stringify(res);
  }

  if (mode === "flatten_image") {
    var imgPath = argv[1];
    var maxDim = parseInt(argv[2], 10);
    var outPath = argv[3];
    var rep = loadBitmapFromImage(imgPath, maxDim);
    return JSON.stringify(writePng(rep, outPath));
  }

  throw new Error("Unknown render mode: " + mode);
}
"""


ARXIV_ID_RE = re.compile(
    r"(?:arXiv\s*:\s*|arxiv\.org/(?:abs|pdf)/)(\d{4}\.\d{4,5}(?:v\d+)?|[a-z\-]+(?:\.[A-Z]{2})?/\d{7}(?:v\d+)?)",
    re.IGNORECASE,
)


def run_jxa(script: str, args: list[str]) -> dict[str, Any]:
    if not shutil.which("osascript"):
        raise RuntimeError(
            "osascript not found; pdf_toolkit.py uses native macOS PDFKit/CoreGraphics. "
            "On Linux/Windows, use your agent's built-in PDF reader or install poppler-utils / PyMuPDF."
        )
    proc = subprocess.run(
        ["osascript", "-l", "JavaScript", "-", *args],
        input=script,
        text=True,
        capture_output=True,
        check=False,
    )
    if proc.returncode != 0:
        err = (proc.stderr or proc.stdout).strip()
        raise RuntimeError(f"JXA execution failed: {err}")
    out = proc.stdout.strip()
    if not out:
        raise RuntimeError(f"JXA returned empty output. stderr={proc.stderr.strip()}")
    return json.loads(out)


def parse_page_spec(spec: str, max_pages: int) -> list[int]:
    spec = spec.strip().lower()
    if spec == "all":
        return list(range(1, max_pages + 1))
    result: list[int] = []
    seen: set[int] = set()
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            lo_s, hi_s = part.split("-", 1)
            lo = int(lo_s.strip())
            hi = int(hi_s.strip()) if hi_s.strip() else max_pages
            if lo < 1 or hi < lo:
                raise ValueError(f"Invalid page range: {part}")
            for p in range(lo, min(hi, max_pages) + 1):
                if p not in seen:
                    seen.add(p)
                    result.append(p)
        else:
            p = int(part)
            if p < 1:
                raise ValueError(f"Invalid page number: {part}")
            if p <= max_pages and p not in seen:
                seen.add(p)
                result.append(p)
    if not result:
        raise ValueError(f"No valid pages in spec '{spec}' (PDF has {max_pages} pages)")
    return result


def parse_box(box_str: str) -> tuple[float, float, float, float]:
    parts = [p.strip() for p in box_str.split(",")]
    if len(parts) != 4:
        raise ValueError("Box must have 4 comma-separated floats: x1,y1,x2,y2 (top-left origin, 0..1)")
    x1, y1, x2, y2 = (float(p) for p in parts)
    if not (0.0 <= x1 < x2 <= 1.0 and 0.0 <= y1 < y2 <= 1.0):
        raise ValueError(
            f"Invalid normalized top-left box ({x1},{y1},{x2},{y2}). "
            "Require 0 <= x1 < x2 <= 1 and 0 <= y1 < y2 <= 1 (x1,y1,x2,y2, NOT x,y,w,h)."
        )
    return x1, y1, x2, y2


def cmd_info(args: argparse.Namespace) -> int:
    pdf_path = str(Path(args.pdf).expanduser().resolve())
    if not os.path.isfile(pdf_path):
        print(json.dumps({"error": f"PDF not found: {pdf_path}"}, ensure_ascii=False), file=sys.stderr)
        return 1
    data = run_jxa(JXA_INFO_AND_EXTRACT, ["info", pdf_path])
    head_text = data.pop("head_text", "")
    arxiv_match = ARXIV_ID_RE.search(head_text) or ARXIV_ID_RE.search(
        json.dumps(data.get("metadata", {}))
    )
    detected_arxiv = None
    if arxiv_match:
        detected_arxiv = re.sub(r"v\d+$", "", arxiv_match.group(1))
    data["detected_arxiv_id"] = detected_arxiv
    data["head_preview"] = head_text.strip()[:500]
    print(json.dumps(data, ensure_ascii=False, indent=2))
    return 0


def cmd_extract(args: argparse.Namespace) -> int:
    pdf_path = str(Path(args.pdf).expanduser().resolve())
    if not os.path.isfile(pdf_path):
        print(f"PDF not found: {pdf_path}", file=sys.stderr)
        return 1
    info = run_jxa(JXA_INFO_AND_EXTRACT, ["info", pdf_path])
    page_count = int(info["page_count"])
    pages = parse_page_spec(args.pages, page_count)
    data = run_jxa(JXA_INFO_AND_EXTRACT, ["extract", pdf_path, json.dumps(pages)])

    chunks = []
    for item in data["pages"]:
        chunks.append(f"=== Page {item['page']} / {page_count} ===\n{item['text'].strip()}\n")
    text = "\n".join(chunks)

    if args.out:
        out_path = Path(args.out).expanduser().resolve()
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(text, encoding="utf-8")
        print(json.dumps({"out": str(out_path), "pages_extracted": len(pages), "chars": len(text)}, ensure_ascii=False))
    else:
        print(text)
    return 0


def cmd_pdf2png(args: argparse.Namespace) -> int:
    src = Path(args.input).expanduser().resolve()
    out = Path(args.out).expanduser().resolve()
    if not src.is_file():
        print(f"Input file not found: {src}", file=sys.stderr)
        return 1

    ext = src.suffix.lower()
    if ext in {".eps", ".ps"}:
        print(
            json.dumps(
                {
                    "status": "needs_pdf_crop",
                    "error": (
                        "EPS/PS is unsupported on macOS 14+ (PostScript removed; sips fails and qlmanage hangs). "
                        "Use Track B instead: render + crop the figure page from the compiled arXiv PDF."
                    ),
                    "input": str(src),
                },
                ensure_ascii=False,
            ),
            file=sys.stderr,
        )
        return 2

    out.parent.mkdir(parents=True, exist_ok=True)

    if ext == ".pdf":
        res = run_jxa(
            JXA_RENDER_AND_CROP,
            ["render_pdf", str(src), str(args.page), str(args.max_dim), "0", str(out)],
        )
        print(json.dumps(res, ensure_ascii=False))
        return 0

    if ext == ".svg":
        if not shutil.which("sips"):
            print("sips not found for SVG conversion", file=sys.stderr)
            return 1
        with tempfile.TemporaryDirectory(prefix="svg2png_") as tmp:
            raw_png = Path(tmp) / "raw.png"
            proc = subprocess.run(
                ["sips", "-s", "format", "png", "-Z", str(args.max_dim), str(src), "--out", str(raw_png)],
                capture_output=True,
                text=True,
                check=False,
            )
            if proc.returncode != 0 or not raw_png.is_file():
                print(
                    json.dumps(
                        {
                            "status": "needs_pdf_crop",
                            "error": f"sips SVG conversion failed: {(proc.stderr or proc.stdout).strip()}",
                        },
                        ensure_ascii=False,
                    ),
                    file=sys.stderr,
                )
                return 2
            res = run_jxa(
                JXA_RENDER_AND_CROP,
                ["flatten_image", str(raw_png), str(args.max_dim), str(out)],
            )
            print(json.dumps(res, ensure_ascii=False))
            return 0

    if ext in {".png", ".jpg", ".jpeg", ".webp", ".tif", ".tiff"}:
        res = run_jxa(
            JXA_RENDER_AND_CROP,
            ["flatten_image", str(src), str(args.max_dim), str(out)],
        )
        print(json.dumps(res, ensure_ascii=False))
        return 0

    print(f"Unsupported figure format '{ext}': {src}", file=sys.stderr)
    return 1


def cmd_render(args: argparse.Namespace) -> int:
    pdf_path = Path(args.pdf).expanduser().resolve()
    out = Path(args.out).expanduser().resolve()
    if not pdf_path.is_file():
        print(f"PDF not found: {pdf_path}", file=sys.stderr)
        return 1
    out.parent.mkdir(parents=True, exist_ok=True)
    res = run_jxa(
        JXA_RENDER_AND_CROP,
        [
            "render_pdf",
            str(pdf_path),
            str(args.page),
            str(args.max_dim),
            "1" if args.grid else "0",
            str(out),
        ],
    )
    print(json.dumps(res, ensure_ascii=False))
    return 0


def cmd_crop(args: argparse.Namespace) -> int:
    x1, y1, x2, y2 = parse_box(args.box)
    out = Path(args.out).expanduser().resolve()
    out.parent.mkdir(parents=True, exist_ok=True)

    if args.pdf:
        pdf_path = Path(args.pdf).expanduser().resolve()
        if not pdf_path.is_file():
            print(f"PDF not found: {pdf_path}", file=sys.stderr)
            return 1
        if args.page is None:
            print("--page is required when cropping from --pdf", file=sys.stderr)
            return 1
        res = run_jxa(
            JXA_RENDER_AND_CROP,
            [
                "crop_pdf",
                str(pdf_path),
                str(args.page),
                str(args.max_dim),
                str(x1),
                str(y1),
                str(x2),
                str(y2),
                str(out),
            ],
        )
        print(json.dumps(res, ensure_ascii=False))
        return 0

    if args.image:
        img_path = Path(args.image).expanduser().resolve()
        if not img_path.is_file():
            print(f"Image not found: {img_path}", file=sys.stderr)
            return 1
        res = run_jxa(
            JXA_RENDER_AND_CROP,
            ["crop_image", str(img_path), str(x1), str(y1), str(x2), str(y2), str(out)],
        )
        print(json.dumps(res, ensure_ascii=False))
        return 0

    print("Must specify either --pdf (with --page) or --image", file=sys.stderr)
    return 1


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="pdf_toolkit.py",
        description="Zero-dependency macOS PDF & figure toolkit (PDFKit/CoreGraphics + sips).",
    )
    sub = p.add_subparsers(dest="command", required=True)

    p_info = sub.add_parser("info", help="Extract PDF page count, metadata, outline TOC, and detect arXiv ID.")
    p_info.add_argument("pdf", help="Path to PDF file")
    p_info.set_defaults(func=cmd_info)

    p_ext = sub.add_parser("extract", help="Extract text from specific page ranges (e.g. 1-5,10).")
    p_ext.add_argument("pdf", help="Path to PDF file")
    p_ext.add_argument("--pages", default="1-5", help="Page spec: e.g. '1-5,10,12-15' or 'all'")
    p_ext.add_argument("--out", help="Optional output text file path")
    p_ext.set_defaults(func=cmd_extract)

    p_p2p = sub.add_parser(
        "pdf2png",
        help="Convert a single-page vector PDF / SVG / raster figure to an opaque white-backed PNG.",
    )
    p_p2p.add_argument("input", help="Source figure file (.pdf/.svg/.png/.jpg); .eps exits 2 (needs_pdf_crop)")
    p_p2p.add_argument("--out", required=True, help="Output PNG path")
    p_p2p.add_argument("--page", type=int, default=1, help="1-based PDF page (default: 1)")
    p_p2p.add_argument("--max-dim", type=int, default=1800, help="Target longest side in px (default: 1800)")
    p_p2p.set_defaults(func=cmd_pdf2png)

    p_ren = sub.add_parser("render", help="Render a PDF page upright on white background, optionally with 0.1 grid.")
    p_ren.add_argument("pdf", help="Path to PDF file")
    p_ren.add_argument("--page", type=int, required=True, help="1-based page number")
    p_ren.add_argument("--out", required=True, help="Output PNG path")
    p_ren.add_argument("--max-dim", type=int, default=2000, help="Target longest side in px (default: 2000)")
    p_ren.add_argument("--grid", action="store_true", help="Overlay 0.1-step top-left coordinate grid for cropping")
    p_ren.set_defaults(func=cmd_render)

    p_crop = sub.add_parser(
        "crop",
        help="Crop a figure using normalized top-left coordinates x1,y1,x2,y2 (0..1).",
    )
    src_grp = p_crop.add_mutually_exclusive_group(required=True)
    src_grp.add_argument("--pdf", help="Source PDF path (renders upright vector at high DPI before cropping)")
    src_grp.add_argument("--image", help="Source raster image path")
    p_crop.add_argument("--page", type=int, help="1-based page number (required with --pdf)")
    p_crop.add_argument(
        "--box",
        required=True,
        help="Normalized top-left box 'x1,y1,x2,y2' with 0 <= x1 < x2 <= 1 and 0 <= y1 < y2 <= 1",
    )
    p_crop.add_argument("--out", required=True, help="Output PNG path")
    p_crop.add_argument("--max-dim", type=int, default=2400, help="Pre-crop PDF render longest side (default: 2400)")
    p_crop.set_defaults(func=cmd_crop)

    return p


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    try:
        return args.func(args)
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
