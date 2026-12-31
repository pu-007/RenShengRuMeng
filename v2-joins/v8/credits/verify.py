"""Audit complete outputs and produce contact sheets from decoded presentation frames."""

import csv
import json
import subprocess as sp

import numpy as np
from PIL import Image, ImageDraw
from project import (
    CUT,
    FF,
    FRAMES,
    HUMAN,
    OUT,
    PARTS,
    ROOT,
    STEP,
    V7,
    check_picture,
    extract,
    read,
    render_lock,
    score,
    sha,
    tc,
)

# isort: split
from graphics import desktop
from mix import ramp
from render import probe

from assets import font

MASTER = OUT / "master.mp4"
STILLS = OUT / "frames"
STILLS.mkdir(exist_ok=True)
KEYS = [
    0,
    618,
    719,
    749,
    810,
    869,
    870,
    880,
    904,
    935,
    936,
    983,
    1013,
    1014,
    1053,
    1079,
    1080,
    1115,
    1139,
    1140,
    1164,
    1206,
    1251,
    1299,
    1437,
    1510,
    1557,
    1624,
    1690,
    1734,
    1798,
    1901,
    1953,
    1989,
    2026,
    2086,
    2129,
    2130,
    2148,
    2272,
    2441,
    2620,
    2699,
    2700,
    2735,
    2803,
    2880,
    2941,
    2999,
]


def decode(path, size):
    with render_lock():
        stream = check_picture(path, FRAMES, size)
        assert stream["pix_fmt"] == "yuv420p"
        raw = sp.check_output(
            [
                *FF,
                "-i",
                path,
                "-map",
                "0:v",
                "-vf",
                "scale=320:180,format=gray",
                "-fps_mode",
                "passthrough",
                "-threads",
                "1",
                "-f",
                "framehash",
                "-",
            ],
            text=True,
        )
        frames = [row.split(",") for row in raw.splitlines() if not row.startswith("#")]
        assert len(frames) == FRAMES and "#tb 0: 1/30" in raw
        assert all(int(r[2]) == i and int(r[3]) == 1 for i, r in enumerate(frames))
        return [r[-1].strip() for r in frames]


def yuv(path, start, length):
    return sp.check_output(
        [
            *FF,
            "-ss",
            str(start / 30),
            "-i",
            path,
            "-frames:v",
            str(length),
            "-an",
            "-threads",
            "1",
            "-f",
            "hash",
            "-",
        ],
        text=True,
    ).strip()


def video():
    assert len(probe(MASTER)) == 1
    primary = decode(MASTER, (1920, 1080))
    assert decode(OUT / "review.mp4", (1920, 1080)) == primary
    decode(OUT / "small.mp4", (1280, 720))
    repeats = [i for i in range(1, 2996) if primary[i] == primary[i - 1] and not 715 <= i <= 875]
    assert not repeats, repeats
    with render_lock():
        intro = yuv(MASTER, 0, 870)
        assert intro == json.loads((V7 / "verified.json").read_text())["video"]["v6_first_870_yuv"]
    with render_lock():
        signature = yuv(MASTER, 2700, 300)
        assert signature == yuv(V7 / "master.mp4", 5100, 300)
        assert json.loads((V7 / "verified.json").read_text())["sha256"]["master.mp4"] == sha(
            V7 / "master.mp4"
        )
    return {
        "frames": FRAMES,
        "rate": 30,
        "color": "BT709",
        "intro_yuv": intro,
        "author_yuv": signature,
        "unexpected_repeats": repeats,
        "decoded": ["master.mp4", "review.mp4", "small.mp4"],
    }


def audio():
    with render_lock():
        music = read(OUT / "music.wav", FRAMES)
        river = read(OUT / "foley.wav", FRAMES)
        assert np.isfinite(music).all() and np.isfinite(river).all()
        assert not music[: 870 * STEP].any() and not music[2880 * STEP :].any()
        assert np.array_equal(music[: 2760 * STEP], read(V7 / "music.wav", 5400)[: 2760 * STEP])
        original = read(V7 / "music.wav", 5400)[2760 * STEP : 2880 * STEP]
        assert np.array_equal(
            music[2760 * STEP : 2880 * STEP], original * (1 - ramp(len(original)))
        )
        assert np.array_equal(river[0], read(HUMAN / "water-tail.wav", 120)[0])
        assert river[2880 * STEP :].any() and not river[-1].any()
        prev = HUMAN / "chapter-foley.wav"
        shots = json.loads((HUMAN / "shots.json").read_text())
        assert [(s["kind"], s["start"], s["stop"], s["replace"]) for s in shots[-2:]] == [
            ("ripple", 13410, 13530, False),
            ("brush", 13530, 13770, False),
        ]
        incoming = read(prev, 13770)[-360 * STEP :].copy()
        prior = ROOT.parent / "v2-human/v7/human/out/chapter-foley.wav"
        assert np.array_equal(incoming, read(prior, 13770)[-360 * STEP :])
        seam = float(abs(incoming[-1] - river[0]).max())
        assert seam < 0.01
        for key in ("music", "foley"):
            path = OUT / (key + ".wav")
            assert probe(path)[0]["codec_name"] == "pcm_f32le"
            sp.run([*FF, "-i", path, "-f", "null", "-"], check=True)
        samples = []
        for filename in ("small.mp4", "review.mp4"):
            src = OUT / filename
            audio = probe(src)[1]
            assert (
                audio["codec_name"] == "aac"
                and audio["channels"] == 2
                and int(audio["sample_rate"]) == 48000
            )
            assert abs(float(audio["duration"]) - 100) < 0.001
            samples.append(sp.check_output([*FF, "-i", src, "-vn", "-f", "f32le", "-"]))
        assert samples[0] == samples[1]
        aac = np.frombuffer(samples[0], dtype="<f4").reshape(-1, 2)
        peak = float(abs(aac).max())
        assert FRAMES * STEP <= len(aac) < FRAMES * STEP + 1024 and peak < 1
        return {
            "samples": FRAMES * STEP,
            "aac_padded_samples": len(aac),
            "aac_peak": peak,
            "water_in": str(prev.relative_to(ROOT.parent)),
            "human_unchanged_tail_frames": 360,
            "join_delta": seam,
            "zither_src_samples": [199200, 3415200],
            "music_in": 870,
            "fade": [2760, 2880],
            "water_only_end": [2880, 3000],
        }


def save_sheet(name, frames, width, cols):
    height = round(width * 9 / 16)
    with CUT.open() as stream:
        first = int(
            next(row["in"] for row in csv.DictReader(stream) if row["chapter"] == "credits")
        )
    page = Image.new(
        "RGB", (cols * width, (height + 26) * ((len(frames) + cols - 1) // cols)), "#07121f"
    )
    draw = ImageDraw.Draw(page)
    for i, f in enumerate(frames):
        x, y = i % cols * width, i // cols * (height + 26)
        with Image.open(STILLS / f"f{f:04}.png") as im:
            page.paste(im.resize((width, height), Image.Resampling.LANCZOS), (x, y))
        draw.text(
            (x + 6, y + height + 2),
            f"f{f:04}   {tc(f)}   {tc(first+f)}",
            font=font(15, "mono"),
            fill="#ffdda0",
        )
    page.save(OUT / (name + ".jpg"), quality=95, subsampling=0)


def join():
    previous = ROOT.parent / "v2-human/v7/human/out/human.mp4"
    current = HUMAN / "human.mp4"
    with render_lock():
        digest = yuv(current, 13410, 360)
        assert digest == yuv(previous, 13410, 360)
        sheet = Image.new("RGB", (1440, 2 * 435), "#07121f")
        draw = ImageDraw.Draw(sheet)
        for i, (path, first) in enumerate(((current, 13768), (MASTER, 0))):
            data = extract(path, first, 2, 720, 405)
            for j in range(2):
                size = 720 * 405 * 3
                tile = Image.frombytes("RGB", (720, 405), data[j * size : (j + 1) * size])
                x, y = j * 720, i * 435
                sheet.paste(tile, (x, y))
                draw.text((x + 10, y + 410), f"{path.stem}  f{first+j}", font=font(17, "mono"))
        sheet.save(OUT / "join.jpg", quality=95, subsampling=0)
        (OUT / "human-tail.sha256").write_text(digest + "\n")
    return digest


def proof():
    for start in range(0, len(KEYS), 10):
        with render_lock():
            for f in KEYS[start : start + 10]:
                im = Image.frombytes("RGB", (1920, 1080), extract(MASTER, f, 1, 1920, 1080))
                im.save(STILLS / f"f{f:04}.png", compress_level=1)
    with render_lock():
        save_sheet("proof", KEYS, 416, 4)
        save_sheet(
            "phone",
            [
                904,
                983,
                1053,
                1115,
                1299,
                1437,
                1510,
                1624,
                1690,
                1734,
                1953,
                2086,
                2272,
                2441,
                2620,
                2803,
            ],
            390,
            4,
        )
        save_sheet("cut", [1690, 1734, 1953, 2026, 2129, 2130], 760, 2)
        save_sheet("signoff", [2699, 2700, 2735, 2803, 2880, 2941, 2999], 490, 3)
        ref = desktop()[0]
        errors = []
        for f in (904, 983, 1053, 1115):
            with Image.open(STILLS / f"f{f:04}.png") as frame:
                for a, b in [(37, 238), (245, 844), (860, 1136)]:
                    source = np.array(ref.crop((a, 50, b, 765)), dtype=np.int16)
                    actual = np.array(frame.crop((372 + a, 226, 372 + b, 941)), dtype=np.int16)
                    errors.append(float(np.mean(abs(actual - source))))
        assert max(errors) < 6, errors
        assert not np.asarray(Image.open(STILLS / "f2999.png")).any()
        return {"frames": KEYS, "desktop_mae": max(errors)}


if __name__ == "__main__":
    for key, (a, b) in score().items():
        check_picture(PARTS / (key + ".mp4"), b - a)
    result = {}
    for stage in (proof, audio, video):
        result[stage.__name__] = stage()
        print(stage.__name__, result[stage.__name__], flush=True)
    print("join", join(), flush=True)
    files = [
        "master.mp4",
        "review.mp4",
        "small.mp4",
        "music.wav",
        "foley.wav",
        "cuts.csv",
        "evidence.json",
        "proof.jpg",
        "phone.jpg",
    ]
    with render_lock():
        result["sha256"] = {name: sha(OUT / name) for name in files}
        result["bytes"] = {name: (OUT / name).stat().st_size for name in files}
        (OUT / "verified.json").write_text(json.dumps(result, indent=2))
    print(result["sha256"], flush=True)
