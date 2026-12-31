from make import full, out, work, ff, lock
from PIL import Image
import subprocess as sp
from pathlib import Path

turns = [480, 1200, 1740, 2280, 2760, 3240, 3810, 4500, 6068, 6248, 6578]


def frame(movie, f, w=320, h=180):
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
            f"scale={w}:{h}",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-",
        ]
    )
    return Image.frombytes("RGB", (w, h), data)


def history():
    versions = [
        ("v6", [812, 914, 1598, 1634, 2420]),
        ("v7", [812, 914, 1598, 1634, 2420]),
        ("v8", [782, 932, 1169, 1192, 2008]),
        ("v9/bsd", [782, 932, 1169, 1192, 2008]),
        ("v7", [2358, 2392, 2454, 5580, 5632]),
        ("v9/bsd", [1950, 1990, 2080, 5270, 5320]),
    ]
    sheet = Image.new("RGB", (320 * 5, 180 * 6))
    for row, (version, frames) in enumerate(versions):
        with lock():
            for i, f in enumerate(frames):
                sheet.paste(
                    frame(Path("out") / version / "news.mp4", f), (320 * i, 180 * row)
                )
    sheet.save(out / "prior.jpg", quality=95)
    sheet = Image.new("RGB", (320 * 4, 180 * len(turns)))
    for row, edge in enumerate(turns):
        with lock():
            for i, t in enumerate([-20, -4, 0, 20]):
                sheet.paste(frame(full, edge + 2169 + t), (320 * i, 180 * row))
    sheet.save(out / "prior-turns.jpg", quality=95)
    with lock():
        sp.run(
            ff
            + [
                "-ss",
                "258",
                "-i",
                full,
                "-vf",
                "fps=2,scale=320:180,tile=4x6",
                "-frames:v",
                "1",
                "-q:v",
                "2",
                work / "prior.jpg",
            ],
            check=True,
        )


if __name__ == "__main__":
    history()
