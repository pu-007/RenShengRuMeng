"""Verify complete frames, packet identity outside insert, stem phase, and phone-size proofs."""

from pathlib import Path
import json
import io
import subprocess as sp

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.signal import correlate
from build import (
    digest,
    full,
    out,
    probe,
    ff,
    entry,
    length,
    read,
    parse,
    render_lock,
    song,
    step,
)

movie = out / "news.mp4"
frames = out / "frames"
frames.mkdir(exist_ok=True)
(video,) = probe(movie)
assert [
    video[k]
    for k in (
        "width",
        "height",
        "avg_frame_rate",
        "color_space",
        "pix_fmt",
        "time_base",
        "nb_frames",
    )
] == [1920, 1080, "30/1", "bt709", "yuv420p", "1/30000", str(length)]
assert float(video["start_time"]) == 0


def packets(path):
    with render_lock():
        meta = json.loads(
            sp.check_output(
                [
                    "ffprobe",
                    "-v",
                    "error",
                    "-select_streams",
                    "v",
                    "-show_packets",
                    "-show_entries",
                    "packet=pts,data_hash",
                    "-show_data_hash",
                    "sha256",
                    "-of",
                    "json",
                    path,
                ]
            )
        )
    ordered = sorted(meta["packets"], key=lambda p: p["pts"])
    assert all(p["pts"] == i * 1000 for i, p in enumerate(ordered))
    return [p["data_hash"] for p in ordered]


old, new = packets(full), packets(movie)
assert len(new) == length and len(old) == 28606
for a, b, src in [(0, 5770, 1899), (5952, 7092, 7701), (7092, 8262, 8991)]:
    assert new[a:b] == old[src : src + b - a], (a, b)
print("8080 identical V5 picture packets", flush=True)

cues = []
for i, block in enumerate((out / "news.srt").read_text().strip().split("\n\n"), 1):
    number, times, *lines = block.splitlines()
    a, b = map(parse, times.split(" --> "))
    assert int(number) == i and 0 <= a < b <= length and b - a >= 50
    assert not cues or cues[-1][1] <= a
    assert len(lines) == 1 or a == 7869
    assert "王慧" not in "".join(lines)
    cues.append((a, b, lines))
assert len(cues) == 34


# Seek and decode in bounded groups to release the render lock between jobs.
def decode(a, b):
    with render_lock():
        raw = sp.check_output(
            ff
            + [
                "-ss",
                str(a / 30),
                "-i",
                movie,
                "-frames:v",
                str(b - a),
                "-vf",
                "scale=160:90,format=gray",
                "-f",
                "rawvideo",
                "-",
            ]
        )
    return np.frombuffer(raw, "u1").reshape(b - a, 90, 160)


parts = [decode(f, min(f + 600, length)) for f in range(0, length, 600)]
thumbs = np.concatenate(parts)
assert thumbs.shape == (8262, 90, 160)
delta = np.abs(np.diff(thumbs[5769:5953].astype("f"), axis=0)).mean(axis=(1, 2))
assert np.all(delta > 0)
print(
    "decoded",
    len(thumbs),
    "Argon min/max frame difference",
    delta.min(),
    delta.max(),
    flush=True,
)

fx, score, mix = [read(out / name) for name in ["foley.wav", "score.wav", "mix.wav"]]
for stem in [fx, score, mix]:
    assert stem.shape == (length * step, 2) and abs(stem).max() < 1
assert np.array_equal(
    mix[: 180 * step],
    read("../../../v3-swarm/v3/swarm/out/phrased/mix44.wav")[1140 * step :],
)
assert np.array_equal(mix[7092 * step : 8022 * step], read("out/math/v2/mix.wav"))
assert np.array_equal(mix[8022 * step :], read("out/year/year.wav")[8022 * step :])
with render_lock():
    raw = sp.check_output(
        ff + ["-i", song, "-ac", "2", "-ar", "48000", "-f", "f32le", "-"]
    )
    recording = np.frombuffer(raw, "<f4").reshape(-1, 2)
    assert np.array_equal(recording[3038400:9302400], score[: 3915 * step])
    assert not score[3915 * step : 4095 * step].any()
    assert np.array_equal(recording[: 6667200 - 26400], score[4095 * step : -26400])
    stats = []
    for f in [
        0,
        96,
        1092,
        2250,
        4095,
        4110,
        5770,
        5952,
        6090,
        6432,
        6942,
        7092,
        8022,
        8214,
    ]:
        ref = score[f * step : (f + 15) * step, 0]
        got = mix[f * step : (f + 15) * step, 0]
        lag = int(correlate(got, ref, method="fft").argmax()) - len(got) + 1
        r = float(np.corrcoef(got, ref)[0, 1])
        # The very quiet first half second of the reprise sits under foreground key strikes.
        if f == 4095:
            assert np.array_equal(
                got, read("out/year/year.wav")[f * step : (f + 15) * step, 0]
            )
        else:
            assert r > 0.85, (f, lag, r)
        assert lag == 0, (f, lag, r)
        stats.append([f, lag, round(r, 5)])
print("mix phase", stats, flush=True)

font = ImageFont.truetype("out/SansCJK-Bold.otf", 13)


def still(f):
    raw = sp.check_output(
        ff
        + [
            "-ss",
            str(f / 30),
            "-i",
            movie,
            "-frames:v",
            "1",
            "-f",
            "image2pipe",
            "-vcodec",
            "png",
            "-",
        ]
    )
    (frames / f"{f}.png").write_bytes(raw)
    image = (
        Image.open(io.BytesIO(raw))
        .convert("RGB")
        .resize((390, 220), Image.Resampling.LANCZOS)
    )
    lines = next((text for a, b, text in cues if a <= f < b), [])
    for j, text in enumerate(reversed(lines)):
        draw = ImageDraw.Draw(image)
        assert draw.textlength(text, font=font) < 375
        draw.text((195, 210 - j * 16), text, anchor="mm", font=font, fill="#201a11")
    return image


def proof(name, indices, cols):
    sheet = Image.new("RGB", (390 * cols, 220 * (len(indices) // cols)))
    for i in range(0, len(indices), cols):
        with render_lock():
            for j, f in enumerate(indices[i : i + cols]):
                sheet.paste(still(f), (390 * j, 220 * (i // cols)))
    sheet.save(out / name, quality=96)


proof(
    "phone.jpg",
    [
        5732,
        5779,
        5810,
        5874,
        5919,
        5947,
        6017,
        6106,
        6226,
        6344,
        6483,
        6756,
        6877,
        6994,
        7058,
        7158,
        7495,
        7574,
        7697,
        7782,
        7844,
        7907,
        8088,
        8261,
    ],
    3,
)
proof("cast.jpg", [1414, 2180, 2943, 4900, 5333, 5749, 6459, 6855], 2)
actors = []
for item in json.loads(Path("out/v5/manifest.json").read_text())["cues"]:
    if item["model"] == "names":
        continue
    shift = 150 if item["in"] >= 6282 else 0
    actors.append(
        dict(
            topic=item["topic"],
            actor=item.get("actor", item["model"]),
            start=item["in"] + shift,
            stop=item["out"] + shift,
        )
    )
report = dict(
    fps=30,
    frames=length,
    full_in=entry,
    full_out=entry + length,
    chapter_samples=step * length,
    rate=48000,
    first_sample=3038400,
    next_sample=6667200,
    subtitle_count=len(cues),
    phase_frame_lag_correlation=stats,
    actors=actors,
    argon_frames=[5770, 5952],
    v5_identical_packets=8080,
    sha256={
        p: digest(out / p)
        for p in [
            "news.mp4",
            "news.srt",
            "mix.wav",
            "score.wav",
            "foley.wav",
            "phone.jpg",
            "cast.jpg",
        ]
    },
)
(out / "manifest.part.json").write_text(
    json.dumps(report, ensure_ascii=False, indent=2) + "\n"
)
(out / "manifest.part.json").replace(out / "manifest.json")
print("manifest", digest(out / "manifest.json"))
