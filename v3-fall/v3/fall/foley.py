"""All cues use the same 30 fps timeline as the drawings."""

import sys
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

SR = 48000
STEP = SR // 30
rng = np.random.default_rng(260104)
sound = np.zeros((240 * STEP, 2))


def put(frame, signal, gain, pan=0):
    start = round(frame * STEP)
    stereo = np.column_stack([signal, signal]) if signal.ndim == 1 else signal
    dest = sound[start : start + len(signal)]
    dest += stereo[: len(dest)] * gain * np.sqrt([1 - pan, 1 + pan])


def time(seconds):
    return np.arange(round(seconds * SR)) / SR


def rub(frame, seconds, lo, hi, gain, pan=0, attack=0.1):
    t = time(seconds)
    band = butter(3, [lo, hi], "bandpass", fs=SR, output="sos")
    noise = sosfilt(band, rng.normal(size=len(t)))
    envelope = np.interp(t / seconds, [0, attack, 1], [0, 1, 0])
    put(frame, noise / noise.std() * envelope, gain, pan)


def knock(frame, freq, decay, gain, pan=0):
    t = time(decay * 7)
    body = np.sin(2 * np.pi * freq * (t + 0.004 * (1 - np.exp(-110 * t))))
    put(frame, body * np.exp(-t / decay), gain, pan)
    rub(frame, decay, 500, 3900, gain * 0.17, pan, 0.04)


def blast():
    # A sharp crack, then the slower pressure front. The reflections stop before the seat hits.
    t = time(0.49)
    crack = rng.standard_normal(len(t)) * np.exp(-t * 72)
    pressure = np.sin(2 * np.pi * (46 * t + 2.4 * (1 - np.exp(-t * 42)))) * np.exp(
        -t * 6
    )
    mid = np.sin(2 * np.pi * (153 * t + 2 * (1 - np.exp(-t * 50)))) * np.exp(-t * 9)
    dry = 0.28 * crack + 0.57 * pressure + 0.28 * mid
    echo = np.zeros((len(t), 2))
    for delay, gain, pan in [
        (0, 1, 0),
        (0.031, 0.34, -0.55),
        (0.076, 0.32, 0.6),
        (0.127, 0.22, -0.7),
        (0.21, 0.15, 0.5),
    ]:
        n = round(delay * SR)
        echo[n:] += gain * dry[: len(t) - n, None] * np.sqrt([1 - pan, 1 + pan])
    echo *= np.clip((0.49 - t) * 19, 0, 1)[:, None]
    put(88, echo, 0.94)
    rub(88, 0.35, 79, 560, 0.16, 0.03, 0.035)
    rub(89, 0.385, 580, 2900, 0.065, -0.1, 0.013)


def performance():
    blast()
    rub(0, 3.45, 60, 420, 0.013, 0.18, 0.61)
    rub(33, 2.30, 200, 1400, 0.063, 0.22, 0.94)
    rub(62, 1.34, 2300, 5000, 0.026, -0.25, 0.96)
    for f in (4, 9, 17, 23, 30, 34, 39, 42, 45, 49, 52, 55, 57, 59, 61, 63, 65):
        knock(f, rng.uniform(480, 630), 0.012, 0.061, 0.3)
    rub(68, 0.58, 450, 4300, 0.034, -0.23, 0.62)
    knock(84, 181, 0.044, 0.29, 0.17)
    rub(89, 0.33, 650, 3200, 0.073, 0.11, 0.67)
    rub(95, 0.29, 140, 790, 0.078, -0.16, 0.8)
    knock(104, 74, 0.099, 0.67, -0.21)
    knock(104.23, 137, 0.051, 0.32, -0.23)
    knock(105, 246, 0.038, 0.18, -0.27)
    rub(105, 0.32, 160, 1900, 0.086, -0.31, 0.21)
    t = time(0.31)
    phase = (
        np.cumsum(410 + 105 * np.sin(19 * t) + 42 * np.sin(109 * t)) * 2 * np.pi / SR
    )
    put(
        105,
        np.sin(np.pi * t / 0.31) * (np.sin(phase) + 0.34 * np.sin(2 * phase)),
        0.069,
        -0.35,
    )
    knock(117, 179, 0.054, 0.15, -0.32)
    rub(121, 0.23, 620, 2650, 0.019, -0.42)
    rub(157, 0.94, 650, 2320, 0.021, -0.18, 0.67)
    rub(183, 1.47, 360, 1350, 0.026, -0.18, 0.29)
    rub(185, 1.5, 1250, 5100, 0.007, -0.17, 0.31)


def opening(action, *, effects_only=False, ordered=False):
    global sound
    sound = np.zeros((780 * STEP, 2))
    sound[: 53 * STEP] = action[70 * STEP : 123 * STEP]
    sound[:240] *= np.linspace(0, 1, 240)[:, None]
    sound[53 * STEP - 240 : 53 * STEP] *= np.linspace(1, 0, 240)[:, None]
    knock(53, 105, 0.056, 0.29)
    rub(90, 0.73, 220, 940, 0.036, -0.24, 0.56)
    rub(93, 0.53, 1400, 4700, 0.014, 0.23, 0.42)
    knock(110, 132, 0.047, 0.085)
    knock(153, 210, 0.032, 0.14)

    from score import compose

    sound += compose(SR, STEP, len(sound), effects_only=effects_only, ordered=ordered)
    knock(757, 290, 0.022, 0.19)
    sound[759 * STEP :] = 0


if __name__ == "__main__":
    name = sys.argv[1]
    performance()
    if name == "opening":
        opening(sound)
    sound = np.tanh(sound * 1.9)
    sound *= 0.79 / np.abs(sound).max()
    wavfile.write(Path(sys.argv[2]) / (name + ".wav"), SR, sound.astype("float32"))
