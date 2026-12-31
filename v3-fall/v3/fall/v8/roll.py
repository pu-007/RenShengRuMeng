"""Render in resumable batches. Recheck the shared resource guard before every Job."""

from pathlib import Path
import sys
import hashlib
import time
import subprocess as sp
from finish import out, count


def fingerprint():
    return hashlib.sha256(
        (out / "midnight-v008.blend").read_bytes() + Path("shoot.py").read_bytes()
    ).hexdigest()


def render():
    frames = out / "final"
    frames.mkdir(exist_ok=True)
    stamp = out / "roll.sha256"
    digest = fingerprint()
    if stamp.exists() and stamp.read_text() != digest:
        raise RuntimeError("Archive the previous out before changing scene or camera")
    stamp.write_text(digest)
    # The wide shot takes longer. Keep headroom under the guard timeout.
    for first, last, step in [(0, 113, 5), (113, 163, 4), (163, count, 5)]:
        missing = [str(f) for f in range(first, last) if not (frames / f"f{f:03d}.png").exists()]
        for i in range(0, len(missing), step):
            for attempt in range(20):
                job = sp.run([sys.executable, "batch.py", "final", *missing[i : i + step]])
                if job.returncode != 75 or attempt == 19:
                    job.check_returncode()
                    break
                # No renderer launched. Release the queue to the editor while idling.
                time.sleep(15)


if __name__ == "__main__":
    render()
