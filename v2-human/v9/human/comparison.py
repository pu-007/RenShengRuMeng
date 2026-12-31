"""Same-frame V8/V9 edit review; only the local dry effects play once under both pictures."""

import csv
import subprocess as sp
import av
import numpy as np
from scipy.io import wavfile
from review import FILM, OUT, OFFSET, N, batch, digest, SUBS, EDIT
from build import FF, SHOT_LIST, AUDIO
from verify import MASTER, RIVER, GALLERY

# Include the unchanged starts and ends, plus the V9 river's first 2 s.
WINDOWS = [
    (7020, 7560),
    (10260, 11160),
    (11970, 12510),
    (12510, 13050),
    (13050, 13410),
    (13410, N),
    (N, N + 60),
]


def stamp(f):
    ms = round(f * 1000 / 30)
    return f"{ms//60000:02d}:{ms//1000%60:02d}.{ms%1000:03d}"


def comparison():
    pieces = []
    sound = []
    cursor = 0
    _, fx = wavfile.read(OUT / "chapter-foley.wav", mmap=True)
    _, water = wavfile.read(RIVER.parents[1] / "foley.wav", mmap=True)
    with (OUT / "comparison.csv").open("w") as table:
        w = csv.writer(table)
        w.writerow(
            [
                "preview_in",
                "preview_out",
                "local_in",
                "local_out",
                "film_in",
                "film_out",
                "film_start",
                "film_stop",
            ]
        )
        for a, b in WINDOWS:
            sec = (b - a) / 30
            piece = OUT / f"pair-{a}.mp4"
            inputs = [
                "-threads",
                "3",
                "-ss",
                str((a + OFFSET) / 30),
                "-t",
                str(sec),
                "-i",
                FILM,
                "-threads",
                "3",
                "-ss",
                str((a % N) / 30),
                "-t",
                str(sec),
                "-i",
                MASTER if a < N else RIVER,
            ]
            graph = ";".join(
                [
                    f"[{i}:v:0]setpts=PTS-STARTPTS,scale=960:540:flags=lanczos,pad=960:580:0:40:color=0x1f2121,drawtext=fontfile=../../../v3-paper/v3/paper/out/SansCJK-Bold.otf:text=V{8+i}:x=460:y=6:fontsize=25:fontcolor=white[v{i}]"
                    for i in (0, 1)
                ]
                + ["[v0][v1]hstack=inputs=2:shortest=1[p]"]
            )
            with batch():
                sp.run(
                    [
                        *FF,
                        *inputs,
                        "-filter_complex_threads",
                        "2",
                        "-filter_complex",
                        graph,
                        "-map",
                        "[p]",
                        "-an",
                        "-frames:v",
                        str(b - a),
                        "-c:v",
                        "libx264",
                        "-crf",
                        "15",
                        "-g",
                        "120",
                        "-threads:v",
                        "5",
                        "-preset",
                        "veryfast",
                        "-video_track_timescale",
                        "30000",
                        piece,
                    ],
                    check=True,
                )
            with av.open(str(piece)) as file:
                assert file.streams.video[0].frames == b - a
            pieces.append("file " + piece.name)
            sound.append(fx[a * 1600 : b * 1600] if a < N else water[: (b - a) * 1600])
            w.writerow(
                [
                    cursor,
                    cursor + b - a,
                    a,
                    b,
                    a + OFFSET,
                    b + OFFSET,
                    stamp(a + OFFSET),
                    stamp(b + OFFSET),
                ]
            )
            cursor += b - a
            print("Review pair", a, b, flush=True)
    with batch():
        (OUT / "pair.txt").write_text("\n".join(pieces) + "\n")
        wavfile.write(OUT / "pair.wav", 48000, np.concatenate(sound))
        target = OUT / "comparison.mp4"
        sp.run(
            [
                *FF,
                "-f",
                "concat",
                "-safe",
                "0",
                "-i",
                OUT / "pair.txt",
                "-i",
                OUT / "pair.wav",
                "-map",
                "0:v",
                "-map",
                "1:a",
                "-c:v",
                "copy",
                "-video_track_timescale",
                "30000",
                "-c:a",
                "aac",
                "-b:a",
                "256k",
                "-movflags",
                "+faststart",
                target,
            ],
            check=True,
        )
        with av.open(str(target)) as movie:
            st = movie.streams.video[0]
            st.thread_count = 4
            for i, frame in enumerate(movie.decode(st)):
                assert frame.pts == i * 1000 and not frame.is_corrupt
            assert (
                i + 1 == cursor
                and abs(
                    float(
                        movie.streams.audio[0].duration
                        * movie.streams.audio[0].time_base
                    )
                    - cursor / 30
                )
                < 0.001
            )
        sp.run([*FF, "-i", target, "-map", "0:a", "-f", "null", "-"], check=True)
        print("Decoded", cursor, "review frames, dry audio", cursor / 30, "s")


def signatures():
    files = [
        "human.mp4",
        *AUDIO,
        *SHOT_LIST,
        "bridges.csv",
        "check.log",
        "motion.csv",
        "seams.csv",
        "comparison.mp4",
        "comparison.csv",
        "subtitle-proxy.jpg",
        *[name + ".jpg" for name in GALLERY],
    ]
    if (OUT / "joined.log").is_file() and (OUT / "mix-points.csv").is_file():
        files.extend(["joined.log", "mix-points.csv"])
    with batch():
        (OUT / "inputs.sha256").write_text(
            "".join(
                digest(p) + "  " + str(p.resolve()) + "\n"
                for p in [
                    FILM,
                    SUBS,
                    EDIT / "v9/out/timeline.csv",
                    RIVER,
                    RIVER.parents[1] / "foley.wav",
                    OUT / "cursors/manifest.json",
                ]
            )
        )
        files.append("inputs.sha256")
        (OUT / "SHA256SUMS").write_text(
            "".join(digest(OUT / name) + "  " + name + "\n" for name in files)
        )


if __name__ == "__main__":
    comparison()
    signatures()
