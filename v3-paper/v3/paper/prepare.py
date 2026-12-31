"""Prepare deterministic paper stock and the SC face of each local TTC."""

from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from fontTools.ttLib import TTFont

out = Path("out")
out.mkdir(exist_ok=True)
for face in ["SerifCJK-Black", "SerifCJK-Regular", "SansCJK-Bold"]:
    font = TTFont("/usr/share/fonts/noto-cjk/Noto" + face + ".ttc", fontNumber=2)
    assert " SC" in font["name"].getDebugName(1)
    font.save(out / (face + ".otf"))

rng = np.random.default_rng(202602)
w, h = 1920, 1080
pulp = rng.normal(0, 4.4, (h, w))
for size, strength in [(4, 3), (19, 2.4), (48, 2), (320, 4)]:
    grain = rng.normal(0, strength, (h // size, w // size)).astype("float32")
    pulp += np.array(Image.fromarray(grain).resize((w, h), Image.Resampling.BICUBIC))
stock = Image.fromarray(
    np.clip(pulp[:, :, None] + [239, 222, 183], 0, 255).astype("uint8")
)
draw = ImageDraw.Draw(stock, "RGBA")
for i in range(36000):
    x, y = rng.random(2) * [w, h]
    a = rng.uniform(-3.14, 3.14)
    dx, dy = rng.exponential(5) * np.array([np.cos(a), np.sin(a)])
    color = (104, 65, 23, 31) if i % 3 else (255, 255, 241, 86)
    draw.line([x, y, x + dx, y + dy, x + dx * 1.4 + 1, y + dy * 1.5], color)
stock.save(out / "stock.png")
