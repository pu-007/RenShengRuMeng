"""Verify the actual exports, including the human/river handoff and caption #70."""

import hashlib
import json
import subprocess as sp

import av
import numpy as np
from inputs import (
    CLOCK,
    EDITOR,
    FIRST,
    OUT,
    PARTS,
    PREV,
    ROOT,
    TOTAL,
    UPDATE,
    check,
    cuts,
    render_lock,
    sha,
)
from PIL import Image, ImageDraw

# isort: split
from render import FF, check_picture, probe

from assets import font

MASTER = OUT / "master.mp4"
HUMAN = ROOT.parent / "v2-human/v9/human/out"
check.MASTER = MASTER
check.HUMAN = HUMAN
check.CUT = CLOCK
check.OUT = OUT
check.STILLS = OUT / "frames"
check.STILLS.mkdir(exist_ok=True)
check.KEYS = sorted(
    set(
        check.KEYS
        + [
            1157,
            1185,
            1227,
            1270,
            1319,
            1320,
            1369,
            1399,
            1469,
            1470,
            1649,
            1650,
            1692,
            1705,
            1706,
            1752,
            1781,
            1829,
            1830,
            1852,
            1880,
            1913,
            1979,
            1980,
            2007,
            2079,
            2159,
            2160,
            2182,
            2226,
            2254,
            2294,
            2295,
            2309,
            2310,
            2336,
            2504,
            2505,
            2760,
            2879,
        ]
    )
)


def packets(path):
    info = check_picture(path, TOTAL)
    assert (
        info["time_base"] == "1/30000"
        and info["codec_name"] == "h264"
        and info["has_b_frames"] == 2
    )
    samples = {}
    keys = []
    with av.open(str(path)) as movie:
        for pkt in movie.demux(video=0):
            if pkt.pts is None:
                continue
            frame = pkt.pts // 1000
            assert frame * 1000 == pkt.pts and pkt.dts == (len(samples) - 2) * 1000
            payload = bytes(pkt)
            if pkt.is_keyframe:
                keys.append(frame)
                # A closed GOP starts with an IDR. Skip auxiliary AVCC units.
                i = 0
                while i < len(payload):
                    size = int.from_bytes(payload[i : i + 4], "big")
                    kind = payload[i + 4] & 31
                    if kind in (1, 5):
                        break
                    i += 4 + size
                assert kind == 5, (frame, kind)
            samples[frame] = hashlib.sha256(payload).digest()
    assert sorted(samples) == list(range(TOTAL))
    assert {0, 870, 2310, 2700}.issubset(keys)
    assert max(np.diff([*keys, TOTAL])) <= 120
    return samples, keys


def identity():
    with render_lock():
        original, _ = packets(PREV / "master.mp4")
        current, keys = packets(MASTER)
        changes = {}
        for key, (a, b) in cuts().items():
            assert a in keys
            check_picture(PARTS / (key + ".mp4"), b - a)
            changes[key] = sum(original[i] != current[i] for i in range(a, b))
            assert bool(changes[key]) == (key in UPDATE)
        for name in ("music.wav", "foley.wav"):
            assert sha(PREV / name) == sha(OUT / name)
        assert sha(HUMAN / "water-tail.wav") == sha(
            ROOT.parent / "v2-human/v8/human/out/water-tail.wav"
        )
        src = json.loads((OUT / "sources.json").read_text())
        assert sha(OUT / "review.f32") == src["bus"]["mix"]
        for bus, expected in src["bus"].items():
            with (EDITOR / "v9/work" / (bus + ".f32")).open("rb") as stream:
                stream.seek(FIRST * 1600 * 8)
                assert hashlib.sha256(stream.read()).hexdigest() == expected
        return {
            "IDR": keys,
            "changed_packet_count": changes,
            "direct": sum(b - a for k, (a, b) in cuts().items() if k not in UPDATE),
        }


def join():
    # V9 human uses the released V8 stream for these 360 frames, not the pre-release reel.
    human = HUMAN / "human.mp4"
    delivered = EDITOR / "v8/out/人生如梦-V8-1080p.mp4"
    with render_lock():
        tail = check.yuv(human, 13410, 360)
        assert tail == check.yuv(delivered, FIRST - 360, 360)
        sheet = Image.new("RGB", (1440, 870), "#07121f")
        for row, (src, start) in enumerate(((human, 13768), (MASTER, 0))):
            data = check.extract(src, start, 2, 720, 405)
            size = 720 * 405 * 3
            for i in range(2):
                im = Image.frombytes("RGB", (720, 405), data[i * size : (i + 1) * size])
                x, y = 720 * i, 435 * row
                sheet.paste(im, (x, y))
                ImageDraw.Draw(sheet).text(
                    (x + 9, y + 409),
                    f"{src.stem}   f{start + i}   film f{FIRST - 2 + row * 2 + i}",
                    font=font(17, "mono"),
                )
        sheet.save(OUT / "join.jpg", quality=96, subsampling=0)
        return {"human_yuv": tail, "master_start": FIRST}


def subtitle():
    # Decode both sides with the exact SRT clock and the editor's libass font style.
    src = OUT / "small.mp4"
    marks = [2181, 2182, 2226, 2254, 2294, 2295]
    select = "+".join(f"eq(n,{i - 2160})" for i in marks)
    vf = f"settb=1/30,setpts=N+2160,select='{select}'"
    style = "force_style='FontName=Noto Sans CJK SC,FontSize=18'"
    layers = []
    with render_lock():
        for sub in ("", f",subtitles={src.with_suffix('.srt')}:{style}"):
            buf = sp.check_output(
                [
                    *FF,
                    "-ss",
                    "72",
                    "-i",
                    src,
                    "-an",
                    "-vf",
                    vf + sub,
                    "-frames:v",
                    "6",
                    "-fps_mode",
                    "passthrough",
                    "-threads",
                    "1",
                    "-pix_fmt",
                    "rgb24",
                    "-f",
                    "rawvideo",
                    "-",
                ]
            )
            layers.append(np.frombuffer(buf, np.uint8).reshape(6, 720, 1280, 3))
        page = Image.new("RGB", (780, 3 * 247), "#07121f")
        coords = {}
        for i, f in enumerate(marks):
            a, b = layers[0][i], layers[1][i]
            pixels = np.any(abs(b.astype(np.int16) - a) > 12, axis=2)
            rows, cols = np.nonzero(pixels)
            assert bool(len(rows)) == (2182 <= f < 2295), (f, len(rows))
            if len(rows):
                assert (
                    rows.min() > 555
                    and rows.max() < 712
                    and cols.min() > 20
                    and cols.max() < 1260
                )
                coords[f] = [
                    int(cols.min()),
                    int(rows.min()),
                    int(cols.max()),
                    int(rows.max()),
                ]
            x, y = (i % 2) * 390, (i // 2) * 247
            page.paste(
                Image.fromarray(b).resize((390, 220), Image.Resampling.LANCZOS), (x, y)
            )
            ImageDraw.Draw(page).text(
                (x + 8, y + 222), f"f{f}    film f{FIRST + f}", font=font(17, "mono")
            )
        page.save(OUT / "caption.jpg", quality=97, subsampling=0)
        return {
            "number": 70,
            "local": [2182, 2295],
            "film": [28101, 28214],
            "bbox720": coords,
        }


def compare():
    with render_lock():
        check.save_sheet(
            "motion",
            [
                1139,
                1140,
                1157,
                1185,
                1227,
                1270,
                1319,
                1320,
                1399,
                1469,
                1470,
                1510,
                1649,
                1650,
                1692,
                1705,
                1706,
                1752,
                1781,
                1829,
                1830,
                1880,
                1913,
                1979,
                1980,
                2007,
                2079,
                2129,
                2130,
                2148,
            ],
            460,
            3,
        )
        check.save_sheet(
            "music",
            [2294, 2309, 2310, 2336, 2441, 2504, 2505, 2620, 2700, 2803],
            640,
            2,
        )
        check.save_sheet(
            "phone-new",
            [983, 1157, 1227, 1299, 1437, 1692, 1706, 1913, 2086, 2130, 2272, 2441],
            390,
            3,
        )
        page = Image.new("RGB", (1280, 7 * 392), "#07121f")
        for i, f in enumerate([1206, 1437, 1734, 1953, 2086, 2272, 2441]):
            for j, folder in enumerate([PREV, OUT]):
                with Image.open(folder / "frames" / f"f{f:04}.png") as frame:
                    page.paste(
                        frame.resize((640, 360), Image.Resampling.LANCZOS),
                        (j * 640, i * 392 + 32),
                    )
                ImageDraw.Draw(page).text(
                    (j * 640 + 10, i * 392 + 3),
                    f"V{8 + j}   f{f}",
                    font=font(20, "mono"),
                    fill="#ffd79c",
                )
        page.save(OUT / "comparison.jpg", quality=96, subsampling=0)
        # The zoomed demo, actual size pull-back, replay restart and true cut are distinct.
        diff = {}
        for f in [1706, 1830, 1980, 2130]:
            window = (320, 180, 1600, 900) if f == 1706 else (115, 247, 1107, 805)
            images = []
            for g in (f - 1, f):
                with Image.open(check.STILLS / f"f{g:04}.png") as im:
                    images.append(np.asarray(im.crop(window).convert("L"), np.int16))
            diff[f] = {
                "window": window,
                "mae": round(float(np.abs(images[0] - images[1]).mean()), 4),
            }
            if f == 1830:
                # Test registration rather than expecting identical quantisation between GOPs.
                prev = images[0][3:-3, 3:-3]
                offsets = {
                    (x, y): float(
                        abs(prev - images[1][3 + y : 555 + y, 3 + x : 989 + x]).mean()
                    )
                    for y in range(-3, 4)
                    for x in range(-3, 4)
                }
                best = min(offsets, key=offsets.get)
                assert best == (0, 0), offsets
                diff[f]["best_offset"] = best
        assert diff[2130]["mae"] < diff[1706]["mae"]
        return diff


def side_by_side():
    with render_lock():
        path = OUT / "comparison.mp4"
        check_picture(path, 1470, (1920, 600))
        assert float(probe(path)[1]["duration"]) == 49
        sp.run([*FF, "-i", path, "-map", "0", "-f", "null", "-"], check=True)
        Image.frombytes(
            "RGB", (1920, 600), check.extract(path, 1953 - 1080, 1, 1920, 600)
        ).save(OUT / "ab.jpg", quality=96)
        return {"frames": 1470, "chapter": [1080, 2550], "audio": "V9 mix"}


def integrated():
    folder = EDITOR / "v9/out"
    manifest = folder / "delivery.json"
    if not manifest.exists():
        return None
    report = json.loads(manifest.read_text())["master"]
    feature = folder / report["file"]
    with render_lock():
        assert report["parts"][-1][2] == sha(MASTER)
        assert (
            sha(feature.with_suffix(".srt"))
            == json.loads((OUT / "sources.json").read_text())["srt"]
        )
    # Match actual decoded frames in short batches so other chapters can take the lock.
    hashes = {}
    for start in range(0, TOTAL, 600):
        with render_lock():
            hashes[start] = check.yuv(MASTER, start, 600)
            assert hashes[start] == check.yuv(feature, FIRST + start, 600)
    return {"file": feature.name, "manifest_sha": report["sha"], "yuv600": hashes}


if __name__ == "__main__":
    result = {}
    for stage in (
        join,
        subtitle,
        check.proof,
        compare,
        identity,
        check.audio,
        check.video,
        side_by_side,
        integrated,
    ):
        result[stage.__name__] = stage()
        print(stage.__name__, result[stage.__name__], flush=True)
    names = [
        "master.mp4",
        "review.mp4",
        "small.mp4",
        "small.srt",
        "music.wav",
        "foley.wav",
        "cuts.csv",
        "sources.json",
        "comparison.jpg",
        "comparison.mp4",
        "ab.jpg",
        "motion.jpg",
        "phone-new.jpg",
        "join.jpg",
        "caption.jpg",
        "music.jpg",
        "signoff.jpg",
    ]
    with render_lock():
        result["sha256"] = {name: sha(OUT / name) for name in names}
        result["bytes"] = {name: (OUT / name).stat().st_size for name in names}
        (OUT / "verified.json").write_text(
            json.dumps(result, ensure_ascii=False, indent=2)
        )
        print(result["sha256"])
