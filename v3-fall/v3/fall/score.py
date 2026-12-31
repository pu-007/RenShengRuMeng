"""Original cue for the opening. Timings are zero-based picture frames."""

import numpy as np
from scipy.signal import butter, sosfilt

# Each phrase changes register, last note and rhythm to answer the previous one.
# 120 bpm gives 15 frames to the beat. Fractional beats stay sample-accurate.
PHRASES = [
    (195, [(0, 74), (0.5, 81), (0.75, 78), (1.5, 76), (2.25, 71)]),
    (240, [(0, 74), (0.5, 81), (0.75, 78), (1.5, 83), (2, 81), (3, 78), (3.5, 76)]),
    (300, [(0, 73), (0.5, 76), (0.75, 81), (1.5, 78), (2, 71), (2.75, 73), (3.5, 76)]),
    (360, [(0, 74), (0.5, 78), (1, 83), (1.25, 81), (2.25, 76), (2.5, 73)]),
    (405, [(0, 74), (0.5, 81), (0.75, 78), (1.25, 71), (1.5, 74), (2, 78), (2.5, 86)]),
    (
        465,
        [
            (0, 71),
            (0.5, 78),
            (0.75, 74),
            (1.5, 73),
            (2, 69),
            (2.5, 76),
            (3, 73),
            (3.5, 78),
        ],
    ),
    (533, [(0, 67), (1, 71), (1.5, 76), (2.25, 74), (3, 69), (3.75, 73)]),
    (
        600,
        [
            (0, 74),
            (0.5, 81),
            (0.75, 78),
            (1.5, 76),
            (2.25, 83),
            (3, 81),
            (4, 78),
            (4.5, 74),
            (5, 76),
            (5.5, 78),
        ],
    ),
    (
        690,
        [
            (0, 81),
            (0.5, 78),
            (1, 74),
            (1.25, 71),
            (1.75, 73),
            (2, 76),
            (2.5, 69),
            (3, 74),
        ],
    ),
]


def picture_effects(air, drum, ordered):
    if ordered:
        air(220, 0.29, 240, 2300, 0.024, -0.21)
        air(293, 0.38, 180, 3800, 0.046, 0.25, 0.81)
        air(305, 0.48, 810, 4750, 0.042, -0.24, 0.29)
        drum(324.4, 0.43, 76)
        air(324.4, 0.24, 170, 1750, 0.079)
        air(395, 0.34, 670, 3300, 0.041, 0.24, 0.33)
        air(482, 0.29, 670, 3300, 0.043, 0.24, 0.33)
        air(519, 0.104, 2400, 8700, 0.035, 0.44)
        air(552, 2.69, 560, 1900, 0.011, 0.33, 0.72)
        air(581, 0.48, 140, 2800, 0.038, -0.14, 0.81)
        air(610, 0.65, 640, 3300, 0.018, -0.28, 0.35)
        for f, pan in [(644, -0.6), (661, 0.1), (671, 0.64)]:
            air(f, 0.033, 1100, 5100, 0.046, pan)
        air(686, 0.41, 700, 4800, 0.039, -0.34, 0.76)
    else:
        air(240, 0.36, 240, 2300, 0.024, -0.21)
        air(418, 0.48, 180, 3800, 0.046, 0.25, 0.81)
        # Arcs above the floor. The amplitude falls away just before the landing.
        air(432, 0.59, 810, 4750, 0.042, -0.24, 0.29)
        drum(455, 0.43, 76)
        air(455, 0.245, 170, 1750, 0.079)
        air(465, 0.104, 2400, 8700, 0.035, 0.44)
        air(530, 0.29, 670, 3300, 0.055, 0.24, 0.33)
        air(592, 0.28, 140, 2800, 0.053, -0.14, 0.91)
        air(605, 2.69, 560, 1900, 0.011, 0.33, 0.72)
        air(681, 0.47, 700, 4800, 0.039, -0.34, 0.76)
    for i, f in enumerate([717, 723, 728, 732, 736, 739, 742, 744, 746]):
        air(f, 0.027, 1900, 6200, 0.046, -0.55 + i * 0.13)


def compose(rate, step, samples, *, effects_only=False, ordered=False):
    rng = np.random.default_rng(405455)
    bus = np.zeros((samples, 2))

    def add(frame, wave, gain, pan=0):
        start = round(frame * step)
        dest = bus[start : start + len(wave)]
        dest += wave[: len(dest), None] * np.sqrt([1 - pan, 1 + pan]) * gain

    def clock(duration):
        return np.arange(round(duration * rate)) / rate

    def tone(frame, midi, length, gain, pan=0, voice="pluck"):
        t = clock(length)
        hz = 440 * 2 ** ((midi - 69) / 12)
        phase = 2 * np.pi * hz * t
        # Fast damped partials give a woody edge while the fundamental sustains.
        if voice == "bass":
            phase += 0.53 * (1 - np.exp(-t * 56))
            wave = np.sin(phase) + 0.45 * np.sin(2 * phase) + 0.2 * np.sin(3 * phase)
            env = (1 - np.exp(-t * 165)) * np.exp(-t * 2.3)
        elif voice == "bow":
            phase += 0.1 * np.sin(2 * np.pi * 4.1 * t)
            wave = sum(
                np.sin(phase * k * detune) / k**1.28
                for k in range(1, 7)
                for detune in (0.997, 1.003)
            )
            env = np.sin(np.pi * t / length) ** 0.82
        else:
            wave = (
                np.sin(phase)
                + 0.42 * np.sin(2.002 * phase) * np.exp(-9 * t)
                + 0.26 * np.sin(3.008 * phase) * np.exp(-14 * t)
            )
            wave += 0.22 * np.sin(5.012 * phase) * np.exp(-26 * t)
            env = (1 - np.exp(-t * 620)) * np.exp(-t * 4.8)
        wave *= env * np.clip((length - t) * 30, 0, 1)
        add(frame, wave, gain, pan)
        if voice == "pluck":
            add(frame + 2.45, wave, 0.16 * gain, -0.63)
            add(frame + 4.8, wave, 0.105 * gain, 0.69)

    def air(frame, duration, low, high, gain, pan=0, rise=0.04):
        t = clock(duration)
        noise = sosfilt(
            butter(2, [low, high], fs=rate, btype="bandpass", output="sos"),
            rng.normal(size=len(t)),
        )
        env = np.interp(t / duration, [0, rise, 1], [0, 1, 0])
        add(frame, noise / noise.std() * env, gain, pan)

    def drum(frame, gain, low=59):
        t = clock(0.38)
        phase = 2 * np.pi * (low * t + 1.68 * (1 - np.exp(-56 * t)))
        add(
            frame, (np.sin(phase) + 0.23 * np.sin(2.05 * phase)) * np.exp(-12 * t), gain
        )
        air(frame, 0.045, 800, 4100, gain * 0.12)

    if effects_only:
        picture_effects(air, drum, ordered)
        return bus

    for start, phrase in PHRASES:
        for i, (beat, note) in enumerate(phrase):
            f = start + 15 * beat
            tone(f, note, 0.79, 0.15 if i == 0 else 0.116, 0.15 * (-1) ** i)
            if 300 <= f < 450 or 600 <= f < 725:
                tone(f + 0.37, note - 12, 0.48, 0.069, -0.31)
    for frame, note, beats in [
        (195, 38, 3),
        (240, 35, 4),
        (300, 33, 4),
        (360, 31, 3),
        (405, 35, 3),
        (455, 30, 3),
        (510, 33, 1),
        (533, 28, 4),
        (600, 31, 3),
        (645, 35, 3),
        (690, 33, 3),
    ]:
        tone(frame, note, 0.58, 0.205, voice="bass")
        if frame >= 240:
            tone(frame + 22.5, note + 7, 0.31, 0.128, voice="bass")
        if beats == 4:
            tone(frame + 43, note + 12, 0.36, 0.133, voice="bass")
        if frame >= 300:
            for index, interval in enumerate([19, 24, 31]):
                tone(
                    frame,
                    note + interval,
                    beats * 0.5,
                    0.023,
                    (index - 1) * 0.64,
                    "bow",
                )
    for f in [
        195,
        240,
        270,
        300,
        330,
        352.5,
        360,
        379,
        405,
        427.5,
        455,
        465,
        487.5,
        510,
        533,
        600,
        630,
        660,
        690,
        712.5,
        735,
    ]:
        drum(f, 0.29 if f in [195, 240, 405, 600, 690] else 0.21)
    # Build the backbeat in stages, then leave a breath at the height of the kick.
    for f in [255, 285, 315, 345, 375, 412.5, 480, 495, 517.5, 615, 645, 675, 705, 720]:
        air(f, 0.108, 750, 5300, 0.061, -0.17)
        drum(f, 0.093, 192)
    for f in np.arange(300, 735, 7.5):
        if 430 < f < 465 or 520 < f < 600:
            continue
        air(f, 0.054, 5900, 11900, 0.018, 0.34)
    picture_effects(air, drum, ordered)
    # Printed score rests: full cut on the upstroke, a shorter one on the paper turn.
    frames = np.arange(samples) / step
    level = np.interp(
        frames,
        [195, 446, 451, 454.9, 455, 524, 529, 532.9, 533, 734, 749, 756],
        [1, 1, 0.035, 0.035, 1, 1, 0.025, 0.025, 1, 1, 0.18, 0],
    )
    return bus * level[:, None]
