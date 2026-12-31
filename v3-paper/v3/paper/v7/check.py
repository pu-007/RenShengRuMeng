"""Validate the cut against the V6 source, full-reel timing and dry stems."""

import csv
import io
import json
from pathlib import Path
import subprocess as sp

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from assemble import out, base, edits, ff, length, digest, render_lock, probe
from build import step, read
from assemble import score_file

movie = out / "news.mp4"
proofs = out / "frames"
proofs.mkdir(exist_ok=True)


def packets(path):
    with render_lock():
        raw = sp.check_output(
            [
                "ffprobe",
                "-v",
                "error",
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
    packets = sorted(json.loads(raw)["packets"], key=lambda p: p["pts"])
    assert len(packets) == length and all(
        p["pts"] == i * 1000 for i, p in enumerate(packets)
    )
    return [p["data_hash"] for p in packets]


def inspect_picture():
    (video,) = probe(movie)
    for key, value in dict(
        width=1920,
        height=1080,
        avg_frame_rate="30/1",
        time_base="1/30000",
        nb_frames=str(length),
        pix_fmt="yuv420p",
        color_space="bt709",
        color_primaries="bt709",
        color_transfer=probe(base)[0]["color_transfer"],
    ).items():
        assert video[key] == value, (key, video[key])
    original = packets(base)
    result = packets(movie)
    same = 0
    for f in range(length):
        if 480 <= f < 569 or any(a <= f < b for a, b in edits):
            continue
        assert result[f] == original[f], f
        same += 1
    print(same, "matched packets", flush=True)
    decoded = 0
    for a in range(0, length, 510):
        count = min(510, length - a)
        with render_lock():
            raw = sp.check_output(
                ff
                + [
                    "-ss",
                    str(a / 30),
                    "-i",
                    movie,
                    "-frames:v",
                    str(count),
                    "-vf",
                    "scale=160:90,format=gray",
                    "-fps_mode",
                    "passthrough",
                    "-f",
                    "rawvideo",
                    "-",
                ]
            )
        small = np.frombuffer(raw, "u1").reshape(count, 90, 160)
        assert small.mean(axis=(1, 2)).min() > 45
        decoded += len(small)
    print(decoded, "decoded", flush=True)
    return same, decoded


def make_proof():
    samples = [
        233,
        273,
        310,
        354,
        365,
        385,
        411,
        449,
        1607,
        1613,
        1629,
        1640,
        1653,
        1662,
        1671,
        1680,
        1699,
        1724,
        1866,
        1917,
        3852,
        3897,
        3948,
        4013,
        4084,
        4114,
        4169,
        5789,
        5951,
        5968,
        5998,
        6042,
        6052,
        6071,
        6124,
        6302,
        7647,
        7703,
        7784,
        7848,
        7908,
        7990,
        8016,
        8022,
    ]
    tsv = Path("../../../brant/v7/subtitles/news.tsv")
    captions = list(csv.DictReader(tsv.open(), delimiter="\t")) if tsv.exists() else []
    font = ImageFont.truetype("out/SansCJK-Bold.otf", 14)
    sheet = Image.new("RGB", (390 * 4, 220 * (len(samples) // 4)))
    for i, f in enumerate(samples):
        with render_lock():
            raw = sp.check_output(
                ff
                + [
                    "-ss",
                    str(f / 30),
                    "-i",
                    movie,
                    "-frames:v",
                    "1",
                    "-threads:v",
                    "1",
                    "-vcodec",
                    "png",
                    "-f",
                    "image2pipe",
                    "-",
                ]
            )
        (proofs / f"{f}.png").write_bytes(raw)
        thumb = Image.open(io.BytesIO(raw)).resize((390, 220), Image.Resampling.LANCZOS)
        ImageDraw.Draw(thumb).text((2, 204), str(f), font_size=12, fill="#802403")
        for cue in captions:
            if cue["start"] and int(cue["start"]) <= f < int(cue["stop"]):
                ImageDraw.Draw(thumb).text(
                    (195, 208),
                    cue["text"],
                    anchor="mm",
                    font=font,
                    fill="white",
                    stroke_fill="#21190f",
                    stroke_width=1,
                )
        sheet.paste(thumb, (390 * (i % 4), 220 * (i // 4)))
    sheet.save(out / "phone.jpg", quality=95, subsampling=0)
    if captions:
        return digest(tsv)


def verify_tables():
    timeline = Path("../../../v2-rough-cut/v7/out/timeline.csv")
    news = next(r for r in csv.DictReader(timeline.open()) if r["chapter"] == "news")
    entry = int(news["in"])
    assert int(news["out_exclusive"]) - entry == length
    rows = list(csv.DictReader(open("v7/events.csv")))
    assert set(f"{m:02d}" for m in range(1, 13)) <= set(row["month"] for row in rows)
    end = 0
    for row in rows:
        a, b = int(row["in"]), int(row["out"])
        assert end == a < b and all(row.values())
        assert "黎曼" not in str(row)
        for src in row["sources"].split():
            assert src.startswith("https://") or Path(src).exists(), src
        row["film_in"] = a + entry
        row["film_out"] = b + entry
        end = b
    assert end == length
    with (out / "events.csv").open("w") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    return entry, len(rows)


def verify_audio():
    levels = json.loads((out / "levels.json").read_text())
    assert digest(score_file) == levels["score_sha256"]
    paper, keys, music = map(
        read, [out / "foley.wav", out / "typewriter.wav", score_file]
    )
    for track in [paper, keys, music]:
        assert track.shape == (length * step, 2) and np.isfinite(track).all()
    old = read("out/v6/foley.wav")
    for a, b in [(0, 240), (7092, length)]:
        assert not keys[a * step : b * step].any() and np.array_equal(
            paper[a * step : b * step], old[a * step : b * step]
        )
    cues = list(csv.DictReader((out / "keys.csv").open()))
    assert len(cues) == levels["strikes"]
    last = 0
    for row in cues:
        a, b = int(row["sample_in"]), int(row["sample_out"])
        assert int(row["in"]) == a // step and int(row["out"]) == (b + step - 1) // step
        assert not keys[last:a].any() and keys[a:b].any()
        last = b
    assert not keys[last:].any()
    assert np.array_equal(music[: 123 * 48000], read("out/v6/score.wav")[: 123 * 48000])
    reference = read("out/v6/score.wav")
    assert np.array_equal(music[140 * 48000 : -48000], reference[140 * 48000 : -48000])
    peaks = []
    for i in range(0, len(music), 48000):
        block = slice(i, i + 48000)
        peaks.append(float(abs(music[block] + keys[block] + paper[block]).max()))
    levels["full_prebus_peak"] = max(peaks)
    assert max(peaks) < 1, max(peaks)
    return levels


def main():
    entry, windows = verify_tables()
    with render_lock():
        levels = verify_audio()
    matched, decoded = inspect_picture()
    proof_text = make_proof()
    files = [
        "news.mp4",
        "typewriter.wav",
        "foley.wav",
        "keys.csv",
        "events.csv",
        "phone.jpg",
        "levels.json",
    ]
    with render_lock():
        report = dict(
            subtitle_draft_sha256=proof_text,
            fps=30,
            film=[entry, entry + length],
            chapter=[0, length],
            decoded=decoded,
            identical_packets=matched,
            edits=edits,
            bridge_reencode=[480, 569],
            windows=windows,
            audio=dict(
                rate=48000,
                channels=2,
                samples_per_channel=length * step,
                format="float32",
                trim_db=0,
                **levels,
            ),
            input_sha256={
                str(p): digest(p)
                for p in [base, Path("out/v6/foley.wav"), Path("v7/events.csv")]
            },
            sha256={name: digest(out / name) for name in files},
        )
    (out / "manifest.json").write_text(json.dumps(report, indent=2) + "\n")
    print(report["sha256"], levels["full_prebus_peak"])


if __name__ == "__main__":
    main()
