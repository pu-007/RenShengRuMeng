"""Serial, atomic exports. Run in v3/paper after rendering and mixing."""

import fcntl
import json
import os
from pathlib import Path
import subprocess as sp
import sys

out = Path("out/year")
out.mkdir(exist_ok=True, parents=True)
words = Path(
    os.getenv("WORDS_MASTER", "../../../v3-words/v3/words/out/words-1080p.mp4")
).resolve()
swarm = Path(
    os.getenv("SWARM_MASTER", "../../../v3-swarm/v3/swarm/out/continuous/master.mp4")
).resolve()
master = out / "paper-1080p.mp4"
months = json.loads(Path("year/plan.json").read_text())["months"]
ff = [
    "ffmpeg",
    "-y",
    "-nostdin",
    "-v",
    "error",
    "-xerror",
    "-threads",
    "1",
    "-filter_threads",
    "1",
    "-filter_complex_threads",
    "1",
]


def export(file, args, small=False):
    tmp = file.with_suffix(".part" + file.suffix)
    with open("/tmp/rsrm-121-render.lock", "a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        sp.run(ff + args + [tmp], check=True)
        if small:
            assert tmp.stat().st_size < 50000000
        tmp.replace(file)
        print(file, file.stat().st_size, flush=True)


def review(name, start, length):
    export(
        out / (name + ".mp4"),
        ["-ss", str(start), "-i", master, "-t", str(length)] + encode,
        True,
    )


encode = [
    "-vf",
    "scale=1280:720:flags=lanczos",
    "-c:v",
    "libx264",
    "-threads:v",
    "2",
    "-preset",
    "veryfast",
    "-crf",
    "17",
    "-maxrate",
    "4300k",
    "-bufsize",
    "4300k",
    "-c:a",
    "aac",
    "-b:a",
    "192k",
    "-movflags",
    "+faststart",
]
if "edges" in sys.argv:
    export(out / "continuous.png", ["-ss", "37.966", "-i", swarm, "-frames:v", "1"])
    export(out / "words.png", ["-i", words, "-frames:v", "1"])
    sys.exit()
if "ashes" in sys.argv:
    # The two index snapshots, back-estimates, ARC and ashes precede the unmodified Words scene.
    export(
        out / "ashes-to-words.mp4",
        [
            "-ss", "10", "-i", out / "dec.mp4",
            "-ss", "246.4", "-i", out / "year.wav",
            "-threads", "1", "-i", words,
            "-filter_complex",
            "[0:v]trim=end_frame=870,setpts=PTS-STARTPTS[v0];"
            "[1:a]atrim=end_sample=1392000,asetpts=PTS-STARTPTS[a0];"
            "[2:v]trim=end_frame=210,setpts=PTS-STARTPTS[v1];"
            "[2:a]atrim=end_sample=336000,asetpts=PTS-STARTPTS[a1];"
            "[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a];[v]scale=1280:720:flags=lanczos[o]",
            "-map", "[o]", "-map", "[a]", *encode[2:],
        ],
        True,
    )
    times = [13.9, 19.2, 23.9, 28.7, 31.6, 32.63, 33.55, 34.65, 35.4, 36.31, 37.35, 38.2, 38.44, 38.7, 38.966]
    frames = "+".join(f"eq(n,{round(t * 30)})" for t in times)
    export(
        out / "ashes-frames.jpg",
        ["-i", out / "dec.mp4", "-vf", f"select='{frames}',scale=640:360:flags=lanczos,tile=3x5",
         "-frames:v", "1", "-q:v", "2"],
    )
if "sample" in sys.argv:
    export(
        out / "september.mp4",
        [
            "-i",
            out / "sep.mp4",
            "-ss",
            "160.4",
            "-i",
            out / "year.wav",
            "-t",
            "33",
            "-map",
            "0:v",
            "-map",
            "1:a",
            *encode,
        ],
        True,
    )
if "head" in sys.argv:
    export(
        out / "jan6-633.mp4",
        [
            "-i",
            out / "jan.mp4",
            "-i",
            out / "jan6-633.wav",
            "-map",
            "0:v",
            "-map",
            "1:a",
            "-t",
            "6",
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-crf",
            "17",
            "-threads:v",
            "2",
            "-c:a",
            "aac",
            "-b:a",
            "224k",
            "-movflags",
            "+faststart",
        ],
        True,
    )
if "master" in sys.argv:
    (out / "pictures.txt").write_text(
        "".join("file " + row[0] + ".mp4\n" for row in months)
    )
    export(
        master,
        [
            "-f",
            "concat",
            "-safe",
            "1",
            "-i",
            out / "pictures.txt",
            "-i",
            out / "year.wav",
            "-map",
            "0:v",
            "-map",
            "1:a",
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "224k",
            "-movflags",
            "+faststart",
        ],
    )
    review("harmonica", 38, 15)
if "march" in sys.argv or "review" in sys.argv:
    review("march", 55.4, 14)
if "march" in sys.argv:
    review("review-03-06", 55.4, 61)
if "review" in sys.argv:
    index = 0
    for stop in [2, 6, 8, 10, 12]:
        first = round(sum(m[1] for m in months[:index]), 1)
        length = round(sum(m[1] for m in months[index:stop]), 1)
        review(f"review-{index+1:02}-{stop:02}", first, length)
        index = stop
    # Decode video and audio within the same filter graph. Cut both sides exactly on frame boundaries.
    export(
        out / "to-words.mp4",
        [
            "-ss",
            "266.4",
            "-i",
            master,
            "-threads",
            "1",
            "-i",
            words,
            "-filter_complex",
            "[0:v]trim=end_frame=270,setpts=PTS-STARTPTS[v0];[0:a]atrim=end_sample=432000,asetpts=PTS-STARTPTS[a0];[1:v]trim=end_frame=570,setpts=PTS-STARTPTS[v1];[1:a]atrim=end_sample=912000,asetpts=PTS-STARTPTS[a1];[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a];[v]scale=1280:720:flags=lanczos[o]",
            "-map",
            "[o]",
            "-map",
            "[a]",
            *encode[2:],
        ],
        True,
    )
