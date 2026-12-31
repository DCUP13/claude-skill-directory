"""Opt-in MiniMax narration. Keep the original WAV and timing marks for local edits."""
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

MODEL = "speech-2.8-hd"
VOICE = "male-qn-badao-jingpin"


def command():
    # Avoid passing arbitrary text, file names or account details through cmd.exe.
    mmx = shutil.which("mmx")
    if mmx:
        path = Path(mmx).resolve()
        if path.suffix.lower() not in (".cmd", ".bat", ".ps1"):
            return [str(path)]
        cli = path.parent / "node_modules/mmx-cli/dist/mmx.mjs"
        if cli.is_file() and shutil.which("node"):
            return ["node", str(cli)]
    raise RuntimeError("Configure the MiniMax mmx CLI on PATH. For npm on Windows use mmx-cli and Node.")


def cache_path(work, voice, text):
    data = json.dumps([MODEL, voice, text], ensure_ascii=False).encode()
    return work / ("mmx-" + hashlib.sha256(data).hexdigest()[:24] + ".wav")


def synthesize(work, voice, text):
    dest = cache_path(work, voice, text)
    if dest.is_file():
        return dest
    if not text.strip() or not re.fullmatch(r"[\w][\w ().-]*", voice):
        raise ValueError("Invalid voice ID or empty narration")
    # Use a clean directory so private workout media cannot be picked up as inputs.
    with tempfile.TemporaryDirectory(dir=work) as tmp:
        root = Path(tmp)
        (root / "line.txt").write_text(text, encoding="utf-8")
        args = command() + [
            "speech", "synthesize", "--non-interactive", "--model", MODEL,
            "--voice", voice, "--text-file", "line.txt", "--format", "wav",
            "--subtitles", "--out", "line.wav", "--timeout", "120",
        ]
        result = subprocess.run(args, cwd=root, capture_output=True, timeout=145)
        wav = root / "line.wav"
        if result.returncode or not wav.is_file() or wav.stat().st_size < 100:
            raise RuntimeError("MiniMax synthesis failed. Check mmx auth, quota and voice. No automatic retries.")
        subprocess.run(["ffmpeg", "-v", "error", "-xerror", "-i", wav,
                        "-f", "null", "-"], check=True)
        subs = root / "line.srt"
        if subs.exists():
            subs.replace(dest.with_suffix(".srt"))
        wav.replace(dest)
    return dest


def caption_frames(srt, rate, lead=8000):
    """Convert start times to the output's 30 fps timeline, including mixer lead-in."""
    result = []
    for block in re.split(r"\n\s*\n", srt.read_text(encoding="utf-8-sig").strip()):
        _, span, text = block.split("\n", 2)
        h, m, s = span.split(" --> ")[0].replace(",", ".").split(":")
        seconds = 3600 * int(h) + 60 * int(m) + float(s)
        text = re.sub(r"<#[\d.]+#>|\([a-z-]+\)", "", text).replace("\n", "").strip()
        if text:
            result.append([round(30 * (seconds / rate + lead / 48000)), text])
    if not result:
        raise ValueError("No usable subtitles in " + srt.name)
    return result
