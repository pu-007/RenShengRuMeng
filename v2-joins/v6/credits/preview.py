"""Local review copy. Encode in scene batches under the shared production lock."""

import subprocess as sp
from render import BT709, DEST, PARTS, FF, OUT, check_picture, render_lock, score


def small():
    clips = []
    for key, (a, b) in score().items():
        source = PARTS / (key + ".mp4")
        part = PARTS / (key + ".720.mp4")
        with render_lock():
            sp.run(
                [
                    *FF,
                    "-i",
                    source,
                    "-vf",
                    "scale=1280:720:flags=lanczos,setsar=1," + BT709,
                    "-c:v",
                    "libx264",
                    "-preset",
                    "veryfast",
                    "-threads",
                    "2",
                    "-crf",
                    "20",
                    "-maxrate",
                    "1750k",
                    "-bufsize",
                    "2800k",
                    "-g",
                    "60",
                    "-pix_fmt",
                    "yuv420p",
                    "-colorspace",
                    "bt709",
                    "-color_primaries",
                    "bt709",
                    "-color_trc",
                    "bt709",
                    "-video_track_timescale",
                    "30000",
                    part,
                ],
                check=True,
            )
            check_picture(part, b - a, (1280, 720))
        clips.append(f"file '{part.name}'")
    seq = PARTS / "small.txt"
    seq.write_text(chr(10).join(clips) + chr(10))
    temp = DEST / "small.tmp.mp4"
    with render_lock():
        sp.run(
            [
                *FF,
                "-f",
                "concat",
                "-safe",
                "0",
                "-i",
                seq,
                "-i",
                DEST / "review.mp4",
                "-map",
                "0:v",
                "-map",
                "1:a",
                "-c",
                "copy",
                "-movflags",
                "+faststart",
                temp,
            ],
            check=True,
        )
        check_picture(temp, 5400, (1280, 720))
        assert temp.stat().st_size < 50000000
        sp.run([*FF, "-i", temp, "-f", "null", "-"], check=True)
        temp.replace(DEST / "small.mp4")
        (DEST / "small.srt").write_bytes((OUT / "master.srt").read_bytes())


if __name__ == "__main__":
    small()
