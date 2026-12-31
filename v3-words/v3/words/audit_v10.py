"""Cross-check delivery-B, display timing, closed GOPs and the playable proof."""

import csv
import hashlib
import json
import os
from pathlib import Path
import subprocess

import av
import numpy as np
from PIL import Image

out = Path("out/v10")
edit = Path("../../../v2-rough-cut")
delivery = Path(os.getenv("DELIVERY_B", edit / "v9/delivery-B/人生如梦-V9-1080p.mp4"))
with (edit / "v10/out/timeline.csv").open() as stream:
    timeline = {
        row["chapter"]: [int(row["in"]), int(row["out_exclusive"])]
        for row in csv.DictReader(stream)
    }
results = {}


def keyframes(path):
    with av.open(str(path)) as clip:
        for packet in clip.demux(video=0):
            if not packet.is_keyframe:
                continue
            data = memoryview(packet)
            offset = 0
            types = []
            while offset < len(data):
                length = int.from_bytes(data[offset : offset + 4], "big")
                types.append(data[offset + 4] & 31)
                offset += 4 + length
            assert offset == len(data) and 5 in types
            yield packet.pts // 1000


for reel in ["words", "questions"]:
    report = json.loads((out / f"{reel}.json").read_text())
    assert report["full"] == timeline[reel]
    keys = list(keyframes(out / f"{reel}.mp4"))
    assert keys == report["keyframes"]
    results[reel + "_IDR"] = keys
    with (out / f"{reel}.csv").open() as stream:
        for row in csv.DictReader(stream):
            assert (out / row["actual"]).exists()
            for field in ["point", "background", "wait", "press", "reset", "clear"]:
                if row[field]:
                    assert (out / f"{reel}-{int(row[field]):04}.jpg").exists()

with av.open(str(out / "compare.mp4")) as clip:
    clip.streams.video[0].thread_count = 2
    frames = samples = 0
    for frame in clip.decode():
        if isinstance(frame, av.VideoFrame):
            assert frame.pts == frames * 1000
            frames += 1
        else:
            samples += frame.samples
    assert frames == 450 and 720000 <= samples < 721024
    assert clip.streams.audio[0].duration == 720000
    results["comparison"] = dict(
        video_frames=frames, audio_duration_samples=720000, samples_with_padding=samples
    )


def reference(version, reel, number):
    base = timeline[reel][0] if version == 9 else 0
    path = delivery if version == 9 else Path(f"out/v{version}/{reel}.mp4")
    seconds, skip = divmod(base + number, 30)
    tag = "q" if reel == "questions" else ""
    target = out / f"ref-{version}-{tag}{number}.png"
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-xerror",
            "-y",
            "-threads",
            "2",
            "-ss",
            str(seconds),
            "-i",
            path,
            "-map",
            "0:v",
            "-filter_threads",
            "1",
            "-vf",
            f"select=eq(n\\,{skip})",
            "-frames:v",
            "1",
            "-threads",
            "1",
            target,
        ],
        check=True,
    )
    return target


for reel, versions, numbers, sheet in [
    ("words", [9, 8, 7, 6], [466, 519, 838, 1233], "reference.jpg"),
    ("questions", [9, 8, 7], [58], "reference-q.jpg"),
]:
    paths = {(v, n): reference(v, reel, n) for v in versions for n in numbers}
    for n in numbers:
        images = {
            v: np.asarray(Image.open(paths[v, n]), dtype=np.int16) for v in versions
        }
        assert np.array_equal(images[9], images[8])
        if n in (466, 519):
            assert np.array_equal(images[7], images[6])
        results[str(n) if reel == "words" else f"q{n}"] = {
            f"V9B_vs_V{v}_MAE": round(float(np.abs(images[9] - images[v]).mean()), 3)
            for v in (8, 7)
        }
    subprocess.run(
        [
            "magick",
            "montage",
            *paths.values(),
            "-tile",
            f"{len(numbers)}x{len(versions)}",
            "-geometry",
            "384x216+1+1" if reel == "words" else "480x270+1+1",
            out / sheet,
        ],
        check=True,
    )

for name in [
    "compare.mp4",
    "words.mp4",
    "questions.mp4",
    "words-foley.wav",
    "questions-foley.wav",
    "words.csv",
    "questions.csv",
    "swarm-real.jpg",
    "actors-real.jpg",
    "states-real.jpg",
    "dive-real.jpg",
    "joins.jpg",
]:
    with (out / name).open("rb") as stream:
        results[name] = hashlib.file_digest(stream, "sha256").hexdigest()
(out / "audit.json").write_text(json.dumps(results, indent=2) + "\n")
