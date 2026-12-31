"""Resolve the human team's 30 fps atlas without converting or retiming it."""

import hashlib
import json
from pathlib import Path
import sys

from PIL import Image

source = Path(sys.argv[1])
out = Path("out/v10" if "--v10" in sys.argv else "out/v8")
manifest = (source / "manifest.json").read_bytes()
meta = json.loads(manifest)
assert meta["order"] == [3, 4, 5, 6, 7, 3] and meta["fps"] == 30 and meta["size"] == 128
states = ["pointer", "background", "wait", "click", "reset"]
lines = []
digest = hashlib.sha256(manifest)
for style in range(3, 8):
    for state in states:
        frames = meta["themes"][str(style)][state]["frames"]
        assert frames and (state not in ["click", "reset"] or len(frames) == 6)
        for i, item in enumerate(frames):
            x, y = item["hotspot"]
            assert (x, y) == ((61, 61) if state == "wait" else (16, 16))
            name = item["file"]
            assert name == f"{style}/{state}/{i:03}.png"
            path = source / name
            with Image.open(path) as image:
                assert image.size == (128, 128) and image.mode == "RGBA"
                assert image.getchannel("A").getextrema() == (0, 255)
            digest.update(path.read_bytes())
            lines.append(f"{style} {states.index(state)} {x} {y} {name}")
content = ("\n".join(lines) + "\n" + f"# {digest.hexdigest()}\n").encode()
for name, data in [("atlas.txt", content), ("manifest.json", manifest)]:
    path = out / name
    if not path.exists() or path.read_bytes() != data:
        path.write_bytes(data)
print(len(lines), "RGBA frames", digest.hexdigest())
