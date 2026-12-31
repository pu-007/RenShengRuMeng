"""Render fresh angles and reuse only clean, native plates at the same action frame."""

import hashlib
import json
from pathlib import Path
import shutil
import subprocess as sp
import sys
from finish import exclusive, out


def v6_index(n):
    if 83 <= n < 123:
        return 240 + n - 70
    if n >= 283:
        return n - 180
    return None


def shoot():
    original = Path("../v6/out")
    frames = out / "final"
    frames.mkdir(exist_ok=True)
    stamp = out / "roll.sha256"
    digest = hashlib.sha256(
        (out / "midnight-v007.blend").read_bytes() + Path("shoot.py").read_bytes()
    ).hexdigest()
    if stamp.exists() and stamp.read_text() != digest:
        raise RuntimeError("Keep earlier renders in their original take before rebuilding")
    stamp.write_text(digest)
    inherited = {}
    for first in range(0, 390, 12):
        with exclusive():
            for n in range(first, min(390, first + 12)):
                old = v6_index(n)
                if old is None:
                    continue
                src = original / "final" / f"f{old:03}.png"
                if not src.exists():
                    continue
                dest = frames / f"f{n:03}.png"
                tmp = dest.with_suffix(".part")
                shutil.copyfile(src, tmp)
                tmp.replace(dest)
                inherited[n] = dict(v6=old, sha256=hashlib.sha256(src.read_bytes()).hexdigest())
    (out / "reuse.json").write_text(json.dumps(inherited, indent=2))
    for lo, hi in [(0, 180), (180, 390)]:
        todo = [f for f in range(lo, hi) if not (frames / f"f{f:03}.png").exists()]
        for i in range(0, len(todo), 5):
            sp.run([sys.executable, "batch.py", "final", *map(str, todo[i : i + 5])], check=True)


if __name__ == "__main__":
    shoot()
