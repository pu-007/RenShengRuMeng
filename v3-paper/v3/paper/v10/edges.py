"""Measure actual plate changes against V7, V8, delivery-B, and downstream pictures."""

import csv
import json
import subprocess as sp
from pathlib import Path
from PIL import Image
from make import ff, out, base, full, entry, lock, digest, length
from samples import bus
from reference import frame, turns

words = Path("../../../v3-words/v3/words/out/v10/words.mp4")
movie = out / "news.mp4"


def cuts():
    motions = [
        (455, 503, "横线转成吸管"),
        (1139, 1234, "四栏收版、盖印、揭开中缝"),
        (1718, 1761, "指数点落到票根"),
        (2257, 2306, "文件袋抽出校样"),
        (2736, 2785, "表盘缩成纸条"),
        (3211, 3258, "红色试剂落向画框"),
        (3795, 3838, "H3 胶片沿右上角出画"),
        (4478, 4523, "分岔线收成单线"),
        (6053, 6091, "卫星旁飞出信封"),
        (6223, 6277, "信纸展开成网页"),
        (6555, 6603, "答题空圈落向通知"),
    ]
    with (out / "months.csv").open("w") as fp:
        writer = csv.writer(fp, lineterminator="\n")
        writer.writerow(
            [
                "month",
                "in",
                "boundary",
                "out",
                "film_in",
                "film_boundary",
                "film_out",
                "tc30",
                "motif",
            ]
        )
        for m, (e, (a, b, job)) in enumerate(zip(turns, motions, strict=True), 2):
            f = e + entry
            writer.writerow(
                [
                    m,
                    a,
                    e,
                    b,
                    a + entry,
                    f,
                    b + entry,
                    f"{f//1800:02}:{f//30%60:02}:{f%30:02}",
                    job,
                ]
            )


def fingerprints(src):
    with lock():
        lines = sp.check_output(
            ff
            + [
                "-i",
                src,
                "-map",
                "0:v",
                "-c:v",
                "copy",
                "-bsf:v",
                "filter_units=pass_types=1-5",
                "-f",
                "framehash",
                "-",
            ],
            text=True,
        )
    rows = [line.split(",") for line in lines.splitlines() if not line.startswith("#")]
    return [r[-1].strip() for r in sorted(rows, key=lambda r: int(r[2]))]


def main():
    cuts()
    v9 = fingerprints(base)
    v8 = fingerprints("out/v8/news.mp4")
    v7 = fingerprints("out/v7/news.mp4")
    v6 = fingerprints("out/v6/news.mp4")
    hd = fingerprints(full)[entry : entry + length]
    assert hd == v9
    windows = {
        "seed": [720, 1008],
        "seal": [1008, 1200],
        "sora": [1940, 2280],
        "api": [5260, 5406],
        "orbit": [5828, 6053],
    }
    earlier = {
        "seed": [769, 945],
        "seal": [1605, 1725],
        "sora": [2352, 2622],
        "api": [5577, 5687],
    }
    report = {
        "v9b_v9_same": len(v9),
        "v9_v8": {},
        "v7_v6": {},
        "words_sha256": digest(words),
    }
    for group, src, ref, intervals in [
        ("v9_v8", v9, v8, windows),
        ("v7_v6", v7, v6, earlier),
    ]:
        for tag, (a, b) in intervals.items():
            report[group][tag] = dict(
                start=a,
                end=b,
                same_vcl=sum(x == y for x, y in zip(src[a:b], ref[a:b], strict=True)),
            )
    with lock():
        sheet = Image.new("RGB", (1440, 404))
        for i, f in enumerate([-30, -15, -3, -1, 0, 1, 9, 30]):
            img = frame(movie if f < 0 else words, length + f if f < 0 else f, 360, 202)
            sheet.paste(img, (360 * (i % 4), 202 * (i // 4)))
        sheet.save(out / "ashes.jpg", quality=95)
    with lock():
        sp.run(
            ff
            + [
                "-ss",
                str(7658 / 30),
                "-i",
                movie,
                "-i",
                words,
                "-f",
                "f32le",
                "-ar",
                "48000",
                "-ac",
                "2",
                "-ss",
                str((7658 + entry) / 30),
                "-i",
                bus,
                "-filter_complex",
                "[0:v]trim=end_frame=240,setpts=PTS-STARTPTS[a];[1:v]trim=end_frame=120,setpts=PTS-STARTPTS[b];[a][b]concat=n=2:v=1:a=0[v]",
                "-t",
                "12",
                "-map",
                "[v]",
                "-map",
                "2:a",
                "-c:v",
                "libx264",
                "-threads:v",
                "4",
                "-crf",
                "16",
                "-preset",
                "veryfast",
                "-c:a",
                "aac",
                "-b:a",
                "256k",
                out / "ashes.mp4",
            ],
            check=True,
        )
        sp.run(ff + ["-i", out / "ashes.mp4", "-f", "null", "-"], check=True)
    report["join_sha256"] = digest(out / "ashes.mp4")
    (out / "history.json").write_text(json.dumps(report, indent=2) + chr(10))
    print(report)


if __name__ == "__main__":
    main()
