"""Take A first, then B. Resume only a matching scene and render script."""

from pathlib import Path
import hashlib
import sys
import subprocess as sp

out = Path("out")
stamp = out / "roll.sha256"
sha = hashlib.sha256(
    (out / "midnight-v005.blend").read_bytes() + Path("shoot.py").read_bytes()
).hexdigest()
if stamp.exists() and stamp.read_text() != sha:
    raise SystemExit("Archive the previous out folder before rebuilding the production pass")
stamp.write_text(sha)
for first, last in [(240, 293), (0, 240)]:
    todo = [f for f in range(first, last) if not (out / "final" / f"f{f:03d}.png").exists()]
    for n in range(0, len(todo), 8):
        frames = todo[n : n + 8]
        sp.run([sys.executable, "batch.py", "final", *map(str, frames)], check=True)
