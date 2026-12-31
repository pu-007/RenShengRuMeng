"""Compare display frames using each edition's own clock."""

import csv
import sys

from PIL import Image, ImageDraw
from remix import BASE, HERE, OUT, render_lock

# isort: split
from film import frame, stamp
from publish import TITLES

EDITIONS = {
    "V6": HERE.parent / "v6/out/rsrm-v6-master.mp4",
    "V7": HERE.parent / "v7/out/人生如梦-V7-1080p.mp4",
    "V8": HERE.parent / "v8/out/人生如梦-V8-1080p.mp4",
    "V9 B": BASE / TITLES["master"],
    "V10": OUT / "人生如梦-V10-1080p.mp4",
}
ROWS = {
    "front": [
        ("Seedance 片头", 269, 449, 539),
        ("词墙单选", 713, 893, 983),
        ("工具首拨", 852, 1076, 1166),
        ("织机裁切", 1407, 1587, 1677),
    ],
    "news": [
        ("二月燕子", 2813, 2993, 3101),
        ("付印", 3497, 3689, 3337),
        ("二月接三月", 3533, 3713, 3361),
        ("四月关窗", 4353, 4533, 4249),
        ("九月拔线", 7531, 7711, 7489),
    ],
    "words": [
        ("Swarm", 10627, 10807, 10533),
        ("玫瑰", 10713, 10893, 10619),
        ("侧脸", 10934, 11114, 10840),
        ("字符绘制", 10999, 11179, 10905),
    ],
    "human": [
        ("分工", None, 16276, 16002),
        ("字符肖像", 14535, 17037, 16763),
        ("生活梗", None, 24173, 23899),
        ("公园", None, 25380, 25109),
    ],
}


def evidence(versions):
    with (OUT / "history.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["sheet", "column", "scene", "edition", "frame", "time"])
        for key, items in ROWS.items():
            board = Image.new("RGB", (320 * len(items), 204 * len(versions)), "#171b22")
            pen = ImageDraw.Draw(board)
            for row, (version, path) in enumerate(versions.items()):
                with render_lock():
                    for col, (scene, six, seven, eight) in enumerate(items):
                        n = {"V6": six, "V7": seven}.get(version, eight)
                        if n is None:
                            continue
                        x, y = 320 * col, 204 * row
                        board.paste(frame(path, n, 320), (x, y))
                        pen.text(
                            (x + 5, y + 183),
                            f"{version}     f{n}     {stamp(n)}",
                            fill="#ffeaba",
                        )
                        w.writerow([key, col + 1, scene, version, n, stamp(n)])
            board.save(OUT / f"history-{key}.jpg", quality=96)


if __name__ == "__main__":
    if "prior" in sys.argv:
        EDITIONS.pop("V10")
    evidence(EDITIONS)
