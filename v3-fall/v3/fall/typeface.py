"""Extract the SC face of each collection for Skia (which loads face zero)."""

from pathlib import Path
from fontTools.ttLib import TTFont

for family, weight in [("Serif", "Black"), ("Sans", "Bold")]:
    src = Path("/usr/share/fonts/noto-cjk") / f"Noto{family}CJK-{weight}.ttc"
    font = TTFont(src, fontNumber=2)
    assert "SC" in font["name"].getDebugName(1)
    font.save(f"out/{family}.otf")
