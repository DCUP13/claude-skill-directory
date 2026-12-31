"""Extract local OCR observations, not a finished slide plan."""

import argparse
import hashlib
import json
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageOps


def scan(path, engine):
    raw = path.read_bytes()
    image = ImageOps.exif_transpose(Image.open(path)).convert("RGBA")
    opaque = Image.new("RGBA", image.size, "white")
    opaque.alpha_composite(image)
    rgb = np.asarray(opaque.convert("RGB"))
    h, w = rgb.shape[:2]
    result = {
        "file": path.name,
        "sha256": hashlib.sha256(raw).hexdigest(),
        "width": w,
        "height": h,
        "lines": [],
    }
    if engine is None:
        return result
    k = min(1.45, 2300 / max(w, h))
    src = cv2.resize(
        cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR),
        None,
        fx=k,
        fy=k,
        interpolation=cv2.INTER_CUBIC if k > 1 else cv2.INTER_AREA,
    )
    observations, _ = engine(src, use_cls=False, max_side_len=2500)
    for n, (poly, s, score) in enumerate(observations or [], 1):
        p = np.asarray(poly) / k
        x, y = np.maximum(p.min(axis=0).round().astype(int), 0)
        r, b = np.minimum(p.max(axis=0).round().astype(int), [w, h])
        if r <= x or b <= y:
            continue
        sample = rgb[y:b, x:r].reshape(-1, 3)
        ink = sample.mean(axis=1)
        order = ink.argsort()

        def color(a):
            return "#%02x%02x%02x" % tuple(np.median(a, axis=0).astype(int))

        band = max(1, len(sample) // 9)
        result["lines"].append(
            dict(
                id=f"L{n:03}",
                text=s,
                score=round(float(score), 3),
                box=[int(x), int(y), int(r - x), int(b - y)],
                dark=color(sample[order[:band]]),
                light=color(sample[order[-band:]]),
            )
        )
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("images", nargs="+", type=Path)
    parser.add_argument("-o", type=Path, required=True)
    parser.add_argument("--no-ocr", action="store_true")
    args = parser.parse_args()
    engine = None
    if not args.no_ocr:
        from rapidocr_onnxruntime import RapidOCR

        engine = RapidOCR(intra_op_num_threads=3, inter_op_num_threads=1)
    data = [scan(p, engine) for p in args.images]
    with args.o.open("x", encoding="utf-8") as stream:
        json.dump(data, stream, ensure_ascii=False, indent=2)
