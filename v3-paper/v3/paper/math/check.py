"""Validate the splice and export contact sheets from the delivered streams."""

import fcntl
import hashlib
import json
from pathlib import Path
import subprocess as sp

import numpy as np
from scipy.io import wavfile
from PIL import Image

out = Path("out/math/v2")
base = Path("out/year")
ff = ["ffmpeg", "-v", "error", "-xerror", "-y", "-threads", "2", "-filter_threads", "1"]
lock = open("/tmp/rsrm-121-render.lock", "a")
fcntl.flock(lock, fcntl.LOCK_EX)
sp.run(
    ff
    + [
        "-i",
        out / "insert.mp4",
        "-i",
        out / "mix.wav",
        "-c:v",
        "copy",
        "-c:a",
        "aac",
        "-b:a",
        "224k",
        out / "review.mp4",
    ],
    check=True,
)
sp.run(ff + ["-i", out / "review.mp4", "-map", "0", "-f", "null", "-"], check=True)
selection = [
    0,
    91,
    229,
    384,
    566,
    570,
    605,
    659,
    690,
    727,
    752,
    779,
    815,
    900,
    914,
    929,
]
contact = Image.new("RGB", (780, 220 * 8))
for i, frame in enumerate(selection):
    dest = out / f"f{frame}.png"
    sp.run(
        ff + ["-ss", str(frame / 30), "-i", out / "insert.mp4", "-frames:v", "1", dest],
        check=True,
    )
    with Image.open(dest) as im:
        contact.paste(
            im.resize((390, 220), Image.Resampling.LANCZOS),
            ((i % 2) * 390, i // 2 * 220),
        )
contact.save(out / "phone.png")
sp.run(
    ff
    + [
        "-ss",
        str(8022 / 30),
        "-i",
        base / "paper-1080p.mp4",
        "-frames:v",
        "1",
        out / "first-ash.png",
    ],
    check=True,
)
edge = np.mean(
    abs(
        np.asarray(Image.open(out / "f929.png"), dtype=float)
        - np.asarray(Image.open(out / "first-ash.png"))
    )
)
sp.run(
    ff
    + [
        "-ss",
        str(8021 / 30),
        "-i",
        base / "paper-1080p.mp4",
        "-frames:v",
        "1",
        out / "original-last.png",
    ],
    check=True,
)
old_last = np.asarray(Image.open(out / "original-last.png"), dtype=float)
matching = np.mean(
    abs(np.asarray(Image.open(out / "f929.png"), dtype=float) - old_last)
)
original_edge = np.mean(
    abs(np.asarray(Image.open(out / "first-ash.png"), dtype=float) - old_last)
)
assert matching < 4 and edge < original_edge + 3, (matching, edge, original_edge)
for filename in ["mix", "foley", "score"]:
    rate, signal = wavfile.read(out / (filename + ".wav"))
    assert rate == 48000 and signal.shape == (1488000, 2) and abs(signal).max() < 1
    if filename != "score":
        _, original = wavfile.read(
            base / ("year.wav" if filename == "mix" else "foley.wav"), mmap=True
        )
        original = original[7092 * 1600 : 8022 * 1600]
        assert np.array_equal(signal[:1600], original[:1600]) and np.array_equal(
            signal[-1600:], original[-1600:]
        )
rows = (out / "insert.srt").read_text().strip().split("\n\n")
assert len(rows) == 8 and rows[-1].splitlines()[1].endswith("00:00:31,000")
files = [base / "paper-1080p.mp4", base / "year.wav", base / "foley.wav"]
files.extend(
    out / name
    for name in [
        "insert.mp4",
        "mix.wav",
        "foley.wav",
        "score.wav",
        "insert.srt",
        "review.mp4",
    ]
)
checks = {
    "edge_mae": float(edge),
    "baseline_edge_mae": float(original_edge),
    "matching_frame_mae": float(matching),
    "frames": selection,
    "sha256": {},
}
for file in files:
    with file.open("rb") as source:
        checks["sha256"][str(file)] = hashlib.file_digest(source, "sha256").hexdigest()
print(json.dumps(checks, indent=2))
(out / "check.json").write_text(json.dumps(checks, indent=2) + "\n")
