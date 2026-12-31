"""Preserve the delivered recording and hand back to the October work-order sounds."""

import json
from pathlib import Path
import subprocess as sp
import hashlib

import numpy as np
from scipy.io import wavfile
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from scipy.signal import butter, sosfilt

out = Path("out/v5")
rate = 48000
step = 1600
start = 5802 * step
n = 480 * step
track = Path("../../assets/audio/times-they-are-a-changin-bob-dylan.mp3")
assert (
    hashlib.sha256(track.read_bytes()).hexdigest()
    == "87c4471af443c8d024fac734bc721ba713e25106528e97e612cad7a0464acfe6"
)
recording = np.frombuffer(
    sp.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            track,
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
first = start - round(136.5 * rate)
score = recording[first : first + n]
_, foley = wavfile.read("out/year/foley.wav", mmap=True)
_, year = wavfile.read("out/year/year.wav", mmap=True)
original = year[start : start + n]
# Carry over the incoming seven arrows and the outgoing letter. Remove the two old story hits.
weight = np.interp(np.arange(n) / step, [0, 4, 12, 447, 461], [1, 1, 0, 0, 1]).astype(
    "f"
)
fx = foley[start : start + n] * weight[:, None]
rng = np.random.default_rng(5802)


def paper(frame, frames, pan, band, volume, hit=False):
    noise = sosfilt(
        butter(2, band, "bandpass", fs=rate, output="sos"),
        rng.standard_normal(step * frames),
    )
    t = np.arange(len(noise)) / len(noise)
    envelope = np.exp(-t * 8) if hit else np.sin(np.pi * t) ** 2
    samples = noise / noise.std() * volume * envelope
    fx[frame * step : (frame + frames) * step] += samples[:, None] * np.sqrt(
        [(1 - pan) * 0.5, (1 + pan) * 0.5]
    )


for j in range(3):
    paper(16 + 3 * j, 5, 0.45, (190, 1000), 0.078, True)
    paper(119 + 2 * j, 5, -0.6 + j * 0.6, (1370, 5230), 0.038, True)
    paper(227 + 4 * j, 6, -0.45, (450, 1860), 0.061, True)
for f in [90, 199, 304]:
    paper(f, 25, -0.32, (330, 1700), 0.023)
    paper(f + 6, 18, 0.45, (1450, 5420), 0.017)
paper(340, 7, 0.21, (165, 710), 0.09, True)
paper(459, 16, 0.13, (325, 3140), 0.024)
combined = score + fx
peak = maximum_filter1d(abs(combined).max(axis=1), size=1440)
level = uniform_filter1d(np.minimum(1, 0.79 / np.maximum(peak, 1e-6)), size=440)
mix = combined * level[:, None]
for edge in [slice(None, step), slice(-step, None)]:
    assert np.array_equal(mix[edge], original[edge])
for name, samples in [("mix", mix), ("foley", fx)]:
    assert samples.shape == (n, 2) and samples.dtype == np.float32
    wavfile.write(out / f"names-{name}.wav", rate, samples)
    print(name, len(samples), abs(samples).max())


def timestamp(frame):
    millis = round(frame * 1000 / 30)
    return f"00:00:{millis//1000:02d},{millis%1000:03d}"


pages = json.loads(Path("v5/names.json").read_text())
with (out / "names.srt").open("w") as srt:
    for i, page in enumerate(pages, 1):
        print(i, file=srt)
        print(timestamp(page["start"]), "-->", timestamp(page["stop"]), file=srt)
        print(page["caption"], file=srt)
        print(file=srt)
