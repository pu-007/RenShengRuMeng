from pathlib import Path
from contextlib import contextmanager
import csv
import fcntl
import hashlib
import json
import re
import subprocess as sp

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]
EDIT = ROOT / "v2-rough-cut"
B = EDIT / "v9/delivery-B"
V = EDIT / "v10/out"
N = 28919
MOVIES = {
    "hd": V / "人生如梦-V10-1080p.mp4",
    "small": V / "人生如梦-V10.mp4",
    "oldhd": B / "人生如梦-V9-1080p.mp4",
    "oldsmall": B / "人生如梦-V9.mp4",
}
INPUTS = {
    "tools": (1029, 1269, "v3-swarm/v3/swarm/v10/out/head.mp4", "442b549b"),
    "news": (2169, 10067, "v3-paper/v3/paper/out/v10/news.mp4", "fe273c6b"),
    "words": (10067, 11327, "v3-words/v3/words/out/v10/words.mp4", "bfe8c663"),
    "questions": (11609, 12149, "v3-words/v3/words/out/v10/questions.mp4", "17c646de"),
    "human": (12149, 25919, "v2-human/v10/human/out/human.mp4", "6dc5686f"),
}


@contextmanager
def lock():
    with open("/tmp/rsrm-121-render.lock", "a") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        yield


def sha(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def save(name, data):
    (OUT / name).write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")


def table(name, rows):
    with (OUT / name).open("w") as f:
        w = csv.DictWriter(f, fieldnames=rows[0])
        w.writeheader()
        w.writerows(rows)


def read_srt(path):
    rows = []
    for i, block in enumerate(
        path.with_suffix(".srt").read_text().strip().split("\n\n"), 1
    ):
        idx, stamp, line = block.splitlines()
        assert i == int(idx) and line.strip()
        edges = []
        for t in stamp.split(" --> "):
            h, m, s, ms = map(int, re.split("[:,]", t))
            v = ((h * 60 + m) * 60 + s) * 1000 + ms
            n = round(v * 0.03)
            assert round(n * 1000 / 30) == v
            edges.append(n)
        a, b = edges
        assert (not rows or rows[-1][1] <= a) and a < b <= N
        rows.append((a, b, line))
    return rows


if __name__ == "__main__":
    expected = [
        "1c26f59dd0e15500b4c028cc6ed88411f220dcc21a0cf7ac2af1b2cc2c3a89a4",
        "79fe03d6162e695e6d1b99196c682ed421c9d80268901037c2837f9d02db281b",
        "02fba9c00e1b495f1e8d1e45b8c24b41ee37af14626eadc369705f6b91df31a6",
        "4492abaf1f83459e37befd8121036eedfc39838aa2c051386dffc665099214f6",
    ]
    report = {}
    files = dict(zip(MOVIES.values(), expected))
    for tag, path in MOVIES.items():
        files[path.with_suffix(".srt")] = (
            "411e176f35bd06dda7f5c78175600cd27c721773bc1225c0aea8514cc86c2342"
            if tag.startswith("old")
            else "c88e58cea9efbe6fa1d95bc58fd3b9cd0020acdf38dd052a5cb95b4b444091c0"
        )
    for a, b, path, digest in INPUTS.values():
        files[ROOT / path] = digest
    for path, digest in files.items():
        with lock():
            item = {"bytes": path.stat().st_size, "sha256": sha(path)}
            assert item["sha256"].startswith(digest)
            if path.suffix == ".mp4":
                item["streams"] = json.loads(
                    sp.check_output(
                        ["ffprobe", "-v", "error", "-show_streams", "-of", "json", path]
                    )
                )["streams"]
        report[str(path.relative_to(ROOT))] = item
        print(path.name, item["bytes"], item["sha256"])
    save("objects.json", report)
    cues = read_srt(MOVIES["hd"])
    assert len(cues) == 74 and cues[:69] + cues[73:] == read_srt(MOVIES["oldhd"])
    with (ROOT / "brant/v10/subtitles/lyrics.tsv").open() as f:
        assert cues[69:73] == [
            (int(x["in"]), int(x["out_exclusive"]), x["text"])
            for x in csv.DictReader(f, delimiter="\t")
        ]
    table(
        "cues.csv",
        [
            dict(
                id=i,
                start=a,
                end=b,
                seconds=round((b - a) / 30, 3),
                cps=round(len(s) * 30 / (b - a), 2),
                text=s,
            )
            for i, (a, b, s) in enumerate(cues, 1)
        ],
    )
