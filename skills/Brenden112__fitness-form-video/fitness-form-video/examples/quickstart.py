"""Exercise the public pipeline with a moving marker. No footage or TTS required."""
import argparse
import json
import math
from pathlib import Path
import subprocess
import sys

import cv2
import numpy as np

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"


def invoke(name, *args):
    subprocess.run([sys.executable, "-B", SCRIPTS / name, *args], check=True)


def save(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="A new folder for test output")
    dest = parser.parse_args().directory.resolve()
    dest.mkdir(parents=True, exist_ok=False)
    work = dest / "analysis"
    source = dest / "marker.mp4"
    frames = []
    for i in range(121):
        x = round(320 + 180 * math.cos(math.pi * i / 30))
        image = np.full((360, 640, 3), (45, 37, 22), np.uint8)
        cv2.line(image, (140, 180), (500, 180), (94, 84, 56), 2)
        cv2.circle(image, (x, 180), 19, (72, 185, 255), -1, cv2.LINE_AA)
        cv2.circle(image, (x, 180), 8, (45, 37, 22), -1, cv2.LINE_AA)
        frames.append(image.tobytes())
    subprocess.run([
        "ffmpeg", "-v", "error", "-n", "-f", "rawvideo", "-pix_fmt", "bgr24",
        "-s", "640x360", "-r", "30", "-i", "-", "-vf", "setsar=1",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", source,
    ], input=b"".join(frames), check=True)
    invoke("analyze.py", "extract", source, work)
    save(work / "points.json", {
        "keys": {str(i): [[500 if i % 60 == 0 else 140, 180]] for i in range(0, 121, 30)},
        "axis": [-1, 0],
        "reps": [[1, 0, 30, 60], [2, 60, 90, 120]],
    })
    invoke("analyze.py", "measure", work, work / "points.json")
    data = json.loads((work / "metrics.json").read_text(encoding="utf-8"))
    if data["warnings"] or len(data["rows"]) != 2 or any(
        row["total"] != 2 or row["travel"] != 360 for row in data["rows"]
    ):
        raise RuntimeError(f"Unexpected marker metrics: {data}")
    save(work / "plan.json", {
        "title": "轨迹测试 · Synthetic motion",
        "phases": ["向左", "返回"],
        "scenes": [
            {"title": "标记点轨迹", "mode": "plot", "frames": [0, 120], "track": True,
             "seconds": 4, "focus": "每次向左移动 360 像素", "say": "观察标记点的两次往返。"},
            {"title": "节拍演示", "mode": "drill", "frames": [0, 30, 60],
             "tempo": [1, 0.5, 2], "say": "向左一秒，停半秒，两秒返回。"},
        ],
    })
    invoke("produce.py", work, work / "plan.json", "--out", dest / "demo.mp4")


if __name__ == "__main__":
    main()
