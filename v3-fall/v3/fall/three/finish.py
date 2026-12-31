"""Run from this directory. Render or verify one take per invocation."""

from pathlib import Path
import subprocess as sp
import os, json, hashlib, sys, fcntl
from contextlib import contextmanager

out = Path("out")
count = {"opening": 53, "clean": 240, "climax": 240}
press = Path(os.environ.get("PRESS_DIR", "../../../../v2-human/v3/human/press/out"))
ffmpeg = [
    "ffmpeg",
    "-nostdin",
    "-y",
    "-v",
    "error",
    "-xerror",
    "-threads",
    "2",
    "-filter_threads",
    "1",
]


@contextmanager
def exclusive():
    with Path("/tmp/rsrm-121-render.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        yield


def assemble(first, last):
    if last > 206:
        with exclusive():
            sp.run(
                [
                    *ffmpeg,
                    "-i",
                    press / "master.mp4",
                    "-frames:v",
                    "1",
                    "-threads",
                    "1",
                    out / "press.png",
                ],
                check=True,
            )
    for start in range(first, last, 24):
        with exclusive():
            frames = list(map(str, range(start, min(start + 24, last))))
            sp.run(["node", "composite.mjs", "final", "edited", *frames], check=True)
            print("Printed", frames[0], frames[-1], flush=True)


def encode(name):
    first = 70 if name == "opening" else 0
    folder = "final" if name == "clean" else "edited"
    temp = out / (name + ".part.mp4")
    with exclusive():
        sp.run(
            [
                *ffmpeg,
                "-framerate",
                "30",
                "-start_number",
                str(first),
                "-start_number_range",
                "1",
                "-i",
                out / folder / "f%03d.png",
                "-frames:v",
                str(count[name]),
                "-an",
                "-vf",
                "scale=out_color_matrix=bt709,format=yuv420p",
                "-c:v",
                "libx264",
                "-threads",
                "3",
                "-preset",
                "veryfast",
                "-crf",
                "14",
                "-g",
                "60",
                "-color_primaries",
                "bt709",
                "-colorspace",
                "bt709",
                "-color_trc",
                "bt709",
                "-movflags",
                "+faststart",
                temp,
            ],
            check=True,
        )
    with exclusive():
        data = json.loads(
            sp.check_output(["ffprobe", "-v", "error", "-of", "json", "-show_streams", temp])
        )
        (stream,) = data["streams"]
        assert stream["codec_name"] == "h264" and stream["pix_fmt"] == "yuv420p"
        assert stream["width"] == 1920 and stream["height"] == 1080
        assert stream["avg_frame_rate"] == "30/1" and int(stream["nb_frames"]) == count[name]
        sp.run([*ffmpeg, "-i", temp, "-map", "0", "-f", "null", "-"], check=True)
        digest = hashlib.sha256(temp.read_bytes()).hexdigest()
        print(
            name, stream["nb_frames"], stream["duration"], temp.stat().st_size, digest, flush=True
        )
        temp.replace(out / (name + ".mp4"))


if __name__ == "__main__":
    if sys.argv[1] == "assemble":
        assemble(*map(int, sys.argv[2:]))
    else:
        for take in sys.argv[1:]:
            encode(take)
