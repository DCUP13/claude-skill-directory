"""Export a silent, looping GIF from selected portions of a finished review."""
import argparse
import math
from pathlib import Path
import tempfile

from PIL import Image
from check import probe, run


def export(source, output, cuts, width=832, fps=10):
    source = Path(source).resolve(strict=True)
    output = Path(output).resolve()
    if output.exists() or output.suffix.lower() != ".gif":
        raise ValueError("Choose a new .gif output path")
    duration = float(probe(source)["format"]["duration"])
    cuts = cuts or [(0, min(20, duration))]
    if not 160 <= width <= 1920 or not 2 <= fps <= 25:
        raise ValueError("Width must be 160–1920 and fps 2–25")
    if any(not (0 <= a < b <= duration + .001 and b-a >= 1/fps) for a, b in cuts):
        raise ValueError("Each cut needs a full frame and must lie inside the film")
    expected = sum(b-a for a,b in cuts)
    if not math.isfinite(expected) or expected > 60:
        raise ValueError("Choose at most 60 seconds of highlights")
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        folder = Path(tmp)
        # Seek each clip before decoding, then stream through one shared palette in two passes.
        args = []
        filters = []
        for i, (a, b) in enumerate(cuts):
            args.extend(["-ss", a, "-t", b-a, "-i", source])
            filters.append(f"[{i}:v]setpts=PTS-STARTPTS,fps={fps},scale={width}:-2:flags=lanczos[v{i}]")
        graph = ";".join(filters) + ";" + "".join(f"[v{i}]" for i in range(len(cuts)))
        graph += f"concat=n={len(cuts)}:v=1:a=0"
        pal = folder / "palette.png"
        gif = folder / "proof.gif"
        run(*args, "-filter_complex", graph + ",palettegen", "-frames:v", 1, pal)
        run(*args, "-i", pal, "-filter_complex", graph + f"[clips];[clips][{len(cuts)}:v]"
            "paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle", "-loop", 0, gif)
        with Image.open(gif) as im:
            if im.info.get("loop") != 0 or im.width != width:
                raise ValueError("Invalid GIF format")
            seconds = 0
            for i in range(im.n_frames):
                im.seek(i)
                im.load()
                seconds += im.info["duration"] / 1000
            if abs(seconds - expected) > (len(cuts)+1)/fps + .05:
                raise ValueError("Check GIF duration")
        if output.exists():
            raise FileExistsError(output)
        gif.rename(output)
    print(output, round(seconds, 2), "seconds")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--cut", nargs=2, type=float, action="append", metavar=("START", "END"),
                        help="Seconds in the finished film. Repeat for more highlights.")
    parser.add_argument("--width", type=int, default=832)
    parser.add_argument("--fps", type=int, default=10)
    args = parser.parse_args()
    export(args.source, args.output, args.cut, args.width, args.fps)
