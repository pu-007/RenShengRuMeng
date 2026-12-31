"""V10 dry stems. All edits on the local 48 kHz, two-channel foley reels."""

import csv
from pathlib import Path
import shutil
import numpy as np
from scipy.io import wavfile

out = Path("out/v10")
step = 1600


def read(version):
    hz, data = wavfile.read(f"out/v{version}/foley.wav", mmap=True)
    assert hz == 48000 and data.dtype == np.float32 and data.shape[1] == 2
    return data


track = read(9).copy()
# The centre stamp lands at f1609.5 in the old four-panel edition.
# Keep the paper draw and the slide separately audible behind March's keys.
clip = read(7)[1576 * step : 1678 * step]
gain = np.interp(
    np.arange(len(clip)) / step,
    [0, 8, 32, 36, 50, 85, 102],
    [0, 0.84, 0.84, 0.84, 0.62, 0.54, 0],
)
track[1134 * step : 1236 * step] = clip * gain[:, None]
# Dip the strong three old metal impacts into the music's breathing space.
a, b = 5766, 5841
u = np.arange((b - a) * step) / step
x = np.where(u < 42, 1 - u / 42, (u - 42) / 33)
track[a * step : b * step] *= (0.08 + 0.92 * x * x * (3 - 2 * x))[:, None]
assert (
    track.shape == (7898 * step, 2)
    and np.isfinite(track).all()
    and abs(track).max() < 1
)
wavfile.write(out / "work/foley.wav", 48000, track)
(out / "work/foley.wav").replace(out / "foley.wav")
for name in ["typewriter.wav", "keys.csv", "film.srt"]:
    shutil.copyfile(Path("out/v9") / name, out / name)
shutil.copyfile("out/v9/bsd/events.csv", out / "events.csv")
with (out / "foley.csv").open("w") as stream:
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(
        [
            "in",
            "out",
            "film_in",
            "film_out",
            "sample_in",
            "sample_out",
            "source",
            "action",
        ]
    )
    for start, end, src, description in [
        (0, 1134, "v9", "原版"),
        (1134, 1168, "v7:1576", "收版落印 1167.5"),
        (1168, 1236, "v7:1610", "揭纸分幅"),
        (1236, a, "v9", "原版"),
        (a, 5808, "v9", "渐弱"),
        (5808, b, "v9", "落笔渐强"),
        (b, 7898, "v9", "原版"),
    ]:
        writer.writerow(
            [
                start,
                end,
                start + 2169,
                end + 2169,
                start * step,
                end * step,
                src,
                description,
            ]
        )
