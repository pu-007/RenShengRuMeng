"""Only the supplied backing track and newly rendered dry Foley enter these buses."""

import hashlib
import os
from pathlib import Path
import subprocess
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

RATE = 48000
OUT = Path("out")


def asset(name, default, digest):
    path = Path(os.environ.get(name, default))
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != digest:
            raise ValueError(f"{name}: unexpected source {path}")
    return path


def pcm(source):
    data = subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-xerror",
            "-i",
            source,
            "-map",
            "0:a:0",
            "-ac",
            "2",
            "-ar",
            str(RATE),
            "-f",
            "f32le",
            "-",
        ]
    )
    return np.frombuffer(data, "<f4").reshape(-1, 2)


def write(name, data):
    peak = np.abs(data).max()
    if peak > 0.975:
        raise ValueError((name, peak))
    wavfile.write(OUT / (name + ".wav"), RATE, data.astype(np.float32))


def envelope(data, times, values):
    for start in range(0, len(data), RATE):
        part = data[start : start + RATE]
        t = (start + np.arange(len(part))) / RATE
        part *= np.interp(t, times, values)[:, None]


def sound(track, rng, at, length, band, level, pan=0.5, knock=False):
    start = round(at * RATE)
    n = min(round(length * RATE), len(track) - start)
    t = np.arange(n) / RATE
    noise = sosfilt(
        butter(2, band, fs=RATE, btype="bandpass", output="sos"), rng.standard_normal(n)
    )
    shape = np.sin(np.pi * t / length) ** 1.4
    if knock:
        shape = np.minimum(t * 1200, 1) * np.exp(-9 * t / length)
    track[start : start + n] += (noise * shape * level / noise.std())[
        :, None
    ] * np.sqrt([1 - pan, pan])


def river(track, rng, at, length):
    for pan in [0.15, 0.85]:
        sound(track, rng, at, length, [78, 425], 0.013, pan)
        sound(track, rng, at, length, [510, 2150], 0.007, pan)
    for i in range(int(length / 2) - 2):
        sound(track, rng, at + 2 * i, 3.7, [165, 1750], 0.012, rng.uniform(0.15, 0.85))
        for _ in range(15):
            sound(
                track,
                rng,
                at + 2 * i + rng.uniform(0.6, 2.6),
                0.19,
                [540, 3100],
                0.007,
                rng.random(),
            )


def mix(score="score.txt", excerpts=None):
    source = asset(
        "BACKING",
        "../../../../local/assets/audio/我要的幸福-孙燕姿-伴奏.mp3",
        "2e7f7791c7be7cbb47f44a71e8f322e2ab077ddafb4cd8b3c89aec0b01921b20",
    )
    song = pcm(source)
    assert len(song) == 10320795
    cuts = [
        (float(row[1:].split("|")[0]), row.split("|")[1])
        for row in Path(score).read_text().splitlines()
        if row.startswith("@")
    ]
    end = int(cuts[-1][0])
    theme = end - 45
    start = end - 60
    music = np.zeros((end * RATE, 2), np.float32)
    # The same phrase at 82.0s and 176.9s. Two-second equal-power overlap, no retuning.
    offset = 2 * RATE
    loop = round(94.9 * RATE)
    cross = RATE * 2
    fade = np.linspace(0, np.pi / 2, cross)[:, None]
    begin = 0
    at = round(176.9 * RATE)
    while theme * RATE - offset > 195 * RATE:
        music[offset + begin : offset + at] = song[begin:at]
        music[offset + at : offset + at + cross] = song[at : at + cross] * np.cos(
            fade
        ) + song[82 * RATE : 82 * RATE + cross] * np.sin(fade)
        print("loop", offset / RATE + 176.9, offset / RATE + 178.9)
        offset += loop
        begin = 84 * RATE
    music[offset + begin : theme * RATE] = song[begin : theme * RATE - offset]
    music[theme * RATE : (theme + 32) * RATE] = song[: 32 * RATE]
    envelope(
        music,
        [
            2,
            2.2,
            4,
            9,
            18,
            27,
            32,
            36,
            42,
            theme - 7,
            theme - 2,
            theme,
            theme + 0.12,
            theme + 5,
            theme + 6,
            theme + 13,
            theme + 24,
            theme + 28,
            theme + 32,
        ],
        [
            0,
            0.61,
            0.5,
            0.26,
            0.31,
            0.24,
            0.36,
            0.24,
            0.25,
            0.26,
            0.16,
            0,
            0.82,
            0.8,
            0.31,
            0.19,
            0.2,
            0.15,
            0,
        ],
    )
    main = np.zeros_like(music)
    rng = np.random.default_rng(137)

    def click(at):
        sound(main, rng, at, 0.24, [330, 2220], 0.061, 0.57, True)

    for i in range(0, end - 21, 6):
        sound(main, rng, i, min(12, end - 21 - i), [85, 505], 0.004, 0.48)
    sound(main, rng, 0.12, 2.2, [225, 930], 0.011, 0.39)
    for t in [4.46, 9.84, 13.02, 16.34, 20.02, 24.7]:
        sound(main, rng, t, 0.3, [500, 5800], 0.018, 0.32)
    for at, kind in cuts:
        if kind in (
            "switch",
            "budget",
            "done",
            "jobs",
            "course",
            "clock",
            "eggs",
            "bottle",
            "edit",
        ):
            click(at + 1.86)
        if kind in ("book", "leaf", "ship", "resume", "pile", "cover", "math", "gate"):
            sound(main, rng, at + 0.07, 0.6, [630, 4200], 0.026, 0.56)
        if kind == "steps":
            for j in range(6):
                sound(main, rng, at + 0.6 * j, 0.29, [100, 580], 0.037, 0.45, True)
        if kind == "chat":
            for j in range(4):
                sound(main, rng, at + 2 + j, 0.29, [730, 4450], 0.021, 0.36)
        if kind == "firstBridge":
            river(main, rng, at, 4)
        if kind == "black" and at < theme:
            music[round(at * RATE) : round((at + 1.8) * RATE)] *= np.interp(
                np.arange(round(1.8 * RATE)) / RATE,
                [0, 0.25, 1.34, 1.8],
                [1, 0.65, 0.65, 1],
            )[:, None]
    for at in [theme + 5.08, theme + 8.14, theme + 12.57, theme + 12.74]:
        click(at)
    river(main, rng, end - 20, 20)
    envelope(main, [end - 2, end - 0.15, end], [1, 0.48, 0])
    for name, lo, hi in excerpts or [
        ("opening", 0, 42),
        ("tail", start, end),
        ("social", end - 135, end - 60),
        ("chapter", 0, end),
    ]:
        sel = slice(lo * RATE, hi * RATE)
        write(name + "-music", music[sel])
        write(name + "-foley", main[sel])
        write(name, music[sel] + main[sel])


if __name__ == "__main__":
    mix()
