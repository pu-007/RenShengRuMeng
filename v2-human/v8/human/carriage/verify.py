"""Inspect the delivered streams, original V8 packets, timing and the subtitle handoff."""

from pathlib import Path
import csv
import hashlib
import json
import re
import av
import numpy as np
from PIL import Image, ImageDraw
from scipy.io import wavfile
from cut import BASE, OUT, START, END, batch, read

PROOF = OUT / "frames"
PROOF.mkdir(exist_ok=True)
SRT = Path("../../../brant/v8/subtitles")
INSPECT = [
    6060,
    6240,
    6299,
    6300,
    6319,
    6330,
    6336,
    6351,
    6363,
    6372,
    6420,
    6479,
    6480,
    6570,
    6750,
    6930,
    7080,
    7200,
    7320,
    7379,
]


def sha(file):
    with file.open("rb") as fp:
        return hashlib.file_digest(fp, "sha256").hexdigest()


def verify_tables():
    shots = json.loads((OUT / "shots.json").read_text())
    old = json.loads((BASE / "shots.json").read_text())
    assert [
        (a["kind"], b["kind"]) for a, b in zip(old, shots, strict=True) if a != b
    ] == [("booklet", "carriage")]
    assert [r[0] for r in read(OUT / "windows.csv")[1:]] == [s["kind"] for s in shots]
    for name in ["windows", "beats", "events", "sources"]:
        a = read(BASE / (name + ".csv"))
        b = read(OUT / (name + ".csv"))
        assert [r for r in a if "booklet" not in r] == [
            r for r in b if "carriage" not in r
        ]
    assert [r[4] for r in read(OUT / "sources.csv") if r[0] == "carriage"] == [
        "c-055",
        "r-051",
    ]
    assert sum(s["stop"] - s["start"] for s in shots if s["q"] == 3) == 1440
    assert [r[0] for r in read(OUT / "reading.csv")[1:]] == [
        shots[36][k] for k in ["title", "copy", "answer"]
    ]
    with (SRT / "human.tsv").open(encoding="utf-8-sig") as f:
        cues = list(csv.DictReader(f, delimiter=chr(9)))
    for s, cue in zip(shots, cues, strict=True):
        assert (cue["shot"], int(cue["in"]), int(cue["out_exclusive"])) == (
            s["kind"],
            s["start"],
            s["stop"],
        )
    assert not cues[36]["text"] and not cues[37]["text"]
    subs = (SRT / "film.srt").read_text(encoding="utf-8-sig")
    assert "这版书还配了 AI 助教" not in subs

    def ms(stamp):
        h, m, s, t = map(int, re.split("[:,]", stamp))
        return ((h * 60 + m) * 60 + s) * 1000 + t

    spans = [(ms(a), ms(b)) for a, b in re.findall("([0-9:,]+) --> ([0-9:,]+)", subs)]
    assert spans and all(b <= 614967 or a >= 620967 for a, b in spans)
    print(
        "82 shot keys and caption windows match. Clean subtitle interval",
        max(b for a, b in spans if b <= 614967),
        min(a for a, b in spans if a >= 620967),
        "ms",
    )
    fs, x = wavfile.read(BASE / "chapter-foley.wav", mmap=True)
    assert fs == 48000 and x.dtype == np.float32 and x.shape == (22032000, 2)
    y = np.abs(x[START * 1600 : END * 1600]).reshape(180, -1).max(axis=1)
    assert y.argmax() == 30
    print("Original 48 kHz float stereo, peak local f6330", float(y[30]))


def decode(name, start, count, expected=None):
    packets = []
    pixels = []
    with av.open(str(OUT / (name + ".mp4"))) as video:
        (st,) = video.streams
        assert (
            st.type,
            st.codec_context.name,
            st.width,
            st.height,
            st.average_rate,
            st.frames,
        ) == ("video", "h264", 1920, 1080, 30, count)
        assert st.time_base * st.duration * 30 == count
        st.thread_count = 3
        stream = video.demux(st)
        i = 0
        for j in range(0, count, 3500):
            with batch():
                for _ in range(j, min(j + 3500, count)):
                    packet = next(stream)
                    packets.append(hashlib.sha256(bytes(packet)).digest())
                    for frame in packet.decode():
                        assert frame.pts * frame.time_base * 30 == i
                        if START <= start + i < END:
                            pixels.append(
                                hashlib.sha256(
                                    frame.to_ndarray(format="yuv420p")
                                ).digest()
                            )
                        if name == "human" and i in INSPECT:
                            frame.to_image().save(PROOF / f"{i}.png", compress_level=1)
                        i += 1
                print(name, "decoded", i, flush=True)
        for packet in stream:
            assert not packet.size
            for frame in packet.decode():
                assert frame.pts * frame.time_base * 30 == i
                i += 1
        assert i == count
        if expected is not None:
            # Concat adds SPS/PPS bytes at the standalone shot's two keyframes.
            # Compare all three decoded planes on the inserted 180 frames.
            assert pixels == expected[1] and len(pixels) == END - START
            if name != "carriage":
                assert expected[0][start : start + count] == packets
            print(name, "all 180 replacement frames match master pixels")
    return packets, pixels


def contact():
    w, h = 384, 216
    sheet = Image.new("RGB", (4 * w, 5 * (h + 25)), "#30291e")
    draw = ImageDraw.Draw(sheet)
    for j, f in enumerate(INSPECT):
        a, b = (j % 4) * w, (j // 4) * (h + 25)
        with Image.open(PROOF / f"{f}.png") as im:
            small = im.resize((w, h), Image.Resampling.LANCZOS)
            sheet.paste(small, (a, b))
            if f == 6420:
                small.save(OUT / "mobile.png")
        draw.text((a + 7, b + h + 4), f"Human f{f}     V8 f{12149+f}", fill="white")
    sheet.save(OUT / "proof.jpg", quality=94)


if __name__ == "__main__":
    verify_tables()
    full = decode("human", 0, 13770)
    with batch(), av.open(str(BASE / "human.mp4")) as old:
        prior = [
            hashlib.sha256(bytes(p)).digest() for p in old.demux(video=0) if p.size
        ]
        assert len(prior) == 13770
        changed = [i for i, (a, b) in enumerate(zip(prior, full[0])) if a != b]
        assert changed == list(range(START, END))
        print("Only carriage [6300,6480) changed. 13590 packets identical.")
    decode("q3", 5940, 1440, full)
    decode("preview", 6120, 540, full)
    decode("carriage", 6300, 180, full)
    with batch():
        contact()
        names = "human.mp4 q3.mp4 preview.mp4 carriage.mp4 events.csv windows.csv sources.csv beats.csv shots.json sound.csv actions.csv cursors.csv bridges.csv reading.csv proof.jpg mobile.png ../../out/chapter-foley.wav ../../out/water-tail.wav".split()
        (OUT / "SHA256SUMS").write_text(
            "".join(sha(OUT / name) + "  " + name + chr(10) for name in names)
        )
    print("PASS")
