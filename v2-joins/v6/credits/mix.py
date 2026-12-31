"""Cut the two local stems at 1600 stereo samples per frame."""

import json
import subprocess
import numpy as np
from scipy.io import wavfile
from assets import DELIVERY, HUMAN, OUT, ZITHER, sha, render_lock

RATE = 48000
STEP = 1600
END = 5400 * STEP
TAIL = HUMAN / "water-tail.wav"
WATER = DELIVERY / "water.wav"
INPUTS = {
    TAIL: "d233a61f7fe610ee94e4058824b721cdbb26bbdc0f5c414bc1b85b3658b9fd23",
    WATER: "35ced1b16dd4c77218d364c00553179cb6ce32c8516b165a1a85a53161c4016d",
    ZITHER: "b57845ec5b425b0787e3aba206ebb0961786d2de9fdb82eea62b95c6fae66a9e",
}


def read(path, frames):
    rate, data = wavfile.read(path, mmap=True)
    assert rate == RATE and data.dtype == np.float32 and data.shape == (frames * STEP, 2)
    return data


def ramp(length):
    return (0.5 - 0.5 * np.cos(np.linspace(0, np.pi, length, dtype=np.float32)))[:, None]


def music():
    raw = subprocess.check_output(
        [
            "ffmpeg",
            "-nostdin",
            "-v",
            "error",
            "-xerror",
            "-threads",
            "1",
            "-i",
            ZITHER,
            "-ar",
            str(RATE),
            "-ac",
            "2",
            "-f",
            "f32le",
            "-",
        ]
    )
    samples = np.frombuffer(raw, dtype="<f4").reshape(-1, 2)
    stem = np.zeros((END, 2), dtype=np.float32)
    part = stem[870 * STEP : 5280 * STEP]
    start = 199200
    part[:] = samples[start : start + len(part)] * 0.32
    part[:480] *= ramp(480)
    part[-120 * STEP :] *= 1 - ramp(120 * STEP)
    assert part[:STEP].any() and not stem[: 870 * STEP].any() and not stem[5280 * STEP :].any()
    return stem


def water():
    previous = read(HUMAN / "chapter-foley.wav", 11520)
    tail = read(TAIL, 120)
    river = read(WATER, 870)
    out = np.zeros((END, 2), dtype=np.float32)
    out[: len(river)] = river
    # One equal-power crossfade. The incoming sample is the exact continuation
    # of the human reel. The supplied river fades linearly over its final second.
    w = ramp(len(tail))
    out[: len(tail)] = tail * np.sqrt(1 - w) + river[: len(tail)] * np.sqrt(w)
    assert np.array_equal(out[0], tail[0])
    seam = float(np.max(np.abs(previous[-1] - out[0])))
    assert seam < 0.01, seam
    # Leave the slate in the open. Under the zither repeat only the unfaded
    # material, overlapping two seconds of each pass at equal power.
    for frame in range(840, 5400, 780):
        layer = out[frame * STEP : (frame + 840) * STEP]
        blend = STEP * (30 if frame == 840 else 60)
        if frame == 840:
            fade = 1 - np.linspace(1, 0, blend, dtype=np.float32)[:, None] ** 2
        else:
            fade = ramp(blend)
            layer[:blend] *= np.sqrt(1 - fade)
        layer[:blend] += river[:blend] * np.sqrt(fade)
        layer[blend:] = river[blend : len(layer)]
    out[840 * STEP : 960 * STEP] *= 1 - 0.75 * ramp(120 * STEP)
    out[960 * STEP : 5100 * STEP] *= 0.25
    out[5100 * STEP : 5280 * STEP] *= 0.25 + 0.75 * ramp(180 * STEP)
    out[-45 * STEP :] *= 1 - ramp(45 * STEP)
    assert out[-STEP:].any() and not out[-1].any()
    return out, seam


def meter(data):
    def rms(a, b):
        section = data[a * STEP : b * STEP]
        return round(float(10 * np.log10(np.mean(section**2))), 3) if section.any() else None

    assert np.isfinite(data).all() and np.max(abs(data)) < 1
    cuts = [
        0,
        120,
        720,
        750,
        840,
        870,
        960,
        1620,
        2400,
        3180,
        3960,
        4740,
        5100,
        5160,
        5280,
        5355,
        5400,
    ]
    return dict(
        samples=len(data),
        peak=float(abs(data).max()),
        rms_dbfs={f"{a}-{b}": rms(a, b) for a, b in zip(cuts, cuts[1:])},
        join_delta={i: float(abs(data[i * STEP] - data[i * STEP - 1]).max()) for i in cuts[1:-1]},
    )


def export():
    for file, digest in INPUTS.items():
        assert sha(file) == digest, file
    foley, seam = water()
    result = {
        "sources": {p.name: h for p, h in INPUTS.items()},
        "human_delta": seam,
        "zither_samples": [199200, 7255200],
    }
    for name, data in [("music", music()), ("foley", foley)]:
        result[name] = meter(data)
        temp = OUT / (name + ".part.wav")
        wavfile.write(temp, RATE, data)
        assert np.array_equal(data, read(temp, 5400))
        result[name]["sha256"] = sha(temp)
        temp.replace(OUT / (name + ".wav"))
    (OUT / "audio.json").write_text(json.dumps(result, indent=2, ensure_ascii=False))
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    with render_lock():
        export()
