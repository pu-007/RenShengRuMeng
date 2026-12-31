"""V10. Keep the approved V9 stereo beds, source clocks, returns and water B."""

import json
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfiltfilt

HERE = Path(__file__).resolve().parent
V9 = HERE.parent / "v9"
sys.path.insert(0, str(V9))
import mixdown as old
import voices
from film import RATE, STEP, TREES, measure, read, render_lock, ride, sha
from rebalance import R3_TRIM, db, rms
from separate import SOURCE, decode

OUT = HERE / "out"
WORK = HERE / "work"
BASE = V9 / "delivery-B"
NEWS = TREES / "v3-paper/v3/paper/out/v10"
HUMAN = TREES / "v2-human/v10/human/out"
WORDS = TREES / "v3-words/v3/words/out/v10"
HEAD = TREES / "v3-swarm/v3/swarm/v10/out/head.mp4"
GAINS = json.loads((V9 / "out/gains.json").read_text())
WINDOWS = dict(old.WINDOWS, hard=(22949, 25306))
LIFT = {"dylan": 4.5, "hard": 1.5, "sun": 3.0}
for folder in (OUT, WORK):
    folder.mkdir(exist_ok=True)


def save(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n")


def pcm(path):
    return np.memmap(path, mode="r", dtype="<f4").reshape(-1, 2)


def interval(a, b):
    return slice(a * STEP, b * STEP)


def amp(value):
    return 10 ** (value / 20)


def materials(name):
    if name == "hard":
        song = "张震岳-很难"
        spec = json.loads((old.V8 / "out/measurements-V8-R3.json").read_text())[song]
        path = SOURCE / (song + ".mp3")
        stem = old.V8 / "work" / (song + ".wav")
        assert sha(path) == spec["source"]["sha256"]
        assert sha(old.previous.HARD) == spec["lossless"]["sha256"]
        return (
            decode(path),
            read(stem),
            decode(old.previous.HARD),
            spec["gain_dB"],
            [(0, -R3_TRIM[song][0]), (1, -R3_TRIM[song][0])],
            stem,
            old.previous.HARD,
        )
    spec = json.loads((V9 / f"out/{name}.json").read_text())
    stem = V9 / f"work/{name}.wav"
    assert sha(stem) == spec["estimate_sha"] and sha(voices.target(name)) == spec["sha"]
    return (
        voices.original(name),
        voices.voice(name),
        decode(voices.target(name)),
        spec["gain"],
        [(t, -g) for t, g in spec["trim"]],
        stem,
        voices.target(name),
    )


def conform(name, data):
    # Only map the additional centre component. At instrumental edits it fades
    # out before the blend and returns afterwards, leaving the V9 joins intact.
    a, b = WINDOWS[name]
    count = (b - a) * STEP
    if name == "hard":
        x = data[4905600 : 4905600 + count].copy()
        x[:480] *= np.sin(np.linspace(0, np.pi / 2, 480))[:, None] ** 2
        ride(x, [(0, 0), (62, 0), (69, -3), (74, -7)])
        tail = x[74 * RATE :]
        tail *= np.cos(np.linspace(0, np.pi / 2, len(tail)))[:, None] ** 2
        return x
    ride(data, old.RIDES[name])
    offset, edits = old.EDITS[name]
    x = np.zeros((count, 2), "f")
    cursor = 0
    for outgoing, incoming, width in edits:
        cut = cursor + outgoing - offset
        x[cursor:cut] = data[offset:outgoing]
        cursor = cut + width
        offset = incoming + width
    x[cursor:] = data[offset : offset + count - cursor]
    for cut in json.loads((V9 / "out/splices.json").read_text()):
        if cut["name"] == name:
            left = cut["film_sample"] - a * STEP
            right = left + cut["overlap"]
            ramp = np.sin(np.linspace(0, np.pi / 2, RATE))[:, None] ** 2
            x[left - RATE : left] *= ramp[::-1]
            x[right : right + RATE] *= ramp
    fade = round((1.6 if name == "sun" else 0.52) * RATE)
    x[-fade:] *= np.cos(np.linspace(0, np.pi / 2, fade))[:, None] ** 2
    if name == "sun":
        x[:960] *= np.sin(np.linspace(0, np.pi / 2, 960))[:, None] ** 2
    return x


def rebalance(name):
    raw, vox, base, makeup, trims, stem, mix = materials(name)
    assert raw.shape == vox.shape == base.shape
    centre = vox.mean(1, keepdims=True)
    ride(centre, trims)
    highpass = butter(4, 85, fs=RATE, btype="highpass", output="sos")
    centre = sosfiltfilt(highpass, centre, axis=0).astype("f")
    extra = centre * (amp(LIFT[name]) - 1)
    bed = raw - vox
    before = base / amp(makeup)
    # Use active seconds in the actual source excerpts, counting the second
    # pass of Sun's verse as played. Measure residual against the same bed.
    count = (WINDOWS[name][1] - WINDOWS[name][0]) * STEP
    offset, edits = old.EDITS.get(name, (4905600, []))
    chunks = []
    for outgoing, incoming, width in edits:
        chunks.append(slice(offset, outgoing))
        count -= outgoing - offset + width
        offset = incoming + width
    chunks.append(slice(offset, offset + count))

    def blocks(y):
        return np.concatenate(
            [y[s][: len(y[s]) // RATE * RATE].reshape(-1, RATE) for s in chunks]
        )

    active = np.mean(blocks(vox.mean(1)) ** 2, axis=1) >= 0.035**2

    def compare(lo, hi):
        bass = blocks(voices.band(bed, lo, hi))[active]
        v = blocks(voices.band(before, lo, hi))[active] - bass
        add = blocks(voices.band(extra, lo, hi))[active]
        old_ratio = db(rms(v) / rms(bass))
        new_ratio = db(rms(v + add) / rms(bass))
        return {
            "old": old_ratio,
            "new": new_ratio,
            "rise": round(new_ratio - old_ratio, 3),
            "mix_delta": db(rms(bass + v + add) / rms(bass + v)),
        }

    report = {
        "stem": str(stem),
        "stem_sha": sha(stem),
        "mix": str(mix),
        "mix_sha": sha(mix),
        "active_seconds": int(active.sum()),
        "target": LIFT[name],
        "frames": WINDOWS[name],
    }
    for lo, hi in [(280, 6000), (35, 110), (110, 400), (5500, 10000)]:
        report[f"{lo}-{hi}"] = compare(lo, hi)
    assert abs(report["280-6000"]["rise"] - LIFT[name]) < 0.08
    delta = conform(
        name, np.repeat(extra, 2, axis=1) * amp(makeup + GAINS[name]["gain"])
    )
    prior = pcm(V9 / f"work/{name}-shaped.f32") * amp(GAINS[name]["gain"])
    assert prior.shape == delta.shape
    # Compensate added loudness in long phrases without changing the level
    # of the harmonica, the instrumental return or the silent opening.
    revised = prior + delta
    a, b = WINDOWS[name]
    x, y = GAINS[name]["frames"]
    temp = WORK / f"{name}.f32"
    revised.tofile(temp)
    added = (
        measure(temp, x - a, y - a)[0]["S50"]
        - GAINS[name]["raw"]["S50"]
        - GAINS[name]["gain"]
    )
    correction = max(0, round(added, 2))
    end = (b - a) / 30
    curve = [(0, 0), (3, -correction), (end - 4, -correction), (end, 0)]
    if name == "dylan":
        curve = [
            (0, 0),
            (4, -correction),
            (30, -correction),
            (33, 0),
            (36, 0),
            (39, -correction),
            (64, -correction),
            (67, 0),
            (78, 0),
            (81, -correction),
            (103, -correction),
            (106, 0),
        ]
    elif name == "sun":
        cut = (9475200 - 47308) / RATE
        curve = [
            (0, 0),
            (20, 0),
            (23, -correction),
            (cut - 5, -correction),
            (cut - 2, 0),
            (cut + 2, 0),
            (cut + 5, -correction),
            (end - 4, -correction),
            (end, 0),
        ]
    ride(revised, curve)
    report["gain_curve"] = curve
    if name == "dylan":
        ride(
            revised[interval(7935 - a, 8010 - a)],
            [(0, 0), (42 / 30, -7.5), (75 / 30, 0)],
        )
    revised.tofile(temp)
    report["music"] = measure(temp, x - a, y - a)[0]
    score = pcm(V9 / "work/music.f32")[interval(a, b)].copy()
    score += revised - prior
    score.tofile(WORK / f"{name}-score.f32")
    if name == "dylan":
        cue = pcm(V9 / "work/music.f32")[interval(7350, 8400)].copy()
        cue[(a - 7350) * STEP :] = score[: (8400 - a) * STEP]
        sf.write(OUT / "names-score.wav", cue, RATE, subtype="FLOAT")
    if name == "hard":
        sf.write(OUT / "hard-score.wav", score, RATE, subtype="FLOAT")
    save(OUT / f"{name}.json", report)
    print(name, report, flush=True)


if __name__ == "__main__":
    for name in sys.argv[1:] or LIFT:
        with render_lock():
            rebalance(name)
