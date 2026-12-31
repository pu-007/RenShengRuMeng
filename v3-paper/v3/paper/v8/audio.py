"""Retarget the dry press sounds to the new calendar. No score is read here."""

import csv
import json
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
from build import length, lock, out, work

rate = 48000
step = rate // 30
rng = np.random.default_rng(801)
keys = np.zeros((length * step, 2), np.float32)
foley = np.zeros_like(keys)
rows = []


def noise(count, low, high):
    sos = butter(2, (low, high), fs=rate, btype="bandpass", output="sos")
    wave = sosfilt(sos, rng.standard_normal(count))
    return wave / wave.std()


def put(track, start, sound, pan, peak):
    gain = np.sqrt([(1 - pan) * 0.5, (1 + pan) * 0.5])
    track[start : start + len(sound)] += (
        sound[:, None] * (peak / abs(sound).max()) * gain
    )


def tap(frame, pan=0, peak=0.145, metal=False):
    n = step * 4
    t = np.arange(n) / rate
    dry = noise(n, 138, 817) * np.exp(-t * 52)
    if metal:
        dry += noise(n, 1570, 5740) * np.exp(-104 * t)
    put(foley, frame * step, dry * np.minimum(1, t * 2400), pan, peak)


def slide(first, last, pan=0, peak=0.083):
    n = (last - first) * step
    motion = noise(n, 247, 3190) * np.sin(np.pi * np.arange(n) / n) ** 1.4
    put(foley, first * step, motion, pan, peak)


def write(a, b, count, text, level=0.26):
    gaps = np.resize([2.15, 3.3, 2.43, 4.17], count - 1) * rng.uniform(
        0.92, 1.08, count - 1
    )
    times = np.r_[0, np.cumsum(gaps)]
    for i, u in enumerate(times / times[-1]):
        start = round((a + (b - a) * u) * step)
        n = round(0.155 * rate)
        t = np.arange(n) / rate
        body = noise(n, 155, 590) * np.exp(-t * 60)
        slug = noise(n, 1350, 4210) * np.exp(-t * 113)
        release = t - rng.uniform(0.027, 0.041)
        pawl = noise(n, 740, 2350) * np.exp(-release * 105) * (release > 0)
        strike = (0.84 * body + 1.76 * slug + 0.46 * pawl) * np.minimum(1, t * 1600)
        peak = level * [1.12, 0.72, 1, 0.79][i % 4]
        pan = -0.29 + 0.49 * u
        put(keys, start, strike, pan, peak)
        rows.append(
            (
                start // step,
                (start + n + step - 1) // step,
                start,
                start + n,
                text,
                round(peak, 4),
                round(pan, 3),
            )
        )


def compose():
    for edge in [270, 480, 720, 1200, 1740, 1940, 2280, 2600, 2760, 3240, 3810, 4500]:
        slide(edge - 15, edge, 0.1, 0.13)
    for a, b in [
        (0, 31),
        (340, 383),
        (493, 541),
        (810, 858),
        (1213, 1251),
        (1513, 1588),
        (1755, 1813),
        (2028, 2109),
        (2320, 2391),
        (2402, 2474),
        (2490, 2544),
        (2943, 3069),
        (3310, 3344),
        (4040, 4084),
        (4165, 4198),
        (4311, 4368),
        (4380, 4437),
        (5285, 5341),
        (6092, 6147),
        (6162, 6219),
        (6587, 6616),
        (6863, 6876),
        (7004, 7021),
    ]:
        slide(a, b)
    for frame in [
        112,
        172,
        376,
        554,
        633,
        858,
        1160,
        1361,
        1494,
        1642,
        1830,
        2109,
        2143,
        2391,
        2474,
        2544,
        2693,
        2857,
        3097,
        3135,
        3303,
        3442,
        3515,
        3601,
        3722,
        3961,
        4084,
        4198,
        4368,
        4385,
        4437,
        4584,
        4719,
        4972,
        4989,
        5341,
        6147,
        6219,
        6324,
        6493,
        6616,
        6698,
        7057,
        7229,
    ]:
        tap(frame, 0.065, 0.23, True)
    for f in range(4840, 4970, 30):
        tap(f, -0.38, 0.12, True)
    for row in json.loads(Path("v8/cues.json").read_text()):
        for offset, level in [(9, 0.11), (21, 0.15), (36, 0.095)]:
            tap(row["grab"] + offset, 0.4, level, offset == 9)
    for row in csv.DictReader(Path("v8/events.csv").open()):
        f = int(row["in"])
        if f in (
            0,
            270,
            480,
            720,
            1200,
            1400,
            1740,
            1940,
            2280,
            2600,
            2930,
            3240,
            3990,
            4280,
            4500,
            4650,
            5260,
            6068,
            6248,
            6425,
            6578,
        ):
            start = f + (23 if f == 0 else 2)
            write(start, start + 21, 8, row["picture"])
    for a, b, n, msg in [
        (531, 548, 6, "订单"),
        (613, 631, 6, "订单"),
        (1092, 1107, 5, "图形题"),
        (1486, 1503, 6, "一月三十日"),
        (1635, 1650, 6, "三月十日"),
        (2970, 2995, 7, "反应次数"),
        (3030, 3059, 9, "产率"),
        (3372, 3391, 7, "提效"),
        (3451, 3478, 9, "未来"),
        (3530, 3553, 8, "焦虑"),
        (3558, 3571, 5, "自评"),
        (3579, 3601, 8, "五分制"),
        (3663, 3682, 8, "协议"),
        (3689, 3717, 10, "插头"),
        (3727, 3753, 10, "H3"),
        (3763, 3792, 10, "胶片"),
        (3840, 3861, 7, "Grok"),
        (3879, 3897, 7, "匿名预览"),
        (4200, 4223, 8, "补注"),
        (6495, 6508, 5, "答题"),
    ]:
        write(a, b, n, msg, 0.36 if 3360 <= a < 3810 else 0.24)
    for name, track in [("foley", foley), ("typewriter", keys)]:
        hz, source = wavfile.read("out/v7/" + name + ".wav", mmap=True)
        assert hz == rate and source.dtype == np.float32
        for a, b in [(5406, 6068), (6728, length)]:
            track[a * step : b * step] = source[(a + 364) * step : (b + 364) * step]
        assert np.isfinite(track).all() and abs(track).max() < 1
        dest = work / (name + ".wav")
        wavfile.write(dest, rate, track)
        dest.replace(out / dest.name)
    for r in csv.DictReader(Path("out/v7/keys.csv").open()):
        if 5770 <= int(r["in"]) < 6432:
            rows.append(
                (
                    int(r["in"]) - 364,
                    min(6432, int(r["out"])) - 364,
                    int(r["sample_in"]) - 364 * step,
                    min(6432 * step, int(r["sample_out"])) - 364 * step,
                    "十月翻页" if int(r["in"]) >= 6428 else r["action"],
                    r["strength"],
                    r["pan"],
                )
            )
    with (out / "keys.csv").open("w") as stream:
        w = csv.writer(stream, lineterminator=chr(10))
        w.writerow(
            ["in", "out", "sample_in", "sample_out", "action", "strength", "pan"]
        )
        w.writerows(sorted(rows))
    print(len(rows), keys.shape, abs(keys).max(), abs(foley).max())


if __name__ == "__main__":
    with lock():
        compose()
