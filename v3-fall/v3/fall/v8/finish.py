"""Composite and encode only the nine-second opening."""

from pathlib import Path
import subprocess as sp
import json, hashlib, sys, fcntl
from contextlib import contextmanager

out = Path("out")
count = 270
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
    with exclusive():
        sp.run(["node", "grade.mjs", str(first), str(last)], check=True)


def encode(regrade=True):
    first = 0
    folder = "graded"
    if regrade:
        for start in range(first, first + count, 30):
            assemble(start, min(first + count, start + 30))
    temp = out / "opening.part.mp4"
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
                str(count),
                "-an",
                "-vf",
                "scale=out_color_matrix=bt709,format=yuv420p,"
                "setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=limited",
                "-c:v",
                "libx264",
                "-threads",
                "3",
                "-preset",
                "veryfast",
                "-crf",
                "10",
                "-x264-params",
                "open-gop=0:colorprim=bt709:transfer=bt709:colormatrix=bt709",
                "-video_track_timescale",
                "30000",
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
        assert all(
            stream[k] == "bt709" for k in ("color_space", "color_primaries", "color_transfer")
        )
        assert stream["codec_name"] == "h264" and stream["pix_fmt"] == "yuv420p"
        assert stream["width"] == 1920 and stream["height"] == 1080
        assert stream["avg_frame_rate"] == "30/1" and int(stream["nb_frames"]) == count
        sp.run([*ffmpeg, "-i", temp, "-map", "0", "-f", "null", "-"], check=True)
        digest = hashlib.sha256(temp.read_bytes()).hexdigest()
        print(
            "opening",
            stream["nb_frames"],
            stream["duration"],
            temp.stat().st_size,
            digest,
            flush=True,
        )
        temp.replace(out / "opening.mp4")


def review(name, video_options):
    """Pair the silent master with the dry mix for viewing."""
    with exclusive():
        tmp = out / f"{name}.part.mp4"
        sp.run(
            [
                *ffmpeg,
                "-i",
                out / "opening.mp4",
                "-i",
                out / "opening.wav",
                "-map",
                "0:v",
                "-map",
                "1:a",
                *video_options,
                "-c:a",
                "aac",
                "-b:a",
                "192k",
                "-movflags",
                "+faststart",
                tmp,
            ],
            check=True,
        )
        sp.run([*ffmpeg, "-i", tmp, "-map", "0", "-f", "null", "-"], check=True)
        tmp.replace(out / f"{name}.mp4")


if __name__ == "__main__":
    if "--review" in sys.argv:
        review("review", ["-c:v", "copy"])
        review(
            "small",
            [
                "-vf",
                "scale=480:270:flags=lanczos",
                "-c:v",
                "libx264",
                "-threads",
                "2",
                "-crf",
                "13",
                "-pix_fmt",
                "yuv420p",
            ],
        )
    else:
        encode(regrade="--encode-only" not in sys.argv)
