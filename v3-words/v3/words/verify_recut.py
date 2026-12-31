"""Read back the replacement reel, without opening or modifying any soundtrack."""

import csv
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont
import numpy as np

clip = Path(sys.argv[1])
v6 = "--v6" in sys.argv
v5 = v6 or "--v5" in sys.argv
out = Path("out/v6" if v6 else "out/v5" if v5 else "out/twelve")
font = ImageFont.truetype("/usr/share/fonts/gsfonts/NimbusMonoPS-Bold.otf", 17)


def timecode(n):
    return f"00:00:{n//30:02}:{n%30:02}"


def glyph_check():
    chs = set(
        "".join(
            re.findall(
                "[一-鿿]", "".join(p.read_text() for p in Path(".").glob("*.hpp"))
            )
        )
    )
    for style in ["SerifCJK-Black", "SerifCJK-Regular", "SansCJK-Bold"]:
        with TTFont(
            "/usr/share/fonts/noto-cjk/Noto" + style + ".ttc", fontNumber=2
        ) as face:
            missing = [ch for ch in chs if not face.getBestCmap().get(ord(ch))]
            assert not missing, (style, missing)
    for style in ["Bold", "BdIta"]:
        with TTFont("/usr/share/fonts/gsfonts/C059-" + style + ".otf") as face:
            assert all(
                face.getBestCmap().get(ord(ch)) for ch in "".join(cues) if ch.isascii()
            )
    print("CJK SC and C059 glyph coverage OK,", len(chs), "Han characters")


# Hold intervals exclude the moving entrance and exit at each end.
cues = {"Harness": (250, 345, 269, 337, 301)}
for word, start, end in re.findall(
    r'\{"([^"\n]+)", (\d+), (\d+),', Path("margins.hpp").read_text()
):
    a, b = int(start), int(end)
    cues[word] = (a, b, a + 12, b - 11, (a + b) // 2)
assert list(cues) == [
    "Harness",
    "ADE",
    "Bot",
    "大肥鱼",
    "Orca",
    "Mira",
    "GPT 龙娘",
    "T3",
    "pi",
    "Claude 大小姐",
    "ohmypi",
    "DeepSeek Harness",
]
poses = {}
if v5:
    cues = {
        name: window
        for name, window in cues.items()
        if name in ("Harness", "ADE", "Bot", "Orca", "Mira")
    }
    source = Path("portraits.hpp").read_text()
    original, revised = source.split(" revised = ")
    if v6:
        del cues["Orca"], cues["Mira"]
        cues["Claude Desktop"] = (603, 687, 618, 675, 645)
    for word, start, end in re.findall(
        r'\{"([^"\n]+)", (\d+), (\d+),', revised if v6 else original
    ):
        a, b = int(start), int(end)
        frame = (a + b) // 2
        if v6 and word in ("T3", "pi", "ohmypi"):
            frame += ("T3", "pi", "ohmypi").index(word)
        cues[word] = (a, b, a + 12, b - 11, frame)
    if v6:
        assert list(cues)[6:] == [
            "Claude Code",
            "T3",
            "pi",
            "ohmypi",
            "Codex",
            "Grok Bot",
            "DeepSeek Harness",
        ]
    else:
        assert list(cues)[5:] == ["T3", "pi", "ohmypi", "DeepSeek Harness"]
    for name, model, start, end in re.findall(
        r'\{"(\w+)",\s*"(\w+)",\s*(\d+),\s*(\d+),', source
    ):
        a, b = int(start), int(end)
        poses[name] = (a, b, a + 22, b - 21, (a + b) // 2)
    assert list(poses) == ["claude", "gemini", "chatgpt", "grok", "rice", "box"]
glyph_check()
probe = json.loads(
    subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "stream=width,height,nb_frames,duration,r_frame_rate,codec_name,pix_fmt,color_space",
            "-of",
            "json",
            clip,
        ]
    )
)["streams"]
assert (
    len(probe) == 1
    and probe[0]["nb_frames"] == "1320"
    and probe[0]["r_frame_rate"] == "30/1"
)
assert float(probe[0]["duration"]) == 44 and (
    probe[0]["width"],
    probe[0]["height"],
) == (1920, 1080)
print(probe)
frames = {v[4]: k for k, v in (cues | poses).items()}
if v6:
    frames = dict.fromkeys(
        [0, 301, 518, 579, 645, 715, 772, 842, 907, 976, 1043, 1106, 1170, 1233, 1319]
    )
strip = Image.new("RGB", (384 * 3, 248 * (5 if v5 else 4)), "#f4e7cc")
positions = [0, 869, 935, 1206, 1265, 1319]
if v5:
    positions.extend([12, 640, 815, 875, 945, 1012, 1077, 1139, 1199, 1233, 1298])
previous = None
movement = []
# Mobile crops cover the type itself. Measure the dark strokes against the
# light paper in every frame of the reading window, including outlined type.
crops = {
    "Harness": (94, 80, 291, 129),
    "ADE": (18, 49, 128, 92),
    "Bot": (262, 110, 366, 160),
    "大肥鱼": (34, 139, 169, 191),
    "Orca": (18, 41, 128, 90),
    "Mira": (251, 113, 365, 166),
    "GPT 龙娘": (105, 69, 301, 132),
    "T3": (141, 62, 252, 136),
    "pi": (143, 20, 213, 73),
    "Claude 大小姐": (95, 15, 308, 77),
    "ohmypi": (85, 73, 297, 132),
    "DeepSeek Harness": (36, 75, 350, 131),
}
if v5:
    crops.update(
        {
            "T3": (55, 65, 143, 143),
            "pi": (57, 62, 148, 142),
            "ohmypi": (201, 46, 362, 108),
            "DeepSeek Harness": (9, 84, 179, 118),
        }
    )
if v6:
    crops.update(
        {
            "Claude Desktop": (197, 34, 360, 66),
            "Claude Code": (18, 83, 174, 128),
            "T3": (48, 45, 91, 83),
            "pi": (102, 42, 145, 83),
            "ohmypi": (26, 86, 163, 138),
            "Codex": (246, 28, 357, 77),
            "Grok Bot": (205, 23, 352, 73),
        }
    )
ratios = {name: [] for name in cues}
channel = np.arange(256) / 255
linear = np.where(
    channel <= 0.04045, channel / 12.92, ((channel + 0.055) / 1.055) ** 2.4
)
with subprocess.Popen(
    [
        "ffmpeg",
        "-v",
        "error",
        "-xerror",
        "-threads",
        "2",
        "-i",
        clip,
        "-filter_threads",
        "1",
        "-vf",
        "scale=384:216:flags=lanczos",
        "-pix_fmt",
        "rgb24",
        "-f",
        "rawvideo",
        "-",
    ],
    stdout=subprocess.PIPE,
) as decoder:
    for n in range(1320):
        raw = decoder.stdout.read(384 * 216 * 3)
        frame = np.frombuffer(raw, "uint8").astype("int16")
        assert len(frame) == 384 * 216 * 3
        if previous is not None:
            movement.append(np.abs(frame - previous).mean())
        previous = frame
        for word, (_, _, left, right, _) in cues.items():
            if left <= n < right:
                x0, y0, x1, y1 = crops[word]
                region = frame.reshape(216, 384, 3)[y0:y1, x0:x1]
                luminance = linear[region] @ [0.2126, 0.7152, 0.0722]
                dark, light = np.percentile(luminance, [2, 85])
                ratios[word].append((light + 0.05) / (dark + 0.05))
        if n in frames:
            i = list(frames).index(n)
            x, y = i % 3 * 384, i // 3 * 248
            strip.paste(Image.frombytes("RGB", (384, 216), raw), (x, y))
            ImageDraw.Draw(strip).text(
                (x + 8, y + 222), f"{timecode(n)}    f{n}", fill="#2b294b", font=font
            )
    assert not decoder.stdout.read(1) and decoder.wait() == 0
strip.save(out / "phone.png")
print(
    "1320 decoded. Identical adjacent frames", np.flatnonzero(np.array(movement) == 0)
)
if v5:
    assert min(movement) > 0
    with (out / "poses.csv").open("w") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(
            [
                "pose",
                "in",
                "out_exclusive",
                "hold_in",
                "hold_out_exclusive",
                "actual_frame",
                "timecode",
                "seconds",
            ]
        )
        for name, (a, b, l, r, n) in poses.items():
            assert r - l >= 30
            writer.writerow([name, a, b, l, r, n, timecode(n), f"{(r-l)/30:.2f}"])
            positions.extend([l, n, r - 1])
with (out / "cues.csv").open("w") as stream:
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(
        [
            "word",
            "in",
            "out_exclusive",
            "hold_in",
            "hold_out_exclusive",
            "actual_frame",
            "timecode",
            "hold_seconds",
            "full_in",
            "full_out_exclusive",
            "min_crop_contrast",
        ]
    )
    for word, (a, b, l, r, frame) in cues.items():
        assert r - l >= 33
        contrast = min(ratios[word])
        print(word, "min local contrast", round(contrast, 2))
        if v5:
            assert contrast >= 4.5
        writer.writerow(
            [
                word,
                a,
                b,
                l,
                r,
                frame,
                timecode(frame),
                f"{(r-l)/30:.2f}",
                10161 + a,
                10161 + b,
                f"{contrast:.2f}",
            ]
        )
        positions.extend([l, frame, r - 1])
selected = "+".join("eq(n," + str(n) + ")" for n in sorted(set(positions)))
subprocess.run(
    [
        "ffmpeg",
        "-v",
        "error",
        "-xerror",
        "-y",
        "-threads",
        "2",
        "-i",
        clip,
        "-filter_threads",
        "1",
        "-vf",
        "select='" + selected + "'",
        "-fps_mode",
        "passthrough",
        "-frame_pts",
        "1",
        "-threads",
        "1",
        "-q:v",
        "1",
        out / "frame-%d.jpg",
    ],
    check=True,
)
assert all((out / f"frame-{n}.jpg").exists() for n in positions)
with clip.open("rb") as file:
    print("SHA-256", hashlib.file_digest(file, "sha256").hexdigest())
