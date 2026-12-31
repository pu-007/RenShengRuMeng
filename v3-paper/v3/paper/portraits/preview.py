from pathlib import Path
import fcntl
import json
import subprocess as sp
from PIL import Image, ImageDraw

out = Path("out/portraits")
out.mkdir(parents=True, exist_ok=True)
source = Path("out/year/paper-1080p.mp4")
cues = json.load(open("portraits/cues.json"))["cues"]
with open("/tmp/rsrm-121-render.lock", "a") as lock:
    fcntl.flock(lock, fcntl.LOCK_EX)
    sheet = Image.new("RGB", (1440, 270 * 6), "#ede4d3")
    for i, cue in enumerate(cues):
        start = cue["in"]
        dest = out / f"ref-{start}.png"
        sp.run(["node", "portraits/actors.mjs", str(i), "sample"], check=True)
        sp.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-threads",
                "1",
                "-y",
                "-ss",
                str((start + 28) / 30),
                "-i",
                source,
                "-frames:v",
                "1",
                dest,
            ],
            check=True,
        )
        image = Image.open(dest)
        actor = Image.open(out / f"actor-{start}.png")
        image.paste(actor, (cue["x"] - 256, cue["y"] - 442), actor)
        sub = image.resize((480, 270), Image.Resampling.LANCZOS)
        ImageDraw.Draw(sub).text((0, 0), str(start), fill="red", font_size=15)
        sheet.paste(sub, (i % 3 * 480, i // 3 * 270))
    sheet.save(out / "placements.jpg", quality=95)
