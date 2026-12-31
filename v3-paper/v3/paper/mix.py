"""Local recording plus deterministic stereo effects. All positions in seconds."""

import hashlib
import json
import os
from pathlib import Path
import subprocess

import numpy as np
from scipy import signal
from scipy.io.wavfile import write

rate = 48000
root = Path("../..")
source = json.loads((root / "script/music-map.json").read_text())
song = root / source["file"]
assert hashlib.sha256(song.read_bytes()).hexdigest() == source["recording"]["sha256"]
length = round(39.4 * rate)
raw = subprocess.check_output(
    [
        "ffmpeg",
        "-v",
        "error",
        "-threads",
        "1",
        "-i",
        song,
        "-t",
        "39.4",
        "-ar",
        str(rate),
        "-ac",
        "2",
        "-f",
        "f32le",
        "-",
    ]
)
music = np.frombuffer(raw, "<f4").reshape(length, 2)
fx = np.zeros_like(music)
rng = np.random.default_rng(206)


def times(seconds):
    return np.arange(round(seconds * rate)) / rate


def texture(t, low, high):
    noise = rng.standard_normal(len(t))
    filt = signal.butter(2, (low, high), btype="bandpass", fs=rate, output="sos")
    sound = signal.sosfilt(filt, noise)
    return sound / sound.std()


def put(start, sound, pan, gain):
    index = round(start * rate)
    end = min(length, index + len(sound))
    stereo = np.sqrt([(1 - pan) * 0.5, (1 + pan) * 0.5])
    fx[index:end] += sound[: end - index, None] * gain * stereo


def tap(start, pan, gain, pitch=370):
    t = times(0.145)
    tick = texture(t, 1600, 7600) * np.exp(-t * 330)
    wood = np.sin(2 * np.pi * pitch * t) * np.exp(-t * 56)
    put(start, tick + wood * 0.89, pan, gain)


def rub(start, duration, pan, gain, band=(380, 5400)):
    t = times(duration)
    pulse = 0.75 + 0.2 * np.sin(t * 120) + 0.12 * np.cos(t * 513)
    put(
        start,
        texture(t, *band) * np.sin(np.pi * t / duration) ** 1.6 * pulse,
        pan,
        gain,
    )


def press(start, pan, gain):
    t = times(0.32)
    strike = np.sin(2 * np.pi * (136 * t - 149 * t * t)) * np.exp(-t * 26)
    put(start, strike + 0.7 * texture(t, 140, 750) * np.exp(-t * 60), pan, gain)
    tap(start + 0.013, pan, gain * 0.73, 288)
    tap(start + 0.072, pan, gain * 0.35, 221)


annual = os.getenv("PAPER_YEAR") == "1"

# Compositor: lead type strikes across the stage, a rasp under the straightedge.
for start, span, count, left, right in [
    (0.26, 1.07, 4, -0.24, 0.18),
    (1.04, 1.23, 6, -0.8, -0.12),
    (2.76, 0.75, 8, -0.8, -0.34),
    (6.57 if annual else 6.84, 0.44, 5, -0.76, -0.4),
    (9.49, 1.05, 10, -0.41, 0.61),
    (15.52, 0.78, 11, -0.39, 0.72),
    (17.58 if annual else 16.21, 0.51 if annual else 0.97, 15, -0.37, 0.79),
    (20.89, 1.02, 8, -0.8, 0.53),
    (28.24, 1.07, 8, -0.33, 0.71),
]:
    for i in range(count):
        f = (i + 1) / count
        # Invert the smoothstep used for typesetting.
        at = 0.5 - np.sin(np.arcsin(1 - 2 * f) / 3)
        tap(
            start + at * span,
            left + (right - left) * f,
            rng.uniform(0.051, 0.09),
            rng.uniform(285, 460),
        )
for start in [
    0.12,
    3.13 if annual else 3.58,
    4.18 if annual else 5.02,
    6.57 if annual else 6.42,
    9.29,
    13.35,
    20.68,
    23.73,
    28,
    31.56,
]:
    rub(start, 0.56, -0.22, 0.022)
    tap(start + 0.56, 0.32, 0.075)
for start in [9.04, 20.51 if annual else 20.04, 27.26, 35.05]:
    rub(start, 0.81, -0.47, 0.043, (150, 1900))
    rub(start + 0.21, 0.78, 0.41, 0.038, (580, 4400))
press(0.33, 0, 0.14)
# Cup: pellets land, liquid rises, then the cup touches the counter.
for j in range(15):
    t = times(0.076)
    bubble = np.sin(2 * np.pi * rng.uniform(340, 790) * t * (1 + 8 * t)) * np.exp(
        -t * 70
    )
    put(1.51 + 0.064 * j, bubble, 0.54, 0.087)
rub(1.26, 1.32, 0.55, 0.043, (210, 1700))
press(2.27, 0.5, 0.19)
for s in ([4.07, 5.12] if annual else [4.52, 5.96]):
    press(s, -0.37, 0.11)
# Reel motor and intermittent sprockets. Swallow crosses out of the film.
press(11.2, -0.54, 0.15)
for i in range(122):
    pos = 10.52 + i * 0.08
    tap(pos, -0.52, 0.027 if i % 4 else 0.047, 230 + (i % 2) * 56)
    rub(pos, 0.039, -0.47, 0.011, (460, 3050))
for i in range(6):
    rub(18.66 + i * 0.43, 0.26, -0.7 + i * 0.26, 0.047, (430, 3210))
# Servo with a decelerating gear whine, gripper contact, soft fabric.
for s, d in [(21.85, 1.88), (24.37, 1.84), (26.3, 1.06)]:
    t = times(d)
    speed = np.sin(np.pi * t / d)
    phase = np.cumsum((181 + 401 * speed) * 2 * np.pi / rate)
    put(s, (np.sin(phase) + 0.4 * np.sin(phase * 3)) * speed, 0.57, 0.028)
    rub(s, d, 0.63, 0.024, (221, 1700))
for s in [23.73, 26.21, 27.36]:
    tap(s, 0.62, 0.125, 622)
    tap(s + 0.047, 0.46, 0.092, 406)
rub(24.43, 1.84, 0.5, 0.055, (415, 4100))
press(26.21, 0.44, 0.12)
for s in [28.69, 29.36, 30.26, 30.52, 31.19, 32.09, 32.65]:
    tap(s, -0.42 if s < 32.5 else 0.46, 0.114, 540)
    tap(s + 0.031, -0.34, 0.058, 310)
press(37.65, 0, 0.28)
rub(37.86, 1.33, 0.46, 0.033)
# Give short impacts space with a shallow local dip in the recording.
clock = times(39.4)
gain = np.interp(
    clock, [0, 0.33, 36.85, 37.65, 38.9, 39.4], [0.36, 0.74, 0.74, 0.48, 0.21, 0]
)
for s in [2.27, 5.96, 11.2, 23.73, 26.21, 32.65]:
    gain *= 1 - 0.17 * np.exp(-(((clock - s) / 0.16) ** 2))
mix = music * gain[:, None] + fx
write("out/mix.wav", rate, mix.astype("float32"))
print(
    "Recording / foley RMS (dBFS)",
    *[
        round(10 * np.log10(np.mean(track**2)), 2)
        for track in [music * gain[:, None], fx]
    ]
)
