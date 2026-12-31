"""Lay original action cues over one continuous edit of the local Dylan recording."""

import hashlib
from pathlib import Path
import os
import subprocess

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
from scipy.ndimage import maximum_filter1d, uniform_filter1d

RATE = 48000
START = 759 * 1600
JANUARY = 1140 * 1600
END = JANUARY + 180 * 1600
PROJECT = Path("../../../local")
SOURCE = PROJECT / "assets/audio/times-they-are-a-changin-bob-dylan.mp3"
EXPECTED = "87c4471af443c8d024fac734bc721ba713e25106528e97e612cad7a0464acfe6"
if hashlib.sha256(SOURCE.read_bytes()).hexdigest() != EXPECTED:
    raise ValueError(f"Project recording changed: {SOURCE}")
raw = subprocess.check_output(
    [
        "ffmpeg",
        "-hide_banner",
        "-loglevel",
        "error",
        "-nostdin",
        "-threads",
        "1",
        "-i",
        str(SOURCE),
        "-t",
        "69.3",
        "-f",
        "f32le",
        "-ac",
        "2",
        "-ar",
        str(RATE),
        "-",
    ]
)
recording = np.frombuffer(raw, dtype="<f4").reshape(-1, 2)
if recording.shape != (START + END, 2):
    raise ValueError(f"Unexpected decoded recording shape: {recording.shape}")
root = Path(__file__).resolve().parent / "out/phrased"
fx = np.zeros((END, 2), dtype=np.float32)
roll = np.random.default_rng(121)
# Decode from sample zero to preserve gapless MP3 trimming and resampler phase.
score = recording[START:]


def layer(time, signal, amp, pan):
    start = round(time * RATE)
    dest = fx[start : start + len(signal)]
    gains = np.sqrt([(1 - pan) * 0.5, (1 + pan) * 0.5])
    dest += signal[: len(dest), None] * gains * amp


def air(time, duration, low, high, amp, pan=0, attack=0.08, tail=1.3):
    n = round(duration * RATE)
    noise = sosfilt(
        butter(2, [low, high], fs=RATE, btype="bandpass", output="sos"),
        roll.standard_normal(n),
    )
    u = np.arange(n) / n
    envelope = np.minimum(1, u / attack) * (1 - u) ** tail
    layer(time, envelope * noise / noise.std(), amp, pan)


def knock(time, hz, amp, pan=0, decay=0.019):
    u = np.arange(round(RATE * decay * 7)) / RATE
    tone = np.sin(2 * np.pi * hz * (u + 0.00043 * (1 - np.exp(-850 * u))))
    tone += 0.53 * np.sin(2 * np.pi * hz * 1.652 * u + 0.46)
    layer(time, tone * np.exp(-u / decay) * np.minimum(1, 3600 * u), amp, pan)
    air(time, 0.028, 990, 8300, amp * 0.32, pan, 0.012, 3)


def key(time, pan, force):
    knock(time, 202, force, pan, 0.026)
    knock(time + 0.008, 821, force * 0.38, pan, 0.013)
    knock(time + 0.055, 416, force * 0.38, pan, 0.012)


# The preceding shot already clicked. Start with the erasure and key travel.
air(0, 0.37, 123, 4600, 0.051, 0.6, 0.02)
knock(0.03, 162, 0.095, 0.48)
for i, t in enumerate([0.63, 0.71, 0.81, 0.93, 1.04, 1.12, 1.21, 1.32, 1.41, 1.54, 2]):
    key(t, -0.46 + 0.089 * i, 0.109 if i != 10 else 0.24)
air(1.99, 0.58, 45, 220, 0.085)
for i in range(30):
    pan = roll.uniform(-0.91, 0.91)
    air(2.02 + 0.054 * (i % 7), 0.88, 170, 2300, 0.0055, pan, 0.53)
    knock(3.04 + roll.random() * 0.6, roll.uniform(630, 2390), 0.02, pan, 0.009)
for i in range(49):
    t = 3.32 + i * 0.037
    knock(t, roll.uniform(366, 1015), 0.023, roll.uniform(-0.8, 0.8), 0.012)
for i in range(20):
    air(
        4.58 + i * 0.18,
        0.26 + roll.random() * 0.2,
        670,
        5480,
        0.011,
        roll.uniform(-0.9, 0.9),
        0.24,
    )
knock(6.01, 118, 0.137, -0.6, 0.053)
air(6.6, 1.8, 65, 290, 0.039, 0.21, 0.41)
knock(8.4, 93, 0.16, -0.1, 0.073)
# Bow direction reverses at a quarter cycle. Friction peaks midway between turns.
for i in range(12):
    t = 8.7 + i / 2.52
    pan = 0.24 * (-1) ** i
    air(t - 0.18, 0.37, 150, 1020, 0.042 + 0.002 * i, pan, 0.43, 0.8)
    air(t - 0.16, 0.32, 1530, 6930, 0.017, pan, 0.32, 0.95)
    knock(t + 0.18, 276 + 18 * (i % 3), 0.037, pan, 0.036)
for t in roll.uniform(10.1, 13.33, 72):
    knock(t, roll.uniform(1340, 5110), 0.018, roll.uniform(-0.5, 0.5), 0.004)
air(11.85, 2.75, 70, 392, 0.064, 0, 0.45, 0.55)
# A short snap, the rightward arc, and the return to the coal bed at f429.
knock(12.2, 1600, 0.068, 0, 0.012)
air(12.2, 1.08, 1070, 4800, 0.031, 0.3, 0.38)
air(13.29, 1.05, 392, 3687, 0.046, 0.08, 0.51)
air(13.21, 4.32, 52, 241, 0.063, -0.19, 0.28, 0.82)
knock(14.3, 77, 0.168, -0.07, 0.12)
air(14.29, 2.17, 267, 3100, 0.046, -0.21, 0.13, 1.05)
for t in roll.uniform(14.5, 16.87, 49):
    knock(t, roll.uniform(800, 4050), 0.043 * (17 - t) / 2.5, -0.31, 0.005)
# Crank dead centres, flywheel rattle and valve vent.
for i in range(23, 31):
    t = i * np.pi / 4.8
    near = min(1, 0.25 + (t - 15) / 1.7)
    knock(t, 99, 0.16 * near, 0.4, 0.086)
    knock(t + 0.034, 476, 0.062 * near, 0.46, 0.09)
    air(t, 0.46, 700, 6290, 0.028, 0.22)
    air(t + 0.07, 0.5, 43, 160, 0.045, 0.33, 0.24)
air(17.85, 2.87, 1153, 9100, 0.061, -0.2, 0.26, 0.73)
for i in range(5):
    t = 20.3 + (0.5 + i) * np.pi / 5.1
    pan = 0.67 * (-1) ** i
    air(t - 0.52, 0.54, 244, 2710, 0.038, pan, 0.63, 0.5)
    knock(t, 226, 0.167, pan, 0.04)
    knock(t + 0.056, 327, 0.083, pan, 0.026)
air(22.87, 1.72, 810, 5860, 0.026, 0, 0.24)
for i in range(28):
    knock(
        23.53 + i * 0.073,
        roll.uniform(1330, 3410),
        0.034,
        roll.uniform(-0.7, 0.7),
        0.014,
    )
knock(25.79, 64, 0.144, 0, 0.17)
air(25.61, 1.32, 250, 7200, 0.027, 0, 0.19)
air(26.45, 4.66, 49, 117, 0.018, 0.03, 0.08, 0.49)
for t, k in zip(
    [28.07, 28.43, 28.72, 29.12, 29.54, 29.92, 30.38], [4, 2, 4, 8, 12, 2, 3]
):
    key(t, (k - 6) / 12, 0.172)
air(30.61, 0.86, 293, 1490, 0.03, 0.65, 0.24)
knock(31.63, 1110, 0.042, 0.2)
knock(32.06, 1437, 0.064, 0.4)
air(32.12, 0.9, 663, 1833, 0.013, -0.2, 0.55)
knock(33.14, 796, 0.072, -0.36)
for i in range(8):
    air(33.17 + i * 0.106, 0.29, 263, 6100, 0.031, -0.42 + 0.11 * i, 0.33)
knock(34.11, 106, 0.174, 0, 0.071)
for i in range(16):
    knock(33.99 + i * 0.049, 489, 0.042, -0.68 + 0.085 * i)
air(34.69, 0.92, 670, 3920, 0.02, 0.4, 0.43)
knock(35.64, 284, 0.079, 0.71)
air(36.96, 0.74, 772, 4722, 0.015, 0.63, 0.33)
knock(37.72, 165, 0.051, 0.72)

# The cold-open tail remains in its own shot. Dylan continues without a restart into January.
for seconds, gain in [(0.014, 0.12), (0.038, 0.078), (0.067, 0.039)]:
    delay = round(seconds * RATE)
    fx[delay:] += fx[:-delay, ::-1] * gain
# Make room for the reed sustain and keep the incoming voice above the furnace.
fx[:JANUARY] *= np.interp(
    np.arange(JANUARY) / RATE,
    [6.1, 6.6, 7.3, 11.95, 12.6, 13.9, 14.3, 15.7, 16.5],
    [1, 0.55, 0.34, 0.34, 0.62, 0.7, 0.48, 0.75, 1],
)[:, None]
if jan_foley := os.environ.get("JAN_FOLEY"):
    rate, samples = wavfile.read(jan_foley, mmap=True)
    assert rate == RATE and samples.dtype.kind == "f" and samples.shape[1] == 2
    fx[JANUARY:] = samples[: END - JANUARY]
mix = score + fx
peak = maximum_filter1d(abs(mix).max(axis=1), size=1440)
level = uniform_filter1d(np.minimum(1, 0.79 / np.maximum(peak, 1e-6)), size=440)
mix *= level[:, None]
root.mkdir(parents=True, exist_ok=True)
wavfile.write(root / "music.wav", RATE, score)
wavfile.write(root / "foley.wav", RATE, fx[:JANUARY])
wavfile.write(root / "mix44.wav", RATE, mix)
wavfile.write(root / "mix.wav", RATE, mix[:JANUARY])
report = subprocess.run(
    [
        "ffmpeg",
        "-hide_banner",
        "-threads",
        "1",
        "-filter_threads",
        "1",
        "-i",
        str(root / "mix.wav"),
        "-af",
        "ebur128=peak=true:framelog=verbose",
        "-f",
        "null",
        "-",
    ],
    capture_output=True,
    text=True,
    check=True,
).stderr.split("Summary:")[-1]
print(report)
