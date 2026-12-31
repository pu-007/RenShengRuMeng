"""Recombine local chapter audio. Preserve B outside the changed spans."""

import numpy as np
from remix import (
    HUMAN,
    NEWS,
    OUT,
    RATE,
    STEP,
    V9,
    WINDOWS,
    WORK,
    amp,
    interval,
    measure,
    old,
    pcm,
    read,
    render_lock,
    save,
    sha,
)

# isort: split
import water_b
from film import END, ff

PATCHES = [(3303, 3405), *sorted(WINDOWS.values())]
MIX = WORK / "mix.f32"


def make():
    with render_lock():
        music = pcm(V9 / "work/music.f32").copy()
        effects = pcm(V9 / "work/effects.f32").copy()
        for name, (a, b) in WINDOWS.items():
            music[interval(a, b)] = pcm(WORK / f"{name}-score.f32")
        for c, digest in [
            (
                "foley",
                "97dcc8932800fa04817d5f1f5fbff75a83fdd746a71e52110f94624477a98baa",
            ),
            (
                "typewriter",
                "983c2116d2767fc2555aade3fcd22e357e75492a9539135f60e5b3a7e86226f4",
            ),
        ]:
            assert sha(NEWS / f"{c}.wav") == digest
        new = read(NEWS / "foley.wav") + read(NEWS / "typewriter.wav")
        prev = effects[interval(2169, 10067)]
        for x, y in [(0, 1134), (1236, 5766), (5841, 7898)]:
            assert np.array_equal(prev[interval(x, y)], new[interval(x, y)])
        prev[:] = new
        if (HUMAN / "chapter-foley.wav").exists():
            assert np.array_equal(
                effects[interval(12149, 25919)], read(HUMAN / "chapter-foley.wav")
            )
        mix = pcm(V9 / "work/mix.f32").copy()
        start = water_b.ab.FIRST
        mix[start : start + water_b.ab.N] = water_b.selected()
        music.tofile(WORK / "music.f32")
        effects.tofile(WORK / "effects.f32")
    logs = []
    for a, b in PATCHES:
        with render_lock():
            # Use handles longer than the limiter release. Include the context
            # on each side so the unchanged waveform meets the same envelope.
            span = slice(a * STEP - RATE, b * STEP + RATE)
            data = music[span] + effects[span]
            stats = old.limit(data)
            data *= amp(0.20)
            assert np.array_equal(mix[span][12000:36000], data[12000:36000])
            mix[interval(a, b)] = data[RATE:-RATE]
            logs.append([a, b, stats])
            print(a, b, stats, flush=True)
    with render_lock():
        assert np.isfinite(mix).all()
        for a, b in [
            (0, 270),
            (11430, 12209),
            (22934, 22949),
            (25306, 26789),
            (28799, END),
        ]:
            assert not music[interval(a, b)].any()
        mix.tofile(MIX)
        save(
            OUT / "bus.json",
            {"limits": logs, "mix": sha(MIX), "measure": measure(MIX, 0, END)[0]},
        )


def encode():
    for label, rate in [("master", 320), ("review", 96)]:
        with render_lock():
            out = WORK / f"{label}.m4a"
            ff(
                "-f",
                "f32le",
                "-ar",
                "48000",
                "-ac",
                "2",
                "-i",
                MIX,
                "-c:a",
                "aac",
                "-b:a",
                f"{rate}k",
                out,
            )
            print(label, out.stat().st_size, measure(out, 0, END)[0], flush=True)


if __name__ == "__main__":
    make()
    encode()
