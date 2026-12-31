"""From v3/paper, render an independent December replacement under the shared lock."""

import fcntl
import os
from pathlib import Path
import subprocess as sp

out = Path("out/math/v2")
out.mkdir(parents=True, exist_ok=True)
ff = ["ffmpeg", "-y", "-v", "error", "-xerror", "-threads", "1", "-filter_threads", "1"]
with open("/tmp/rsrm-121-render.lock", "a") as lock:
    fcntl.flock(lock, fcntl.LOCK_EX)
    temp = out / "insert.part.mp4"
    encode = ff + [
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
        temp,
    ]
    with sp.Popen(encode, stdin=sp.PIPE) as encoder:
        for start in range(0, 930, 60):
            sp.run(
                ["node", "math/render.mjs", str(start), str(min(start + 60, 930))],
                stdout=encoder.stdin,
                check=True,
                env=dict(os.environ, DISABLE_SYSTEM_FONTS_LOAD="1"),
            )
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError("Video encoder failed")
    count = sp.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-count_frames",
            "-show_entries",
            "stream=nb_read_frames",
            "-of",
            "csv=p=0",
            temp,
        ]
    )
    assert int(count) == 930
    temp.replace(out / "insert.mp4")
