from pathlib import Path
import os, sys, json, hashlib, subprocess as sp, fcntl
from contextlib import contextmanager

out = Path("out/v8")
work = out / "work"
work.mkdir(exist_ok=True, parents=True)
base = Path("out/v7/news.mp4")
upstream = Path("../../../v3-swarm/v3/swarm/v7/out/picture-aligned.mp4")
length = 7898
entry = 2169
# These edges are local GOPs of the supplied V7 reel. The named insert and
# the mathematical stack retain the approved cuts. The ashes stay full frame.
edges = [
    0,
    480,
    1200,
    1740,
    2280,
    2760,
    3240,
    3810,
    4500,
    4820,
    5406,
    5708,
    6053,
    6578,
    7298,
    7898,
]
copy_starts = {5708, 7298}
ff = [
    "ffmpeg",
    "-v",
    "error",
    "-xerror",
    "-y",
    "-threads",
    "2",
    "-filter_threads",
    "1",
    "-filter_complex_threads",
    "1",
]
node_env = dict(os.environ, DISABLE_SYSTEM_FONTS_LOAD="1")


@contextmanager
def lock():
    with open("/tmp/rsrm-121-render.lock", "a") as stream:
        fcntl.flock(stream, fcntl.LOCK_EX)
        yield


def digest(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def verify(path, n):
    (stream,) = json.loads(
        sp.check_output(
            ["ffprobe", "-v", "error", "-show_streams", "-of", "json", path]
        )
    )["streams"]
    assert [
        stream[k]
        for k in (
            "width",
            "height",
            "avg_frame_rate",
            "time_base",
            "color_space",
            "nb_frames",
        )
    ] == [1920, 1080, "30/1", "1/30000", "bt709", str(n)], path
    assert float(stream["start_time"]) == 0


def encode(path, a, b):
    tmp = path.with_suffix(".part.mp4")
    if a in copy_starts:
        with lock():
            sp.run(
                ff
                + [
                    "-ss",
                    str((a + 364) / 30),
                    "-i",
                    base,
                    "-map",
                    "0:v",
                    "-c:v",
                    "copy",
                    "-frames:v",
                    str(b - a),
                    tmp,
                ],
                check=True,
            )
    else:
        args = [
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgba",
            "-framerate",
            "30",
            "-s",
            "1920x1080",
            "-i",
            "-",
            "-vf",
            "scale=1920:1080:out_color_matrix=bt709:out_range=tv,format=yuv420p",
            "-an",
            "-c:v",
            "libx264",
            "-threads:v",
            "3",
            "-colorspace",
            "bt709",
            "-color_primaries",
            "bt709",
            "-color_trc",
            "bt709",
            "-g",
            "120",
            "-preset",
            "veryfast",
            "-crf",
            "15",
            "-video_track_timescale",
            "30000",
            tmp,
        ]
        with lock(), sp.Popen(ff + args, stdin=sp.PIPE) as enc:
            for f in range(a, b, 67):
                sp.run(
                    ["node", "v8/render.mjs", str(f), str(min(b, f + 67))],
                    stdout=enc.stdin,
                    env=node_env,
                    check=True,
                )
            enc.stdin.close()
            if enc.wait():
                raise RuntimeError(path)
    verify(tmp, b - a)
    tmp.replace(path)


def build(keep):
    assert (
        digest(base)
        == "570d7c656d7f3bde291c4c44e4e76a8c6a33935a1cd9e2be5ded02247b0aed61"
    )
    if not keep or 0 in keep:
        with lock():
            sp.run(
                ff
                + [
                    "-ss",
                    str(1139 / 30),
                    "-i",
                    upstream,
                    "-frames:v",
                    "1",
                    "-threads:v",
                    "1",
                    work / "first.png",
                ],
                check=True,
            )
    if not keep or 6053 in keep:
        with lock():
            sp.run(
                ff
                + [
                    "-ss",
                    str(6416 / 30),
                    "-i",
                    base,
                    "-frames:v",
                    "1",
                    "-threads:v",
                    "1",
                    work / "orbit.png",
                ],
                check=True,
            )
    order = []
    for a, b in zip(edges, edges[1:]):
        path = work / f"{a}.mp4"
        if not keep or a in keep:
            print(a, b, flush=True)
            encode(path, a, b)
        order.append(f"file '{path.name}'\nduration {(b-a)/30:.9f}\n")
    if keep and not all((work / f"{i}.mp4").exists() for i in edges[:-1]):
        return
    (work / "order.txt").write_text("".join(order))
    with lock():
        sp.run(
            ff
            + [
                "-f",
                "concat",
                "-safe",
                "0",
                "-i",
                work / "order.txt",
                "-c:v",
                "copy",
                "-an",
                "-movflags",
                "+faststart",
                work / "news.mp4",
            ],
            check=True,
        )
    verify(work / "news.mp4", length)
    (work / "news.mp4").replace(out / "news.mp4")


if __name__ == "__main__":
    build(set(map(int, sys.argv[1:])))
