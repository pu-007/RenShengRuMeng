"""Decode the actual reels, including all reading windows and matched frames."""

import csv
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

from fontTools.ttLib import TTFont
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.io import wavfile

v10 = "--v10" in sys.argv
v8 = v10 or "--v8" in sys.argv
out = Path("out/v10" if v10 else "out/v8" if v8 else "out/v7")
reel = sys.argv[1]
total, base = {"words": (1260, 10341), "questions": (540, 11883)}[reel]
if v8:
    base = {"words": 10067, "questions": 11609}[reel]
clip = out / (reel + ".mp4")
sound = out / (reel + "-foley.wav")
with Path("v7.csv").open() as file:
    rows = [row for row in csv.DictReader(file) if row["reel"] == reel]
for row in rows:
    for key in ("start", "end", "read_in", "read_out", "frame"):
        row[key] = int(row[key])
    assert (
        0
        <= row["start"]
        <= row["read_in"]
        <= row["frame"]
        < row["read_out"]
        <= row["end"]
        <= total
    )
    row["full_start"] = row["start"] + base
    row["full_end"] = row["end"] + base
    n = row["frame"]
    row["actual"] = f"{reel}-{n:04}.jpg"
    row["tc"] = f"00:00:{n//30:02}:{n%30:02}"

if reel == "questions":
    lines = re.findall(
        r'\{(\d+),\s*(\d+),\s*"([^"]+)",\s*"([^"]+)"', Path("bridge.hpp").read_text()
    )
    assert [(int(a), int(b), c + d) for a, b, c, d in lines] == [
        (r["start"], r["end"], r["text"]) for r in rows[1:]
    ]
    for r in rows[1:]:
        width = sum(0.5 if ch.isascii() else 1 for ch in r["text"] if ch != " ")
        assert width * 30 / (r["read_out"] - r["read_in"]) <= 6

han = set(
    re.findall("[一-鿿？，]", "".join(p.read_text() for p in Path(".").glob("*.hpp")))
)
for style in ["SerifCJK-Black", "SerifCJK-Regular", "SansCJK-Bold"]:
    with TTFont(
        "/usr/share/fonts/noto-cjk/Noto" + style + ".ttc", fontNumber=2
    ) as face:
        cmap = face.getBestCmap()
        assert all(ord(ch) in cmap for ch in han)
probe = json.loads(
    subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "stream=codec_name,width,height,r_frame_rate,nb_frames,duration,pix_fmt,color_space",
            "-of",
            "json",
            clip,
        ]
    )
)["streams"]
assert probe == [
    dict(
        codec_name="h264",
        width=1920,
        height=1080,
        r_frame_rate="30/1",
        nb_frames=str(total),
        duration=f"{total/30:.6f}",
        pix_fmt="yuv420p",
        color_space="bt709",
    )
], probe
if v10:
    audit = json.loads(
        subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_entries",
                "stream=time_base,color_primaries,color_transfer,start_pts:packet=pts,dts,duration,flags",
                "-of",
                "json",
                clip,
            ]
        )
    )
    (clock,) = audit["streams"]
    assert clock == dict(
        time_base="1/30000",
        color_primaries="bt709",
        color_transfer="bt709",
        start_pts=0,
    )
    packets = audit["packets"]
    assert sorted(p["pts"] for p in packets) == list(range(0, total * 1000, 1000))
    assert all(
        p["duration"] == 1000 and p["dts"] == (i - 2) * 1000
        for i, p in enumerate(packets)
    )
    keys = [p["pts"] // 1000 for p in packets if "K" in p["flags"]]
    assert keys == [i for i in range(total) if i % 120 in (0, 90)]
    assert sound.read_bytes() == (Path("out/v8") / sound.name).read_bytes()
sr, data = wavfile.read(sound)
assert sr == 48000 and data.dtype == np.float32 and data.shape == (total * 1600, 2)
assert np.isfinite(data).all() and 0.01 < np.max(abs(data)) < 1
assert not data[-1600:].any()
if reel == "questions":
    assert not data[495 * 1600 :].any()

# Capture full frames and small-screen reductions from the very same decode.
frames = {row["frame"] for row in rows}
if reel == "words":
    frames.update(
        [0, 12, 821, 831, 855, 1134, 1139, 1146, 1153, 1158, 1196, 1210, 1244, 1259]
    )
elif not v8:
    frames.update([0, 20, 32, 44, 79, 444, 529, 539])
    themes = ["粉呆毛黄蓝夹", "双向箭头", "金色问号", "手指", "粉幽灵", "红气球"]
    poses = dict(point=16, wait=22, press=35, clear=56)
    for idx, row in enumerate(rows):
        row["theme"] = themes[idx - 1] if idx else ""
        for pose, offset in poses.items():
            row[pose] = row["start"] + offset if idx else ""
            if idx:
                frames.add(row[pose])
if v8:
    manifest = json.loads((out / "manifest.json").read_text())
    source = Path("relay.hpp").read_text()
    theme_names = {3: "金白星", 4: "绿叶", 5: "粉呆毛", 6: "蓝水滴", 7: "金羽绿尾"}
    offsets = dict(point=8, background=16, wait=24, press=34, reset=39, clear=56)
    if reel == "words":
        cast = re.findall(r"\{(\d{3,4}), (\d), \{", source.split("actors =")[1])
        assert [int(style) for _, style in cast] == [3, 5, 4, 6, 7, 3]
        starts = {int(start): int(style) for start, style in cast}
        cues = dict(zip([801, 868, 935, 1002, 1069, 1127], starts, strict=True))
        assert cues[1127] + offsets["press"] == 1149
        frames.update([1148, 1150, 1200])
    else:
        order = re.search(r"order\{([^}]+)\}", source).group(1)
        assert [int(i) for i in order.split(",")] == manifest["order"]
        starts = dict(
            zip([r["start"] for r in rows[1:]], manifest["order"], strict=True)
        )
        cues = {f: f for f in starts}
        frames.update([0, 20, 32, 44, 79, 444, 529, 539])
    for row in rows:
        first = cues.get(row["start"])
        style = starts.get(first)
        row["stmc"] = style or ""
        row["theme"] = theme_names.get(style, "")
        row["cue"] = first or ""
        for pose, offset in offsets.items():
            row[pose] = first + offset if first else ""
            if first:
                frames.add(row[pose])
        if first:
            assert (
                np.max(np.abs(data[(first + 31) * 1600 : (first + 37) * 1600])) > 0.001
            )
    assert len([r for r in rows if r["cue"]]) == 6
if v10:
    if reel == "words":
        frames.update(
            [
                35,
                148,
                452,
                466,
                467,
                478,
                486,
                499,
                519,
                552,
                592,
                699,
                730,
                773,
                815,
                1233,
            ]
        )
        for row in rows:
            if row["start"] == 427:
                row["read_in"] = 442
                row["action"] = "三笔排字，普通箭头沿字形散开"
    for row in rows:
        row["partner"] = ""
        if row["stmc"]:
            if reel == "words":
                row["partner"] = {804: 6, 871: 4, 938: 3, 1005: 4, 1072: 3, 1115: 6}[
                    row["cue"]
                ]
            else:
                row["partner"] = 3 + (row["stmc"] - 2) % 5
strip = Image.new("RGB", (384 * 3, 244 * ((len(frames) + 2) // 3)), "#f4e7cc")
font = ImageFont.truetype("/usr/share/fonts/gsfonts/NimbusMonoPS-Bold.otf", 17)
crops = {
    "Claude Desktop": (198, 34, 360, 66),
    "Claude Code": (18, 83, 174, 128),
    "大肥鱼": (32, 132, 145, 189),
    "GPT → Codex": (246, 28, 357, 77),
    "Grok Bot": (205, 23, 352, 73),
    "DeepSeek Harness": (9, 84, 179, 118),
    "DSH Go": (26, 53, 187, 93),
    "社区开发的手机端": (38, 99, 174, 123),
}
ratios = {}
previous = None
movement = []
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
        "-pix_fmt",
        "rgb24",
        "-f",
        "rawvideo",
        "-",
    ],
    stdout=subprocess.PIPE,
) as process:
    for n in range(total):
        pixels = process.stdout.read(1920 * 1080 * 3)
        assert len(pixels) == 1920 * 1080 * 3
        frame = Image.frombytes("RGB", (1920, 1080), pixels)
        if n in frames:
            frame.save(out / f"{reel}-{n:04}.jpg", quality=94, subsampling=0)
        if reel == "words" and n == 1259:
            assert np.array_equal(
                np.asarray(frame), np.asarray(Image.open(out / "last.png"))
            )
        phone = frame.resize((384, 216), Image.Resampling.BOX)
        if n in frames:
            index = sorted(frames).index(n)
            x, y = (index % 3) * 384, (index // 3) * 244
            strip.paste(phone, (x, y))
            ImageDraw.Draw(strip).text(
                (x + 8, y + 218),
                f"f{n}    00:00:{n//30:02}:{n%30:02}",
                fill="#2b294b",
                font=font,
            )
        small = np.array(phone, dtype=np.int16)
        if previous is not None:
            movement.append(float(np.abs(small - previous).mean()))
        previous = small
        for row in rows:
            if not row["read_in"] <= n < row["read_out"]:
                continue
            key = row["text"].split("／")[0]
            if reel == "questions" and row["start"]:
                regions = [("上", (109, 66, 275, 103)), ("下", (109, 109, 275, 149))]
            elif key in crops:
                regions = [("", crops[key])]
                if key == "社区开发的手机端":
                    regions.extend(
                        [
                            ("·屏内 DSH Go", (245, 28, 304, 49)),
                            ("·移动 Agent", (239, 90, 309, 112)),
                        ]
                    )
            else:
                continue
            for label, (x1, y1, x2, y2) in regions:
                luma = linear[small[y1:y2, x1:x2]] @ [0.2126, 0.7152, 0.0722]
                lo, hi = np.percentile(luma, [2, 85])
                ratios.setdefault(key + label, []).append((hi + 0.05) / (lo + 0.05))
    assert not process.stdout.read(1) and process.wait() == 0
strip.save(out / (reel + "-phone.jpg"), quality=96, subsampling=0)
assert min(movement) > 0
contrast = {key: round(float(min(values)), 2) for key, values in ratios.items()}
print(contrast)
assert min(contrast.values()) >= 3
with (out / (reel + ".csv")).open("w") as stream:
    writer = csv.DictWriter(stream, rows[0].keys(), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


report = dict(
    stream=probe[0],
    frames_decoded=total,
    full=[base, base + total],
    sample_rate=sr,
    sample_frames=len(data),
    channels=2,
    format="float32",
    peak=float(np.max(abs(data))),
    adjacent_min_mae=min(movement),
    glyphs=len(han),
    phone_contrast=contrast,
    sha256={
        p.name: sha(p)
        for p in (clip, sound, out / (reel + ".csv"), out / (reel + "-phone.jpg"))
    },
)
print(report)
if v10:
    report.update(clock=clock, keyframes=keys, timestamp_step=1000, foley_equal_v8=True)
(out / (reel + ".json")).write_text(
    json.dumps(report, indent=2, ensure_ascii=False) + "\n"
)
