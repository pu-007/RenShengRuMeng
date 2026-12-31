"""Run from this directory. Render or verify one take per invocation."""

from pathlib import Path
import subprocess as sp
import json, hashlib, sys, fcntl
from contextlib import contextmanager

out = Path("out")
count = {"opening": 53, "climax": 240}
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


def verify_idr(src):
    # Inspect length-prefixed AVC NALs as a keyframe flag alone does not prove IDR.
    packets = json.loads(
        sp.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_packets",
                "-show_entries",
                "packet=pts,flags,pos,size",
                "-of",
                "json",
                src,
            ]
        )
    )["packets"]
    assert sorted(p["pts"] for p in packets[:168]) == list(range(0, 168000, 1000))
    cut = packets[168]
    assert cut["pts"] == 168000 and "K" in cut["flags"]
    with src.open("rb") as data:
        data.seek(int(cut["pos"]))
        packet = data.read(int(cut["size"]))
    units = []
    while packet:
        size = int.from_bytes(packet[:4], "big")
        assert 0 < size <= len(packet) - 4
        units.append(packet[4] & 31)
        packet = packet[size + 4 :]
    assert 5 in units
    return units


def encode(name, regrade=True):
    first = 240 if name == "opening" else 0
    folder = "graded"
    if regrade:
        for start in range(first, first + count[name], 30):
            assemble(start, min(first + count[name], start + 30))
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
                "-force_key_frames",
                "expr:eq(n,168)",
                "-forced-idr",
                "1",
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
        assert stream["avg_frame_rate"] == "30/1" and int(stream["nb_frames"]) == count[name]
        sp.run([*ffmpeg, "-i", temp, "-map", "0", "-f", "null", "-"], check=True)
        if name == "climax":
            verify_idr(temp)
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
