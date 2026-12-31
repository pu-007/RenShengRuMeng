"""Decode the delivered streams and inspect the wave crest and the dry tracks."""

import csv
import hashlib
import json
import fcntl
from pathlib import Path
from contextlib import contextmanager
import av
import numpy as np
from PIL import Image, ImageDraw
from scipy.io import wavfile
from timeline import OUT, BASE, OFFSET, LAST, CHAPTERS, read, stamp

RIVER = Path("../../../v2-finale/blender/finale/v6/master/f0000.png")
END = LAST - OFFSET
FRAMES = OUT / "frames"
FRAMES.mkdir(exist_ok=True)


@contextmanager
def batch():
    with open("/tmp/rsrm-121-render.lock", "a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        yield


def inspect_tables(shots):
    windows = read(OUT / "windows.csv")
    assert (
        len(shots)
        == len(windows)
        == len(read(OUT / "events.csv"))
        == len(read(OUT / "beats.csv"))
        == 82
    )
    assert {s["镜头"] for s in read(OUT / "sources.csv")} == {s["kind"] for s in shots}
    assert (
        CHAPTERS["phone"][1] == CHAPTERS["questions"][0]
        and CHAPTERS["questions"][1] == OFFSET
    )
    pos = 0
    for s, w in zip(shots, windows):
        assert pos == s["start"] and s["stop"] > pos
        assert (
            int(w["全片入"]) == pos + OFFSET
            and int(w["全片出不含"]) == s["stop"] + OFFSET
            and w["全片入点"] == stamp(pos + OFFSET)
        )
        pos = s["stop"]
    assert pos == END == 13770
    assert {s["kind"] for s in shots}.isdisjoint(
        ["cluster", "cover", "localQ", "noteQ"]
    )
    assert [s["title"] for s in shots if s["key"] == "joke"] == [
        "卖酱香饼大模型看不上",
        "酱香饼大模型做不了",
        "所以创业真谛是卖酱香饼",
    ]
    assert [s["title"] for s in shots if s["q"] == 6 and s["title"]] == [
        "我要怎样的幸福？",
        "给岁月以文明",
    ]
    print(
        "82 contiguous shots", OFFSET, LAST, "sources", len(read(OUT / "sources.csv"))
    )


def subtitles(shots):
    folder = Path("../../../brant/v8/subtitles")
    with (folder / "human.tsv").open(encoding="utf-8-sig") as f:
        cues = list(csv.DictReader(f, delimiter="\t"))
    film = {
        row["shot"]: row
        for row in read(folder / "reading.csv")
        if row["chapter"] == "human"
    }
    for shot, cue in zip(shots, cues, strict=True):
        assert (cue["shot"], int(cue["in"]), int(cue["out_exclusive"])) == (
            shot["kind"],
            shot["start"],
            shot["stop"],
        )
        if not cue["text"]:
            assert shot["kind"] not in film
            continue
        assert shot["q"] < 6 and shot["kind"] not in ("marks", "meme-token")
        a, b = int(cue["start"]), int(cue["stop"])
        assert shot["start"] <= a < b <= shot["stop"]
        row = film[shot["kind"]]
        assert (int(row["in"]), int(row["out_exclusive"]), row["text"]) == (
            a + OFFSET,
            b + OFFSET,
            cue["text"],
        )
    print(
        "Subtitle team",
        len(cues),
        "matched shots",
        len(film),
        "supplementary cues",
        max(float(x["cps"]) for x in film.values()),
        "max chars/s",
    )


def audio():
    tracks = []
    for name, n in [
        ("chapter-foley", END * 1600),
        ("water-tail", 192000),
        ("phone-foley", 72 * 1600),
    ]:
        rate, x = wavfile.read(OUT / (name + ".wav"), mmap=True)
        assert rate == 48000 and x.shape == (n, 2) and x.dtype == np.float32
        peak = max(abs(x[a : a + rate]).max() for a in range(0, n, rate))
        assert 0 < peak < 0.95
        print(name, "48 kHz stereo float32", n, "peak", round(float(peak), 6))
        tracks.append(x)
    track, tail, _ = tracks
    assert not track[10785 * 1600 : 10800 * 1600].any()
    for cue in read(OUT / "actions.csv"):
        start = int(cue["点按"]) * 1600
        assert abs(track[start : start + 6 * 1600]).max() > 0.01
    first = track[45 * 1600 : 57 * 1600]
    assert first.any() and np.array_equal(first, track[12870 * 1600 : 12882 * 1600])
    _, room = wavfile.read("../../v3/human/coffee/out/chapter-foley.wav", mmap=True)
    assert np.array_equal(
        np.concatenate([track[-rate:], tail[:rate]]),
        room[420 * rate : 422 * rate] * np.float32(1.68),
    )
    print(
        "Cue 45 = 12870, matched 400 ms. Water 2 s splice sample exact, step",
        abs(tail[0] - track[-1]).max(),
    )


def decode(name, count, wanted):
    stats = []
    with av.open(str(OUT / (name + ".mp4"))) as video:
        (stream,) = video.streams
        assert (
            stream.type,
            stream.codec_context.name,
            stream.width,
            stream.height,
            stream.frames,
        ) == ("video", "h264", 1920, 1080, count)
        assert (
            stream.average_rate == 30
            and stream.duration * stream.time_base * 30 == count
        )
        stream.thread_count = 3
        frames = video.decode(stream)
        for start in range(0, count, 3500):
            with batch():
                for i in range(start, min(start + 3500, count)):
                    frame = next(frames)
                    assert frame.pts * frame.time_base * 30 == i, (i, frame.pts)
                    if i in wanted:
                        frame.to_image().save(
                            FRAMES / f"{name}-{i}.png", compress_level=1
                        )
                    plane = frame.planes[0]
                    stats.append(
                        hashlib.blake2b(
                            memoryview(plane)[::71].tobytes(), digest_size=12
                        ).digest()
                    )
                print(name, "decoded through", len(stats) - 1, flush=True)
        assert next(frames, None) is None
    return stats


def sheet(name, frames, columns=4, w=384, source="human"):
    h = w * 9 // 16
    image = Image.new(
        "RGB",
        ((w + 2) * columns, (h + 22) * ((len(frames) + columns - 1) // columns)),
        "#201e19",
    )
    draw = ImageDraw.Draw(image)
    for i, f in enumerate(frames):
        x, y = (i % columns) * (w + 2), (i // columns) * (h + 22)
        path = RIVER if f == END else FRAMES / f"{source}-{f}.png"
        with Image.open(path) as im:
            image.paste(im.resize((w, h), Image.Resampling.LANCZOS), (x, y))
        offset = OFFSET if source == "human" else CHAPTERS["phone"][0]
        draw.text(
            (x + 3, y + h + 2),
            "River f0" if f == END else f"{source}  f{f}    {stamp(f+offset)}",
            fill="white",
        )
    image.save(OUT / (name + ".jpg"), quality=94)


def crests():
    prev = None
    for path in (FRAMES / "human-13769.png", RIVER):
        row = np.asarray(Image.open(path).convert("L"))[670]
        peaks = []
        for x in (492, 524, 556, 1364, 1396, 1428):
            sample = row[x - 8 : x + 8]
            assert 175 <= max(sample) <= 210, (path, x, max(sample))
            peaks.append(int(x - 8 + sample.argmax()))
        print(path.name, peaks, "luma", row[peaks])
        if prev is not None:
            diff = (np.asarray(peaks) - prev) * [-1, -1, -1, 1, 1, 1]
            assert all(0 <= x <= 3 for x in diff)
            print("Outward movement px", diff)
        prev = np.array(peaks)


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def verify_inputs(shots):
    atlas = json.loads((OUT / "cursors/manifest.json").read_text())
    assert atlas["order"] == [3, 4, 5, 6, 7, 3]
    assert atlas["license"] == "CC BY-NC-SA 3.0"
    from sprites import ROOT, STATES

    files = set()
    for theme in atlas["themes"].values():
        assert list(theme) == STATES
        for state, entry in theme.items():
            path = ROOT / entry["source"]
            assert digest(path) == entry["sha256"]
            files.add(path)
            for frame in entry["frames"]:
                assert frame["hotspot"] == ([61, 61] if state == "wait" else [16, 16])
                assert (OUT / "cursors" / frame["file"]).is_file()
    print("STMC 3-7", len(files), "original cursor hashes matched")
    clips = (OUT / "clips.txt").read_text().splitlines()
    for shot, entry in zip(shots, clips, strict=True):
        path = OUT / entry.split()[1]
        assert path.is_file()
        assert (path.parent == OUT / "shots") == shot["replace"]
        if shot["replace"]:
            assert path.name.startswith(shot["kind"] + "-")
    print("Re-rendered", sum(s["replace"] for s in shots), "of", len(shots), "shots")


def compare_tail():
    # Compare decoded luma and both chroma planes in display order.
    def frames(path):
        with av.open(str(path)) as video:
            stream = video.streams.video[0]
            stream.thread_count = 2
            video.seek(int(13410 / (30 * stream.time_base)), stream=stream)
            for f in video.decode(stream):
                if f.pts * f.time_base * 30 >= 13410:
                    yield hashlib.sha256(f.to_ndarray(format="yuv420p")).digest()

    with batch():
        prior = list(frames(BASE / "human.mp4"))
        assert len(prior) == 360 and prior == list(frames(OUT / "human.mp4"))
        assert digest(BASE / "water-tail.wav") == digest(OUT / "water-tail.wav")
        print("V7 final 360 frames identical, water tail SHA identical")


if __name__ == "__main__":
    shots = json.loads((OUT / "shots.json").read_text())
    inspect_tables(shots)
    verify_inputs(shots)
    subtitles(shots)
    with batch():
        audio()
    phone = [0, 24, 43, 71]
    assert digest(OUT / "phone.mp4") == digest(BASE / "phone.mp4")
    assert len(set(decode("phone", 72, phone))) > 50
    pointers = read(OUT / "cursors.csv")
    assert set(x["题序"] for x in pointers) == set("123456")
    actions = read(OUT / "actions.csv")
    assert [int(x["套系"]) for x in actions if x["角色"]] == [3, 4, 5, 6, 7, 3]
    assert [x["镜头"] for x in actions if int(x["光标数"]) > 1] == [
        "split",
        "xqc",
        "student",
    ]
    for x in actions:
        assert [
            int(x[k]) - int(x["指向"]) for k in ("后台", "等待", "点按", "复位", "回指")
        ] == [14, 31, 45, 51, 57]
    cursor = [int(x["指向"]) + j for x in actions for j in (10, 22, 38, 48, 54, 66)]
    assert max(cursor) < 12510
    actors = [
        int(x["指向"]) + j for x in actions if x["角色"] for j in (40, 56, 62, 68, 82)
    ]
    changes = [
        int(b["接点"]) + delta
        for b in read(OUT / "bridges.csv")
        for delta in (-43, -17, -1, 0, 17, 44)
    ]
    assert (
        shots[62]["start"] == 10800
        and shots[62]["question"] == "效率越高，为什么越累？"
    )
    park = [
        12205,
        12276,
        12386,
        12480,
        12580,
        12735,
        12888,
        13010,
        13065,
        13101,
        13125,
        13149,
        13163,
        13174,
        13189,
        13204,
        13271,
        13409,
        13410,
        13444,
        13525,
        13655,
        13769,
        END,
    ]
    story = [s["start"] + (s["stop"] - s["start"]) * 2 // 3 for s in shots]
    hashes = decode(
        "human",
        END,
        set(
            cursor
            + actors
            + changes
            + park
            + story
            + [0, 45, 10801, 12870, 13157, 13290, 13530]
        ),
    )
    for s in shots:
        n = len(set(hashes[s["start"] : s["stop"]]))
        print(s["kind"], s["start"], s["stop"], n, "distinct")
        assert n > 20, (s["kind"], n)
    compare_tail()
    crests()
    with batch():
        sheet("phone", phone, 2, 480, "phone")
        sheet("themes", cursor, 6, 320)
        sheet("actors", actors, 5, 384)
        sheet("park-final", park, 4, 432)
    with batch():
        sheet("changes", changes, 6, 320)
        for i in range(0, len(story), 28):
            sheet("chapter-" + str(1 + i // 28), story[i : i + 28], 4, 352)
    names = "phone.mp4 phone-foley.wav human.mp4 chapter-foley.wav water-tail.wav shots.json windows.csv events.csv sources.csv beats.csv cursors.csv actors.jpg actions.csv bridges.csv sound.csv cursors/manifest.json cursors/proof.png themes.jpg phone.jpg changes.jpg park-final.jpg chapter-1.jpg chapter-2.jpg chapter-3.jpg".split()
    (OUT / "SHA256SUMS").write_text(
        "".join(digest(OUT / n) + "  " + n + "\n" for n in names)
    )
    print("PASS")
