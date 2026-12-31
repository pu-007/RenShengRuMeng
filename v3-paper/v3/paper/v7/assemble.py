"""Run from v3/paper. Keep complete V6 GOPs outside the four inserts."""

import os
import sys
import subprocess as sp
from pathlib import Path

sys.path.insert(0, str(Path("v6").resolve()))
from build import ff, digest, render_lock, probe, length

score_file = Path(
    os.environ.get("NEWS_SCORE", "../../../v2-rough-cut/v7/work/news-score.wav")
)
out = Path("out/v7")
work = out / "work"
work.mkdir(parents=True, exist_ok=True)
base = Path("out/v6/news.mp4")
edits = [(211, 480), (1605, 1725), (5952, 6072), (7662, 8022)]
node_env = dict(os.environ, DISABLE_SYSTEM_FONTS_LOAD="1")


def prepare():
    with render_lock():
        with sp.Popen(
            ["node", "portraits/actors.mjs", "1"], env=node_env, stdout=sp.PIPE
        ) as actor:
            sp.run(
                ff
                + [
                    "-f",
                    "image2pipe",
                    "-vcodec",
                    "png",
                    "-i",
                    "-",
                    "-c:v",
                    "copy",
                    "-start_number",
                    "375",
                    work / "kimi-%d.png",
                ],
                stdin=actor.stdout,
                check=True,
            )
            assert actor.wait() == 0
    with render_lock():
        sp.run(
            ff
            + [
                "-ss",
                str(1605 / 30),
                "-i",
                base,
                "-vf",
                "crop=1760:990:80:0,scale=1920:1080:in_color_matrix=bt709",
                "-frames:v",
                "9",
                "-threads:v",
                "1",
                "-start_number",
                "1605",
                work / "seal-%d.png",
            ],
            check=True,
        )


def encode(path, a, b):
    width = 1632 if a >= 7662 else 1760
    h = width * 9 // 16
    overlay = (
        f"[0:v]scale={width}:{h}:flags=lanczos:out_color_matrix=bt709:out_range=tv,format=yuv420p[page];"
        "[1:v]scale=1920:1080:out_color_matrix=bt709:out_range=tv,format=yuv420p[margin];"
        f"[margin][page]overlay={(1920-width)//2}:0:shortest=1,setsar=1,settb=1/30,setpts=N"
    )
    options = [
        "-an",
        "-c:v",
        "libx264",
        "-threads:v",
        "2",
        "-pix_fmt",
        "yuv420p",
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
        path,
    ]
    if a == 480:
        # The first keyframe following the end of January is f569.
        with render_lock():
            sp.run(
                ff + ["-ss", "16", "-i", base, "-frames:v", str(b - a)] + options,
                check=True,
            )
        return
    sources = [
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
        "-loop",
        "1",
        "-framerate",
        "30",
        "-i",
        "out/stock.png",
        "-filter_complex",
        overlay,
    ]
    with sp.Popen(ff + sources + options, stdin=sp.PIPE) as encoder:
        for f in range(a, b, 45):
            with render_lock():
                sp.run(
                    ["node", "v7/render.mjs", str(f), str(min(b, f + 45))],
                    env=node_env,
                    stdout=encoder.stdin,
                    check=True,
                )
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError(path)


def picture(only):
    assert (
        digest(base)
        == "964d9a8e8a7578a5f51466167f4eae4aa49397cca1696f35f0998917760b83f3"
    )
    if not only or {211, 1605} & only:
        prepare()
    points = sorted([0, 569, length] + [p for pair in edits for p in pair])
    order = []
    for a, b in zip(points, points[1:]):
        part = work / f"{a}.mp4"
        if not only or a in only:
            print(a, b, flush=True)
            if (a, b) in edits or a == 480:
                encode(part, a, b)
            else:
                with render_lock():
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
                            "-frames:v",
                            str(b - a),
                            part,
                        ],
                        check=True,
                    )
        (video,) = probe(part)
        assert int(video["nb_frames"]) == b - a and float(video["start_time"]) == 0, (
            a,
            b,
            video,
        )
        order.append(f"file '{part.name}'\nduration {(b-a)/30:.9f}\n")
    (work / "order.txt").write_text("".join(order))
    with render_lock():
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
    (video,) = probe(work / "news.mp4")
    assert int(video["nb_frames"]) == length and video["avg_frame_rate"] == "30/1"
    (work / "news.mp4").replace(out / "news.mp4")


if __name__ == "__main__":
    picture(set(map(int, sys.argv[1:])))
