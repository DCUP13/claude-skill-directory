#!/usr/bin/env python3
"""Pull still frames from a recording so on-screen facts can be read. Needs only ffmpeg.

  python3 frames.py REC --out DIR 0:12:40 0:37:40 1:03:05 ... [--crop W:H:X:Y] [--sheet]

One PNG per timecode, named by timecode. --sheet also tiles them 2x2 (left to right,
top to bottom) to view more moments per image.
"""
import argparse, subprocess, sys
from pathlib import Path

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("recording", type=Path)
ap.add_argument("times", nargs="+", help="H:MM:SS, MM:SS or seconds")
ap.add_argument("--out", type=Path, required=True)
ap.add_argument("--crop", help="ffmpeg crop W:H:X:Y in source pixels, e.g. only the shared screen")
ap.add_argument("--width", type=int, default=1600)
ap.add_argument("--sheet", action="store_true")
a = ap.parse_args()
if not a.recording.is_file():
    sys.exit(f"error: no such file: {a.recording}")
a.out.mkdir(parents=True, exist_ok=True)
vf = (f"crop={a.crop}," if a.crop else "") + f"scale={a.width}:-2"
made = []
for t in a.times:
    p = a.out / f"{a.recording.stem}_{t.replace(':', '-')}.png"
    p.unlink(missing_ok=True)
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", t, "-i", str(a.recording),
                        "-frames:v", "1", "-vf", vf, str(p)], capture_output=True, text=True, stdin=subprocess.DEVNULL)
    if r.returncode or not p.exists():
        print(f"no frame at {t}: {r.stderr.strip()[-200:] or 'past the end?'}", file=sys.stderr)
        continue
    made.append((t, p))
    print(p)
if a.sheet:
    for i in range(0, len(made), 4):
        g = made[i:i + 4]
        s = a.out / f"{a.recording.stem}_sheet{i // 4 + 1}.png"
        inputs = [x for _, p in g for x in ("-i", str(p))]
        fc = "".join(f"[{k}:v]" for k in range(len(g))) + f"concat=n={len(g)}:v=1,tile=2x2:padding=8"
        subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", fc, "-frames:v", "1", str(s)], check=True)
        print(f"{s}  =  " + " | ".join(t for t, _ in g))
sys.exit(0 if made else 1)
