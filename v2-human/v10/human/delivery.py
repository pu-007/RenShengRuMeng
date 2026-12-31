"""Conform the V9 editorial tables without shifting any other shot or cue."""

import csv
import json
import re
import shutil
from pathlib import Path
from reference import ORIGINAL, OUT, OFFSET, N, digest, batch, sheet
from build import BLOCKS


def load(name):
    with (ORIGINAL / name).open(encoding="utf-8-sig") as stream:
        return list(csv.reader(stream))


def write(name, rows):
    with (OUT / name).open("w", encoding="utf-8-sig", newline="") as stream:
        csv.writer(stream).writerows(rows)


def stamp(f):
    seconds, ms = divmod(round(f * 1000 / 30), 1000)
    return f"00:{seconds//60:02}:{seconds%60:02},{ms:03}"


def timeline():
    shots = json.loads((ORIGINAL / "shots.json").read_text())
    items = [s for s in shots if s["key"] == "habits"]
    assert [s["kind"] for s in items] == ["bottle", "eggs", "sleep"]
    captions = [s["title"] + " " + s["copy"] for s in items]
    start, stop = items[0]["start"], items[-1]["stop"]
    beats = [11542, 11604, 11665]
    wheel = dict(
        items[0],
        kind="wheel",
        stop=stop,
        replace=True,
        title=captions[0],
        copy=captions[1],
        answer=captions[2],
        action=dict(items[-1]["action"], start=180, x=1421, y=363),
        landings=beats,
    )
    shots = [s for s in shots if s["kind"] not in ("eggs", "sleep")]
    shots[shots.index(items[0])] = wheel
    for s in shots:
        if s["kind"] == "split":
            s["action"] = dict(s["action"], x=1406, y=501, count=16)
        if s["kind"] == "meme-token":
            s["replace"] = True
        if s["kind"] in ("split", "meme-token"):
            s["leaders"] = [4, 3, 6]
            s["followers"] = 13 if s["kind"] == "split" else 42
    assert len(shots) == 80 and shots[0]["start"] == 0 and shots[-1]["stop"] == N
    assert all(a["stop"] == b["start"] for a, b in zip(shots, shots[1:]))
    (OUT / "shots.json").write_text(json.dumps(shots, ensure_ascii=False, indent=2))
    windows = [load("windows.csv")[0]]
    events = [load("events.csv")[0]]
    for s in shots:
        a, b = s["start"], s["stop"]
        windows.append(
            [
                s["kind"],
                a,
                b,
                a + OFFSET,
                b + OFFSET,
                stamp(a + OFFSET),
                stamp(b + OFFSET),
                s["key"],
            ]
        )
        events.append(
            [
                s[k]
                for k in "question kind start stop date source title copy answer key".split()
            ]
        )
    write("windows.csv", windows)
    write("events.csv", events)
    sources = [r for r in load("sources.csv") if r[0] not in ("eggs", "sleep")]
    for r in sources:
        if r[0] == "bottle":
            assert r[4] == "c-253"
            r[0:3] = ["wheel", start, stop]
    write("sources.csv", sources)
    reading = load("reading.csv")
    for a, title in zip(beats, captions):
        reading.append(
            [
                title,
                a,
                stop,
                a + OFFSET,
                stop + OFFSET,
                stamp(a + OFFSET),
                stamp(stop + OFFSET),
                round((stop - a) / 30, 3),
            ]
        )
    write("reading.csv", reading)
    rows = [r for r in load("beats.csv") if r[3] not in ("eggs", "sleep")]
    for r in rows:
        if r[3] == "bottle":
            r[1], r[3], r[5], r[6] = (
                stop,
                "wheel",
                "　".join(captions),
                "三项依次到位，合为三角，点枕头",
            )
    write("beats.csv", rows)
    actions = load("actions.csv")
    cursors = load("cursors.csv")
    for r in actions:
        if r[0] == "split":
            r[1:] = [
                "4/3/6",
                3808,
                "",
                "",
                3853,
                3859,
                3865,
                3902,
                16,
                "",
                "",
                "",
                1406,
                501,
            ]
        if r[0] == "sleep":
            r[0] = "wheel"
            r[-2:] = [1421, 363]
    actions.insert(
        7,
        [
            "meme-token",
            "4/3/6",
            4501,
            "",
            "",
            4551,
            4557,
            4563,
            4576,
            45,
            "",
            "",
            "",
            1398,
            601,
        ],
    )
    for r in cursors:
        if r[2] == "split":
            r[1], r[4], r[7] = "STMC 4/3/6", "", 3879
        if r[2] == "sleep":
            r[2] = "wheel"
    cursors.insert(
        7,
        [
            2,
            "STMC 4/3/6",
            "meme-token",
            4501,
            "",
            4551,
            4557,
            4554,
            4576,
            16650,
            stamp(16650),
        ],
    )
    write("actions.csv", actions)
    write("cursors.csv", cursors)
    sound = load("sound.csv")
    for r in sound:
        if r[1] == "sleep":
            r[1] = "wheel"
    write("sound.csv", sound)
    shutil.copyfile(ORIGINAL / "bridges.csv", OUT / "bridges.csv")
    rows = [["mode", "in", "out_exclusive", "film", "film_out_exclusive"]]
    cursor = 0
    for a, b in BLOCKS:
        if cursor < a:
            rows.append(["copy", cursor, a, OFFSET + cursor, OFFSET + a])
        rows.append(["render", a, b, OFFSET + a, OFFSET + b])
        cursor = b
    rows.append(["copy", cursor, N, OFFSET + cursor, OFFSET + N])
    write("conform.csv", rows)


def subtitle_windows():
    path = Path("../../../brant/v10/subtitles/film.srt")
    stamps = re.findall(r"(\d+):(\d+):(\d+),(\d+)", path.read_text())
    times = [
        round(30 * (int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000))
        for h, m, s, ms in stamps
    ]
    cues = list(zip(times[::2], times[1::2]))
    rows = [["shot", "in", "out_exclusive", "subtitle", "start", "end"]]
    for key, a, b in [
        ("split", 15929, 16109),
        ("meme-token", 16649, 16829),
        ("wheel", 23669, 23939),
        ("later", 23939, 24119),
    ]:
        matching = [(i, x, y) for i, (x, y) in enumerate(cues, 1) if a < y and b > x]
        if key in ("meme-token", "wheel"):
            assert not matching
        for cue in matching or [("", "", "")]:
            rows.append([key, a, b, *cue])
    write("subtitle-windows.csv", rows)
    (OUT / "sidecar.sha256").write_text(f"{digest(path)}  {path.resolve()}\n")


if __name__ == "__main__":
    timeline()
    subtitle_windows()
    sheet(
        "pilot.jpg",
        [
            ("pilot", OUT / "preview.mp4", ids, 0)
            for ids in [
                [20, 74, 103, 139, 196],
                [277, 295, 314, 335, 385],
                [510, 547, 583, 609, 640],
                [666, 670, 706, 750, 798],
            ]
        ],
        320,
    )
    assert (OUT / "check.log").read_text().endswith("PASS\n")
    files = (
        "human.mp4 chapter-foley.wav water-tail.wav preview.mp4 check.log "
        "inputs.sha256 sidecar.sha256 shots.json compare.jpg history.jpg ownership.jpg "
        "three-old.jpg pilot.jpg cuts.jpg drop.jpg birds.jpg gap.jpg"
    ).split()
    if (OUT / "joined.log").exists():
        assert (OUT / "joined.log").read_text().endswith("PASS\n")
        files.extend(["joined.log", "joined.jpg"])
    paths = (
        [OUT / name for name in files]
        + sorted(OUT.glob("*.csv"))
        + sorted((OUT / "frames").glob("*.png"))
    )
    with batch():
        (OUT / "SHA256SUMS").write_text(
            "".join(f"{digest(p)}  {p.relative_to(OUT)}\n" for p in paths)
        )
