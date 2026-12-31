"""Check both assembly routes against decoded V9 B and the original tools plate."""

import csv
import hashlib
import itertools
import json
import math
from fractions import Fraction
from pathlib import Path

import av
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.io import wavfile

out = Path("out")
editor = Path("../../../../v2-rough-cut")
v9 = editor / "v9/delivery-B/人生如梦-V9-1080p.mp4"
review = v9.with_name("人生如梦-V9.mp4")
v7 = Path("../v7/out/picture-aligned.mp4")
foley = v7.with_name("foley.wav")
head = out / "head.mp4"
chapter = out / "picture.mp4"
preview = out / "preview.mp4"
atlas = Path("../../../../v2-human/v8/human/out/cursors")
start = 1029


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def decode(path, count, offset=0):
    with av.open(str(path)) as src:
        video = src.streams.video[0]
        video.thread_count = 1
        assert (video.width, video.height, video.average_rate) == (1920, 1080, 30)
        if offset:
            src.seek(int(offset / 30 / video.time_base), stream=video)
        else:
            assert video.frames == count and video.time_base == Fraction(1, 30000)
            assert video.duration == count * 1000
        index = 0
        for frame in src.decode(video):
            pts = frame.pts * frame.time_base * 30
            if pts < offset:
                continue
            assert pts == offset + index and frame.duration * frame.time_base * 30 == 1
            assert not frame.is_corrupt and frame.format.name == "yuv420p"
            if path == chapter:
                assert (frame.color_primaries, frame.color_trc, frame.colorspace) == (
                    1,
                    1,
                    1,
                )
            index += 1
            yield frame
            if offset and index == count:
                break
        assert index == count, (path, index)


def keyframes(path, offset=0):
    # Check the IDR NAL itself, including both original delivery versions.
    result = []
    with av.open(str(path)) as src:
        video = src.streams.video[0]
        assert video.codec_context.extradata[4] & 3 == 3
        if offset:
            src.seek(offset * 1000, stream=video)
        for packet in src.demux(video):
            if not packet.is_keyframe:
                continue
            f = int(packet.pts * video.time_base * 30) - offset
            if f < 0:
                continue
            if offset and f > 240:
                break
            data = bytes(packet)
            types = []
            i = 0
            while i < len(data):
                n = int.from_bytes(data[i : i + 4], "big")
                types.append(data[i + 4] & 31)
                i += 4 + n
            assert 5 in types, (path, f, types)
            result.append(f)
    return result


def digest(frame):
    return hashlib.md5(frame.to_ndarray()).hexdigest()


def gray(frame):
    return small(frame.to_image())


def small(image):
    return np.array(
        image.convert("L").resize((320, 180), Image.Resampling.BOX),
        dtype=np.int16,
    )


def mae(a, b):
    return round(float(np.abs(a - b).mean()), 4)


def contact(name, pairs):
    sheet = Image.new("RGB", (1280, 390 * len(pairs)), "#201c18")
    font = ImageFont.truetype("/usr/share/fonts/liberation/LiberationMono-Bold.ttf", 18)
    pen = ImageDraw.Draw(sheet)
    for row, pair in enumerate(pairs):
        for col, (label, f, image) in enumerate(pair):
            x, y = 640 * col, 390 * row
            sheet.paste(image.resize((640, 360), Image.Resampling.LANCZOS), (x, y))
            pen.text(
                (x + 8, y + 363),
                f"{label}    f{start+f}   /   tools {f}    {(start+f)/30:.3f}s",
                font=font,
                fill="#ffedc2",
            )
    sheet.save(out / name, quality=96, subsampling=0)


for version in ("v9", "v10"):
    with (editor / version / "out/timeline.csv").open() as stream:
        row = next(x for x in csv.DictReader(stream) if x["chapter"] == "tools")
        assert (int(row["in"]), int(row["out_exclusive"])) == (start, start + 1140)
rate, dry = wavfile.read(foley)
assert rate == 48000 and dry.shape == (1824000, 2) and dry.dtype == np.float32
assert (
    sha(foley)
    == json.loads((editor / "v9/inputs.json").read_text())["files"][
        "v3-swarm/v3/swarm/v7/out/foley.wav"
    ]
)
assert sha(v9) == "02fba9c00e1b495f1e8d1e45b8c24b41ee37af14626eadc369705f6b91df31a6"
keys = {
    str(p): keyframes(p, start if p in (v9, review) else 0)
    for p in (chapter, head, v7, v9, review)
}
assert keys[str(head)] == [0] and keys[str(chapter)][:3] == [0, 240, 250]
assert keys[str(v7)][1] == 250 and all(240 in keys[str(p)] for p in [review, v9])

# Decode preview audio with encoder delay removed and check its alignment to dry sound.
with av.open(str(preview)) as src:
    audio = src.streams.audio[0]
    pcm = np.concatenate([frame.to_ndarray().T for frame in src.decode(audio)])[:240000]
    assert audio.duration * audio.time_base == 5 and pcm.shape == (240000, 2)
window = dry[75 * 1600 : 225 * 1600]
coeff = [
    float(np.corrcoef(window[4:-4, 0], pcm[4 + i : len(pcm) - 4 + i, 0])[0, 1])
    for i in range(-3, 4)
]
assert np.argmax(coeff) == 3 and coeff[3] > 0.96, coeff

# The old montage ends at global f1028. At f1269 the editor restores the V9 B stream.
compare = [105, 119, 132, 137, 149, 160, 171, 182, 189, 198]
inspect = set(compare + [0, 96, 104, 239, 240, 249, 250, 1139])
old = {}
new = {}
ref = {}
thumbs = {}
for i, frame in enumerate(decode(v9, 252, start - 1), -1):
    if i in inspect or i == -1:
        old[i] = frame.to_image()
    if 75 <= i <= 225:
        ref[i] = gray(frame)
old[1140] = next(decode(v9, 1, start + 1140)).to_image()
heads = [digest(x) for x in decode(head, 240)]
pre = [gray(x) for x in decode(preview, 150)]
base = []
for i, frame in enumerate(decode(v7, 1140)):
    base.append(digest(frame))
    if 75 <= i <= 225:
        thumbs[i] = gray(frame)

# Compare with +/- one frame to detect a latent frame slip, even after AVC recompression.
lag_cost = {
    d: round(float(np.mean([mae(thumbs[i], ref[i + d]) for i in range(105, 198)])), 4)
    for d in [-1, 0, 1]
}
assert lag_cost[0] < min(lag_cost[-1], lag_cost[1]) and lag_cost[0] < 2
leads = json.loads((out / "leads.json").read_text())
assert [row["f"] for row in leads] == list(range(250))
assert leads[75:225] == json.loads((out / "preview.json").read_text())
separations = []
positions = {}
for row in leads:
    f = row["f"]
    tips = {item["theme"]: item for item in row["leads"]}
    assert len(tips) == len(row["leads"]) <= 3
    if not 105 <= f < 198:
        assert not tips
    for a, b in itertools.combinations(tips.values(), 2):
        if min(a["alpha"], b["alpha"]) > 0.1:
            separations.append(math.hypot(a["x"] - b["x"], a["y"] - b["y"]))
    for theme, tip in tips.items():
        assert 0 <= tip["x"] < 1920 and 0 <= tip["y"] < 1080 and tip["alpha"] <= 0.98
        positions.setdefault(theme, []).append((f, tip["x"], tip["y"]))
assert min(separations) > 100 and set(positions) == {3, 4, 6}
for points in positions.values():
    assert all(b[0] == a[0] + 1 for a, b in itertools.pairwise(points))
assert all(len(leads[f]["leads"]) == 3 for f in range(115, 161))
for f, theme, x, y in [
    (134, 3, 108, 86),
    (135, 4, 138, 319.8),
    (131, 6, 1144, 536 + 368 * math.sin(math.pi / 3)),
    (174, 6, 412, 558),
]:
    tip = next(tip for tip in leads[f]["leads"] if tip["theme"] == theme)
    assert math.hypot(tip["x"] - x, tip["y"] - y) < 1

pre_diff = []
rows = []
for i, frame in enumerate(decode(chapter, 1140)):
    checksum = digest(frame)
    if i < 240:
        assert checksum == heads[i]
    if i >= 250:
        assert checksum == base[i], i
    if i in inspect:
        new[i] = frame.to_image()
    if 75 <= i < 225:
        pre_diff.append(mae(gray(frame), pre[i - 75]))
    tips = {p["theme"]: p for p in leads[i]["leads"]} if i < len(leads) else {}
    coords = []
    for theme in (3, 4, 6):
        p = tips.get(theme)
        coords += (
            [p["job"], round(p["x"], 2), round(p["y"], 2), round(p["alpha"], 4)]
            if p
            else [""] * 4
        )
    rows.append(
        [
            i,
            start + i,
            frame.pts,
            i * 1600,
            int(frame.key_frame),
            int(105 <= i < 198),
            checksum,
            *coords,
        ]
    )
assert max(pre_diff) < 2, max(pre_diff)
with (out / "frames.csv").open("w") as fp:
    writer = csv.writer(fp, lineterminator="\n")
    writer.writerow(
        [
            "local",
            "global",
            "pts_30k",
            "foley_sample",
            "idr",
            "restaged",
            "decoded_yuv_md5",
        ]
        + [f"stmc{n}_{key}" for n in (3, 4, 6) for key in ["job", "x", "y", "alpha"]]
    )
    writer.writerows(rows)

for index in range(2):
    contact(
        f"compare-{index+1}.jpg",
        [
            [("V9 B", f, old[f]), ("V10", f, new[f])]
            for f in compare[index * 5 : index * 5 + 5]
        ],
    )
pairs = [
    [("V9 B", -1, old[-1]), ("V10", 0, new[0])],
    [("V10", 104, new[104]), ("V10", 105, new[105])],
    [("V10", 239, new[239]), ("V9 B", 240, old[240])],
    [("V10", 249, new[249]), ("V10", 250, new[250])],
    [("V10", 1139, new[1139]), ("V9 B", 1140, old[1140])],
]
contact("edges.jpg", pairs)
seams = {str(right[1]): mae(small(left[2]), small(right[2])) for left, right in pairs}
assert max(seams.values()) < 6, seams
files = [
    head,
    chapter,
    preview,
    out / "frames.csv",
    foley,
    v7,
    v9,
    atlas / "manifest.json",
    *[atlas / str(i) / "pointer/000.png" for i in (3, 4, 6)],
]
report = dict(
    sha256={str(p): sha(p) for p in files},
    global_frames=[start, start + 1140],
    restaged=[105, 198],
    idr=keys,
    chapter_bt709_frames=len(rows),
    head_matches=240,
    original_decoded_suffix=890,
    foley_samples=len(dry),
    preview_audio_correlation=round(coeff[3], 6),
    preview_audio_lag=0,
    v9_alignment_mae=lag_cost,
    preview_max_mae=max(pre_diff),
    cut_mae=seams,
    min_lead_distance_over_10pct=round(min(separations), 2),
    runs={k: [p[0][0], p[-1][0] + 1] for k, p in positions.items()},
)
(out / "validation.json").write_text(
    json.dumps(report, ensure_ascii=False, indent=2) + "\n"
)
print(json.dumps(report, ensure_ascii=False, indent=2))
