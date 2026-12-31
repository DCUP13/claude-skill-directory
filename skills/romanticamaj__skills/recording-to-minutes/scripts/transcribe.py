#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10,<3.13"
# dependencies = [
#   "mlx-whisper==0.4.3; sys_platform == 'darwin' and platform_machine == 'arm64'",
#   "faster-whisper>=1.1; sys_platform != 'darwin' or platform_machine != 'arm64'",
#   "opencc-python-reimplemented==0.1.7",
# ]
# ///
"""Recording(s) -> transcript (.txt) + one subtitle file (.srt) per recording. Runs locally.

  uv run transcribe.py REC [REC ...] --out DIR --name "20260105 Weekly" [--glossary g.txt]

Speech recognition is cached in DIR/.transcribe-cache, so re-running after a glossary
edit takes seconds. Several recordings = parts of one meeting, in the order given.
"""
import argparse, hashlib, json, re, shutil, subprocess, sys
from pathlib import Path

MLX_MODEL = "mlx-community/whisper-large-v3-turbo"
FW_MODEL = "large-v3-turbo"
# Phrases Whisper invents over silence or music (learned from video subtitles).
JUNK = re.compile(r"點贊|点赞|請不吝|请不吝|訂閱.{0,12}(轉發|打賞)|订阅.{0,12}(转发|打赏)|明鏡與點點|明镜与点点|"
                  r"字幕由|字幕志願者|字幕志愿者|Amara\.org|Thanks for watching|Subtitles by", re.I)


def die(msg):
    sys.exit(f"error: {msg}")


def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode:
        die(f"{cmd[0]} failed: {p.stderr.strip()[-600:]}")
    return p


def audio_streams(path):
    out = run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries",
               "stream=index", "-of", "csv=p=0", str(path)]).stdout
    return len(out.split())


def to_wav(src, wav, track):
    n = audio_streams(src)
    if not n:
        die(f"{src.name} has no audio track")
    if track == "mix" and n > 1:
        sel = ["-filter_complex", "".join(f"[0:a:{i}]" for i in range(n)) + f"amix=inputs={n}:normalize=0[a]", "-map", "[a]"]
    else:
        i = 0 if track == "mix" else int(track)
        if i >= n:
            die(f"{src.name} has {n} audio track(s); --track {i} does not exist")
        sel = ["-map", f"0:a:{i}"]
        if n > 1:
            print(f"note: {src.name} has {n} audio tracks, using #{i}. If a voice is missing, use --track mix")
    # first_pts=0 keeps subtitles in sync when the audio track starts late or has gaps
    af = ["-af", "aresample=async=1:first_pts=0"] if sel[0] == "-map" else []
    run(["ffmpeg", "-v", "error", "-y", "-i", str(src), *sel, *af, "-vn", "-ac", "1", "-ar", "16000", str(wav)])
    vol = run(["ffmpeg", "-hide_banner", "-i", str(wav), "-af", "volumedetect", "-f", "null", "-"]).stderr
    mean = float(re.search(r"mean_volume: (-?[\d.]+|-inf)", vol).group(1))
    if mean < -80:
        die(f"{src.name}: the selected audio is silent ({n} track(s) in the file); try another --track or mix")
    if mean < -50:
        print(f"WARNING: {src.name} is nearly silent (mean {mean} dB): wrong audio track?")
    return wav.stat().st_size / 32000  # 16 kHz, 16-bit mono


def recognise(wav, lang, model):
    lang = None if lang == "auto" else lang
    # Feeding earlier text back in makes long recordings fall into repetition loops; keep it off.
    try:
        import mlx_whisper
    except ImportError:
        from faster_whisper import WhisperModel
        segs, info = WhisperModel(model or FW_MODEL, compute_type="auto").transcribe(
            str(wav), language=lang, condition_on_previous_text=False)
        return {"language": info.language, "segments": [{"start": s.start, "end": s.end, "text": s.text} for s in segs]}
    r = mlx_whisper.transcribe(str(wav), path_or_hf_repo=model or MLX_MODEL, language=lang,
                               condition_on_previous_text=False, verbose=None)
    return {"language": r["language"],
            "segments": [{k: s[k] for k in ("start", "end", "text")} for s in r["segments"]]}


def load_glossary(path):
    rules = []
    for n, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if "=>" not in line:
            die(f"{path}:{n}: expected 'wrong => right'")
        a, b = (x.strip() for x in line.split("=>", 1))
        if a.startswith("re:"):
            pat, rep = a[3:].strip(), b
        else:
            # \b treats Chinese characters as letters, so guard Latin words explicitly
            pat = re.escape(a)
            if re.match(r"[A-Za-z0-9]", a): pat = r"(?<![A-Za-z0-9])" + pat
            if re.search(r"[A-Za-z0-9]$", a): pat += r"(?![A-Za-z0-9])"
            rep = b.replace("\\", r"\\")
        try:
            rules.append((re.compile(pat), rep))
        except re.error as e:
            die(f"{path}:{n}: bad regex: {e}")
    return rules


def make_cleaner(lang, zh, rules):
    conv = lambda t: t
    if lang == "zh" and zh != "none":
        from opencc import OpenCC
        cc = OpenCC(zh)
        # s2twp turns 导入 (adopt) into 匯入 (import a file); keep the more general word
        conv = lambda t: "導入".join(cc.convert(p) for p in re.split("导入|導入", t)) if zh.startswith("s2tw") else cc.convert(t)

    def clean(t):
        t = conv(t.strip())
        for pat, rep in rules:
            t = pat.sub(rep, t)
        return t.strip()
    return clean


def tidy(segments, clean):
    out, dropped, last, rep = [], [], None, 0
    for s in segments:
        raw = s["text"].strip()
        if not raw:
            continue
        rep = rep + 1 if raw == last else 0
        last = raw
        if JUNK.search(raw) or rep >= 3:
            dropped.append((s["start"], raw))
            continue
        t = clean(raw)
        if t:
            out.append((s["start"], max(s["end"], s["start"] + 0.1), t))
    return out, dropped


def ts(x, sep=","):
    ms = round(x * 1000)
    return f"{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02}{sep}{ms%1000:03}"


def srt(segs):
    out = []
    for i, (a, b, t) in enumerate(segs):
        if i + 1 < len(segs):
            b = min(b, max(segs[i + 1][0], a + 0.1))
        out.append(f"{i+1}\n{ts(a)} --> {ts(b)}\n{t}\n")
    return "\n".join(out)


def paragraphs(segs, cjk, span=45, gap=4):
    """Join segments into ~45 s paragraphs; a pause longer than 4 s also starts a new one."""
    paras, buf, start, prev = [], [], 0, 0
    for a, b, t in segs + [(float("inf"), 0, "")]:
        if buf and (a - start >= span or a - prev > gap):
            text = re.sub(r"([，。？！、,.?!])，", r"\1", "，".join(buf)) if cjk else " ".join(buf)
            paras.append(f"[{ts(start)[:8]}] {text}")
            buf = []
        if not buf:
            start = a
        buf.append(t.strip(" ，") if cjk else t)
        prev = b
    return paras


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("recordings", nargs="+", type=Path)
    ap.add_argument("--out", type=Path, required=True, help="output folder")
    ap.add_argument("--name", required=True, help="base name of the output files, also the transcript title")
    ap.add_argument("--lang", default="zh", help="spoken language code, or auto (default: zh)")
    ap.add_argument("--zh", default="s2twp", help="OpenCC conversion for Chinese: s2twp = Taiwan (default), t2s = Simplified, none")
    ap.add_argument("--glossary", help="correction file, one 'wrong => right' per line")
    ap.add_argument("--track", default="0", help="audio track number, or mix (default: 0)")
    ap.add_argument("--model", help="override the Whisper model")
    ap.add_argument("--force", action="store_true", help="overwrite existing outputs")
    a = ap.parse_args()

    for tool in ("ffmpeg", "ffprobe"):
        if not shutil.which(tool):
            die(f"{tool} not found (macOS: brew install ffmpeg)")
    if a.track != "mix" and not a.track.isdigit():
        die("--track takes a number or 'mix'")
    for r in a.recordings:
        if not r.is_file():
            die(f"no such file: {r}")
    many = len(a.recordings) > 1
    txt = a.out / f"{a.name}_transcript.txt"
    srts = [a.out / (f"{a.name}_part{i}.srt" if many else f"{a.name}.srt") for i in range(1, len(a.recordings) + 1)]
    existing = [str(p) for p in [txt, *srts] if p.exists()]
    if existing and not a.force:
        die("already exists (use --force to overwrite): " + ", ".join(existing))
    rules = load_glossary(a.glossary) if a.glossary else []
    cache = a.out / ".transcribe-cache"
    cache.mkdir(parents=True, exist_ok=True)

    body = []
    for i, (rec, srt_path) in enumerate(zip(a.recordings, srts), 1):
        st = rec.stat()
        key = hashlib.sha1(f"{rec.resolve()}|{st.st_size}|{st.st_mtime_ns}|{a.lang}|{a.track}|{a.model}".encode()).hexdigest()[:16]
        cj = cache / f"{key}.json"
        if cj.exists():
            data = json.loads(cj.read_text(encoding="utf-8"))
            print(f"[{i}/{len(a.recordings)}] {rec.name}: using cached recognition")
        else:
            print(f"[{i}/{len(a.recordings)}] {rec.name}: transcribing ...", flush=True)
            wav = cache / f"{key}.wav"
            try:
                length = to_wav(rec, wav, a.track)
                data = recognise(wav, a.lang, a.model)
                # Whisper pads the last window and may time text past the end of the audio
                data["segments"] = [dict(s, end=min(s["end"], length)) for s in data["segments"] if s["start"] < length]
            finally:
                wav.unlink(missing_ok=True)
            cj.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        segs, dropped = tidy(data["segments"], make_cleaner(data["language"], a.zh, rules))
        if not segs:
            die(f"no speech found in {rec.name}; check --track and --lang")
        srt_path.write_text(srt(segs), encoding="utf-8")
        if many:
            body += [f"## Part {i}: {rec.name}", ""]
        for p in paragraphs(segs, data["language"] in ("zh", "ja", "yue")):
            body += [p, ""]
        print(f"    {len(segs)} segments, ends {ts(segs[-1][1])[:8]} -> {srt_path}")
        for t, raw in dropped:
            print(f"    dropped {ts(t)[:8]} {raw[:60]}")
    head = [f"# {a.name}", "", "- Source: " + ", ".join(r.name for r in a.recordings),
            "- Machine transcript (Whisper large-v3-turbo). No speaker labels; not proofread line by line."]
    if many:
        head.append("- Timecodes restart at 00:00:00 in each part.")
    txt.write_text("\n".join(head + [""] + body), encoding="utf-8")
    print(f"transcript -> {txt}")


if __name__ == "__main__":
    main()
