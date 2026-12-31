"""Produce the edit and provide a sample-aligned effects stem to the swarm editor."""

import hashlib
import os
import runpy
import tempfile
import json
import subprocess as sp
import sys
from pathlib import Path

import numpy as np
from scipy.io import wavfile
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from scipy.signal import butter, sosfilt

rate = 48000
out = Path("out/year")
plan = json.loads(Path("year/plan.json").read_text())
original = Path("../../assets/audio/times-they-are-a-changin-bob-dylan.mp3")
assert (
    hashlib.sha256(original.read_bytes()).hexdigest()
    == "87c4471af443c8d024fac734bc721ba713e25106528e97e612cad7a0464acfe6"
)
recording = np.frombuffer(
    sp.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-threads",
            "1",
            "-i",
            original,
            "-ac",
            "2",
            "-ar",
            "48000",
            "-f",
            "f32le",
            "-",
        ]
    ),
    "<f4",
).reshape(-1, 2)


def pos(sec):
    return round(sec * rate)


rng = np.random.default_rng(1219)
fx = np.zeros((sum(pos(m[1]) for m in plan["months"]), 2), np.float32)


def cue(start, duration, pan, gain, low=480, high=4950, pitch=0):
    t = np.arange(pos(duration)) / rate
    noise = sosfilt(
        butter(2, (low, high), "bandpass", fs=rate, output="sos"),
        rng.standard_normal(len(t)),
    )
    z = noise / noise.std()
    if pitch:
        z = z * np.exp(-t * 310) + np.sin(2 * np.pi * pitch * t) * np.exp(
            -t * 9 / duration
        )
    else:
        z *= np.sin(np.pi * t / duration) ** 1.6 * (0.8 + 0.2 * np.sin(194 * t))
    target = fx[pos(start) : pos(start) + len(t)]
    target += (
        z[: len(target), None] * gain * np.sqrt([(1 - pan) * 0.5, (1 + pan) * 0.5])
    )


def click(start, pan, gain=0.092, pitch=385):
    cue(start, 0.163, pan, gain, 1470, 7300, pitch)


def limit(signal):
    peak = maximum_filter1d(abs(signal).max(axis=1), size=1440)
    level = uniform_filter1d(np.minimum(1, 0.79 / np.maximum(peak, 1e-6)), size=440)
    return signal * level[:, None]


# Carry the pointer across the fold, trolley wheels, then draw the receipt.
cue(0.01, 0.94, 0.31, 0.042, 181, 2430)
cue(0.18, 0.87, -0.4, 0.035)
for i in range(23):
    click(
        0.76 + 0.087 * i, 0.8 - 0.013 * i, 0.04 if i % 3 else 0.069, 185 + 20 * (i % 3)
    )
for i in range(10):
    click(0.98 + 0.117 * i, -0.8 + 0.061 * i, 0.076, rng.uniform(290, 430))
cue(1.99, 2.1, 0.54, 0.031, 1190, 6430)
click(2.96, 0.54, 0.167, 151)
click(4.1, 0.44, 0.129, 685)
for i in range(8):
    click(5.08 + 0.108 * i, -0.7 + 0.087 * i, 0.076, rng.uniform(300, 470))

if "head" in sys.argv:
    stem = fx[: pos(6)]
    wavfile.write(out / "jan6-foley.wav", rate, stem)
    wavfile.write(
        out / "jan6-633.wav", rate, limit(recording[3038400 : 3038400 + pos(6)] + stem)
    )
    sys.exit()


# Restore the February effects before its old music bed, inside a scratch directory.


def february():
    paper = Path.cwd()
    with tempfile.TemporaryDirectory(dir=out) as path:
        root = Path(path).resolve()
        for directory in ["script", "assets"]:
            (root / directory).symlink_to((paper / "../.." / directory).resolve())
        work = root / "v3/paper"
        (work / "out").mkdir(parents=True)
        try:
            os.chdir(work)
            os.environ["PAPER_YEAR"] = "1"
            return runpy.run_path(str(paper / "mix.py"))["fx"]
        finally:
            os.chdir(paper)


fx[pos(16) : pos(55.4)] = february()


def turn(t):
    cue(t - 0.48, 0.82, -0.4, 0.041, 190, 2210)
    cue(t - 0.28, 0.74, 0.42, 0.028, 680, 4450)
    click(t + 0.25, 0.36, 0.137, 164)


def type_line(t, span, count, pan=-0.72):
    for j in range(count):
        click(
            t + span * (j + 0.5) / count,
            pan + 0.64 * j / count,
            rng.uniform(0.051, 0.096),
            rng.uniform(282, 510),
        )


def strike(t, pan):
    cue(t, 0.31, pan, 0.19, 103, 873, 126)
    click(t + 0.017, pan, 0.099, 488)
    click(t + 0.086, pan, 0.062, 255)


turn(7.99)
type_line(9.17, 0.81, 8)
for j in range(10):
    click(8.55 + j * 0.51, 0.58, 0.075, 460 if j % 2 else 344)
strike(12.22, -0.24)
turn(16)
# Page folds. The second loop enters under the strip of film at the start of August.
folds = {
    "mar": [],
    "apr": [9],
    "may": [8.87],
    "jun": [6.73],
    "jul": [12.4],
    "aug": [5.17, 10.87, 17.93],
    "sep": [6, 14, 25.51],
    "oct": [8, 14.8],
    "nov": [5.9, 11.4],
    "dec": [5.47, 10.97, 15.67, 20.37, 25.42],
}
start = 0
for name, duration, *_ in plan["months"]:
    if name in folds:
        for edge in [0, *folds[name]]:
            turn(start + edge)
            type_line(start + edge + 0.12, 0.53, 5, -0.14)
            type_line(start + edge + 0.97, 0.81, 10)
    if name == "mar":
        for j in range(5):
            click(start + 1.91 + j * 2.49, 0.39, 0.11, 205)
            click(start + 2.03 + j * 2.49, 0.58, 0.081, 567)
        for at in [2.13, 3.49, 6.5]:
            cue(start + at, 1.37, -0.33, 0.032, 250, 2990)
    if name == "apr":
        for j in range(27):
            click(start + 2.24 + j * 0.072, 0.48, 0.082, rng.uniform(520, 760))
        for j in range(34):
            click(start + 9.35 + j * 0.127, -0.61, 0.051, 244)
        cue(start + 10.82, 2.99, 0.51, 0.03, 125, 1660)
        strike(start + 13.79, 0.41)
    if name == "may":
        for j, at in enumerate([2, 3.85, 5.85]):
            cue(start + at, 1.61, -0.56 + j * 0.51, 0.029, 472, 2690)
            for k in range(9):
                click(
                    start + at + 0.17 * k,
                    -0.68 + j * 0.51 + k * 0.038,
                    0.066,
                    228 + 49 * (k % 3),
                )
        strike(start + 7.45, 0.76)
        type_line(start + 10.27, 2.1, 9, -0.7)
    if name == "jun":
        cue(start + 3.16, 1.19, 0.52, 0.04)
        lab = start + 6.73
        for j in range(38):
            click(lab + 1.29 + j * 0.113, 0.63, 0.037, 182)
        for j in range(4):
            cue(lab + 2 + j, 1.96, 0.22 + 0.14 * j, 0.024, 206, 2100)
        cue(lab + 3.47, 1.67, 0.56, 0.035, 166, 1075)
        strike(lab + 5.14, 0.47)
        cue(lab + 5.19, 1.5, 0.49, 0.027, 341, 1701)
    if name == "jul":
        for j, k in enumerate([21, 7]):
            for i in range(k):
                click(
                    start + 1.32 + 2.3 * j + 2.65 * i / k, -0.48 + 0.58 * j, 0.076, 420
                )
        # The source tail is quiet. Leave room around the connection and key strikes.
        cue(start + 13.53, 1.66, -0.33, 0.053, 140, 1880)
        strike(start + 15.02, 0.07)
        type_line(start + 15.33, 0.97, 9)
        cue(start + 16.88, 1.92, 0.04, 0.021, 422, 2750)
        type_line(start + 17.26, 1.32, 16, 0.07)
    if name in ("aug", "oct", "nov"):
        at = start + ({"aug": 5.17, "oct": 0, "nov": 0}[name])
        for i in range(4):
            click(at + 1.37 + i * 0.46, 0.44, 0.125, 204 - 18 * i)
        cue(at + 2.67, 1.96, 0.57, 0.027, 518, 4048)
    if name == "aug":
        for i in range(25):
            click(start + 1.03 + i * 0.139, 0.67, 0.043, 196)
        cue(start + 14.22, 0.56, 0.4, 0.05)
        strike(start + 14.78, 0.46)
        cue(start + 19.43, 1.3, -0.32, 0.042)
        strike(start + 20.72, 0.06)
        cue(start + 21.03, 1.76, 0.25, 0.037)
    if name == "sep":
        for i in range(3):
            cue(start + 6.51 + i * 2.41, 2.09, 0.47, 0.03, 186, 2712)
        strike(start + 9.44, 0.41)
        for i in range(7):
            click(start + 17.05 + i * 0.17, -0.44, 0.058, 435)
        strike(start + 18.31, -0.44)
        cue(start + 19.65, 0.51, 0.42, 0.037)
        cue(start + 26.24, 1.84, -0.31, 0.042)
        click(start + 28.12, -0.13, 0.17, 619)
    if name == "oct":
        for i in range(10):
            click(start + 3.31 + i * 0.16, 0.23 + i * 0.051, 0.082, 256)
        for at, side in [(9.03, -0.41), (15.82, 0.42), (18.45, -0.45)]:
            cue(start + at, 2.11, side, 0.045, 212, 3312)
            strike(start + at + 2.12, side)
    if name == "nov":
        for i in range(49):
            cue(start + 7.1 + 0.053 * i, 0.049, -0.5, 0.046, 2000, 6980)
        cue(start + 12.45, 2.37, -0.52, 0.046)
        strike(start + 14.71, -0.47)
    if name == "dec":
        cue(start + 0.2, 2.15, 0.44, 0.036, 130, 1280)
        click(start + 2.35, 0.42, 0.135, 223)
        type_line(start + 3.05, 1.33, 12, 0.1)
        strike(start + 4.83, 0.43)
        cue(start + 6.75, 1.2, -0.49, 0.043, 155, 2230)
        strike(start + 7.95, -0.42)
        for at in [10.97, 15.67]:
            for i in range(4):
                cue(start + at + 0.8 + i * 0.16, 0.63, 0.45, 0.024, 584, 3768)
        cue(start + 21.83, 0.5, 0.1, 0.035)
        for i in range(3):
            cue(start + 26.4 + i * 0.34, 0.89, -0.46, 0.027, 584, 3768)
        turn(start + 30.5)
        for at, keys in [(30.79, 5), (32.82, 3), (34.59, 14), (36.41, 12)]:
            type_line(start + at - 0.18, 0.61, keys, -0.27)
            cue(start + at + 1.19, 1.34, -0.36, 0.012, 1040, 4600)
            cue(start + at + 1.44, 1.10, 0.65, 0.013, 730, 5500)
    start = round(start + duration, 1)

score = np.zeros_like(fx)
sections = json.loads(Path("../../script/music-map.json").read_text())["sections"]
for base, left, right in plan["song"]:
    part = recording[pos(left) : pos(right)]
    score[pos(base) : pos(base) + len(part)] = part
    for section in sections:
        name, (a, b) = section["id"], section["songSeconds"]
        if not name.startswith(("instrumental", "outro")) or a < left or a >= right:
            continue
        begin, end = pos(base + a - left), pos(base + b - left)
        # Preserve the already matched first six seconds, soften effects under each bridge.
        begin = max(begin, pos(6.1))
        fx[begin:end] *= np.interp(
            np.arange(end - begin),
            [0, 7200, end - begin - 7200, end - begin],
            [1, 0.42, 0.42, 1],
        ).astype("f")[:, None]
# The Words master ramps its own score in over three frames at 138.9 seconds.
score[-pos(0.55) :] *= np.linspace(1, 0.78, pos(0.55), dtype="f")[:, None]
score[-pos(0.06) :] *= np.linspace(1, 0, pos(0.06), dtype="f")[:, None]
mix = limit(score + fx)
assert np.array_equal(mix[: pos(6)], wavfile.read(out / "jan6-633.wav")[1])
for name, track in [("year", mix), ("foley", fx)]:
    wavfile.write(out / (name + ".wav"), rate, track)
    print(name, len(track), abs(track).max(), 10 * np.log10(np.mean(track**2)))
