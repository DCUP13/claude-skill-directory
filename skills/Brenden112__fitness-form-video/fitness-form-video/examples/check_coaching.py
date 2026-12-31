"""Offline regression test for two views, cached speech, tempo, chapters and GIF."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import wave

import cv2
import numpy as np
from PIL import Image

from quickstart import SCRIPTS, invoke, save

sys.path.insert(0, str(SCRIPTS))
from check import probe
from coach import VOICE, cache_path
from produce import score
from unittest.mock import patch


def check(root):
    subprocess.run([sys.executable, "-B", Path(__file__).with_name("quickstart.py"), root], check=True)
    a, b = root / "analysis", root / "vertical"
    b.mkdir()
    (b / "frames").mkdir()
    save(b / "info.json", dict(n=61, width=240, height=480, offset=0, fps=30))
    for i in range(61):
        dot = np.full((480, 240, 3), 32, np.uint8)
        y = round(np.interp(i, [0, 20, 60], [380, 100, 380]))
        cv2.circle(dot, (120, y), 14, (255, 150, 30), -1)
        cv2.imencode(".jpg", dot)[1].tofile(b / "frames" / f"{i:06}.jpg")
    save(b / "points.json", {
        "keys": {"0": [[120, 380]], "20": [[120, 100]], "60": [[120, 380]]},
        "axis": [0, -1], "reps": [[1, 0, 20, 60]]
    })
    invoke("analyze.py", "measure", b, b / "points.json")

    # A stand-in for the cached WAV/SRT pair. Block any attempt to locate mmx.
    line = "开始。<#0.40#>(breath)放下。"
    wav = cache_path(a, VOICE, line)
    with wave.open(str(wav), "wb") as f:
        f.setparams((1, 2, 32000, 0, "NONE", ""))
        t = np.arange(64000) / 32000
        f.writeframes((5000 * np.sin(2*np.pi*220*t)).astype("<i2").tobytes())
    wav.with_suffix(".srt").write_text(
        "1\n00:00:00,000 --> 00:00:00,500\n开始。\n\n"
        "2\n00:00:01,000 --> 00:00:01,900\n(breath)放下。\n", encoding="utf-8")
    scenes = [
        dict(mode="dual", title="双机位测试", frames=[0, 30, 60], second_frames=[0, 20, 60],
             labels=["水平", "竖直"], say="观察换向", track=True, seconds=1,
             spoken=line, auto_captions=True),
        dict(mode="drill", title="跟练", view=2, frames=[0, 20, 60], say="保持节拍"),
    ]
    plan = dict(title="合成测试", phases=["上举", "还原"], scenes=scenes)
    with patch("coach.command", side_effect=AssertionError("Unexpected network attempt")):
        for rate in [1, 1.25]:
            score(plan, a, "minimax", rate)
            with wave.open(str(a / "mix.wav")) as f:
                f.setpos(scenes[1]["src"]*1600)
                drill = f.readframes(f.getnframes())
            if rate == 1:
                original = drill
                duration = scenes[0]["n"]
            else:
                assert drill == original and scenes[0]["n"] < duration
                assert scenes[0]["timed_captions"][1] == [29, "放下。"]
    for item in scenes:
        if item.get("spoken"):
            item.update(audio=wav.name, srt=wav.with_suffix(".srt").name)
    scenes.insert(1, dict(mode="clip", title="原速", frames=[0, 60], view=2,
                          say="保持原速", focus="竖直运动", points=[], realtime=True))
    scenes.insert(2, dict(mode="muscle", title="图示", frames=[10, 20], art="lateral-raise",
                          say="图示测试", focus="三角肌中束", points=["橙色为斜方肌"]))
    save(a / "two.json", plan)
    video = root / "two.mp4"
    invoke("produce.py", a, a / "two.json", "--second-work", b, "--speech-rate", "1.25", "--out", video)
    info = probe(video)
    assert len(info["chapters"]) == 4
    assert abs(float(info["chapters"][1]["end_time"]) - float(info["chapters"][1]["start_time"]) - 61/30) < .002
    invoke("chapters.py", video, root / "review.html")
    assert (root / "review.html").read_text(encoding="utf-8").count("data-time=") == 4
    invoke("demo_gif.py", video, root / "demo.gif", "--cut", ".2", "1.2", "--cut", "3", "4", "--width", "320")
    with Image.open(root / "demo.gif") as gif:
        assert gif.info["loop"] == 0 and gif.n_frames > 1
    scenes[0]["second_crop"] = [140, 0, 240, 480]
    save(a / "bad.json", plan)
    bad = subprocess.run([sys.executable, "-B", SCRIPTS / "produce.py", a, a / "bad.json",
                          "--second-work", b], capture_output=True)
    assert bad.returncode != 0 and b"Point out of crop" in bad.stderr
    print("Offline coaching checks passed")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as temp:
        check(Path(temp) / "synthetic")
