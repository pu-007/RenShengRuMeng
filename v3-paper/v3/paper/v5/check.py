"""Decode the actual deliverables, inspect edit edges and build a subtitled 390 px proof."""

import fcntl
import io
import json
import subprocess as sp
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.io import wavfile
from render import out, ff, old, cast, actors, source, lock, digest

path = Path(sys.argv[1]) if len(sys.argv) > 1 else out / "manifest.json"
plan = json.loads(path.read_text())
previous = {c["in"]: c for c in json.loads((old / "manifest.json").read_text())["cues"]}
assert digest(source) == plan["base_sha256"]
for name, checksum in plan["cast_sha256"].items():
    assert digest(cast / name) == checksum
for name, checksum in plan["names_sha256"].items():
    assert digest(out / name) == checksum
assert len(plan["cues"]) == 17
assert {c["in"]: c["actor"] for c in plan["cues"] if "actor" in c} == {
    i: r["actor"] for i, r in actors.items()
}
rate, year = wavfile.read("out/year/year.wav", mmap=True)
assert rate == 48000
for name in ["foley", "mix"]:
    rate, samples = wavfile.read(out / f"names-{name}.wav")
    assert (
        samples.shape == (768000, 2)
        and samples.dtype == np.float32
        and rate == 48000
        and abs(samples).max() < 1
    )
for edge in [slice(None, 1600), slice(-1600, None)]:
    assert np.array_equal(year[5802 * 1600 : 6282 * 1600][edge], samples[edge])
pages = json.loads(Path("v5/names.json").read_text())
captions = (out / "names.srt").read_text().strip().split("\n\n")
assert len(captions) == 4
for p, block in zip(pages, captions):
    index, times, caption = block.splitlines()
    frames = [
        round(float(t.split(":")[-1].replace(",", ".")) * 30)
        for t in times.split(" --> ")
    ]
    assert (
        frames == [p["start"], p["stop"]]
        and p["caption"] == caption
        and len(caption) <= 18
    )
    assert 0 <= frames[0] < frames[1] <= 480 and frames[1] - frames[0] >= 80

stock = Image.open("out/stock.png").convert("RGB").resize((390, 220))
font = ImageFont.truetype("out/SansCJK-Bold.otf", 13)
proof = Image.new("RGB", (390 * 3, 220 * 8))
names = Image.new("RGB", (390 * 2, 220 * 4))
frames = out / "frames"
frames.mkdir(exist_ok=True)


def still(file, f):
    return Image.open(
        io.BytesIO(
            sp.check_output(
                ff
                + [
                    "-ss",
                    str(f / 30),
                    "-i",
                    file,
                    "-frames:v",
                    "1",
                    "-f",
                    "image2pipe",
                    "-vcodec",
                    "png",
                    "-",
                ]
            )
        )
    ).convert("RGB")


def phone(file, offset, start, caption=""):
    frame = still(file, offset)
    frame.save(frames / f"{start+offset}.png")
    shot = stock.copy()
    shot.paste(frame.resize((358, 202), Image.Resampling.LANCZOS), (16, 0))
    ImageDraw.Draw(shot).text(
        (195, 210), caption, font=font, anchor="mm", fill="#221a11"
    )
    return shot


end = 0
row = 0
count = 0
for cue in plan["cues"]:
    a, b = cue["in"], cue["out"]
    assert end <= a < b <= 8022 and cue["frames"] == b - a
    assert b <= 1932 or a >= 2082
    assert b <= 6792
    end = b
    file = out / cue["file"]
    assert digest(file) == cue["sha256"]
    if a in previous:
        assert previous[a]["out"] == b and previous[a]["model"] == cue["model"]
        assert (cue["sha256"] != previous[a]["sha256"]) == (a in actors)
    else:
        assert (a, b) == (5802, 6282)
    fcntl.flock(lock, fcntl.LOCK_EX)
    streams = json.loads(
        sp.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-threads",
                "2",
                "-count_frames",
                "-show_entries",
                "stream=width,height,avg_frame_rate,pix_fmt,nb_read_frames,start_time",
                "-of",
                "json",
                file,
            ]
        )
    )["streams"]
    assert streams == [
        dict(
            width=1920,
            height=1080,
            avg_frame_rate="30/1",
            pix_fmt="yuv420p",
            start_time="0.000000",
            nb_read_frames=str(b - a),
        )
    ], streams
    count += b - a
    if a in actors:
        for j, f in enumerate([27, cue["blink"] - a, b - a - 12]):
            proof.paste(phone(file, f, a), (390 * j, 220 * row))
        row += 1
    if a == 5802:
        for i, f in enumerate([65, 105, 154, 222, 274, 328, 392, 453]):
            caption = next(
                (p["caption"] for p in pages if p["start"] <= f < p["stop"]), ""
            )
            names.paste(phone(file, f, a, caption), (390 * (i % 2), 220 * (i // 2)))
        errors = []
        for f in [0, 479]:
            original = still(source, a + f)
            actual = still(file, f)
            actual.save(frames / f"{a+f}.png")
            errors.append(
                float(
                    np.abs(np.asarray(original, dtype="f") - np.asarray(actual)).mean()
                )
            )
        print("edge RGB MAE", errors, flush=True)
        assert max(errors) < 5
    fcntl.flock(lock, fcntl.LOCK_UN)
    print(file.name, b - a, flush=True)
assert row == 8
proof.save(out / "cast-phone.jpg", quality=97)
names.save(out / "names-phone.jpg", quality=97)
print(count, "frames decoded, original recording edges identical")
