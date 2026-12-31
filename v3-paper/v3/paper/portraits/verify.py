"""Compare all decoded inserts against their source ranges, including the two clean edges."""

import fcntl
import hashlib
import json
from pathlib import Path
import subprocess as sp
import numpy as np

out = Path("out/portraits")
manifest = json.loads((out / "manifest.json").read_text())
source = Path("out/year/paper-1080p.mp4")
ff = ["ffmpeg", "-v", "error", "-xerror", "-threads", "1", "-filter_threads", "1"]


def decode(path, start, count):
    raw = sp.check_output(
        ff
        + [
            "-ss",
            f"{start/30:.8f}",
            "-i",
            path,
            "-frames:v",
            str(count),
            "-an",
            "-vf",
            "scale=480:270",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "gray",
            "-",
        ]
    )
    return np.frombuffer(raw, "u1").reshape(count, 270, 480).astype("i2")


checks = []
with open("/tmp/rsrm-121-render.lock", "a") as lock:
    for cue in manifest["cues"]:
        fcntl.flock(lock, fcntl.LOCK_EX)
        clip = out / cue["file"]
        assert hashlib.sha256(clip.read_bytes()).hexdigest() == cue["sha256"]
        count = cue["frames"]
        delta = abs(decode(clip, 0, count) - decode(source, cue["in"], count))
        edge = delta[[0, -1]].mean(axis=(1, 2))
        y, x = np.where(delta.max(axis=0) > 47)
        area = [int(n * 4) for n in [x.min(), y.min(), x.max() + 1, y.max() + 1]]
        assert edge.max() < 2 and len(x) > 250 and area[3] < 962, (cue, edge, area)
        checks.append(
            dict(file=cue["file"], clean_edges=edge.tolist(), bounds=area, frames=count)
        )
        print(clip.name, area, edge.round(2), flush=True)
        fcntl.flock(lock, fcntl.LOCK_UN)
(out / "checks.json").write_text(json.dumps(checks, indent=2) + "\n")
