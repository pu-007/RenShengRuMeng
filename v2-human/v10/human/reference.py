"""Use chapter frame numbers for cross-edition comparisons."""

import csv
import fcntl
import hashlib
from contextlib import contextmanager
from pathlib import Path

import av
from PIL import Image, ImageDraw

OUT = Path("out")
EDITOR = Path("../../../v2-rough-cut")
FILM = EDITOR / "v9/delivery-B/人生如梦-V9-1080p.mp4"
ORIGINAL = Path("../../v9/human/out")
OFFSET = 12149
N = 13770


@contextmanager
def batch():
    with open("/tmp/rsrm-121-render.lock", "a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        yield


def digest(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def sample(path, ids, offset=0):
    with av.open(str(path)) as video:
        stream = video.streams.video[0]
        stream.thread_count = 3
        for frame in ids:
            target = frame + offset
            video.seek(int(target / (30 * stream.time_base)), stream=stream)
            picture = next(
                p for p in video.decode(stream) if p.pts * p.time_base * 30 >= target
            )
            assert picture.pts * picture.time_base * 30 == target
            yield picture.to_image()


def sheet(name, rows, width=368):
    columns = len(rows[0][2])
    height = round(width * 9 / 16)
    board = Image.new("RGB", (columns * width, (height + 20) * len(rows)), "#16181a")
    draw = ImageDraw.Draw(board)
    for i, (label, src, ids, offset) in enumerate(rows):
        y = i * (height + 20)
        with batch():
            for j, pic in enumerate(sample(src, ids, offset)):
                x = j * width
                board.paste(
                    pic.resize((width, height), Image.Resampling.LANCZOS), (x, y)
                )
                draw.text((x + 5, y + height + 2), f"{label}  f{ids[j]}")
    board.save(OUT / name, quality=96, subsampling=0)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    with (EDITOR / "v10/out/timeline.csv").open() as file:
        schedule = {k: (int(a), int(b)) for k, a, b in list(csv.reader(file))[1:]}
    assert schedule["human"] == (OFFSET, OFFSET + N)
    ids = [3858, 4522, 4540, 4614]
    sheet(
        "history.jpg",
        [
            ("V7", Path("../../v7/human/out/human.mp4"), ids, 0),
            ("V8", Path("../../v8/human/carriage/out/human.mp4"), ids, 0),
            ("V9 B local", FILM, ids, OFFSET),
        ],
    )
    sheet(
        "ownership.jpg",
        [
            (
                "V5 local",
                Path("../../v5/human/out/master.mp4"),
                [5700, 5760, 5820, 6650],
                0,
            ),
            ("V9 B news", FILM, [2990, 4199, 4330, 7490], 0),
            ("V9 B words", FILM, [10533, 10586, 10905, 11173], 0),
            ("V9 B human", FILM, [16189, 21955, 24434, 25464], 0),
        ],
    )
    with batch():
        for f, pic in zip([3853, 4614], sample(FILM, [3853, 4614], OFFSET)):
            pic.save(OUT / f"old-{f}.png")
    sheet(
        "three-old.jpg",
        [
            ("V9 B local", FILM, [11508, 11580, 11655, 11745, 11840], OFFSET),
            ("V9 B full", FILM, [27059, 27104, 27146, 27189, 27222], 0),
        ],
        352,
    )
    sheet(
        "birds.jpg",
        [
            ("V9 B full", FILM, group, 0)
            for group in [
                [24299, 24389, 24479, 24535, 24543, 24544],
                [24815, 24847, 24879, 24919, 25019, 25100],
                [25199, 25201, 25232, 25249, 25255, 25256],
            ]
        ],
        304,
    )
    sheet(
        "gap.jpg",
        [
            ("V9 B full", FILM, group, 0)
            for group in [[24586, 24620, 24640, 24657], [24659, 24662, 24687, 24741]]
        ],
    )
