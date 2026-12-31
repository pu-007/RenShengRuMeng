"""Run from v3/paper. Closed GOP splices. Preview is always cut on the full film clock."""

import sys
from pathlib import Path
import subprocess as sp
import json

sys.path.insert(0, str(Path("v9").resolve()))
from build import ff, lock, metadata, verify, digest, node_env, entry, length

out = Path("out/v10")
work = out / "work"
work.mkdir(exist_ok=True, parents=True)
base = Path("out/v9/bsd/news.mp4")
full = Path("../../../v2-rough-cut/v9/delivery-B/人生如梦-V9-1080p.mp4")
color = [
    "-color_primaries",
    "bt709",
    "-color_trc",
    "bt709",
    "-colorspace",
    "bt709",
    "-video_track_timescale",
    "30000",
]
x264 = [
    "-an",
    "-c:v",
    "libx264",
    "-threads:v",
    "4",
    "-preset",
    "fast",
    "-crf",
    "12",
    "-g",
    "120",
    "-x264-params",
    "open-gop=0:scenecut=0",
    *color,
]


def encode(a, b, draw):
    target = work / f"{a}.mp4"
    temp = target.with_suffix(".part.mp4")
    print("render" if draw else "copy", a, b, flush=True)
    if draw:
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
            *x264,
            temp,
        ]
        with lock(), sp.Popen(ff + args, stdin=sp.PIPE) as enc:
            for f in range(a, b, 58):
                sp.run(
                    ["node", "v10/render.mjs", str(f), str(min(b, f + 58))],
                    env=node_env,
                    stdout=enc.stdin,
                    check=True,
                )
            enc.stdin.close()
            if enc.wait():
                raise RuntimeError(target)
    else:
        with lock():
            sp.run(
                ff
                + [
                    "-ss",
                    str(a / 30),
                    "-i",
                    base,
                    "-map",
                    "0:v",
                    "-c:v",
                    "copy",
                    "-bsf:v",
                    metadata,
                    "-frames:v",
                    str(b - a),
                    temp,
                ],
                check=True,
            )
    verify(temp, b - a)
    temp.replace(target)


def assemble(windows, dest, keep=False):
    idrs = json.loads(
        sp.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_entries",
                "packet=pts,flags",
                "-of",
                "json",
                base,
            ]
        )
    )["packets"]
    cuts = {p["pts"] // 1000 for p in idrs if "K" in p["flags"]}
    order = []
    edges = sorted({0, length, *[v for w in windows for v in w]})
    for a, b in zip(edges, edges[1:]):
        assert a in cuts
        draw = (a, b) in windows
        if not (keep and draw and (work / f"{a}.mp4").exists()):
            encode(a, b, draw)
        order.append(f"file '{a}.mp4'\nduration {(b-a)/30:.9f}\n")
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
                "-an",
                "-c:v",
                "copy",
                "-bsf:v",
                metadata,
                *color,
                "-movflags",
                "+faststart",
                work / "merged.mp4",
            ],
            check=True,
        )
    verify(work / "merged.mp4", length)
    (work / "merged.mp4").replace(dest)


windows = [
    (360, 480),
    (480, 600),
    (720, 960),
    (960, 1200),
    (1200, 1320),
    (1320, 1560),
    (1680, 1740),
    (1740, 1860),
    (1940, 2060),
    (2060, 2180),
    (2180, 2300),
    (2300, 2420),
    (2660, 2760),
    (2760, 2880),
    (3120, 3240),
    (3240, 3360),
    (3720, 3810),
    (3810, 3930),
    (4410, 4500),
    (4500, 4620),
    (5180, 5300),
    (5300, 5406),
    (5406, 5526),
    (5766, 5948),
    (6053, 6173),
    (6173, 6293),
    (6293, 6413),
    (6533, 6578),
    (6578, 6698),
]


def plates():
    with lock():
        sp.run(
            ff
            + [
                "-ss",
                str(5841 / 30),
                "-i",
                base,
                "-frames:v",
                "107",
                "-start_number",
                "5841",
                "-compression_level",
                "1",
                work / "plate-%d.png",
            ],
            check=True,
        )


def preview():
    temp = work / "pre.mp4"
    assemble([(5766, 5948)], temp)
    with lock():
        sp.run(
            ff
            + [
                "-ss",
                "172.7",
                "-i",
                temp,
                "-frames:v",
                "1050",
                *x264,
                work / "names.mp4",
            ],
            check=True,
        )
    verify(work / "names.mp4", 1050)
    (work / "names.mp4").replace(out / "names.mp4")


if __name__ == "__main__":
    assert (
        digest(base)
        == "51ebb77df8470595caeb6614b93630c53ab21437c1ec3f263ed21f1476c37074"
    )
    if "resume" not in sys.argv:
        plates()
    if "preview" in sys.argv:
        preview()
    else:
        assemble(windows, out / "news.mp4", "resume" in sys.argv)
