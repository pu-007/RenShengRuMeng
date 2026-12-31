"""Two dry stems on the 30 fps assembly grid. No score or room track."""

from pathlib import Path
import hashlib
import os
import sys

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

v10 = "--v10" in sys.argv
v8 = v10 or "--v8" in sys.argv
out = Path("out/v10" if v10 else "out/v8" if v8 else "out/v7")
rate = 48000
step = 1600
rng = np.random.default_rng(703)


def sound(track, start, seconds, band, gain, pan, strike=False):
    count = round(seconds * rate)
    t = np.arange(count) / rate
    filt = butter(2, band, fs=rate, output="sos", btype="bandpass")
    friction = sosfilt(filt, rng.standard_normal(count))
    signal = friction / friction.std()
    if strike:
        signal += 2.1 * np.sin(2 * np.pi * band[0] * t)
        signal *= np.exp(-7 * t / seconds)
    else:
        signal *= np.sin(np.pi * t / seconds) ** 2
    offset = start * step
    track[offset : offset + count] += (
        signal[:, None] * gain * np.sqrt([1 - pan, 1 + pan])
    )


def save(name, track):
    path = out / (name + "-foley.wav")
    temp = path.with_suffix(".tmp.wav")
    wavfile.write(temp, rate, track)
    os.replace(temp, path)


base = Path("out/v6/foley.wav")
assert (
    hashlib.sha256(base.read_bytes()).hexdigest()
    == "1b6bd967ec44307f2183da504aa9f02dcf6fb9eeca1e0227eb03cc5d3f2a276e"
)
sr, dry = wavfile.read(base)
assert sr == rate and dry.shape == (1320 * step, 2)
words = dry[: 1260 * step].copy()
words[1200 * step : 1210 * step] *= np.linspace(1, 0, 10 * step)[:, None]
words[1210 * step :] = 0
# Quiet wood taps at the rocker's turning points, paper at the box flap.
for f in [825, 838, 852, 865]:
    sound(words, f, 0.117, (276, 1240), 0.037, -0.29, True)
for f in [1096, 1100, 1104]:
    sound(words, f, 0.064, (520, 3870), 0.022, -0.55, True)
sound(words, 1129, 0.33, (218, 2200), 0.043, 0.49)
sound(words, 1149, 0.13, (155, 1240), 0.06, 0.42, True)
sound(words, 1201, 1.45, (272, 3600), 0.043, -0.25)
sound(words, 1226, 0.91, (775, 5500), 0.029, 0.62)
if v8:
    # The carton already lands on the existing f1149 paper hit.
    for f, pan in [(835, -0.2), (902, -0.24), (969, 0.18), (1036, 0), (1103, 0.07)]:
        sound(words, f, 0.055, (610, 3980), 0.018, pan, True)
save("words", words)

questions = np.zeros((540 * step, 2), dtype=np.float32)
sound(questions, 0, 0.85, (402, 4980), 0.033, 0.34)
for f in range(3, 24, 2):
    sound(questions, f, 0.08, (195, 3540), 0.024, 0.73 - f / 18, True)
for index, f in enumerate([24, 114, 195, 261, 330, 423]):
    energy = [0.046, 0.041, 0.034, 0.035, 0.051, 0.025][index]
    sound(questions, f - 5, 0.48, (355, 3072), energy * 0.57, -0.21)
    sound(questions, f + 9, 0.105, (276, 3105), energy * 0.78, -0.2, True)
    sound(questions, f + 15, 0.127, (161, 2330), energy, 0.15, True)
for f in range(351, 413, 6):
    sound(questions, f, 0.061, (352, 2327), 0.014, 0, True)
sound(questions, 446, 1.62, (308, 1810), 0.011, 0.03)
if v8:
    for index, first in enumerate([24, 114, 195, 261, 330, 423]):
        pan = -0.57 if index % 2 == 0 else 0.57
        sound(questions, first + 31, 0.062, (430, 3300), 0.016, pan, True)
        sound(questions, first + 36, 0.054, (520, 3290), 0.011, -pan, True)
save("questions", questions)
