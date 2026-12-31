"""Render one scene per lock, then concatenate without another video encode."""

import argparse
import csv
import hashlib
import io
from pathlib import Path
import os
import json
import subprocess as sp
import time
from PIL import Image
from art import compose, SCENES
from assets import (
    HERE,
    OUT,
    DELIVERY,
    RIVER,
    SIZE,
    render_lock,
    proof_stills,
    sha,
    SCREEN,
    HERO,
    PAIR,
    EVIDENCE,
    SEAT,
    OLD,
    RETAKE,
    ROOT,
)

EDITOR_IN = 23241
ASSEMBLY = os.environ.get("CREDITS_ASSEMBLY") == "1"
PLATE = DELIVERY if ASSEMBLY else RIVER / "master"
DEST = OUT / "assembly" if ASSEMBLY else OUT
DEST.mkdir(exist_ok=True)
PARTS = OUT / ("parts" if ASSEMBLY else "shore-parts")
PNG = Path(os.environ.get("RIVER_PNG", "/mnt/c/rsrm-render/finale/v6shore"))
RGB = OUT / "shore.rgb"
PARTS.mkdir(exist_ok=True)
FF = ["ffmpeg", "-y", "-nostdin", "-v", "error", "-xerror", "-filter_threads", "1", "-threads", "1"]
COLOR_FIELDS = ("color_space", "color_transfer", "color_primaries")
BT709 = "setparams=range=limited:colorspace=bt709:color_trc=bt709:color_primaries=bt709"


def stamp(f):
    seconds, ms = divmod(round(f * 1000 / 30), 1000)
    minutes, s = divmod(seconds, 60)
    return f"00:{minutes:02}:{s:02},{ms:03}"


def score():
    cuts = []
    cues = []
    for line in (HERE / "score.txt").read_text().splitlines():
        if not line or line.startswith("#"):
            continue
        values = line.split(maxsplit=2)
        if len(values) == 2:
            start = int(values[0])
            cuts.append((start, values[1]))
        else:
            a, b, words = values
            cues.append((start + int(a), start + int(b), words))
    assert cuts[0] == (0, "river") and cuts[-1] == (5400, "end")
    assert [key for _, key in cuts[3:-1]] == list(SCENES)
    with (OUT / "master.srt").open("w") as f:
        prev = 1470
        for i, (a, b, words) in enumerate(cues, 1):
            assert (
                prev <= a < b <= 5100
                and b - a >= 42
                and len(words) <= 18
                and len(words) * 30 / (b - a) <= 6
            )
            assert all(ch.isalnum() or ch.isspace() for ch in words)
            print(i, stamp(a) + " --> " + stamp(b), words, "", sep=chr(10), file=f)
            prev = b
    scenes = {key: (a, b) for (a, key), (b, _) in zip(cuts, cuts[1:])}
    with (OUT / "cuts.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(
            [
                "scene",
                "in",
                "out_exclusive",
                "start",
                "film_in",
                "film_out",
                "film_start",
                "source",
                "source_in",
            ]
        )
        for key, (a, b) in scenes.items():
            src, offset = source(a)
            w.writerow(
                [
                    key,
                    a,
                    b,
                    stamp(a),
                    EDITOR_IN + a,
                    EDITOR_IN + b,
                    stamp(EDITOR_IN + a),
                    src.name if src else "black",
                    offset,
                ]
            )
    return scenes


def source(a):
    if a < 480:
        return PLATE / "jiangyue.mp4", a
    if a < 720:
        return (PLATE / "loop.mp4", a - 480) if ASSEMBLY else (RGB, a - 480)
    if a < 870:
        return None, 0
    return (PLATE / "loop.mp4" if ASSEMBLY else RGB), (a - 870) % 240


def probe(path):
    return json.loads(
        sp.check_output(["ffprobe", "-v", "error", "-show_streams", "-of", "json", path])
    )["streams"]


def check_picture(path, frames, size=SIZE):
    stream = probe(path)[0]
    assert (stream["width"], stream["height"]) == size
    if not ASSEMBLY:
        assert all(stream.get(k) == "bt709" for k in COLOR_FIELDS), (
            path,
            [stream.get(k) for k in COLOR_FIELDS],
        )
    assert (
        stream["avg_frame_rate"] == "30/1"
        and int(stream["nb_frames"]) == frames
        and float(stream["start_time"]) == 0
    ), path
    return stream


def cache_loop():
    # Scan the source PNGs once and retain the exact RGB bytes locally.
    listing = PLATE / "loop.sha256"
    assert sha(listing) == "9ff296ece15501da8f2dbf9ed139edebb11040775668372e50d56f1613690389"
    digests = {
        name: digest for digest, name in (row.split() for row in listing.read_text().splitlines())
    }
    temp = RGB.with_suffix(".part.rgb")
    manifest = {}
    with temp.open("wb") as cache:
        for start in range(480, 720, 120):
            with render_lock():
                for f in range(start, start + 120):
                    path = PNG / f"f{f:04}.png"
                    data = path.read_bytes()
                    assert hashlib.sha256(data).hexdigest() == digests[path.name], path
                    with Image.open(io.BytesIO(data)) as im:
                        assert im.size == SIZE, path
                        raw = im.convert("RGB").tobytes()
                    cache.write(raw)
                    manifest[f] = hashlib.sha256(raw).hexdigest()
    assert len(set(manifest.values())) == 240
    temp.replace(RGB)
    (OUT / "shore.json").write_text(json.dumps(manifest, indent=2))


def copy_river(src, temp):
    stream = check_picture(src, 720)
    assert stream["color_space"] == "bt709" and stream["pix_fmt"] == "yuv420p"
    sp.run(
        [
            *FF,
            "-i",
            src,
            "-map",
            "0:v",
            "-frames:v",
            "480",
            "-c:v",
            "copy",
            "-video_track_timescale",
            "30000",
            temp,
        ],
        check=True,
    )
    check_picture(temp, 480)


def encode(key, a, b):
    src, phase = source(a)
    count = b - a
    target = PARTS / (key + ".mp4")
    temp = target.with_suffix(".tmp.mp4")
    if key == "river":
        copy_river(src, temp)
        temp.replace(target)
        return
    if src and ASSEMBLY:
        check_picture(src, 240)
        decoder = sp.Popen(
            [
                *FF,
                "-stream_loop",
                "-1",
                "-i",
                src,
                "-vf",
                f"trim=start_frame={phase},scale=in_color_matrix=bt709",
                "-frames:v",
                str(count),
                "-threads",
                "1",
                "-pix_fmt",
                "rgb24",
                "-f",
                "rawvideo",
                "-",
            ],
            stdout=sp.PIPE,
        )
        reader = decoder.stdout
    elif src:
        reader = src.open("rb")
        reader.seek(phase * 1920 * 1080 * 3)
    enc = sp.Popen(
        [
            *FF,
            "-f",
            "rawvideo",
            "-s",
            "1920x1080",
            "-pix_fmt",
            "rgb24",
            "-r",
            "30",
            "-i",
            "-",
            "-vf",
            "scale=out_color_matrix=bt709:flags=lanczos,format=yuv420p,setsar=1," + BT709,
            "-pix_fmt",
            "yuv420p",
            "-colorspace",
            "bt709",
            "-color_trc",
            "bt709",
            "-color_primaries",
            "bt709",
            "-c:v",
            "libx264",
            "-threads",
            "2",
            "-g",
            "120",
            "-sc_threshold",
            "0",
            "-x264-params",
            "open-gop=0",
            "-preset",
            "veryfast",
            "-crf",
            "15" if ASSEMBLY else "10",
            "-video_track_timescale",
            "30000",
            temp,
        ],
        stdin=sp.PIPE,
    )
    try:
        for t in range(count):
            if src and not ASSEMBLY and (phase + t) % 240 == 0:
                reader.seek(0)
            frame = Image.frombytes("RGB", SIZE, reader.read(1920 * 1080 * 3)) if src else None
            enc.stdin.write(compose(frame, key, t, count).tobytes())
    finally:
        if src:
            reader.close()
        enc.stdin.close()
        rc = enc.wait()
        decoder_rc = decoder.wait() if src and ASSEMBLY else 0
    if rc or decoder_rc:
        raise RuntimeError(key)
    check_picture(temp, count)
    temp.replace(target)


def inputs():
    files = [
        SCREEN,
        HERO,
        PAIR,
        OLD,
        RETAKE,
        *EVIDENCE,
        ROOT / "content/references.json",
        *(SEAT / f"f{i:03}.png" for i in range(95, 108)),
        OUT / "orca-safe.png",
        OUT / "build.diff",
        PLATE / "jiangyue.mp4",
        PLATE / "loop.mp4",
    ]
    if not ASSEMBLY:
        files.append(OUT / "shore.json")
    return {p.name: sha(p) for p in files}


def assemble(scenes):
    for name, (a, b) in scenes.items():
        check_picture(PARTS / (name + ".mp4"), b - a)
    seq = PARTS / "order.txt"
    seq.write_text(
        "".join(f"file '{name}.mp4'\nduration {(b-a)/30:.9f}\n" for name, (a, b) in scenes.items())
    )
    master = DEST / "master.part.mp4"
    sp.run(
        [
            *FF,
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            seq,
            "-c:v",
            "copy",
            "-video_track_timescale",
            "30000",
            "-movflags",
            "+faststart",
            master,
        ],
        check=True,
    )
    check_picture(master, 5400)
    master.replace(DEST / "master.mp4")
    (DEST / "inputs.json").write_text(json.dumps(inputs(), indent=2, ensure_ascii=False))


def review():
    # The editor applies a separate gain curve on the feature. Here the two
    # stems are heard at their delivered levels plus a fixed 7 dB on zither.
    temp = DEST / "review.part.mp4"
    sp.run(
        [
            *FF,
            "-i",
            DEST / "master.mp4",
            "-i",
            OUT / "music.wav",
            "-i",
            OUT / "foley.wav",
            "-filter_complex_threads",
            "1",
            "-filter_complex",
            "[1:a]volume=7dB[m];[m][2:a]amix=inputs=2:normalize=0[a]",
            "-map",
            "0:v",
            "-map",
            "[a]",
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-movflags",
            "+faststart",
            temp,
        ],
        check=True,
    )
    check_picture(temp, 5400)
    temp.replace(DEST / "review.mp4")
    (DEST / "review.srt").write_bytes((OUT / "master.srt").read_bytes())


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "stage", choices=["score", "river", "credits", "finish", "all", *SCENES, "poem", "slate"]
    )
    stage = parser.parse_args().stage
    if not ASSEMBLY and stage in ("all", "credits"):
        cache_loop()
    scenes = score()
    for key, (a, b) in scenes.items():
        group = "river" if a < 480 else "credits"
        if stage not in (key, group, "all"):
            continue
        print("Queued", key, a, b, flush=True)
        with render_lock():
            clock = time.monotonic()
            if key == "redo":
                proof_stills()
            encode(key, a, b)
            print("Rendered", key, round(time.monotonic() - clock, 2), flush=True)
    if stage in ("finish", "all"):
        with render_lock():
            assemble(scenes)
        with render_lock():
            review()
