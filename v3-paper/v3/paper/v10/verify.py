import csv
from make import (
    out,
    base,
    full,
    length,
    entry,
    ff,
    sp,
    lock,
    digest,
    verify,
    windows,
    json,
    Path,
)
from reference import turns
from check import payloads
from scipy.io import wavfile
from PIL import Image, ImageDraw
import numpy as np

movie = out / "news.mp4"
film = Path("../../../v2-rough-cut/v10/out/timeline.csv")
reads = [(7455, 7548), (7551, 7644)]


def audit():
    assert (
        digest(full)
        == "02fba9c00e1b495f1e8d1e45b8c24b41ee37af14626eadc369705f6b91df31a6"
    )
    assert (
        digest(base)
        == "51ebb77df8470595caeb6614b93630c53ab21437c1ec3f263ed21f1476c37074"
    )
    assert (
        digest(out / "film.srt")
        == "411e176f35bd06dda7f5c78175600cd27c721773bc1225c0aea8514cc86c2342"
    )
    assert (out / "film.srt").read_text().count("-->") == 70
    assert (out / "events.csv").read_bytes() == (
        base.parent / "events.csv"
    ).read_bytes()
    assert (
        film.read_bytes()
        == Path("../../../v2-rough-cut/v9/out/timeline.csv").read_bytes()
    )
    events = list(csv.DictReader((out / "events.csv").open()))
    assert len(events) == 44 and all(
        int(row["film_in"]) == entry + int(row["in"]) for row in events
    )
    assert [
        int(r["in"]) for r in events if r["month"].isdigit() and int(r["in"]) in turns
    ] == turns
    verify(movie, length)
    with lock():
        old, new = payloads(base), payloads(movie)
    with (out / "cuts.csv").open("w") as stream:
        table = csv.writer(stream, lineterminator="\n")
        table.writerow(["in", "out", "film_in", "film_out", "method"])
        edges = sorted({0, length, *[f for window in windows for f in window]})
        for a, b in zip(edges, edges[1:]):
            changed = (a, b) in windows
            assert (new[a:b] != old[a:b]) == changed, (a, b)
            table.writerow(
                [a, b, entry + a, entry + b, "render" if changed else "copy"]
            )
    for a, b in reads:
        assert new[a:b] == old[a:b] and b - a == 93
    assert new[7298:] == old[7298:]
    with lock():
        frames = json.loads(
            sp.check_output(
                [
                    "ffprobe",
                    "-v",
                    "error",
                    "-threads",
                    "4",
                    "-show_entries",
                    "frame=pts,key_frame,color_space,color_transfer,color_primaries",
                    "-of",
                    "json",
                    movie,
                ]
            )
        )["frames"]
    assert len(frames) == length
    for i, f in enumerate(frames):
        assert f["pts"] == i * 1000 and all(
            f[k] == "bt709"
            for k in ["color_space", "color_transfer", "color_primaries"]
        ), f
    # Check the bitstream itself. A container's key flag alone cannot
    # guarantee the new picture is independent of the outgoing GOP.
    with lock():
        packets = sp.check_output(
            ff
            + [
                "-i",
                movie,
                "-map",
                "0:v",
                "-c:v",
                "copy",
                "-bsf:v",
                "filter_units=pass_types=5",
                "-f",
                "framehash",
                "-",
            ],
            text=True,
        )
    idrs = sorted(
        int(line.split(",")[2]) // 1000
        for line in packets.splitlines()
        if not line.startswith("#")
    )
    assert idrs == [i for i, frame in enumerate(frames) if frame["key_frame"]]
    assert set(edges[:-1]) <= set(idrs)
    for stem in ["foley", "typewriter"]:
        hz, data = wavfile.read(out / (stem + ".wav"), mmap=True)
        assert data.shape == (12636800, 2) and hz == 48000 and data.dtype == np.float32
        assert np.isfinite(data).all() and abs(data).max() < 1
        if stem == "foley":
            oldfx = wavfile.read("out/v9/foley.wav", mmap=True)[1]
            for a, b in [(0, 1134), (1236, 5766), (5841, length)]:
                assert np.array_equal(
                    data[a * 1600 : b * 1600], oldfx[a * 1600 : b * 1600]
                )
    assert digest(out / "typewriter.wav") == digest("out/v9/typewriter.wav")
    assert len(list(csv.DictReader((out / "keys.csv").open()))) == 325
    report = dict(
        frames=length,
        range=[entry, entry + length],
        checked_pts_bt709=len(frames),
        idr=idrs,
        copy_vcl=sum(x == y for x, y in zip(old, new)),
        stable=reads,
        stems_48k=length * 1600,
        keys=325,
        srt=70,
        sha256={
            k: digest(out / k)
            for k in [
                "news.mp4",
                "events.csv",
                "film.srt",
                "keys.csv",
                "foley.wav",
                "typewriter.wav",
                "foley.csv",
                "cuts.csv",
            ]
        },
    )
    (out / "manifest.json").write_text(json.dumps(report, indent=2) + chr(10))
    print(report)


def contact():
    groups = {
        "turns": [[e + d for d in [-18, -6, -1, 0, 7, 18]] for e in turns],
        "phone": [
            [366, 394, 475, 723, 785, 916],
            [1105, 1143, 1168, 1186, 1202, 1220],
            [1433, 1712, 1967, 2043, 2141, 2247],
            [2308, 2323, 2501, 2745, 3142, 3291],
            [3572, 3751, 3809, 3810, 3824, 3861],
            [5276, 5301, 5327, 5352, 5405, 5412],
            [5610, 5699, 5766, 5796, 5808, 5817],
            [5835, 5869, 6043, 6094, 6289, 6333],
            [6560, 6581, 6648, 7465, 7571, 7854],
        ],
    }
    for title, rows in groups.items():
        for sub in ([False, True] if title == "phone" else [False]):
            sheet = Image.new("RGB", (360 * 6, 220 * len(rows)), "#352e29")
            for i, row in enumerate(rows):
                with lock():
                    for j, f in enumerate(row):
                        vf = f"settb=1/30,setpts=N+{entry+f},"
                        if sub:
                            vf += f"subtitles={out}/film.srt:force_style='FontName=Noto Sans CJK SC,FontSize=18,Alignment=2',"
                        data = sp.check_output(
                            ff
                            + [
                                "-ss",
                                str(f / 30),
                                "-i",
                                movie,
                                "-frames:v",
                                "1",
                                "-vf",
                                vf + "scale=360:202:flags=lanczos",
                                "-f",
                                "rawvideo",
                                "-pix_fmt",
                                "rgb24",
                                "-",
                            ]
                        )
                        sheet.paste(
                            Image.frombytes("RGB", (360, 202), data), (j * 360, i * 220)
                        )
                        ImageDraw.Draw(sheet).text(
                            (j * 360 + 5, i * 220 + 202),
                            f"{f} / {f+entry}",
                            fill="white",
                        )
            sheet.save(out / (title + ("-srt" if sub else "") + ".jpg"), quality=96)


if __name__ == "__main__":
    import sys

    if "contact" in sys.argv:
        contact()
    else:
        audit()
