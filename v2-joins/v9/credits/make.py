"""Render a draft and revise the changed parts in separate render-lock windows."""

import subprocess as sp
import sys

from inputs import OUT, PARTS, PREV, ROOT, UPDATE, V6, cuts, render_lock
from motion import SCENES, compose
from PIL import Image, ImageDraw

# isort: split
import film
from render import BT709, FF, check_picture

from assets import SIZE, font

film.OUT = OUT
film.encoder.PARTS = PARTS
film.encoder.compose = compose
assert SCENES.keys() == UPDATE.keys()


def draft():
    page = Image.new("RGB", (3 * 560, 7 * 345), "#07121f")
    frames = {
        "wheel": [17, 80, 157],
        "fact": [38, 75, 120],
        "jump": [17, 74, 122],
        "change": [18, 57, 129],
        "result": [37, 130, 156],
        "build": [42, 81, 130],
        "music": [11, 60, 168],
    }
    with render_lock(), (V6 / "shore.rgb").open("rb") as src:
        for row, (key, times) in enumerate(frames.items()):
            a, b = cuts()[key]
            for col, t in enumerate(times):
                src.seek((a + t - 870) % 240 * 1920 * 1080 * 3)
                plate = Image.frombytes("RGB", SIZE, src.read(1920 * 1080 * 3))
                shot = compose(plate, key, t, b - a)
                shot.save(OUT / f"{key}-{t}.jpg", quality=94, subsampling=0)
                page.paste(
                    shot.resize((560, 315), Image.Resampling.LANCZOS),
                    (col * 560, row * 345),
                )
                ImageDraw.Draw(page).text(
                    (col * 560 + 9, row * 345 + 319),
                    f"{key}   f{a + t}",
                    font=font(17, "mono"),
                )
        page.save(OUT / "draft.jpg", quality=96, subsampling=0)


def finish(scenes):
    with render_lock():
        order = PARTS / "order.txt"
        order.write_text(
            "".join(
                f"file '{key}.mp4'\nduration {(b - a) / 30:.9f}\n"
                for key, (a, b) in scenes.items()
            )
        )
        master = OUT / "master.tmp.mp4"
        sp.run(
            [
                *FF,
                "-f",
                "concat",
                "-safe",
                "0",
                "-i",
                order,
                "-an",
                "-c:v",
                "copy",
                "-video_track_timescale",
                "30000",
                "-movflags",
                "+faststart",
                master,
            ],
            check=True,
        )
        check_picture(master, 3000)
        master.replace(OUT / "master.mp4")
        tmp = OUT / "review.tmp.mp4"
        sp.run(
            [
                *FF,
                "-i",
                OUT / "master.mp4",
                "-f",
                "f32le",
                "-ar",
                "48000",
                "-ac",
                "2",
                "-i",
                OUT / "review.f32",
                "-c:v",
                "copy",
                "-c:a",
                "aac",
                "-b:a",
                "256k",
                "-movflags",
                "+faststart",
                tmp,
            ],
            check=True,
        )
        check_picture(tmp, 3000)
        tmp.replace(OUT / "review.mp4")


def compare():
    # Start at the last Orca line and continue through the first 1.5 s of the acknowledgments.
    panel = "scale=960:540:flags=lanczos,pad=960:600:0:60:color=0x07121f"
    face = ROOT / "assets/fonts/jetbrains-mono/JetBrainsMono.ttf"
    label = f"drawtext=fontfile={face}:fontsize=32:fontcolor=0xffd79c:x=24:y=14"
    layout = (
        f"[0:v]{panel},{label}:text=V8[old];[1:v]{panel},{label}:text=V9[new];"
        f"[old][new]hstack,{BT709}[ab]"
    )
    tmp = OUT / "comparison.tmp.mp4"
    with render_lock():
        sp.run(
            [
                *FF,
                "-ss",
                "36",
                "-i",
                PREV / "master.mp4",
                "-threads",
                "1",
                "-ss",
                "36",
                "-i",
                OUT / "master.mp4",
                "-f",
                "f32le",
                "-ar",
                "48000",
                "-ac",
                "2",
                "-ss",
                "36",
                "-i",
                OUT / "review.f32",
                "-filter_complex_threads",
                "1",
                "-filter_complex",
                layout,
                "-map",
                "[ab]",
                "-map",
                "2:a",
                "-t",
                "49",
                "-c:v",
                "libx264",
                "-crf",
                "18",
                "-preset",
                "veryfast",
                "-threads",
                "2",
                "-g",
                "60",
                "-pix_fmt",
                "yuv420p",
                "-video_track_timescale",
                "30000",
                "-c:a",
                "aac",
                "-b:a",
                "192k",
                "-movflags",
                "+faststart",
                tmp,
            ],
            check=True,
        )
        check_picture(tmp, 1470, (1920, 600))
        tmp.replace(OUT / "comparison.mp4")


if __name__ == "__main__":
    scenes = cuts()
    for action in sys.argv[1:]:
        if action == "draft":
            draft()
        elif action == "finish":
            for key, (a, b) in scenes.items():
                check_picture(PARTS / (key + ".mp4"), b - a)
            finish(scenes)
        elif action == "small":
            film.small()
        elif action == "compare":
            compare()
        else:
            for key in SCENES if action == "render" else [action]:
                assert key in SCENES
                with render_lock():
                    print("render", key, scenes[key], flush=True)
                    film.encoder.encode(key, *scenes[key])
