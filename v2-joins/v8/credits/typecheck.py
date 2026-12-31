"""Compare the rendered Orca headings with the original and the next credit."""

import json
import subprocess as sp
from pathlib import Path

import numpy as np
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw

# Import the local audit before project adds the V6 and V7 helpers to sys.path.
from verify import STILLS, save_sheet

# isort: split
from project import BASE, FRAMES, OUT, V6, render_lock, sha

from scenes import ORCA_STEPS, heading

# isort: split
from art import BLACK, VEIL, smooth, text

from assets import font

SAMPLES = (904, 983, 1053, 1115)
NEXT = (1164, 1206, 1251, 1299)
NEXT_TITLE = "四份报告都提到了养虾"


def face_info(face, size, words):
    face_file = font(size, face)
    path = Path(face_file.path)
    with TTFont(path, fontNumber=face_file.index) as ttc:
        glyphs = ttc.getBestCmap()
        assert all(ord(c) in glyphs for c in words)
        weight = ttc["OS/2"].usWeightClass
    return {
        "name": " ".join(face_file.getname()),
        "weight": weight,
        "size": size,
        "index": face_file.index,
        "file": path.name,
        "sha256": sha(path),
    }


def compare_ink(frame, number, words, original=False):
    # Rasterize only the external label. Compare its strokes to the decoded picture.
    expected = BLACK.copy()
    if original:
        text(expected, (960, 109), words, 57, "white", "sans", "mm")
    else:
        heading(expected, words)
    box = expected.getbbox()
    assert box[0] >= 120 and box[2] <= 1800 and box[3] <= 158 and "\n" not in words
    region = (0, 40, 1920, 168)
    # The moon and clouds move. Use half coverage above the actual plate per pixel.
    t = number - 870
    strength = 0.39 + 0.23 * smooth((t - 240) / 30)
    with (V6 / "shore.rgb").open("rb") as stream:
        stream.seek(t % 240 * 1920 * 1080 * 3)
        plate = Image.frombytes("RGB", (1920, 1080), stream.read(1920 * 1080 * 3))
    bg = Image.blend(plate.crop(region), VEIL.crop(region), strength)
    raster = np.asarray(expected.crop(region).convert("L"))
    midpoint = float(raster.max()) * 0.5
    ink = raster > midpoint
    seen = np.asarray(frame.crop(region).convert("L")) > midpoint + 0.5 * np.asarray(
        bg.convert("L")
    )
    overlap = float(np.sum(ink & seen) / np.sum(ink | seen))
    assert overlap > 0.9, (words, overlap)
    return {"title": words, "bbox": box, "ink_iou": overlap}


def compare_frames():
    names = ["原版", "修订", "下一镜"]
    full = Image.new("RGB", (3 * 640, 4 * 398), "#07121f")
    lines = Image.new("RGB", (3 * 1120, 4 * 176), "#07121f")
    checks = []
    for i, (f, following) in enumerate(zip(SAMPLES, NEXT)):
        title = ORCA_STEPS[i][1]
        values = []
        paths = [
            BASE / "frames" / f"f{f:04}.png",
            STILLS / f"f{f:04}.png",
            STILLS / f"f{following:04}.png",
        ]
        for j, path in enumerate(paths):
            with Image.open(path) as frame:
                label = f"{names[j]}    {path.stem}"
                x, y = 640 * j, 398 * i
                full.paste(
                    frame.resize((640, 360), Image.Resampling.LANCZOS), (x, y + 38)
                )
                ImageDraw.Draw(full).text(
                    (x + 12, y + 2), label, font=font(22), fill="#ffcf85"
                )
                x, y = 1120 * j, 176 * i
                lines.paste(frame.crop((400, 36, 1520, 174)), (x, y + 38))
                ImageDraw.Draw(lines).text(
                    (x + 12, y + 2), label, font=font(22), fill="#ffcf85"
                )
                words = [title.removeprefix("Orca　"), title, NEXT_TITLE][j]
                values.append(
                    compare_ink(
                        frame, following if j == 2 else f, words, original=j == 0
                    )
                )
                if j == 0:
                    old_window = np.asarray(
                        frame.crop((392, 196, 1528, 982)), dtype=np.int16
                    )
                if j == 1:
                    delta = abs(
                        np.asarray(frame.crop((392, 196, 1528, 982))) - old_window
                    )
                    assert delta.mean() < 3
        checks.append(
            {
                "frame": f,
                "next_frame": following,
                "labels": values,
                "window_mae": float(delta.mean()),
            }
        )
    full.save(OUT / "compare.jpg", quality=96, subsampling=0)
    lines.save(OUT / "type.png")
    save_sheet("phone-type", [*SAMPLES, 1164, 1299], 390, 2)
    save_sheet(
        "edges",
        [
            869,
            870,
            880,
            935,
            936,
            983,
            1013,
            1014,
            1053,
            1079,
            1080,
            1115,
            1139,
            1140,
            1164,
        ],
        480,
        3,
    )
    return checks


def packets(movie):
    rows = sp.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "v:0",
            "-show_entries",
            "packet=pts,data_hash",
            "-show_data_hash",
            "sha256",
            "-of",
            "csv=p=0",
            movie,
        ],
        text=True,
    )
    hashes = {int(pts): h for pts, h in (line.split(",") for line in rows.splitlines())}
    assert sorted(hashes) == list(range(0, FRAMES * 1000, 1000))
    return hashes


if __name__ == "__main__":
    with render_lock():
        words = NEXT_TITLE + "".join(w for _, w in ORCA_STEPS)
        old = face_info("sans", 57, words)
        new = face_info("serif", 53, words)
        assert new["weight"] == 600 and new["name"] == "Noto Serif CJK SC SemiBold"
        result = {"original": old, "revision": new, "proof": compare_frames()}
        print(new, flush=True)
    with render_lock():
        original = packets(BASE / "master.mp4")
        current = packets(OUT / "master.mp4")
        changes = sorted(t // 1000 for t in current if original[t] != current[t])
        assert changes and min(changes) >= 870 and max(changes) < 1140
        result["changed_packets"] = [changes[0], changes[-1], len(changes)]
        for name in ("music.wav", "foley.wav"):
            assert sha(BASE / name) == sha(OUT / name)
        result["sha256"] = {
            name: sha(OUT / name)
            for name in (
                "compare.jpg",
                "type.png",
                "phone-type.jpg",
                "edges.jpg",
                "master.mp4",
                "small.mp4",
            )
        }
        (OUT / "type.json").write_text(json.dumps(result, ensure_ascii=False, indent=2))
        print(result["changed_packets"], result["sha256"])
