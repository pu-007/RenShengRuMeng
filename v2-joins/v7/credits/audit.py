"""Decode the actual chapter and review, check clock, evidence, and sound."""

import csv
import hashlib
import json
import subprocess as sp
from unittest.mock import patch

import numpy as np
from timeline import FIRST, HUMAN, OUT, PARTS, ROOT, V6, render_lock, score, sha, tc

# isort: split
from graphics import art, compose, desktop, diff_lines
from make import FF, check_picture, grab, probe
from mix import INPUTS, music, read, water
from PIL import Image, ImageDraw

from assets import HUMAN as BASE_HUMAN
from assets import MASKS, SCREEN, font

MASTER = OUT / "master.mp4"
FRAMES = OUT / "frames"
FRAMES.mkdir(exist_ok=True)
KEYS = [
    0,
    479,
    618,
    719,
    749,
    813,
    869,
    905,
    978,
    1038,
    1176,
    1220,
    1345,
    1410,
    1492,
    1552,
    1612,
    1672,
    1893,
    2143,
    2397,
    2658,
    2903,
    3122,
    3410,
    3533,
    3582,
    3650,
    3775,
    3859,
    4102,
    4218,
    4315,
    4390,
    4488,
    4552,
    4812,
    5064,
    5100,
    5124,
    5172,
    5210,
    5280,
    5340,
    5358,
    5370,
    5399,
]


def still(f):
    return FRAMES / f"f{f:04}.png"


def sheet(name, frames, cols=3, w=480):
    h = w * 9 // 16
    page = Image.new("RGB", (cols * w, (h + 28) * ((len(frames) + cols - 1) // cols)), "#07121f")
    d = ImageDraw.Draw(page)
    for i, f in enumerate(frames):
        x, y = i % cols * w, i // cols * (h + 28)
        with Image.open(still(f)) as im:
            page.paste(im.resize((w, h), Image.Resampling.LANCZOS), (x, y))
        d.text(
            (x + 10, y + h + 3),
            f"f{f:04}   {tc(f)}   {tc(FIRST+f)}",
            font=font(16, "mono"),
            fill="#ffe4bc",
        )
    page.save(OUT / (name + ".jpg"), quality=94)


def decode(movie, size):
    with render_lock():
        stream = check_picture(movie, 5400, size)
        assert stream["pix_fmt"] == "yuv420p"
        raw = sp.check_output(
            [
                *FF,
                "-i",
                movie,
                "-map",
                "0:v",
                "-vf",
                "scale=320:180,format=gray",
                "-threads",
                "1",
                "-fps_mode",
                "passthrough",
                "-f",
                "framehash",
                "-",
            ],
            text=True,
        )
        frames = [row.split(",") for row in raw.splitlines() if not row.startswith("#")]
        assert len(frames) == 5400 and "#tb 0: 1/30" in raw
        assert all(int(r[2]) == i and int(r[3]) == 1 for i, r in enumerate(frames))
        return [r[-1].strip() for r in frames]


def video():
    primary = decode(MASTER, (1920, 1080))
    assert decode(OUT / "review.mp4", (1920, 1080)) == primary
    decode(OUT / "small.mp4", (1280, 720))
    repeats = [i for i in range(1, 5396) if primary[i - 1] == primary[i] and not 715 <= i <= 875]
    assert not repeats, repeats
    with render_lock():
        hashes = []
        for file in [MASTER, V6 / "master.mp4"]:
            digest = sp.check_output(
                [*FF, "-i", file, "-frames:v", "870", "-an", "-threads", "1", "-f", "hash", "-"],
                text=True,
            ).strip()
            hashes.append(digest)
        assert hashes[0] == hashes[1]
        listing = json.loads((V6 / "shore.json").read_text())
        with (V6 / "shore.rgb").open("rb") as stream:
            for i in range(480, 720):
                assert hashlib.sha256(stream.read(1920 * 1080 * 3)).hexdigest() == listing[str(i)]
    return {
        "frames": len(primary),
        "fps": 30,
        "colors": "BT709",
        "v6_first_870_yuv": hashes[0],
        "shore_frames": 240,
        "repeats_outside_black": repeats,
    }


def sound():
    previous = HUMAN / "chapter-foley.wav"
    with render_lock():
        for file, digest in INPUTS.items():
            assert sha(file) == digest
        assert sha(HUMAN / "water-tail.wav") == sha(BASE_HUMAN / "water-tail.wav")
        zither = read(OUT / "music.wav", 5400)
        river = read(OUT / "foley.wav", 5400)
        assert np.array_equal(zither, music()) and np.array_equal(river, water()[0])
        assert not zither[: 870 * 1600].any() and not zither[5280 * 1600 :].any()
        assert river[5280 * 1600 :].any() and not river[-1].any()
        prior = read(previous, 13770)
        delta = float(abs(prior[-1] - river[0]).max())
        assert delta < 0.01
        aac = []
        for name in ("review.mp4", "small.mp4"):
            file = OUT / name
            stream = probe(file)[1]
            assert (
                stream["codec_name"] == "aac"
                and stream["channels"] == 2
                and int(stream["sample_rate"]) == 48000
            )
            aac.append(sp.check_output([*FF, "-i", file, "-vn", "-f", "f32le", "-"]))
        assert aac[0] == aac[1]
        samples = np.frombuffer(aac[0], dtype=np.float32).reshape(-1, 2)
        peak = float(abs(samples).max())
        assert len(samples) == 8640000 and peak < 1
    return {
        "samples": len(samples),
        "peak": peak,
        "human": str(previous.relative_to(ROOT.parent)),
        "seam": delta,
        "source_samples": [199200, 7255200],
        "zither": [870, 5280],
        "river_only": [5280, 5400],
    }


def visuals():
    for start in range(0, len(KEYS), 8):
        with render_lock():
            for f in KEYS[start : start + 8]:
                grab(MASTER, f, still(f))
    with render_lock():
        sheet("proof", KEYS, 4, 408)
        sheet("workspace", [978, 1038, 1220, 1345], 2, 800)
        sheet("wheel", [1492, 1552, 1612, 1672], 2, 680)
        sheet("match", [3533, 3582, 3650], 3, 589)
        sheet("signature", [5100, 5124, 5172, 5210, 5280, 5340, 5358, 5370, 5399])
        original = Image.open(SCREEN).convert("RGB")
        for box in MASKS:
            original.paste("#272727", box)
        assert np.array_equal(original, Image.open(V6 / "orca-safe.png").convert("RGB"))
        screen = desktop()[0]
        delta = []
        for f in [1038, 1176, 1220, 1345, 1410]:
            frame = Image.open(still(f)).convert("RGB")
            for a, b in [(37, 238), (245, 844), (860, 1136)]:
                ref = np.array(screen.crop((a, 50, b, 765)), dtype=np.int16)
                observed = np.array(frame.crop((372 + a, 251, 372 + b, 966)), dtype=np.int16)
                delta.append(float(np.mean(abs(ref - observed))))
        assert max(delta) < 8, delta
        assert len(art.references()) == 48 and len(diff_lines()) == 4
        assert (
            sha(V6 / "orca-safe.png")
            == "21c59e14aeeac112f17696ca94dc6c0cf3e28cee10c79c82fcd424eb7557255e"
        )

        # Recreate the uncompressed signature with a forbidden pointer hook and compare to the delivery.
        def forbidden(*args):
            raise AssertionError("cursor in signature")

        errors = []
        with (
            patch.object(art, "pointer", forbidden),
            patch("graphics.pointer", forbidden),
            (V6 / "shore.rgb").open("rb") as rgb,
        ):
            for f in range(5100, 5400):
                rgb.seek((f - 870) % 240 * 1920 * 1080 * 3)
                expected = compose(
                    Image.frombytes("RGB", (1920, 1080), rgb.read(1920 * 1080 * 3)),
                    "author",
                    f - 5100,
                    300,
                )
                if f not in KEYS:
                    continue
                actual = Image.open(still(f)).convert("RGB")
                errors.append(
                    float(
                        np.mean(
                            abs(
                                np.array(actual, dtype=np.int16)
                                - np.array(expected, dtype=np.int16)
                            )
                        )
                    )
                )
        assert max(errors) < 4, errors
        assert not np.asarray(Image.open(still(5399))).any()
        return {"orca_mae": max(delta), "signature_mae": max(errors), "frames": KEYS}


def verify():
    scenes = score()
    for key, (a, b) in scenes.items():
        check_picture(PARTS / (key + ".mp4"), b - a)
    with (ROOT.parent / "v2-rough-cut/v7/out/timeline.csv").open() as stream:
        assert list(csv.reader(stream))[-1] == ["credits", str(FIRST), str(FIRST + 5400)]
    result = {}
    for stage in [visuals, sound, video]:
        result[stage.__name__] = stage()
        print(stage.__name__, result[stage.__name__], flush=True)
    with render_lock():
        result["sha256"] = {
            file: sha(OUT / file)
            for file in [
                "master.mp4",
                "review.mp4",
                "small.mp4",
                "music.wav",
                "foley.wav",
                "cuts.csv",
                "inputs.json",
                "proof.jpg",
            ]
        }
        (OUT / "verified.json").write_text(json.dumps(result, indent=2))
        print(result["sha256"])


if __name__ == "__main__":
    verify()
