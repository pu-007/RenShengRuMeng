"""Gain rides for the supplied stems. No time stretch or replacement score."""

import json
import numpy as np
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from scipy.signal import resample_poly
from project import base, HUMAN, NEWS, ORBIT, PRESS, MOON, BTS, BLACK, STOP, END, STEP, RATE, WORK, CREDITS

# Time in seconds from each section's first frame, gain in dB. Smooth in dB between anchors.
FIRST = [
    (0, -1.3),
    (4, -1.3),
    (7, 0),
    (19, 0),
    (24, -0.7),
    (49, -0.7),
    (62, -1.8),
    (110, -1.8),
    (120, -1.1),
    (143, -1.1),
    (151, -0.6),
    (180, -0.9),
    (201, -0.9),
    (220, -0.4),
    (249, -0.4),
    (263, -1.8),
    (310, -1.8),
    (330, -1),
    (338.7, 0),
    (344, 1),
    (357, 1.7),
    (366, 0.8),
    (375, -0.3),
    (381, -0.3),
    (385.2, 0),
    (386, 0),
]
SECOND = [
    (0, 10),
    (7, 10.6),
    (16, 10),
    (19, 10.4),
    (23, 14),
    (43, 14),
    (62, 13.6),
    (68, 11),
    (77, 11),
    (92, 10.7),
    (97, 10),
    (111, 11.4),
    (121, 11.4),
    (132, 9.5),
    (148, 9.4),
    (162, 9.1),
    (176, 9.1),
    (182, 10.2),
    (198, 10.2),
    (204, 11.4),
    (215, 11),
    (225, 9.5),
    (247, 9.4),
    (260, 9.1),
    (278, 9.1),
    (284, 8.3),
    (291, 8.3),
    (298, 9.7),
    (307, 9.7),
    (317, 0),
]
RIVER = [(0, 4.0), (10, 4.0), (15, 3), (19, 1.5), (22, 0)]
ZITHER_GAIN = [
    (0, 5.8),
    (5, 7.7),
    (30, 8.1),
    (44, 7.2),
    (83, 7.2),
    (101, 6.9),
    (110, 7.7),
    (121, 7.7),
    (131, 6.2),
    (168, 6.2),
    (181, 5.7),
    (195, 5.7),
    (205, 4.9),
]


def ride(data, anchors):
    times, db = map(np.array, zip(*anchors))
    assert np.all(np.diff(times) > 0)
    for start in range(0, len(data), RATE * 4):
        part = data[start : start + RATE * 4]
        ts = (start + np.arange(len(part))) / RATE
        j = np.searchsorted(times, ts, side='right').clip(1, len(times) - 1)
        u = ((ts - times[j - 1]) / (times[j] - times[j - 1])).clip(0, 1)
        gain = db[j - 1] + (db[j] - db[j - 1]) * u * u * (3 - 2 * u)
        part *= np.power(10, gain / 20)[:, None]


def ceiling(data, db=-2.6):
    # Inter-sample detector at 192 kHz. Linked envelope, 10 ms lookahead, 50 ms recovery.
    # Blocks overlap so neither the interpolation nor the lookahead resets at a boundary.
    peak_limit = 10 ** (db / 20)
    lowest = 1.0
    touched = 0
    carry = None
    chunk = RATE * 6
    for i in range(0, len(data), chunk):
        end = min(i + chunk, len(data))
        piece = data[i : end + RATE // 8].copy()
        if carry is not None:
            piece = np.concatenate([carry, piece])
        offset = 0 if i == 0 else len(carry)
        carry = data[end - RATE // 8 : end].copy()
        peaks = np.abs(resample_poly(piece, 4, 1, axis=0)).reshape(-1, 8).max(axis=1)
        gain = np.minimum(1.0, peak_limit / np.maximum(maximum_filter1d(peaks, 2881, origin=960), 1e-6))
        smooth = uniform_filter1d(gain, 769)
        apply = smooth[offset : offset + end - i]
        data[i:end] *= apply[:, None]
        lowest = min(lowest, float(apply.min()))
        touched += int((apply < 0.999).sum())
    return dict(ceiling=db, minimum_dB=20 * np.log10(lowest), active_seconds=touched / RATE)


def mix(path):
    # Use only the opening and year beds already cut against Dylan in V4.
    base.soundtrack(path)
    bus = np.memmap(path, dtype='<f4', mode='r+').reshape(-1, 2)
    replacement = base.read(NEWS / 'names-mix.wav')
    assert len(replacement) == 480 * STEP
    before = bus[ORBIT * STEP : (ORBIT + 480) * STEP]
    for edge in [slice(0, STEP), slice(-STEP, None)]:
        assert np.max(abs(before[edge] - replacement[edge])) < 1e-5
    before[:] = replacement
    ride(bus[: STOP * STEP], FIRST)
    # Final loudness trim after the AAC pilot, back to unity before the blast.
    ride(bus[: STOP * STEP], [(0, 0.28), (380, 0.28), (385, 0)])
    bed = bus[PRESS * STEP : MOON * STEP]
    bed[:] = base.read(HUMAN / 'chapter-music.wav')
    assert not bed[: 60 * STEP].any() and not bed[9510 * STEP :].any()
    ride(bed, [(t, g + 0.28) for t, g in SECOND])
    fx = base.read(HUMAN / 'chapter-foley.wav').copy()
    ride(fx, [(0, 0), (2, 0), (8, 4), (298, 4), (309, 0)])
    bed += fx
    bed[-2400:] *= np.linspace(1, 0, 2400)[:, None]
    river = bus[MOON * STEP : BLACK * STEP]
    river[:] = base.read(CREDITS / 'full-music.wav')[1350 * STEP : 2070 * STEP]
    ride(river, RIVER)
    river += base.read(CREDITS / 'full-foley.wav')[1350 * STEP : 2070 * STEP]
    ride(bus[BTS * STEP :], [(t, g + 0.28) for t, g in ZITHER_GAIN])
    report = ceiling(bus)
    bus.flush()
    assert np.isfinite(bus).all() and len(bus) == END * STEP
    assert np.array_equal(
        bus[BLACK * STEP : BTS * STEP], base.read(CREDITS / 'full-foley.wav')[2070 * STEP : 2100 * STEP]
    )
    print(report, flush=True)
    (path.parent / 'limiter.json').write_text(json.dumps(report, indent=2))


if __name__ == '__main__':
    mix(WORK / 'final.f32')
