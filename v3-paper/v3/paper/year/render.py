"""Encode a month at a time. Keep Skia buffers bounded."""

import fcntl
import json
import os
from pathlib import Path
import subprocess as sp
import sys

out = Path("out/year")
out.mkdir(parents=True, exist_ok=True)
os.environ.update(
    OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", DISABLE_SYSTEM_FONTS_LOAD="1"
)
plan = json.loads(Path("year/plan.json").read_text())
ff = ["ffmpeg", "-y", "-v", "error", "-xerror", "-threads", "1", "-filter_threads", "1"]


def month(name, count):
    dest = out / (name + ".mp4")
    tmp = dest.with_suffix(".part.mp4")
    args = [
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgba",
        "-s",
        "1920x1080",
        "-framerate",
        "30",
        "-i",
        "-",
        "-c:v",
        "libx264",
        "-threads:v",
        "2",
        "-crf",
        "16",
        "-preset",
        "veryfast",
        "-pix_fmt",
        "yuv420p",
        tmp,
    ]
    with sp.Popen(ff + args, stdin=sp.PIPE) as encoder:
        for i in range(0, count, 60):
            stop = min(i + 60, count)
            if name == "feb":
                script = ["node", "edition.mjs"]
            else:
                script = ["node", "year/run.mjs", name, str(i), str(stop), "1"]
            sp.run(
                script,
                check=True,
                stdout=encoder.stdin,
                env=dict(
                    os.environ, PAPER_YEAR="1", START_FRAME=str(i), STOP_FRAME=str(stop)
                ),
            )
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError(name)
    check = sp.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "stream=nb_frames",
            "-of",
            "csv=p=0",
            tmp,
        ]
    )
    assert int(check) == count, check
    tmp.replace(dest)
    print(name, count, dest.stat().st_size, flush=True)


for name, duration, *_ in plan["months"]:
    if len(sys.argv) == 1 or name in sys.argv[1:]:
        with open("/tmp/rsrm-121-render.lock", "a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            month(name, round(duration * 30))
