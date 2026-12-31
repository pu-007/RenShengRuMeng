"""Make a dry typewriter stem, moving the original keystroke windows off the paper bed."""

import csv
import json

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
from assemble import out, work, length, render_lock, digest, score_file
from build import read, rate, step

keys = np.zeros((length * step, 2), dtype="f")
foley = read("out/v6/foley.wav").copy()
score = read(score_file)
assert score.shape == foley.shape == keys.shape
rng = np.random.default_rng(725)
rows = []


def band(data, lo, hi):
    return sosfilt(
        butter(2, (lo, hi), fs=rate, btype="bandpass", output="sos"), data, axis=0
    )


def noise(count, lo, hi):
    grain = band(rng.standard_normal(count), lo, hi)
    return grain / grain.std()


def pan(x):
    return np.sqrt([(1 - x) * 0.5, (1 + x) * 0.5])


def pull(a, b, level):
    # Old taps and unrelated effects share the same stereo recording. Retain
    # a little of the original low paper motion under each replacement.
    zone = foley[a * step : b * step]
    curve = np.interp(
        np.arange(len(zone)), [0, 1200, len(zone) - 1201, len(zone) - 1], [0, 1, 1, 0]
    )
    low = sosfilt(butter(2, 340, fs=rate, output="sos"), zone, axis=0)
    zone += curve[:, None] * (level * low - zone)


def strike(f, weight, x, tag):
    begin = round(f * step)
    count = round(rate * 0.155)
    t = np.arange(count) / rate
    # A damped platen, the sharp metal slug, then the escapement on key release.
    thud = noise(count, 155, 590) * np.exp(-t * 60)
    slug = noise(count, 1350, 4210) * np.exp(-t * 113)
    release = np.maximum(0, t - rng.uniform(0.027, 0.041))
    pawl = noise(count, 740, 2350) * np.exp(-release * 105) * (release > 0)
    resonator = np.sin(2 * np.pi * rng.uniform(330, 460) * t) * np.exp(-t * 46)
    sound = (0.84 * thud + 1.76 * slug + 0.46 * pawl + 0.68 * resonator) * np.minimum(
        1, t * 1600
    )
    sound *= weight / np.sqrt(np.mean(sound[:720] ** 2))
    # Give the head of the strike presence without raising the release.
    strength = 2.75 if 3690 <= f < 4150 else 1.34
    sound *= 1 + (strength - 1) * np.exp(-t * 34)
    sound = 0.76 * np.tanh(sound / 0.76)
    keys[begin : begin + count] += sound[:, None] * pan(x)
    rows.append(
        (
            begin // step,
            (begin + count + step - 1) // step,
            begin,
            begin + count,
            tag,
            round(weight, 4),
            round(x, 3),
        )
    )


def run(a, b, n, tag, level=0.095):
    # Unequal pairs, heavier leading stroke. Short pauses separate word groups.
    gaps = np.resize([2.2, 3.3, 2.35, 4.2], n - 1) * rng.uniform(0.9, 1.1, n - 1)
    times = np.r_[0, np.cumsum(gaps)]
    for i, u in enumerate(times / times[-1]):
        strength = [1.28, 0.74, 1.02, 0.8][i % 4] * rng.uniform(0.93, 1.07)
        strike(a + (b - a) * u, level * strength, -0.29 + 0.49 * u, tag)


def slide(a, b, volume):
    count = (b - a) * step
    t = np.arange(count) / count
    for direction in [-1, 1]:
        paper = noise(count, 270, 2460) * np.sin(np.pi * t) ** 1.4
        foley[a * step : b * step] += volume * paper[:, None] * pan(0.56 * direction)


def produce():
    # Set dates, then headings. Frame positions use the source type-on animation.
    for at in [
        1662,
        2082,
        2346,
        2622,
        2888,
        3042,
        3244,
        3492,
        3852,
        4092,
        4247,
        4418,
        4630,
        4812,
        4992,
        5224,
        5576,
        6422,
        6612,
        6784,
        6942,
    ]:
        if at == 1662:
            pull(1662, 1719, 0.27)
            run(1619, 1642, 7, "OpenClaw", 0.092)
            run(1661, 1707, 8, "三月标题", 0.106)
            continue
        pull(at + 2, at + 60, 0.35)
        level = 0.098 if at not in (3492, 3852, 4092) else 0.126
        run(at + 6, at + 19, 5, "顶栏", level * 0.8)
        run(at + 29, at + 53, 9, "标题", level)
    for a, b, n, tag in [
        (246, 258, 5, "Claude 教程"),
        (263, 278, 7, "公司购入"),
        (363, 374, 5, "Kimi"),
        (379, 394, 7, "分工"),
        (5774, 5790, 7, "命名引子"),
    ]:
        pull(a - 2, b + 6, 0.35)
        run(a, b, n, tag)
    pull(279, 305, 0.4)
    slide(354, 376, 0.031)
    slide(1613, 1676, 0.027)
    strike(5977, 0.102, 0.35, "氦")
    for a, b, n in [
        (488, 520, 4),
        (511, 548, 6),
        (563, 586, 8),
        (677, 690, 5),
        (765, 796, 10),
        (946, 969, 9),
        (1007, 1022, 6),
        (1107, 1137, 8),
        (1327, 1359, 8),
    ]:
        pull(a, b + 5, 0.46)
        run(a + 1, b, n, "二月排印", 0.063 if a == 677 else 0.088)
    # The carriage starts moving from the last survey figure and gathers
    # speed. A break on the plug gives the locking sound its own downstroke.
    pull(3940, 4071, 0.08)
    for a, b, n, tag, level in [
        (3710, 3728, 6, "焦虑自评", 0.106),
        (3742, 3754, 5, "比例", 0.117),
        (3769, 3785, 6, "五分制", 0.099),
        (3806, 3833, 8, "调查收行", 0.096),
        (3911, 3939, 9, "插头滑入", 0.102),
        (3953, 3963, 4, "换行", 0.113),
        (3967, 3998, 11, "Kimi K3", 0.122),
        (4006, 4047, 14, "MiniMax H3", 0.123),
        (4060, 4083, 7, "进纸", 0.098),
        (4154, 4175, 7, "开放范围", 0.095),
    ]:
        run(a, b, n, tag, level)
    strike(3948, 0.21, 0.075, "接口扣合")
    slide(3938, 3952, 0.042)
    slide(4062, 4106, 0.023)
    # Keep the original ashes transition and out-point bit-identical.
    assert not keys[7092 * step :].any()
    for name, track in [("foley.wav", foley), ("typewriter.wav", keys)]:
        assert np.isfinite(track).all() and abs(track).max() < 1
        wavfile.write(work / name, rate, track)
        (work / name).replace(out / name)
    with (out / "keys.csv").open("w") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(
            ["in", "out", "sample_in", "sample_out", "action", "strength", "pan"]
        )
        writer.writerows(sorted(rows))


def db(x):
    return round(10 * np.log10(max(float(np.mean(x**2)), 1e-12)).item(), 2)


def review():
    a, b = 3690 * step, 4200 * step
    mix = score[a:b] + foley[a:b] + keys[a:b]
    old = read("out/v6/foley.wav")[a:b]

    def mid(data):
        return band(data.mean(axis=1), 1350, 4210)

    before = mid(old)
    after = mid(keys[a:b])
    bed = mid(score[a:b] + foley[a:b])
    deltas = []
    for _, _, begin, _, *rest in sorted(rows):
        if a <= begin < b:
            window = slice(begin - a, begin - a + 720)
            deltas.append(db(after[window]) - db(bed[window]))
    gap = score[3915 * step : 4095 * step]
    windows = gap.reshape(-1, 4800, 2)
    report = dict(
        score_sha256=digest(score_file),
        strikes=len(rows),
        gap_db=db(gap),
        min_100ms_db=min(map(db, windows)),
        key_band_before_db=db(before),
        key_band_after_db=db(after),
        attacks_measured=len(deltas),
        median_attack_over_bed_db=round(float(np.median(deltas)), 2),
        mix_peak=float(abs(mix).max()),
        mix_rms_db=db(mix),
        type_peak=float(abs(keys).max()),
        foley_peak=float(abs(foley).max()),
    )
    print(report)
    assert report["min_100ms_db"] > -42 and np.median(deltas) > 0
    (out / "levels.json").write_text(json.dumps(report, indent=2) + "\n")
    wavfile.write(work / "july.wav", rate, mix)


if __name__ == "__main__":
    with render_lock():
        produce()
    with render_lock():
        review()
