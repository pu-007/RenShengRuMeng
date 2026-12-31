"""Check the chapter on disk. Times are 30 fps, zero based, exclusive out."""

from contextlib import contextmanager
import csv
import fcntl
import hashlib
import json
from pathlib import Path
import subprocess as sp
import numpy as np
from PIL import Image, ImageDraw
from scipy.io import wavfile
from tables import END, OUT, START, QUESTIONS, stamp
from sources import export

MOVIE = OUT / "master.mp4"
RIVER = Path("../../../v2-finale/blender/finale/v6/delivery/f0000.png")
FF = [
    "ffmpeg",
    "-v",
    "error",
    "-xerror",
    "-nostdin",
    "-threads",
    "2",
    "-filter_threads",
    "2",
]


@contextmanager
def batch():
    with open("/tmp/rsrm-121-render.lock", "a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        yield


def read_csv(name):
    with (OUT / name).open(encoding="utf-8-sig") as f:
        return list(csv.reader(f))[1:]


def clock(shots):
    events = read_csv("events.csv")
    beats = read_csv("beats.csv")
    windows = read_csv("windows.csv")
    assert len(shots) == len(events) == len(beats) == len(windows) == 67
    captions = []
    previous = 0
    rates = []
    for s, event, beat, window in zip(shots, events, beats, windows):
        a, b = s["start"], s["stop"]
        assert previous == a < b and s["question"] == QUESTIONS[s["q"] - 1]
        assert (
            event[1:4] == window[:3] == [s["kind"], str(a), str(b)]
            and beat[:2] == window[1:3]
        )
        assert window[3:6] == [str(a + START), str(b + START), stamp(a + START)]
        previous = b
        if a >= 10080:
            assert event[6] == {"question": QUESTIONS[-1], "brush": "给岁月以文明"}.get(
                s["kind"], ""
            )
            assert not any(event[7:10])
        if s["caption"]:
            start, end = a + 35, b - 10
            rates.append(len(s["caption"]) * 30 / (end - start))
            captions.append(
                [
                    str(len(captions) + 1),
                    stamp(start) + " --> " + stamp(end),
                    s["caption"],
                ]
            )
    assert previous == END and len(captions) == 28 and max(rates) <= 4.1
    assert [s["title"] for s in shots if s["key"] == "joke"] == [
        "卖酱香饼大模型看不上",
        "酱香饼大模型做不了",
        "所以创业真谛是卖酱香饼",
    ]
    assert (OUT / "human.srt").read_bytes() == (OUT / "master.srt").read_bytes()
    assert [
        r.splitlines() for r in (OUT / "human.srt").read_text().strip().split("\n\n")
    ] == captions
    assert {r[0] for r in read_csv("sources.csv")} == {s["kind"] for s in shots}
    print(
        "Cue count",
        len(captions),
        "maximum chars/s",
        round(max(rates), 3),
        "final supplemental cue",
        captions[-1][1],
    )


def video(shots):
    info = json.loads(
        sp.check_output(
            ["ffprobe", "-v", "error", "-show_streams", "-of", "json", MOVIE]
        )
    )
    (stream,) = info["streams"]
    assert (
        stream["codec_name"],
        stream["width"],
        stream["height"],
        stream["avg_frame_rate"],
    ) == ("h264", 1920, 1080, "30/1")
    assert int(stream["nb_frames"]) == END and float(stream["duration"]) == END / 30
    pts = sp.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "packet=pts",
            "-of",
            "csv=p=0",
            MOVIE,
        ],
        text=True,
    ).splitlines()
    num, den = map(int, stream["time_base"].split("/"))
    assert len(pts) == END and all(
        int(x) * num * 30 == i * den for i, x in enumerate(pts)
    )
    hashes = []
    for a in range(0, END, 960):
        with batch():
            data = sp.check_output(
                [
                    *FF,
                    "-ss",
                    str(a / 30),
                    "-i",
                    MOVIE,
                    "-frames:v",
                    "960",
                    "-vf",
                    "scale=320:180:flags=area",
                    "-threads",
                    "2",
                    "-fps_mode",
                    "passthrough",
                    "-f",
                    "framemd5",
                    "-",
                ],
                text=True,
            )
        rows = [r.split(",") for r in data.splitlines() if not r.startswith("#")]
        assert len(rows) == 960 and all(int(r[2]) == i for i, r in enumerate(rows))
        hashes.extend(r[-1] for r in rows)
        print("Decoded through frame", len(hashes) - 1)
    assert len(hashes) == END
    print("H.264 only, 1920x1080p30, 384s, all 11520 PTS correct")
    for s in shots:
        n = len(set(hashes[s["start"] : s["stop"]]))
        assert n > 20, (s["kind"], n)
        print(s["kind"], s["start"], s["stop"], "distinct frames at 320x180", n)


def audio():
    with batch():
        stems = []
        for name, n in [("chapter-foley", END * 1600), ("water-tail", 192000)]:
            rate, x = wavfile.read(OUT / (name + ".wav"), mmap=True)
            assert x.dtype == np.float32 and x.shape == (n, 2) and rate == 48000
            peak = max(float(abs(x[i : i + 48000]).max()) for i in range(0, n, 48000))
            assert 0 < peak < 0.95
            stems.append(x)
            print(name, "stereo float32 48k", n, "peak", round(peak, 5))
        main, tail = stems
        first = main[45 * 1600 : 57 * 1600]
        assert first.any() and np.array_equal(first, main[10800 * 1600 : 10812 * 1600])
        _, room = wavfile.read("../../v3/human/coffee/out/chapter-foley.wav", mmap=True)
        around = np.concatenate([main[-48000:], tail[:48000]])
        assert np.array_equal(
            around, room[420 * 48000 : 422 * 48000] * np.float32(1.68)
        )
        print(
            "Repeated 400ms cue bit-exact, water splice 2s bit-exact. Max sample step",
            abs(tail[0] - main[-1]).max(),
        )


def still(frame, sub=False):
    out = OUT / f"{'sub' if sub else 'frame'}-{frame}.png"
    vf = []
    if sub:
        vf = [
            "-vf",
            f"setpts=PTS+{frame}/30/TB,subtitles=out/human.srt:force_style='FontName=Noto Sans CJK SC,Fontsize=18,Outline=1,MarginV=9'",
        ]
    sp.run(
        [
            *FF,
            "-ss",
            str(frame / 30),
            "-i",
            MOVIE,
            *vf,
            "-frames:v",
            "1",
            "-threads",
            "2",
            "-y",
            out,
        ],
        check=True,
    )
    return out


def proof(name, frames, columns=4, w=384, sub=False):
    h = w * 9 // 16
    sheet = Image.new(
        "RGB",
        ((w + 2) * columns, (h + 21) * ((len(frames) + columns - 1) // columns)),
        "#211d1a",
    )
    label = ImageDraw.Draw(sheet)
    for i in range(0, len(frames), columns):
        with batch():
            for j, f in enumerate(frames[i : i + columns]):
                src = RIVER if f == END else still(f, sub)
                x, y = j * (w + 2), i // columns * (h + 21)
                with Image.open(src) as im:
                    sheet.paste(im.resize((w, h), Image.Resampling.LANCZOS), (x, y))
                label.text(
                    (x + 3, y + h + 2),
                    "River f0" if f == END else f"f{f}   " + stamp(START + f),
                    fill="white",
                )
    sheet.save(OUT / (name + ".jpg"), quality=94)
    print(name, len(frames), "decoded frames")


def measure():
    previous = None
    for file in (OUT / "frame-11519.png", RIVER):
        row = np.asarray(Image.open(file).convert("L"))[670]
        peaks = []
        for x in (492, 524, 556, 1364, 1396, 1428):
            sample = row[x - 8 : x + 8]
            assert 175 <= sample.max() <= 210
            peaks.append(int(x - 8 + sample.argmax()))
        print(file.name, "crest x", peaks, "luma", [int(row[x]) for x in peaks])
        if previous is not None:
            delta = (np.asarray(peaks) - previous) * [-1, -1, -1, 1, 1, 1]
            assert all(0 <= v <= 3 for v in delta)
            print("Outward displacement in pixels", delta)
        previous = np.asarray(peaks)


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


if __name__ == "__main__":
    export()
    shots = json.loads((OUT / "shots.json").read_text())
    clock(shots)
    audio()
    proof(
        "joins",
        [
            0,
            45,
            179,
            180,
            10079,
            10080,
            10490,
            10800,
            11159,
            11160,
            11200,
            11279,
            11467,
            11504,
            11519,
            END,
        ],
        4,
        480,
    )
    measure()
    video(shots)
    for i in range(0, len(shots), 24):
        proof(
            "chapter-" + str(i // 24 + 1),
            [s["start"] + (s["stop"] - s["start"]) * 2 // 3 for s in shots[i : i + 24]],
        )
    proof("proof", [s["start"] + 100 for s in shots if s["caption"]], sub=True)
    files = "master.mp4 human.srt master.srt chapter-foley.wav water-tail.wav beats.csv events.csv windows.csv sources.csv joins.jpg chapter-1.jpg chapter-2.jpg chapter-3.jpg proof.jpg frame-11519.png"
    (OUT / "SHA256SUMS").write_text(
        "".join(digest(OUT / name) + "  " + name + "\n" for name in files.split())
    )
    print("PASS")
