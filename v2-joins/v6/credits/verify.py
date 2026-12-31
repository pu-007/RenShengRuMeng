"""Decode the delivery, audit measured joins, and save real presentation frames."""

import argparse
import json
import subprocess as sp
import numpy as np
from PIL import Image, ImageDraw
from assets import HUMAN, MASKS, OUT, ROOT, SCREEN, SIZE, font, sha, render_lock
from art import references, delta
from mix import read
from render import ASSEMBLY, DEST, PLATE, RGB, check_picture, FF, PARTS, probe, EDITOR_IN, stamp
from render import COLOR_FIELDS

FRAMES = DEST / "frames"
FRAMES.mkdir(exist_ok=True)
MASTER = DEST / "master.mp4"
REVIEW = DEST / "review.mp4"
SCREEN_FRAMES = [960, 999, 1089, 1190, 1305, 1355, 1430, 1469]
LANDMARKS = [
    0,
    1,
    42,
    140,
    320,
    479,
    480,
    484,
    512,
    530,
    540,
    550,
    599,
    616,
    645,
    675,
    695,
    701,
    703,
    719,
    720,
    749,
    750,
    755,
    800,
    855,
    869,
    870,
    891,
    916,
    959,
    *SCREEN_FRAMES,
    1470,
    1512,
    1602,
    1692,
    1782,
    2040,
    2089,
    2295,
    2690,
    2975,
    3216,
    3258,
    3586,
    3772,
    3890,
    4218,
    4491,
    4800,
    5065,
    5100,
    5160,
    5220,
    5279,
    5280,
    5320,
    5350,
    5399,
]


def still(path, f):
    raw = sp.check_output(
        [
            *FF,
            "-ss",
            f"{f/30:.9f}",
            "-i",
            path,
            "-frames:v",
            "1",
            "-threads",
            "1",
            "-pix_fmt",
            "rgb24",
            "-f",
            "rawvideo",
            "-",
        ]
    )
    assert len(raw) == 1920 * 1080 * 3, (path, f, len(raw))
    return Image.frombytes("RGB", SIZE, raw)


def save(im, f):
    im.save(FRAMES / f"f{f:04}.png", compress_level=1)


def saved(f):
    with Image.open(FRAMES / f"f{f:04}.png") as im:
        return im.convert("RGB")


def sheet(items, cols, name, w=488):
    h = round(w * 9 / 16)
    page = Image.new("RGB", (w * cols, (h + 32) * ((len(items) + cols - 1) // cols)), "#07121f")
    for j, f in enumerate(items):
        xy = (j % cols * w, j // cols * (h + 32))
        im = saved(f)
        page.paste(im.resize((w, h), Image.Resampling.LANCZOS), xy)
        label = (
            f"f{f:04}    {stamp(f)}    {stamp(f+EDITOR_IN)}"
            if f >= 0
            else f"human f11519    {stamp(EDITOR_IN-1)}"
        )
        ImageDraw.Draw(page).text(
            (xy[0] + 9, xy[1] + h + 4), label, font=font(17, "mono"), fill="#ffe4bc"
        )
    page.save(DEST / (name + ".jpg"), quality=93, subsampling=0)


def mae(a, b):
    return round(
        float(np.abs(np.asarray(a, dtype=np.int16) - np.asarray(b, dtype=np.int16)).mean()), 4
    )


def screen_check():
    clean = Image.open(OUT / "orca-safe.png").convert("RGB")
    original = Image.open(SCREEN).convert("RGB")
    for box in MASKS:
        original.paste("#272727", box)
    assert mae(original, clean) == 0
    rows = {}
    for f in SCREEN_FRAMES:
        region = saved(f).crop((306, 40, 1614, 945))
        errors = []
        for box in [(0, 0, 274, 905), (274, 0, 960, 905), (960, 0, 1308, 905)]:
            errors.append(mae(region.crop(box), clean.crop(box)))
        assert max(errors) < 5, (f, errors)
        for x, y, r, b in MASKS:
            patch = region.crop((x + 6, y + 6, r - 6, b - 6))
            assert np.std(np.asarray(patch).astype(float), axis=(0, 1)).max() < 2, f
        rows[f] = errors
    return {
        "sha256_original": sha(SCREEN),
        "sha256_safe": sha(OUT / "orca-safe.png"),
        "mae_rgb_by_column": rows,
        "shot_sha256": sha(PARTS / "orca.mp4"),
    }


def decode(movie, n):
    stream = check_picture(movie, n)
    assert stream["color_space"] == "bt709" and stream["pix_fmt"] == "yuv420p"
    # Check the decoded frame clock, not just container metadata. Only the
    # transition to/from black may contain completely repeated frames.
    decoded = sp.check_output(
        [
            *FF,
            "-i",
            movie,
            "-map",
            "0:v:0",
            "-vf",
            "scale=320:180,format=gray",
            "-threads",
            "1",
            "-fps_mode",
            "passthrough",
            "-f",
            "framehash",
            "-",
        ]
    ).decode()
    rows = [row.split(",") for row in decoded.splitlines() if not row.startswith("#")]
    assert len(rows) == n and "#tb 0: 1/30" in decoded
    assert all(int(row[2]) == i and int(row[3]) == 1 for i, row in enumerate(rows))
    return [row[-1].strip() for row in rows]


def motion(hashes):
    repeats = [i for i in range(1, 5398) if hashes[i] == hashes[i - 1] and not 715 <= i <= 875]
    assert not repeats, repeats[:30]
    # A strip with no foreground must keep moving even when the cursor rests.
    for a, b in [(999, 1089), (5280, 5320)]:
        water = (1660, 725, 1910, 1050)
        assert mae(saved(a).crop(water), saved(b).crop(water)) > 0.1
    tip = (1533, 638, 1580, 690)
    assert mae(saved(5280).crop(tip), saved(5350).crop(tip)) < 4
    return {
        "duplicate_frames_outside_slate": repeats,
        "cursor_mae_after_stop": mae(saved(5280).crop(tip), saved(5350).crop(tip)),
    }


def audio_check():
    streams = probe(REVIEW)
    assert len(streams) == 2 and streams[1]["codec_name"] == "aac"
    assert int(streams[1]["duration_ts"]) == 8640000
    audio = json.loads((OUT / "audio.json").read_text())
    for name in ["music", "foley"]:
        path = OUT / (name + ".wav")
        assert sha(path) == audio[name]["sha256"]
        sp.run([*FF, "-i", path, "-f", "null", "-"], check=True)
    music = read(OUT / "music.wav", 5400)
    assert not music[: 870 * 1600].any() and not music[5280 * 1600 :].any()
    foley = read(OUT / "foley.wav", 5400)
    assert np.array_equal(foley[0], read(HUMAN / "water-tail.wav", 120)[0])
    assert foley[-48000:].any() and not foley[-1].any()
    raw = sp.check_output([*FF, "-i", REVIEW, "-map", "0:a", "-f", "f32le", "-"])
    decoded = np.frombuffer(raw, dtype="<f4").reshape(-1, 2)
    assert 8640000 <= len(decoded) < 8641024 and abs(decoded).max() < 1
    return {"aac_samples_with_padding": len(decoded), "peak": float(abs(decoded).max())}


def seam():
    last = still(HUMAN / "master.mp4", 11519)
    first = saved(0)
    save(last, -1)
    sheet([-1, 0], 2, "join", 820)

    # Average along each projected ellipse. This rejects noise from the
    # turbulent highlights, boat and shore away from the three actual crests.
    def peaks(im, outer):
        grey = np.asarray(im.convert("L"))
        angle = np.linspace(0, 2 * np.pi, 1440)
        result = []
        for i in range(3):
            expected = outer - i * 32
            rr = np.arange(expected - 12, expected + 12, 0.25)[:, None]
            y = np.rint(670 + 0.30 * rr * np.sin(angle)).astype(int)
            x = np.rint(960 + rr * np.cos(angle)).astype(int)
            light = grey[y, x].mean(axis=1)
            peak = float(rr[light.argmax(), 0])
            assert abs(peak - expected) < 6, (peak, expected)
            result.append(round(peak, 2))
        return result

    return {"human_11519": peaks(last, 466.7), "river_0": peaks(first, 468)}


def sources():
    claims = {r["id"]: r for r in json.loads((ROOT.parent / "content/claims.json").read_text())["claims"]}
    assert claims["c-028"]["value"][-1] == 165600000
    assert (
        claims["c-031"]["status"] == "rejected" and "澎湃号" in claims["c-031"]["rejection_reason"]
    )
    rejected = {r.get("reference_id") for r in claims.values() if r.get("status") == "rejected"}
    assert not rejected.intersection(dict(references()))
    lines = delta()
    assert "- " in lines[1] and ",180," in lines[1] and "+ " in lines[2] and ",360," in lines[2]
    return {"source_table": len(references()), "diff": lines}


def plate_check():
    plate = PLATE / "jiangyue.mp4"
    loop = PLATE / "loop.mp4"

    # Raw YUV checksums protect the first 480 frames from an accidental
    # second encode. Also verify the loop is the same take as the wide shot.
    def yuv(path, count):
        return (
            sp.check_output(
                [
                    *FF,
                    "-i",
                    path,
                    "-an",
                    "-frames:v",
                    str(count),
                    "-threads",
                    "1",
                    "-f",
                    "framehash",
                    "-",
                ]
            )
            .decode()
            .splitlines()[-count:]
        )

    original = yuv(plate, 720)
    assert original[:480] == yuv(MASTER, 480)
    assert [s.split(",")[-1] for s in original[480:]] == [s.split(",")[-1] for s in yuv(loop, 240)]
    seam = mae(still(loop, 239), still(loop, 0))
    assert 0 < seam < 8, seam
    comparison = {}
    if not ASSEMBLY:
        hashes = json.loads((OUT / "shore.json").read_text())
        with RGB.open("rb") as source:
            for i in (0, 59, 120, 179, 239):
                source.seek(1920 * 1080 * 3 * i)
                frame = Image.frombytes("RGB", SIZE, source.read(1920 * 1080 * 3))
                comparison[i] = mae(frame, still(loop, i))
                assert comparison[i] < 4, (i, comparison[i])
        assert len(hashes) == 240
    return dict(copied_yuv=480, matching_loop=240, seam_mae=seam, png_to_loop_mae=comparison)


def verify():
    report = {"evidence": sources()}
    report["colors"] = {}
    for path in [
        PLATE / "jiangyue.mp4",
        PLATE / "loop.mp4",
        PARTS / "river.mp4",
        PARTS / "poem.mp4",
        MASTER,
        REVIEW,
    ]:
        stream = probe(path)[0]
        colors = [stream.get(field) for field in COLOR_FIELDS]
        if not ASSEMBLY:
            assert colors == ["bt709"] * 3, (path, colors)
        report["colors"][path.name] = colors
    for path in [MASTER, REVIEW]:
        with render_lock():
            print("Decode", path.name, flush=True)
            hashes = decode(path, 5400)
            if path == MASTER:
                picture = hashes
            else:
                assert picture == hashes
    with render_lock():
        report["river"] = plate_check()
    for start in range(0, len(LANDMARKS), 12):
        with render_lock():
            for f in LANDMARKS[start : start + 12]:
                save(still(MASTER, f), f)
    with render_lock():
        report["orca"] = screen_check()
        report["motion"] = motion(picture)
        for f in [719, 720, 749, 869, 870, 5399]:
            # H.264 may differ by a code value at either end of a fade.
            assert np.asarray(saved(f)).max() <= 2, f
        assert saved(800).getbbox()
        for f in [0, 479, 480, 701]:
            error = mae(saved(f), still(PLATE / "jiangyue.mp4", f))
            assert error < 3, (f, error)
        report["rings"] = seam()
    with render_lock():
        sheet(
            [
                0,
                140,
                320,
                480,
                512,
                540,
                550,
                599,
                645,
                695,
                703,
                720,
                800,
                891,
                999,
                1190,
                1430,
                1692,
                2089,
                2295,
                2690,
                2975,
                3258,
                3586,
                3890,
                4218,
                4491,
                4800,
                5065,
                5160,
                5280,
                5399,
            ],
            4,
            "proof",
        )
        sheet([999, 1190, 1355, 1430], 2, "workspace", 780)
        sheet([480, 512, 530, 550, 599, 645, 695, 703], 2, "ink", 675)
        sheet([5160, 5220, 5280, 5350], 2, "author-frames", 760)
        report["review_audio"] = audio_check()
        report["sha256"] = {
            p.name: sha(p)
            for p in [
                MASTER,
                REVIEW,
                OUT / "master.srt",
                OUT / "music.wav",
                OUT / "foley.wav",
                FRAMES / "f0999.png",
                FRAMES / "f5280.png",
            ]
        }
    report["frames"] = len(picture)
    result = json.dumps(report, indent=2, ensure_ascii=False)
    (DEST / "verified.json").write_text(result)
    print(result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--screen", action="store_true")
    if parser.parse_args().screen:
        with render_lock():
            for f in SCREEN_FRAMES:
                save(still(PARTS / "orca.mp4", f - 960), f)
            print(screen_check())
            sheet([999, 1190, 1355, 1430], 2, "workspace", 780)
    else:
        verify()
