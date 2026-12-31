"""Release the shared lock between short batches and resume after interruption."""

from pathlib import Path
import sys, subprocess as sp

out = Path("out")
for first, last in ((70, 123), (0, 70), (123, 240)):
    todo = [f for f in range(first, last) if not (out / "final" / f"f{f:03d}.png").exists()]
    for n in range(0, len(todo), 14):
        portion = todo[n : n + 14]
        sp.run([sys.executable, "batch.py", "final", *map(str, portion)], check=True)
