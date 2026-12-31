"""Render a reviewed rear-view dumbbell lateral raise as a local 3D anatomy film."""

import argparse
import base64
import json
import os
import subprocess
import sys
from contextlib import contextmanager
from functools import lru_cache
from html import escape
from pathlib import Path
from tempfile import TemporaryDirectory

import cv2 as cv
import numpy as np
from analyze import load, read, write
from check import probe, run
from PIL import Image, ImageDraw, ImageFont

ASSETS = Path(__file__).resolve().parent.parent / "assets" / "shoulder3d"
OUT_NAMES = (
    "shoulder-model.mp4",
    "shoulder-comparison.mp4",
    "shoulder-detail.mp4",
    "shoulder-observer.html",
)
DETAIL_VIEW = (-0.61, -0.15, 0.53, -0.185, 0.473)
POINTS = (
    "shoulder_left",
    "shoulder_right",
    "elbow_left",
    "elbow_right",
    "hip_left",
    "hip_right",
)


def reviewed_pose(work, annotation):
    from scipy.interpolate import PchipInterpolator

    info = load(work / "info.json")
    cfg = load(annotation)
    if info.get("fps") != 30 or cfg.get("view") != "back":
        raise ValueError("Use a rear-view recording extracted at 30 fps.")
    keys = sorted((int(key), points) for key, points in cfg["keys"].items())
    times = np.array([key for key, _ in keys])
    if (
        len(times) < 3
        or times[0] < 0
        or times[-1] >= info["n"]
        or np.any(np.diff(times) <= 0)
    ):
        raise ValueError(
            "Mark three or more distinct frames within the extracted window."
        )
    if np.max(np.diff(times)) > 15:
        print(
            "Sparse landmarks. Inspect interpolated motion around the direction changes.",
            file=sys.stderr,
        )
    sampled = np.array(
        [[joint[name] for name in POINTS] for _, joint in keys], dtype=float
    )
    dimensions = [info["width"], info["height"]]
    if sampled.shape != (len(keys), 6, 2) or not np.isfinite(sampled).all():
        raise ValueError("Each of the six joints needs a finite [x, y] pair.")
    pose = PchipInterpolator(times, sampled, axis=0)(np.arange(times[0], times[-1] + 1))
    if np.any(pose < 0) or np.any(pose >= dimensions):
        raise ValueError("Landmarks must stay inside the extracted frame.")
    if np.any(pose[:, 0, 0] >= pose[:, 1, 0]) or np.any(pose[:, 4, 0] >= pose[:, 5, 0]):
        raise ValueError(
            "Use screen-left and screen-right consistently in this rear view."
        )
    arms = pose[:, 2:4] - pose[:, :2]
    torso = pose[:, 4:6].mean(axis=1) - pose[:, :2].mean(axis=1)
    span = np.median(np.linalg.norm(pose[:, 1] - pose[:, 0], axis=1))
    if (
        span < 8
        or np.any(np.linalg.norm(arms, axis=-1) < 0.18 * span)
        or np.any(torso[:, 1] < 0.25 * span)
    ):
        raise ValueError(
            "Review framing or collapsed shoulder, elbow or hip positions."
        )
    return int(times[0]), pose, info


def crop_box(info, box, pose):
    box = box or (0, 0, info["width"], info["height"])
    left, top, right, bottom = box
    if not (0 <= left < right <= info["width"] and 0 <= top < bottom <= info["height"]):
        raise ValueError("Crop must stay inside the extracted image.")
    if (pose < [left, top]).any() or (pose >= [right, bottom]).any():
        raise ValueError(
            "Crop must retain the six tracked landmarks throughout the clip."
        )
    return box


@lru_cache(maxsize=20)
def label(size, mode, language):
    if mode == "detail":
        return None
    captions = {
        "zh": ("哑铃侧平举", ("三角肌", "斜方肌", "肩胛骨透视"), "三维模拟"),
        "en": (
            "Dumbbell lateral raise",
            ("Deltoid", "Trapezius", "Scapula"),
            "3D simulation",
        ),
    }
    name, parts, note = captions[language]
    w, h = size
    title = parts[("muscle", "trap", "bone").index(mode)]
    words = (title, f"{name}  /  {note}")
    path = os.environ.get("FORM_FONT")
    if not path and language == "zh":
        path = "C:/Windows/Fonts/NotoSansSC-VF.ttf"
    try:
        sizes = [round(w * ratio) for ratio in (0.057, 0.027)]
        fonts = [
            ImageFont.truetype(path, size)
            if path
            else ImageFont.load_default(size=size)
            for size in sizes
        ]
    except OSError as error:
        raise ValueError(
            "Set FORM_FONT to a font file or use --language en."
        ) from error
    canvas = Image.new("RGBA", (w, round(h * 0.13)))
    draw = ImageDraw.Draw(canvas)
    draw.rounded_rectangle(
        (w * 0.071, h * 0.013, w * 0.082, h * 0.039), radius=3, fill="#ffad62"
    )
    draw.text(
        (w * 0.105, h * 0.027), words[0], font=fonts[0], fill="#fff6e8", anchor="lm"
    )
    draw.text(
        (w * 0.071, h * 0.072), words[1], font=fonts[1], fill="#e0dad0", anchor="lm"
    )
    data = np.array(canvas)
    return data[:, :, :3][:, :, ::-1], data[:, :, 3:4].astype("f") / 255


def view_style(frame, length, style):
    from shoulder_model.rig import smoothstep

    if style == "detail":
        return (*DETAIL_VIEW, 0.88, 0.22, 0.02), style
    t = frame / max(1, length - 1)
    if style == "layers":
        trap = smoothstep(t, 0.31, 0.42) - smoothstep(t, 0.64, 0.76)
        bone = smoothstep(t, 0.64, 0.76)
        name = "bone" if bone >= 0.5 else "trap" if trap >= 0.5 else "muscle"
        return (
            -0.16 + 0.29 * trap - 0.20 * bone,
            -0.060 - 0.091 * bone,
            0.749 - 0.074 * trap - 0.084 * bone,
            -0.014 - 0.017 * bone,
            0.471,
            0.97 - 0.66 * trap - 0.56 * bone,
            0.13 + 0.80 * trap,
            0.025 + 0.92 * bone,
        ), name
    return {
        "muscle": ((-0.15, -0.05, 0.745, 0.0, 0.47, 0.96, 0.15, 0.03), "muscle"),
        "bone": ((-0.32, -0.15, 0.670, -0.02, 0.47, 0.54, 0.16, 0.96), "bone"),
        "trap": ((0.13, -0.065, 0.685, 0.0, 0.47, 0.33, 0.96, 0.06), "trap"),
    }[style]


def draw_model(renderer, frame, length, style, size, language):
    view, name = view_style(frame, length, style)
    pixels = renderer.draw(frame, *view)
    if pixels.shape[:2] != size[::-1]:
        pixels = cv.resize(pixels, size, interpolation=cv.INTER_AREA)
    overlay = label(size, name, language)
    if overlay:
        color, alpha = overlay
        zone = pixels[-len(color) :]
        zone[:] = zone * (1 - alpha) + color * alpha
    return pixels


def fit_panel(image, width, height):
    h, w = image.shape[:2]
    factor = min(width / w, height / h)
    size = (max(1, round(w * factor)), max(1, round(h * factor)))
    tile = cv.resize(
        image, size, interpolation=cv.INTER_AREA if factor < 1 else cv.INTER_LINEAR
    )
    panel = np.full((height, width, 3), 14, np.uint8)
    x, y = (width - size[0]) // 2, (height - size[1]) // 2
    panel[y : y + size[1], x : x + size[0]] = tile
    return panel


@contextmanager
def encoder(path, size, number, credit):
    width, height = size
    command = [
        "ffmpeg",
        "-v",
        "error",
        "-n",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "bgr24",
        "-s",
        f"{width}x{height}",
        "-r",
        "30",
        "-i",
        "-",
        "-an",
        "-vf",
        "scale=out_color_matrix=bt709,format=yuv420p",
        "-colorspace",
        "bt709",
        "-color_primaries",
        "bt709",
        "-color_trc",
        "bt709",
        "-c:v",
        "libx264",
        "-crf",
        "15",
        "-preset",
        "veryfast",
        "-threads",
        "4",
        "-movflags",
        "+faststart",
        "-metadata",
        f"comment={credit}",
        str(path),
    ]
    with subprocess.Popen(command, stdin=subprocess.PIPE) as video:
        try:
            yield video.stdin
            video.stdin.close()
            if video.wait():
                raise RuntimeError(f"Unable to encode {path.name}")
        finally:
            if video.poll() is None:
                video.kill()
    stream = probe(path)["streams"][0]
    actual = (
        stream["codec_name"],
        stream["width"],
        stream["height"],
        stream["r_frame_rate"],
        int(stream["nb_frames"]),
    )
    if actual != ("h264", width, height, "30/1", number):
        raise RuntimeError(
            f"Unexpected format or frame count for {path.name}: {actual}"
        )
    run("-i", path, "-map", "0:v:0", "-f", "null", "-")


def review_preview(work, first, pose, box, out, options):
    from shoulder_model.render import Tissue
    from shoulder_model.rig import ShoulderRig

    rig = ShoulderRig(pose)
    renderer = Tissue(rig, 270, 480, options.backend)
    try:
        # Include both sides' peak elevation to expose tracking asymmetry.
        arms = pose[:, 2:4] - pose[:, :2]
        peaks = np.arctan2(abs(arms[..., 0]), arms[..., 1]).argmax(axis=0)
        ids = sorted(
            {0, *peaks, len(pose) - 1, *np.linspace(0, len(pose) - 1, 5, dtype=int)}
        )
        frames = []
        left, top, right, bottom = box
        for i in ids:
            frame = read(work, first + i)
            if frame is None:
                raise ValueError(f"Missing extracted image {first + i}")
            for a, b, colour in [
                (0, 2, (48, 205, 250)),
                (1, 3, (80, 250, 140)),
                (0, 1, (251, 217, 111)),
                (4, 5, (251, 217, 111)),
            ]:
                cv.line(
                    frame,
                    tuple(pose[i, a].astype(int)),
                    tuple(pose[i, b].astype(int)),
                    colour,
                    3,
                    cv.LINE_AA,
                )
            for xy in pose[i].astype(int):
                cv.circle(frame, tuple(xy), 5, (240, 240, 240), -1, cv.LINE_AA)
            panel = fit_panel(frame[top:bottom, left:right], 530, 480)
            cv.putText(
                panel,
                f"F{first + i}",
                (12, 462),
                cv.FONT_HERSHEY_SIMPLEX,
                0.68,
                (242, 240, 232),
                1,
                cv.LINE_AA,
            )
            model = draw_model(
                renderer, i, len(pose), options.style, (270, 480), options.language
            )
            frames.append(np.hstack((panel, model)))
        frames.extend([np.zeros_like(frames[0])] * (-len(frames) % 2))
        write(
            out,
            np.vstack([np.hstack(frames[i : i + 2]) for i in range(0, len(frames), 2)]),
        )
    finally:
        renderer.close()


def project_path(points):
    yaw, pitch, width, center_x, center_y = DETAIL_VIEW
    x, y, z = (points - [center_x, center_y, -0.087]).T
    u = -np.cos(yaw) * x - np.sin(yaw) * z
    v = np.cos(pitch) * y + np.sin(pitch) * (np.sin(yaw) * x - np.cos(yaw) * z)
    return np.array([0.5 + u / width, 0.5 - v / width]).T


def observer(out, rig, cycle, first, backend, credit):
    from shoulder_model.render import Tissue

    start, turn, end = np.subtract(cycle, first)
    # Bound the standalone HTML size even for unusually slow reps.
    samples = np.unique(
        np.r_[np.linspace(start, end, min(96, (end - start) * 2 + 1)), turn]
    )
    renderer = Tissue(rig, 640, 640, backend)
    images, paths = [], []
    try:
        for frame in samples:
            surface = renderer.draw(frame, *DETAIL_VIEW, 0.87, 0.247, 0.02)
            bones = renderer.draw(frame, *DETAIL_VIEW, 0.56, 0.16, 0.996)
            body = rig.body_at(frame)
            guides = []
            # Image-right shoulder, lateral/posterior deltoid and upper trapezius.
            for number, section in ((3, 3), (3, 1), (1, 5)):
                sheet = renderer.tissues[number]
                mesh = sheet.frame(frame, body).reshape(sheet.n, sheet.m, -1)[:, :, :3]
                center = np.mean(sheet.edges[section : section + 2])
                row = np.abs(sheet.u[:, 0] - center).argmin()
                guides.append(
                    [
                        float(sheet.length[section]),
                        project_path(mesh[row, 4:-5]).round(5).tolist(),
                    ]
                )
            paths.append(guides)
            ok, image = cv.imencode(
                ".webp", np.hstack((surface, bones)), [cv.IMWRITE_WEBP_QUALITY, 90]
            )
            if not ok:
                raise RuntimeError("Could not encode observer image")
            images.append(base64.b64encode(image).decode("ascii"))
    finally:
        renderer.close()
    content = (ASSETS / "observer.html.in").read_text(encoding="utf-8")
    data = {"frames": samples.tolist(), "turn": int(np.argmin(abs(samples - turn)))}
    for key, value in {
        "CREDIT": escape(credit),
        "PATHS": json.dumps(paths, separators=(",", ":")),
        "IMAGES": json.dumps(images),
        "TIMELINE": json.dumps(data),
    }.items():
        content = content.replace("[[" + key + "]]", value)
    out.write_text(content, encoding="utf-8")


def render(work, first, pose, box, out, options):
    from shoulder_model.render import Tissue
    from shoulder_model.rig import ShoulderRig

    credit = (ASSETS / "attribution.txt").read_text(encoding="utf-8").strip()
    rig = ShoulderRig(pose)
    order = np.minimum(
        np.arange(round(len(pose) / options.speed)) * options.speed, len(pose) - 1
    )
    w, h = (1080, 1920) if not options.draft else (540, 960)
    scale = 1 if options.draft else 4 / 3
    pair_size = (1920, 1080) if not options.draft else (960, 540)
    requested = [OUT_NAMES[0]] + ([OUT_NAMES[1]] if work else [])
    if options.detail:
        requested.append(OUT_NAMES[2])
    if options.cycle:
        requested.append(OUT_NAMES[3])
    for name in requested:
        if (out / name).exists():
            raise FileExistsError(out / name)
    out.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".shoulder-", dir=out) as folder:
        temp = Path(folder)
        renderer = Tissue(rig, round(w * scale), round(h * scale), options.backend)
        try:
            with encoder(temp / OUT_NAMES[0], (w, h), len(order), credit) as pipe:
                for i, frame in enumerate(order):
                    pipe.write(
                        draw_model(
                            renderer,
                            frame,
                            len(pose),
                            options.style,
                            (w, h),
                            options.language,
                        ).tobytes()
                    )
                    if i and i % 90 == 0:
                        print(f"3D: {i}/{len(order)} frames", flush=True)
        finally:
            renderer.close()
        if work:
            replay = cv.VideoCapture(str(temp / OUT_NAMES[0]))
            left, top, right, bottom = box
            pw, ph = pair_size
            model_width = round(ph * w / h)

            @lru_cache(maxsize=3)
            def real_tile(index):
                image = read(work, first + index)[top:bottom, left:right]
                return fit_panel(image, pw - model_width, ph)

            try:
                with encoder(
                    temp / OUT_NAMES[1], pair_size, len(order), credit
                ) as pipe:
                    for frame in order:
                        ok, model = replay.read()
                        if not ok:
                            raise RuntimeError("Unexpected end of the 3D stream")
                        model = fit_panel(model, model_width, ph)
                        pipe.write(np.hstack((real_tile(int(frame)), model)).tobytes())
            finally:
                replay.release()
        if options.detail:
            side = 1080 if not options.draft else 540
            detail = Tissue(
                rig, round(side * scale), round(side * scale), options.backend
            )
            try:
                with encoder(
                    temp / OUT_NAMES[2], (side, side), len(order), credit
                ) as pipe:
                    for frame in order:
                        image = draw_model(
                            detail,
                            frame,
                            len(pose),
                            "detail",
                            (side, side),
                            options.language,
                        )
                        pipe.write(image.tobytes())
            finally:
                detail.close()
        if options.cycle:
            observer(
                temp / OUT_NAMES[3], rig, options.cycle, first, options.backend, credit
            )
        for name in requested:
            (temp / name).rename(out / name)
            print(out / name)


def demo_pose():
    time = np.linspace(0, 1, 46)
    angle = np.radians(10 + 77 * np.sin(np.pi * time) ** 2)
    points = np.zeros((len(time), 6, 2), dtype=float)
    points[:, 0] = [225, 170]
    points[:, 1] = [415, 170]
    points[:, 4] = [260, 395]
    points[:, 5] = [380, 395]
    points[:, 2] = points[:, 0] + 132 * np.stack(
        [-np.sin(angle), np.cos(angle)], axis=1
    )
    angle *= 0.94
    points[:, 3] = points[:, 1] + 132 * np.stack([np.sin(angle), np.cos(angle)], axis=1)
    return points


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="action", required=True)
    for name in ("preview", "render", "demo"):
        action = actions.add_parser(name)
        if name != "demo":
            action.add_argument(
                "work", type=Path, help="Folder from analyze.py extract"
            )
            action.add_argument(
                "pose", type=Path, help="Reviewed 30 fps rear-view landmark JSON"
            )
            action.add_argument(
                "--crop", nargs=4, type=int, metavar=("L", "T", "R", "B")
            )
        action.add_argument("out", type=Path)
        action.add_argument(
            "--style", choices=("layers", "muscle", "trap", "bone"), default="layers"
        )
        action.add_argument("--language", choices=("zh", "en"), default="zh")
        action.add_argument(
            "--backend",
            choices=("egl",),
            help="Use EGL instead of the platform OpenGL context",
        )
        if name != "preview":
            action.add_argument("--speed", type=float, default=0.5)
            action.add_argument("--draft", action="store_true")
            action.add_argument(
                "--detail",
                action="store_true",
                help="Also export an uncaptioned square close-up",
            )
            if name == "render":
                action.add_argument(
                    "--cycle",
                    nargs=3,
                    type=int,
                    metavar=("START", "TURN", "END"),
                    help="Also export an offline observer for one verified rep",
                )
            else:
                action.add_argument(
                    "--observe",
                    action="store_true",
                    help="Also export an offline observer",
                )
    args = parser.parse_args()
    try:
        if args.action == "demo":
            args.cycle = (0, 22, 45) if args.observe else None
            work, first, pose, box = None, 0, demo_pose(), None
        else:
            work = args.work
            first, pose, info = reviewed_pose(work, args.pose)
            box = crop_box(info, args.crop, pose)
        if args.action == "preview":
            if args.out.exists():
                raise FileExistsError(args.out)
            args.out.parent.mkdir(parents=True, exist_ok=True)
            review_preview(work, first, pose, box, args.out, args)
        else:
            if not 0.25 <= args.speed <= 1:
                raise ValueError("Playback speed must be between 0.25 and 1.")
            if args.cycle and not first <= args.cycle[0] < args.cycle[1] < args.cycle[
                2
            ] < first + len(pose):
                raise ValueError(
                    "Observer cycle must be inside the tracked window in start/turn/end order."
                )
            render(work, first, pose, box, args.out, args)
    except (
        ValueError,
        RuntimeError,
        FileNotFoundError,
        FileExistsError,
        KeyError,
        ImportError,
    ) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
