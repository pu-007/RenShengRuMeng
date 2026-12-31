"""Render only the revised material in V8. Stream-copy the river and signature."""

import argparse
import subprocess as sp

from PIL import Image, ImageDraw
from project import DIRECT, FRAMES, OUT, PARTS, V6, render_lock, score, tc
from project import render as encoder

# isort: split
from render import BT709, FF, check_picture

from assets import SIZE, font
from scenes import SCENES, compose

assert not encoder.ASSEMBLY
encoder.PARTS = PARTS
encoder.compose = compose


def preview(scenes):
    samples = {
        "orca": [34, 125, 183, 245],
        "wheel": [27, 159],
        "fact": [105],
        "match": [53, 149],
        "jump": [39, 81],
        "change": [103],
        "result": [102, 163],
        "build": [114],
        "music": [124],
        "credits": [118],
    }
    proof = Image.new("RGB", (4 * 480, 5 * 300), "#041421")
    with render_lock(), (V6 / "shore.rgb").open("rb") as stream:
        n = 0
        for key, times in samples.items():
            a, b = scenes[key]
            for t in times:
                stream.seek((a + t - 870) % 240 * 1920 * 1080 * 3)
                raw = Image.frombytes("RGB", SIZE, stream.read(1920 * 1080 * 3))
                frame = compose(raw, key, t, b - a)
                frame.save(OUT / (key + ".jpg"), quality=94)
                x, y = n % 4 * 480, n // 4 * 300
                proof.paste(frame.resize((480, 270)), (x, y))
                ImageDraw.Draw(proof).text(
                    (x + 6, y + 272), f"f{a+t}  {tc(a+t)}  {key}", font=font(16, "mono")
                )
                n += 1
        proof.save(OUT / "draft.jpg", quality=94)


def concat(scenes):
    with render_lock():
        seq = PARTS / "order.txt"
        seq.write_text(
            "".join(
                f"file '{key}.mp4'\nduration {(b-a)/30:.9f}\n" for key, (a, b) in scenes.items()
            )
        )
        tmp = OUT / "master.tmp.mp4"
        sp.run(
            [
                *FF,
                "-f",
                "concat",
                "-safe",
                "0",
                "-i",
                seq,
                "-c:v",
                "copy",
                "-video_track_timescale",
                "30000",
                "-movflags",
                "+faststart",
                tmp,
            ],
            check=True,
        )
        check_picture(tmp, FRAMES)
        tmp.replace(OUT / "master.mp4")
    with render_lock():
        tmp = OUT / "review.tmp.mp4"
        sp.run(
            [
                *FF,
                "-i",
                OUT / "master.mp4",
                "-i",
                OUT / "music.wav",
                "-i",
                OUT / "foley.wav",
                "-filter_complex_threads",
                "1",
                "-filter_complex",
                "[1:a]volume=7dB[m];[m][2:a]amix=inputs=2:normalize=0[a]",
                "-map",
                "0:v",
                "-map",
                "[a]",
                "-c:v",
                "copy",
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
        check_picture(tmp, FRAMES)
        tmp.replace(OUT / "review.mp4")


def small():
    with render_lock():
        tmp = OUT / "small.tmp.mp4"
        sp.run(
            [
                *FF,
                "-i",
                OUT / "review.mp4",
                "-vf",
                "scale=1280:720:flags=lanczos," + BT709,
                "-c:v",
                "libx264",
                "-preset",
                "veryfast",
                "-threads",
                "2",
                "-crf",
                "20",
                "-maxrate",
                "1750k",
                "-bufsize",
                "2800k",
                "-g",
                "60",
                "-pix_fmt",
                "yuv420p",
                "-c:a",
                "copy",
                "-movflags",
                "+faststart",
                tmp,
            ],
            check=True,
        )
        tmp.replace(OUT / "small.mp4")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "stages", nargs="+", choices=["draft", "render", "finish", "small", *SCENES]
    )
    scenes = score()
    assert list(SCENES) == [k for k in scenes if k not in DIRECT]
    for stage in parser.parse_args().stages:
        if stage == "draft":
            preview(scenes)
        elif stage == "finish":
            for key, (a, b) in scenes.items():
                check_picture(PARTS / (key + ".mp4"), b - a)
            concat(scenes)
        elif stage == "small":
            small()
        else:
            for key in (SCENES if stage == "render" else [stage]):
                with render_lock():
                    print("render", key, scenes[key], flush=True)
                    encoder.encode(key, *scenes[key])
