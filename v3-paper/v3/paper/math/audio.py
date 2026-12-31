"""Retain the original score samples. Move comparison effects, then strike the new type."""

import hashlib
import json
from pathlib import Path
import subprocess as sp

import numpy as np
from scipy.io import wavfile
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from scipy.signal import butter, sosfilt

out = Path("out/math/v2")
rate = 48000
rng = np.random.default_rng(1229)
start = 7092 * 1600
length = 930 * 1600
source = Path("../../assets/audio/times-they-are-a-changin-bob-dylan.mp3")
assert (
    hashlib.sha256(source.read_bytes()).hexdigest()
    == "87c4471af443c8d024fac734bc721ba713e25106528e97e612cad7a0464acfe6"
)
raw = sp.check_output(
    [
        "ffmpeg",
        "-v",
        "error",
        "-i",
        source,
        "-ac",
        "2",
        "-ar",
        "48000",
        "-f",
        "f32le",
        "-",
    ]
)
song_in = start - round(136.5 * rate)
score = np.frombuffer(raw, "<f4").reshape(-1, 2)[song_in : song_in + length]
_, original = wavfile.read("out/year/foley.wav", mmap=True)
old = original[start : start + length]
fx = np.zeros_like(score)
# Original turn at the first cut already starts in November. Preserve it and its tail.
shift = round(10.97 * rate)
end = 570 * 1600
fx[:end] = original[start + shift : start + shift + end]
fx[:24000] = old[:24000]
fx[24000:30000] += (old[24000:30000] - fx[24000:30000]) * np.linspace(1, 0, 6000)[
    :, None
]
fx[901 * 1600 :] = old[901 * 1600 :]


def impact(frame, duration, pan, gain, low, high, hit=False):
    a = frame * 1600
    time = np.arange(round(duration * rate)) / rate
    noise = sosfilt(
        butter(2, (low, high), "bandpass", fs=rate, output="sos"),
        rng.standard_normal(len(time)),
    )
    envelope = np.exp(-time * 42) if hit else np.sin(np.pi * time / duration) ** 2
    signal = noise / noise.std() * envelope * gain
    fx[a : a + len(time)] += signal[:, None] * np.sqrt([(1 - pan) / 2, (1 + pan) / 2])


for index, event in enumerate(
    json.loads(Path("math/events.json").read_text())["events"]
):
    frame = event["at"]
    pan = -0.5 + index * 0.32
    impact(frame - 2, (9 - index) / 30, pan, 0.042, 550, 4090)
    impact(frame + 7 - index, 0.19, pan, 0.15, 90, 530, True)
    impact(frame + 8 - index, 0.13, -pan, 0.068, 1630, 7800, True)
impact(frame + 10, 0.14, 0.46, 0.137, 170, 970, True)
combined = score + fx
peak = maximum_filter1d(abs(combined).max(axis=1), size=1440)
level = uniform_filter1d(np.minimum(1, 0.79 / np.maximum(peak, 1e-6)), size=440)
mix = combined * level[:, None]
_, baseline = wavfile.read("out/year/year.wav", mmap=True)
base = baseline[start : start + length]
assert np.array_equal(base[:1600], mix[:1600]) and np.array_equal(
    base[-1600:], mix[-1600:]
)
for name, samples in [("mix", mix), ("foley", fx), ("score", score)]:
    assert samples.shape == (1488000, 2)
    print(name, len(samples), abs(samples).max())
    wavfile.write(out / (name + ".part.wav"), rate, samples)
    (out / (name + ".part.wav")).replace(out / (name + ".wav"))
