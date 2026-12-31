"""Read the V6 dry tracks and subtitle cues back on the assembly sample grid."""

import hashlib
import json
from pathlib import Path
import re
import subprocess
import unicodedata

import numpy as np
from scipy.io import wavfile

out = Path("out/v6")
rate = 48000
step = 1600


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read(name, frames):
    sr, data = wavfile.read(out / name)
    assert sr == rate and data.dtype == np.float32
    assert data.shape == (frames * step, 2) and np.isfinite(data).all()
    return data


def frame(stamp):
    h, m, s, ms = map(int, re.split("[:,]", stamp))
    return 30 * ((h * 60 + m) * 60 + s) + round(ms * 30 / 1000)


def check_subtitles():
    rows = (out / "words.srt").read_text().strip().split("\n\n")
    speeds = []
    previous = 0
    for n, row in enumerate(rows, 1):
        index, times, line = row.splitlines()
        a, b = map(frame, times.split(" --> "))
        width = sum(
            1 if unicodedata.east_asian_width(c) in ("W", "F") else 0.5
            for c in line
            if not c.isspace()
        )
        speed = width * 30 / (b - a)
        assert int(index) == n and previous <= a < b <= 1320
        assert b - a >= 42 and width <= 18 and speed <= 6, (line, speed)
        assert "木马" not in line and "全盘扫描" not in line
        previous = b
        speeds.append(speed)
    return len(rows), max(speeds)


music = read("music.wav", 1423)
foley = read("foley.wav", 1320)
room = read("room.wav", 240)
mix = read("mix.wav", 1560)
raw = np.zeros_like(mix)
raw[: len(music)] = music
raw[: len(foley)] += foley
raw[len(foley) :] += room
error = float(np.max(abs(mix - 0.835 * np.tanh(1.42 * raw))))
assert error < 1e-6
assert not np.any(foley[-step:])
assert np.array_equal(raw[len(music) :], room[103 * step :])

# Confirm phase independently by decoding the owner's file from the beginning.
record = json.loads(Path("../../script/music-map.json").read_text())
source = Path("../..") / record["file"]
assert sha(source) == record["recording"]["sha256"]
start = 6667200
pcm = subprocess.check_output(
    [
        "ffmpeg",
        "-v",
        "error",
        "-xerror",
        "-threads",
        "1",
        "-i",
        source,
        "-ar",
        "48000",
        "-ac",
        "2",
        "-f",
        "f32le",
        "-",
    ]
)
song = np.frombuffer(pcm, "<f4").reshape(-1, 2)
correlations = []
for f in (3, 427, 805, 1320, 1394):
    i = f * step
    window = music[i : i + step].ravel()
    reference = song[start + i : start + i + step].ravel()
    correlations.append(float(np.corrcoef(window, reference)[0, 1]))
assert min(correlations) > 0.9999, correlations
count, speed = check_subtitles()
files = [
    "words.mp4",
    "words.srt",
    "mix.wav",
    "music.wav",
    "room.wav",
    "foley.wav",
    "phone.png",
    "motion.jpg",
    "cues.csv",
    "poses.csv",
]
report = dict(
    fps=30,
    frames=1320,
    full_in=10161,
    full_out=11481,
    sample_rate=rate,
    samples_per_frame=step,
    first_music_sample=start,
    stem_frames={
        "music": [0, 1423],
        "foley": [0, 1320],
        "room": [1320, 1560],
        "mix": [0, 1560],
    },
    blast=1408,
    stop=1423,
    seat=1424,
    peak=float(np.max(abs(mix))),
    recombined_max_error=error,
    music_correlations=correlations,
    subtitle_count=count,
    max_characters_per_second=speed,
    sha256={name: sha(out / name) for name in files},
)
print(json.dumps(report, indent=2))
(out / "manifest.json").write_text(json.dumps(report, indent=2) + "\n")
