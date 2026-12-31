"""Verify and sample the actual V8 master, including the full-film subtitle placement."""

import csv
import json
import os
import subprocess as sp
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from PIL import Image, ImageDraw
from build import (
    base,
    out,
    work,
    length,
    entry,
    lock,
    digest,
    ff,
    verify,
    edges,
    copy_starts,
    upstream,
)

movie = out / "news.mp4"
proofs = out / "frames"
proofs.mkdir(exist_ok=True)
subs = Path("../../../brant/v8/subtitles")
clock = Path("../../../v2-rough-cut/v8/out/timeline.csv")
downstream = Path("../../../v3-words/v3/words/out/v8/words.mp4")
cast = Path(os.getenv("PAPER_CAST", "../../../v3-words/v3/words/out/cast"))
cursors = Path(os.getenv("PAPER_CURSORS", "../../../v2-human/v8/human/out/cursors"))
step = 1600


def table(path, separator=","):
    with path.open() as f:
        return list(csv.DictReader(f, delimiter=separator))


def tables():
    timeline = table(clock)
    assert next(
        (int(r["in"]), int(r["out_exclusive"]))
        for r in timeline
        if r["chapter"] == "news"
    ) == (entry, entry + length)
    assert (
        next(int(r["in"]) for r in timeline if r["chapter"] == "words")
        == entry + length
    )
    rows = table(Path("v8/events.csv"))
    captions = table(subs / "news.tsv", chr(9))
    assert len(rows) == len(captions) == 44
    last = 0
    for row, cue in zip(rows, captions):
        a, b = int(row["in"]), int(row["out"])
        assert last == a < b and all(row.values())
        assert (a, b) == (int(cue["in"]), int(cue["out_exclusive"])), cue
        if cue["text"]:
            assert a <= int(cue["start"]) < int(cue["stop"]) <= b, cue
        for url in row["sources"].split():
            assert url.startswith("https://") or Path(url).is_file(), url
        row.update(film_in=a + entry, film_out=b + entry)
        last = b
    assert last == length
    assert [row["film_in"] for row in rows[26:29]] == [7575, 7757, 7867]
    actors = json.loads(Path("v8/cues.json").read_text())
    atlas = json.loads((cursors / "manifest.json").read_text())
    assert atlas["license"] == "CC BY-NC-SA 3.0"
    assert {r["cast"] for r in actors} == {
        "rice",
        "box",
        "claude",
        "chatgpt",
        "gemini",
        "grok",
    }
    month = 0
    theme = 0
    for row in actors:
        segment = next(x for x in rows if int(x["in"]) == row["at"])
        m = int(segment["month"])
        if m != month:
            assert m == month + 1 and row["theme"] != theme
        else:
            assert row["theme"] == theme
        theme = row["theme"]
        month = m
        assert all(
            atlas["themes"][str(theme)][s]["frames"]
            for s in ["pointer", "background", "wait", "click", "reset"]
        )
    assert month == 12
    with (work / "events.csv").open("w") as stream:
        w = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator=chr(10))
        w.writeheader()
        w.writerows(rows)
    (work / "events.csv").replace(out / "events.csv")
    return len(rows), sum(bool(c["text"]) for c in captions)


def stems():
    tracks = {}
    for name in ["typewriter", "foley"]:
        hz, data = wavfile.read(out / (name + ".wav"), mmap=True)
        assert (
            hz == 48000
            and data.shape == (length * step, 2)
            and data.dtype == np.float32
        )
        assert np.isfinite(data).all() and abs(data).max() < 1
        tracks[name] = data
        old = wavfile.read("out/v7/" + name + ".wav", mmap=True)[1]
        for a, b in [(5406, 6053), (6728, length)]:
            assert np.array_equal(
                data[a * step : b * step], old[(a + 364) * step : (b + 364) * step]
            )
    keys = tracks["typewriter"]
    rows = table(out / "keys.csv")
    last = 0
    for row in rows:
        a, b = int(row["sample_in"]), int(row["sample_out"])
        assert (int(row["in"]), int(row["out"])) == (a // step, (b + step - 1) // step)
        assert not keys[last:a].any() and keys[a:b].any(), row
        last = b
    assert not keys[last:].any()
    return dict(
        rate=hz,
        format="float32",
        channels=2,
        samples=length * step,
        strikes=len(rows),
        peaks={k: float(abs(t).max()) for k, t in tracks.items()},
    )


def packets(path, count):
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
    rows = sorted(json.loads(raw)["packets"], key=lambda x: x["pts"])
    assert len(rows) == count
    assert all(p["pts"] == i * 1000 for i, p in enumerate(rows))
    return [r["data_hash"] for r in rows]


def compare():
    verify(movie, length)
    old = packets(base, length + 364)
    new = packets(movie, length)
    matches = 0
    for a, b in zip(edges, edges[1:]):
        if a in copy_starts:
            assert new[a:b] == old[a + 364 : b + 364], (a, b)
            matches += b - a
    return matches


# Capture both the plain frames and a 390 px player simulation with libass.
samples = [
    0,
    175,
    299,
    311,
    328,
    408,
    646,
    943,
    1096,
    1178,
    1218,
    1339,
    1498,
    1665,
    1774,
    1865,
    2056,
    2192,
    2444,
    2556,
    2632,
    2871,
    2971,
    3110,
    3146,
    3275,
    3456,
    3611,
    3779,
    3861,
    3953,
    4096,
    4250,
    4393,
    4462,
    4523,
    4775,
    4921,
    4952,
    4994,
    5143,
    5206,
    5350,
    5406,
    5438,
    5534,
    5588,
    5627,
    5698,
    5754,
    5869,
    6002,
    6053,
    6060,
    6112,
    6201,
    6380,
    6452,
    6554,
    6643,
    6809,
    6958,
    7129,
    7264,
    7318,
    7406,
    7483,
    7573,
    7657,
    7658,
    7743,
    7813,
    7866,
    7897,
]


def decode():
    total = 0
    sheet = Image.new("RGB", (390 * 4, 240 * ((len(samples) + 3) // 4)), "#28221a")
    for a, b in [(0, 2760), (2760, 5406), (5406, length)]:
        marks = [f for f in samples if a <= f < b]
        select = "+".join("eq(n," + str(f - a) + ")" for f in marks)
        graph = (
            f"[0:v]trim=end_frame={b-a},settb=1/30,setpts=N,split[full][subset];"
            f"[full]scale=160:90,format=gray[check];[subset]select='{select}',split[frame][player];"
            f"[player]setpts=PTS+{entry+a},subtitles={subs}/film.srt:force_style='FontName=Noto Sans CJK SC,FontSize=18',scale=390:220:flags=lanczos[phone]"
        )
        with lock():
            raw = sp.check_output(
                ff
                + [
                    "-ss",
                    str(a / 30),
                    "-i",
                    movie,
                    "-filter_complex",
                    graph,
                    "-map",
                    "[check]",
                    "-fps_mode",
                    "passthrough",
                    "-threads:v",
                    "1",
                    "-f",
                    "rawvideo",
                    "-",
                    "-map",
                    "[frame]",
                    "-fps_mode",
                    "passthrough",
                    "-threads:v",
                    "2",
                    "-compression_level",
                    "1",
                    "-start_number",
                    "0",
                    work / "still-%d.png",
                    "-map",
                    "[phone]",
                    "-fps_mode",
                    "passthrough",
                    "-threads:v",
                    "1",
                    "-start_number",
                    "0",
                    work / "phone-%d.png",
                ]
            )
            small = np.frombuffer(raw, "u1").reshape(b - a, 90, 160)
            assert small.mean(axis=(1, 2)).min() > 45
            for j, f in enumerate(marks):
                (work / f"still-{j}.png").replace(proofs / f"{f}.png")
                pos = samples.index(f)
                x = pos % 4 * 390
                y = pos // 4 * 240
                with Image.open(work / f"phone-{j}.png") as image:
                    sheet.paste(image, (x, y))
                ImageDraw.Draw(sheet).text(
                    (x + 8, y + 221),
                    f"f{f}   /   film f{f+entry}",
                    fill="white",
                    font_size=13,
                )
            total += len(small)
        print("decoded", total, flush=True)
    sheet.save(out / "phone.jpg", quality=95, subsampling=0)
    return total


def joins():
    sheet = Image.new("RGB", (960, 540))
    for i, (file, f) in enumerate(
        [(upstream, 1139), (movie, 0), (movie, length - 1), (downstream, 0)]
    ):
        raw = sp.check_output(
            ff
            + [
                "-ss",
                str(f / 30),
                "-i",
                file,
                "-vf",
                "scale=480:270,format=rgb24",
                "-frames:v",
                "1",
                "-threads:v",
                "1",
                "-f",
                "rawvideo",
                "-",
            ]
        )
        sheet.paste(
            Image.frombytes("RGB", (480, 270), raw), (i % 2 * 480, i // 2 * 270)
        )
    sheet.save(out / "joins.jpg", quality=97)


def main():
    windows, titles = tables()
    with lock():
        audio = stems()
        identical = compare()
        joins()
    report = dict(
        film=[entry, entry + length],
        fps=30,
        chapter=[0, length],
        windows=windows,
        subtitles=titles,
        audio=audio,
        identical_packets=identical,
        decoded=decode(),
        proofs=samples,
    )
    paths = [
        base,
        Path("out/v7/foley.wav"),
        Path("out/v7/typewriter.wav"),
        Path("out/v5/manifest.json"),
        upstream,
        downstream,
        clock,
        subs / "news.tsv",
        subs / "film.srt",
        cursors / "manifest.json",
        cast / "eyes.json",
        *sorted(cast.glob("*.png")),
    ]
    report["inputs"] = {str(p): digest(p) for p in paths}
    names = [
        "news.mp4",
        "typewriter.wav",
        "foley.wav",
        "keys.csv",
        "events.csv",
        "phone.jpg",
        "joins.jpg",
    ]
    report["sha256"] = {p: digest(out / p) for p in names}
    (out / "manifest.json").write_text(json.dumps(report, indent=2) + chr(10))
    print(report["sha256"])


if __name__ == "__main__":
    main()
