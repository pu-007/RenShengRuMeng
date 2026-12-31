"""Check the actual exported pictures, direct packet copies, caption schedule and dry joins."""

import csv, json, re, subprocess as sp
from pathlib import Path
import av
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.io import wavfile
from build import AUDIO, BLOCKS, SHOT_LIST
from review import OUT, DRY, EDIT, N, OFFSET, FILM, SUBS, SHOTS, V8, batch, digest

MASTER = OUT / "human.mp4"
FRAMES = OUT / "frames"
RIVER = Path("../../../v2-joins/v9/credits/out/parts/river.mp4")
GALLERY = {
    "reading": [
        45,
        3670,
        6012,
        6330,
        6372,
        6479,
        6770,
        6960,
        7100,
        7220,
        7320,
        7396,
        7448,
        9820,
        10388,
        10431,
        10550,
        10618,
        10694,
        10787,
        10920,
        12149,
        12285,
        12590,
    ],
    "movement": [
        7365,
        7379,
        7380,
        7394,
        10405,
        10438,
        10465,
        10580,
        10610,
        10640,
        10680,
        10746,
        10784,
        10799,
        10800,
        10828,
        10882,
        10919,
        10920,
        10935,
        12126,
        12149,
        12150,
        12181,
    ],
    "park": [
        12659,
        12660,
        12684,
        12789,
        12867,
        12870,
        12892,
        13026,
        13090,
        13101,
        13125,
        13141,
        13156,
        13157,
        13165,
        13185,
        13211,
        13231,
        13257,
        13295,
        13379,
        13380,
        13409,
        13410,
        13450,
        13539,
        13769,
        13770,
    ],
}


def records(file, sep=","):
    with file.open(encoding="utf-8-sig") as src:
        return list(csv.DictReader(src, delimiter=sep))


def timing():
    assert (
        digest(SUBS)
        == "411e176f35bd06dda7f5c78175600cd27c721773bc1225c0aea8514cc86c2342"
    )
    assert (EDIT / "v8/out/timeline.csv").read_bytes() == (
        EDIT / "v9/out/timeline.csv"
    ).read_bytes()
    for name in SHOT_LIST:
        assert digest(OUT / name) == digest(V8 / name)
    assert len(SHOTS) == 82
    assert {x["镜头"] for x in records(OUT / "sources.csv")} == {
        s["kind"] for s in SHOTS
    }
    assert [int(x["套系"]) for x in records(OUT / "actions.csv") if x["角色"]] == [
        3,
        4,
        5,
        6,
        7,
        3,
    ]
    assert [s["title"] for s in SHOTS if s["q"] == 6 and s["title"]] == [
        "我要怎样的幸福？",
        "给岁月以文明",
    ]
    assert [s["kind"] for s in SHOTS if s["start"] >= 6300 and s["stop"] <= 7380] == [
        "carriage",
        "course",
        "exam",
        "marks",
        "pancake1",
        "pancake2",
        "pancake3",
    ]
    cue_rows = records(Path("../../../brant/v8/subtitles/human.tsv"), "\t")
    full = SUBS.read_text(encoding="utf-8-sig").strip().split("\n\n")
    assert len(full) == 70

    def parse(s):
        h, m, sec, ms = map(int, re.split("[:,]", s))
        return round((((h * 60 + m) * 60 + sec) * 1000 + ms) * 0.03) - OFFSET

    cues = []
    for row in full:
        _, times, *words = row.splitlines()
        a, b = map(parse, times.split(" --> "))
        if a < N and b > 0:
            cues.append((a, b, "".join(words)))
    cursor = 0
    expected = []
    for shot, w, cue in zip(SHOTS, records(OUT / "windows.csv"), cue_rows, strict=True):
        assert cursor == shot["start"] == int(w["全片入"]) - OFFSET == int(cue["in"])
        cursor = shot["stop"]
        assert cursor == int(w["全片出不含"]) - OFFSET == int(cue["out_exclusive"])
        assert w["镜头"] == shot["kind"] == cue["shot"]
        if cue["text"]:
            a, b = int(cue["start"]), int(cue["stop"])
            assert shot["start"] <= a < b <= cursor
            expected.append((a, b, cue["text"]))
    assert cursor == N and cues == expected, (len(cues), len(expected))
    assert all(stop <= 6300 or start >= 6480 for start, stop, _ in cues)
    print(
        "82 shots,",
        len(records(OUT / "sources.csv")),
        "source rows, 70 cues matched,",
        len(cues),
        "local, max raw chars/s",
        round(max(30 * len(s) / (b - a) for a, b, s in cues), 2),
    )
    print(
        "Local subtitles overlapping replacement blocks:",
        [(a, b) for a, b, _ in cues if any(x < b and a < y for x, y in BLOCKS)],
    )
    return cues


def audio():
    signals = []
    for name, n in zip(AUDIO, [N * 1600, 192000]):
        assert digest(OUT / name) == digest(DRY / name)
        rate, x = wavfile.read(OUT / name, mmap=True)
        assert rate == 48000 and x.dtype == np.float32 and x.shape == (n, 2)
        peak = max(abs(x[i : i + rate]).max() for i in range(0, n, rate))
        assert 0 < peak < 0.95
        print(name, n, rate, x.dtype, x.shape[1], "peak", peak)
        signals.append(x)
    track, tail = signals
    assert np.array_equal(
        track[45 * 1600 : 57 * 1600], track[12870 * 1600 : 12882 * 1600]
    )
    assert not track[10785 * 1600 : 10800 * 1600].any()
    assert abs(track[13157 * 1600 : 13158 * 1600]).max() > 0.04
    _, water = wavfile.read("../../v3/human/coffee/out/chapter-foley.wav", mmap=True)
    splice = np.concatenate([track[-rate:], tail])
    original = water[420 * rate : 425 * rate] * np.float32(1.68)
    # The source edit in v6/human/foley.py fades only the far end of the handle.
    ramp = round(0.23 * rate)
    original[-ramp:] *= np.linspace(1, 0, ramp)[:, None]
    assert np.array_equal(splice, original)
    rate, next_track = wavfile.read(RIVER.parents[1] / "foley.wav", mmap=True)
    assert rate == 48000 and np.array_equal(next_track[0], tail[0])
    print(
        "Water last second + 4 s tail sample-exact, boundary step",
        max(abs(tail[0] - track[-1])),
    )


def packets():
    # Compare V8 *compressed* data byte for byte, including all headers.
    with av.open(str(FILM)) as base, av.open(str(MASTER)) as master:
        st = base.streams.video[0]
        base.seek(OFFSET * 1000, stream=st)
        old = base.demux(st)
        new = master.demux(master.streams.video[0])
        direct = 0
        keys = []
        for i in range(N):
            a, b = next(old), next(new)
            assert b.dts == (i - 2) * 1000
            if b.is_keyframe:
                assert b.pts == i * 1000
                keys.append(i)
                data = bytes(b)
                units = []
                while data:
                    n = int.from_bytes(data[:4], "big")
                    units.append(data[4] & 31)
                    data = data[4 + n :]
                assert 5 in units and 7 in units and 8 in units, (i, units)
            if not any(lo <= i < hi for lo, hi in BLOCKS):
                assert a.pts - OFFSET * 1000 == b.pts and bytes(a) == bytes(b), i
                direct += 1
        assert all(
            f in keys
            for f in [0, 1800, 3600, 5940, 7380, 9180, 10800, 12150, 12660, 13380]
        )
        assert max(np.diff(keys + [N])) <= 120
        print(
            "In-band SPS/PPS + IDR",
            len(keys),
            "max GOP",
            max(np.diff(keys + [N])),
            "V8 packets exact",
            direct,
            "re-rendered",
            N - direct,
        )


def decode(cues):
    probe = json.loads(
        sp.check_output(
            ["ffprobe", "-v", "error", "-show_streams", "-of", "json", MASTER]
        )
    )
    (st,) = probe["streams"]
    assert (
        st["width"],
        st["height"],
        st["pix_fmt"],
        st["codec_name"],
        st["time_base"],
        st["has_b_frames"],
        st["r_frame_rate"],
    ) == (1920, 1080, "yuv420p", "h264", "1/30000", 2, "30/1")
    assert st["color_space"] == st["color_primaries"] == st["color_transfer"] == "bt709"
    print("1080p30 H.264 yuv420p BT.709 x3 1/30000, video only")
    FRAMES.mkdir(exist_ok=True)
    needed = set(sum(GALLERY.values(), [])) | {(a + b) // 2 for a, b, _ in cues}
    joins = set(sum(([a, b] for a, b in BLOCKS), [])) | {10440, 10980, 13410, 13530}
    old = np.loadtxt(OUT / "motion.csv", delimiter=",", skiprows=1)
    with av.open(str(MASTER)) as movie, (OUT / "seams.csv").open("w") as file:
        rows = csv.writer(file)
        rows.writerow(["local", "film", "v8_abs_luma_step", "v9_abs_luma_step"])
        st = movie.streams.video[0]
        st.thread_count = 4
        st.codec_context.options = {"err_detect": "explode"}
        frames = movie.decode(st)
        for start in range(0, N, 1500):
            with batch():
                for i in range(start, min(start + 1500, N)):
                    frame = next(frames)
                    assert (
                        not frame.is_corrupt
                        and frame.pts == i * 1000
                        and frame.colorspace
                        == frame.color_primaries
                        == frame.color_trc
                        == 1
                    ), i
                    if i in needed:
                        frame.to_image().save(FRAMES / f"{i}.png", compress_level=1)
                    plane = frame.planes[0]
                    y = (
                        np.frombuffer(plane, np.uint8)
                        .reshape(-1, plane.line_size)[:1080:8, :1920:8]
                        .astype(np.int16)
                    )
                    if i in joins:
                        delta = round(abs(y - prev).mean(), 3)
                        rows.writerow([i, i + OFFSET, old[i, 1], delta])
                        assert delta <= old[i, 1] + 5, (i, delta)
                    prev = y
                print("Full decode", i + 1, flush=True)
        assert next(frames, None) is None


def river():
    with av.open(str(RIVER)) as file:
        next(file.decode(video=0)).to_image().save(FRAMES / f"{N}.png")
    positions = []
    for i in [N - 1, N]:
        row = np.asarray(Image.open(FRAMES / f"{i}.png").convert("L"))[670]
        peaks = [
            int(x - 8 + row[x - 8 : x + 8].argmax())
            for x in (492, 524, 556, 1364, 1396, 1428)
        ]
        print("Crest", i, peaks, "L", row[peaks])
        assert all(170 <= x <= 215 for x in row[peaks])
        positions.append(peaks)
    steps = np.diff(positions, axis=0)[0] * [-1, -1, -1, 1, 1, 1]
    print("Crest motion outward px", steps)
    assert np.all((0 <= steps) & (steps <= 3))


def sheets(cues):
    captions = {(a + b) // 2: s for a, b, s in cues}
    font = ImageFont.truetype("../../../v3-paper/v3/paper/out/SansCJK-Bold.otf", 12)
    for name, items in {**GALLERY, "subtitle-proxy": list(captions)}.items():
        with batch():
            sheet = Image.new("RGB", (1440, 224 * ((len(items) + 3) // 4)), "#181615")
            pen = ImageDraw.Draw(sheet)
            for i, x in enumerate(items):
                pos = (360 * (i % 4), 224 * (i // 4))
                pic = Image.open(FRAMES / f"{x}.png").resize(
                    (360, 202), Image.Resampling.LANCZOS
                )
                if name == "subtitle-proxy":
                    ImageDraw.Draw(pic).text(
                        (180, 184),
                        captions[x],
                        fill="white",
                        stroke_fill="black",
                        stroke_width=1,
                        anchor="mm",
                        font=font,
                    )
                sheet.paste(pic, pos)
                pen.text((pos[0] + 4, pos[1] + 203), str(x) + " / " + str(x + OFFSET))
            sheet.save(OUT / (name + ".jpg"), quality=95)


if __name__ == "__main__":
    cues = timing()
    with batch():
        audio()
        packets()
    decode(cues)
    with batch():
        river()
    sheets(cues)
    print("PASS")
