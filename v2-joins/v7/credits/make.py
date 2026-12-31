"""Render only changed scenes and mux the two original stems for review."""

import argparse
import json
import subprocess as sp
import time
from pathlib import Path

from timeline import OUT, PARTS, ROOT, TOOLS, V6, carry, render_lock, score, sha

# isort: split
import render as encoder
from graphics import SCENES, compose, git_lines
from PIL import Image, ImageDraw
from render import BT709, FF, check_picture, probe

from assets import HERO, RIVER, SCREEN, SIZE, font

PROLOGUE = Path("/var/tmp/rsrm-prologue/out/prologue-v1.mp4")
TOOL_BASE = TOOLS.parents[1] / "out/phrased/master.mp4"
# The shared V6 encoder takes its part location and compositor from the module.
assert not encoder.ASSEMBLY
encoder.PARTS = PARTS
encoder.compose = compose


def grab(src, frame, target):
    sp.run(
        [*FF, "-ss", str(frame / 30), "-i", src, "-frames:v", "1", "-threads", "1", target],
        check=True,
    )
    with Image.open(target) as im:
        assert im.size == SIZE


def motion():
    # Use contiguous source frames at one-third speed in the code walkthrough.
    for file, start, count, key in [
        (TOOL_BASE, 495, 70, "crank"),
        (RIVER / "master/jiangyue.mp4", 0, 70, "ripple"),
    ]:
        with render_lock():
            dst = OUT / (key + "-motion.rgb")
            tmp = dst.with_suffix(".tmp.rgb")
            sp.run(
                [
                    *FF,
                    "-ss",
                    str(start / 30),
                    "-i",
                    file,
                    "-frames:v",
                    str(count),
                    "-vf",
                    "scale=768:432:flags=lanczos",
                    "-threads",
                    "1",
                    "-pix_fmt",
                    "rgb24",
                    "-f",
                    "rawvideo",
                    tmp,
                ],
                check=True,
            )
            assert tmp.stat().st_size == count * 768 * 432 * 3
            tmp.replace(dst)


def prepare():
    carry()
    with render_lock():
        current = TOOL_BASE
        grab(PROLOGUE, 690, OUT / "initial.png")
        grab(current, 510, OUT / "current.png")
        grab(RIVER / "master/jiangyue.mp4", 0, OUT / "ripple.png")
        assert "Co-Authored-By: Claude Opus 5.6" in sp.check_output(
            ["git", "show", "-s", "--format=%B", "819e789"], text=True
        )
        assert git_lines("6c41916:justfile") == (ROOT / "justfile").read_text().splitlines()
        recipe = sp.check_output(["just", "--show", "build"], cwd=ROOT)
        (OUT / "recipe.txt").write_bytes(recipe)
        files = [
            PROLOGUE,
            current,
            V6 / "orca-safe.png",
            SCREEN,
            HERO,
            V6 / "first.png",
            V6 / "retake.png",
            V6 / "shore.json",
            V6 / "build.diff",
            OUT / "initial.png",
            OUT / "current.png",
            OUT / "ripple.png",
            *(
                ROOT / "research/reports" / f"{name}.md"
                for name in ["grok", "yuanbao", "deepseek", "gemini"]
            ),
            ROOT / "research/bilibili/late-2026-addendum.md",
            ROOT / "research/notes/verify-report.md",
        ]
        data = {p.name: sha(p) for p in files}
        data["tool_source"] = str(current.relative_to(ROOT.parent))
        (OUT / "inputs.json").write_text(json.dumps(data, ensure_ascii=False, indent=2))


def stills(scenes):
    with render_lock(), encoder.RGB.open("rb") as raw:
        sheet = Image.new("RGB", (3 * 540, 6 * 321))
        times = [
            35,
            385,
            157,
            178,
            209,
            140,
            203,
            200,
            181,
            225,
            142,
            135,
            182,
            169,
            191,
            228,
            180,
            121,
        ]
        for i, ((key, func), t) in enumerate(zip(SCENES.items(), times, strict=True)):
            a, b = scenes[key]
            offset = (a + t - 870) % 240
            raw.seek(offset * 1920 * 1080 * 3)
            image = compose(Image.frombytes("RGB", SIZE, raw.read(1920 * 1080 * 3)), key, t, b - a)
            image.save(OUT / (key + ".jpg"), quality=94)
            x, y = i % 3 * 540, i // 3 * 321
            sheet.paste(image.resize((540, 304)), (x, y))
            ImageDraw.Draw(sheet).text((x + 6, y + 304), f"{a+t}  {key}", font=font(13, "mono"))
        sheet.save(OUT / "draft.jpg", quality=94)


def concat(scenes):
    with render_lock():
        rows = []
        for key, (a, b) in scenes.items():
            check_picture(PARTS / (key + ".mp4"), b - a)
            rows.extend([f"file '{key}.mp4'", f"duration {(b-a)/30:.9f}"])
        seq = PARTS / "order.txt"
        seq.write_text(chr(10).join(rows) + chr(10))
        master = OUT / "master.tmp.mp4"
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
                master,
            ],
            check=True,
        )
        check_picture(master, 5400)
        assert len(probe(master)) == 1
        master.replace(OUT / "master.mp4")
    with render_lock():
        review = OUT / "review.tmp.mp4"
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
                review,
            ],
            check=True,
        )
        check_picture(review, 5400)
        review.replace(OUT / "review.mp4")


def small(scenes):
    segments = []
    for key, (a, b) in scenes.items():
        src = PARTS / (key + ".mp4")
        dst = PARTS / (key + ".720.mp4")
        if not dst.exists() or dst.stat().st_mtime < src.stat().st_mtime:
            with render_lock():
                temp = dst.with_suffix(".tmp.mp4")
                sp.run(
                    [
                        *FF,
                        "-i",
                        src,
                        "-vf",
                        "scale=1280:720:flags=lanczos,setsar=1," + BT709,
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
                        "-video_track_timescale",
                        "30000",
                        temp,
                    ],
                    check=True,
                )
                check_picture(temp, b - a, (1280, 720))
                temp.replace(dst)
        segments.append(f"file '{dst.name}'")
    with render_lock():
        path = PARTS / "small.txt"
        path.write_text(chr(10).join(segments) + chr(10))
        temp = OUT / "small.tmp.mp4"
        sp.run(
            [
                *FF,
                "-f",
                "concat",
                "-safe",
                "0",
                "-i",
                path,
                "-i",
                OUT / "review.mp4",
                "-map",
                "0:v",
                "-map",
                "1:a",
                "-c",
                "copy",
                "-movflags",
                "+faststart",
                temp,
            ],
            check=True,
        )
        check_picture(temp, 5400, (1280, 720))
        assert temp.stat().st_size < 50000000
        temp.replace(OUT / "small.mp4")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "steps",
        nargs="+",
        choices=["prepare", "motion", "draft", "render", "finish", "small", *SCENES],
    )
    args = parser.parse_args()
    scenes = score()
    assert list(scenes)[3:] == list(SCENES)
    for step in args.steps:
        if step == "prepare":
            prepare()
        elif step == "motion":
            motion()
        elif step == "draft":
            stills(scenes)
        elif step == "finish":
            concat(scenes)
        elif step == "small":
            small(scenes)
        else:
            for key in (SCENES if step == "render" else [step]):
                print("queue", key, flush=True)
                with render_lock():
                    start = time.monotonic()
                    encoder.encode(key, *scenes[key])
                    print("rendered", key, round(time.monotonic() - start, 1), flush=True)
