"""Re-cut examples at their native frame rate, full film mix drives review only."""

import csv
import json
import subprocess as sp
from make import entry, full, out, work, lock, ff, digest
from samples import bus, compare_names

movie = out / "news.mp4"


def ab(tag, a, b):
    old = entry + a
    count = b - a
    start = str(old / 30)
    graph = ";".join(
        [
            f"[{i}:v]trim=end_frame={count},scale=960:540:flags=lanczos,settb=1/30,setpts=N,setsar=1[v{i}]"
            for i in [0, 1]
        ]
    )
    graph += ";[v0][v1]hstack=shortest=1[v]"
    path = work / (tag + ".mp4")
    with lock():
        sp.run(
            ff
            + [
                "-ss",
                start,
                "-i",
                full,
                "-ss",
                str(a / 30),
                "-i",
                movie,
                "-filter_complex",
                graph,
                "-map",
                "[v]",
                "-an",
                "-c:v",
                "libx264",
                "-preset",
                "veryfast",
                "-crf",
                "15",
                "-g",
                "60",
                "-threads:v",
                "4",
                path,
            ],
            check=True,
        )
    return path


def main():
    compare_names(False)
    examples = [
        (340, 529),
        (707, 1008),
        (1052, 1261),
        (1380, 1504),
        (1695, 1785),
        (1920, 2374),
        (2715, 2805),
        (3195, 3285),
        (3765, 3855),
        (4455, 4545),
        (5245, 5440),
        (6023, 6113),
        (6203, 6345),
        (6533, 6623),
    ]
    lengths = []
    with (out / "review.csv").open("w") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(
            ["start", "stop", "film_in", "film_out", "chapter_in", "chapter_out"]
        )
        total = 0
        for i, (a, b) in enumerate(examples):
            reel = ab("compare-" + str(i), a, b)
            writer.writerow([total, total + b - a, a + entry, b + entry, a, b])
            total += b - a
            lengths.append(f"file '{reel.name}'\nduration {(b-a)/30:.9f}\n")
    (work / "examples.txt").write_text("".join(lengths))
    # Audio cut once, avoiding repeated AAC priming at sample joins.
    import numpy as np

    mix = np.memmap(bus, "<f4", "r").reshape(-1, 2)
    with (work / "ab.f32").open("wb") as audio:
        for a, b in examples:
            clip = mix[(a + entry) * 1600 : (b + entry) * 1600].copy()
            clip[:480] *= np.linspace(0, 1, 480)[:, None]
            clip[-480:] *= np.linspace(1, 0, 480)[:, None]
            clip.tofile(audio)
    with lock():
        sp.run(
            ff
            + [
                "-f",
                "concat",
                "-safe",
                "0",
                "-i",
                work / "examples.txt",
                "-f",
                "f32le",
                "-ar",
                "48000",
                "-ac",
                "2",
                "-i",
                work / "ab.f32",
                "-map",
                "0:v",
                "-map",
                "1:a",
                "-c:v",
                "copy",
                "-c:a",
                "aac",
                "-b:a",
                "256k",
                out / "compare.mp4",
            ],
            check=True,
        )
    info = {}
    for name, n in [
        ("names-sound.mp4", 1050),
        ("names-ab.mp4", 1050),
        ("compare.mp4", total),
    ]:
        with lock():
            sp.run(ff + ["-i", out / name, "-map", "0", "-f", "null", "-"], check=True)
        video = json.loads(
            sp.check_output(
                [
                    "ffprobe",
                    "-v",
                    "error",
                    "-select_streams",
                    "v",
                    "-show_streams",
                    "-of",
                    "json",
                    out / name,
                ]
            )
        )["streams"][0]
        assert int(video["nb_frames"]) == n and video["avg_frame_rate"] == "30/1", video
        info[name] = dict(sha256=digest(out / name), frames=n)
    info["bus"] = digest(bus)
    (out / "review.json").write_text(json.dumps(info, indent=2) + chr(10))
    print(info)


if __name__ == "__main__":
    main()
