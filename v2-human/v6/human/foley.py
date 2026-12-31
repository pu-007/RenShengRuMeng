"""Spot local dry effects on the cut. The music bed is edited on the full-film clock."""

import fcntl, hashlib
from pathlib import Path
import numpy as np
from scipy.io import wavfile

out = Path("out")
rate = 48000
step = 1600
end = 11520 * step
track = np.zeros((end + 4 * rate, 2), dtype=np.float32)


def stem(path, digest):
    with open(path, "rb") as f:
        assert hashlib.file_digest(f, "sha256").hexdigest() == digest
    fs, x = wavfile.read(path, mmap=True)
    assert fs == rate and x.shape[1] == 2 and x.dtype == np.float32
    return x


def paste(source, src, dest, length, level, fade=0.005):
    a = round(src * rate)
    b = round(dest * rate)
    n = round(length * rate)
    ramp = round(fade * rate)
    sample = source[a : a + n].copy() * np.float32(level)
    assert len(sample) == n
    sample[:ramp] *= np.linspace(0, 1, ramp)[:, None]
    sample[-ramp:] *= np.linspace(1, 0, ramp)[:, None]
    track[b : b + n] += sample


with open("/tmp/rsrm-121-render.lock", "a") as lock:
    fcntl.flock(lock, fcntl.LOCK_EX)
    paper = stem(
        "../../../v3-paper/v3/paper/out/year/foley.wav",
        "387fa07661c441a41460cf66cc2b752df6c5bfd200c03c8ebda5be80c0758cb3",
    )
    room = stem(
        "../../v3/human/coffee/out/chapter-foley.wav",
        "53184125769418f6bfdd4c092301cecb43c62c733dfe253c768654c99a23038c",
    )
    # Old subway insert ends on the paper turn. Keep its attack and release.
    assert not paper[6942 * step : 7077 * step].any()
    paste(paper, 235.9, 4.5, 0.94, 0.83)
    # Two isolated interface clicks. Exactly the same pair returns at the park gate.
    for t in [1.5, 360]:
        paste(paper, 8.547, t, 0.18, 2.7, 0.001)
        paste(paper, 9.057, t + 0.208, 0.18, 2.65, 0.001)
    for t in [
        6.8,
        14,
        27,
        56,
        62,
        90,
        134,
        151,
        157,
        165,
        177,
        186,
        195,
        202,
        213,
        218,
        229,
        237,
        249,
        253,
        267,
        285,
        297,
        302,
        311,
        314,
        326,
        340,
    ]:
        paste(room, 28.83, t, 0.3, 1.46)
    for t in [
        11.8,
        41.8,
        83.8,
        107.8,
        125.8,
        143.8,
        173.8,
        191.8,
        233.8,
        257.8,
        269.8,
        281.8,
        305.8,
        335.8,
    ]:
        paste(room, 36, t, 0.7, 1.12)
    for t in [73, 84.75, 118, 151.7, 198.4, 207, 252.4, 271.8]:
        paste(paper, 10.08, t, 0.82, 0.68)
    for t in [180.2, 184.2, 188.2]:
        paste(paper, 12.21, t, 0.36, 0.8)
    for t in [330.2, 353.34, 356.41]:
        paste(room, 343.99, t, 3.44, 1.45)
    # First sound of water under the leaves, then 384.000 seconds is an open cut.
    paste(room, 405, 368, 20, 1.68, 0.23)
    paste(room, 63, 372, 0.32, 1.33, 0.012)
    assert np.max(abs(track)) < 0.95
    for name, data in [("chapter-foley", track[:end]), ("water-tail", track[end:])]:
        temp = out / (name + ".part.wav")
        wavfile.write(temp, rate, data)
        temp.replace(out / (name + ".wav"))
        print(name, len(data), float(abs(data).max()), float(np.std(data[:rate])))
    for t in [1.5, 360, 372, 383, 384]:
        print("RMS", t, float(np.std(track[round(t * rate) : round((t + 0.4) * rate)])))
    assert np.array_equal(
        track[45 * step : 57 * step], track[10800 * step : 10812 * step]
    )
    assert abs(track[end] - track[end - 1]).max() < 0.03
