"""Independent, silent replacements. The base chapter stays available for conform."""

import csv
import json
import os
from pathlib import Path
import subprocess as sp
from PIL import Image, ImageDraw
from tables import OUT, START, stamp
from verify import batch, digest, FF

ASSET = Path(
    os.environ.get(
        "MEME",
        "../../../local/meme.jpg",
    )
)
MEME = OUT / "meme-token"
PHONE = OUT / "phone"


def token_tables():
    MEME.mkdir(exist_ok=True)
    assert (
        digest(ASSET)
        == "57a29e01bf3e4bc16da64979d6b95737ce55031a07f765ab3269eb3631a808ba"
    )
    label = "meme-token"
    lines = ["天才就是", "1%的灵感", "加99%的token"]
    credit = "网络梗图"
    for name in ["events", "beats", "windows", "sources"]:
        src = OUT / (name + ".csv")
        with src.open(encoding="utf-8-sig") as stream:
            rows = list(csv.reader(stream))
        (row,) = [r for r in rows if "split" in r]
        if name == "events":
            row[1:] = [label, "2700", "2880", "", credit, *lines, "", label]
        if name == "beats":
            row[3:] = [label, credit, lines[0], "　".join(lines[1:])]
        if name == "windows":
            row[0] = row[-1] = label
        if name == "sources":
            row[:] = [
                label,
                "2700",
                "2880",
                label,
                "",
                "",
                "用户提供",
                credit,
                ASSET.name,
                "　".join(lines),
                "按原图明暗排印。百分比为笑点，原图署名 xqc，未核为本人发言。",
            ]
        with (MEME / src.name).open("w", encoding="utf-8-sig", newline="") as stream:
            csv.writer(stream).writerows(rows)
    blocks = (OUT / "human.srt").read_text().strip().split("\n\n")
    assert blocks[10].endswith("用 GCC 帮忙定位出错的文件")
    blocks.pop(10)
    assert len(blocks) == 27
    (MEME / "human.srt").write_text(
        "".join(
            str(i) + "\n" + s.split("\n", 1)[1] + "\n\n"
            for i, s in enumerate(blocks, 1)
        )
    )


def encode(folder, name, count):
    folder.mkdir(exist_ok=True)
    temp = folder / (name + ".part.mp4")
    movie = folder / (name + ".mp4")
    with batch():
        with sp.Popen(
            ["node", name + ".mjs"],
            env={**os.environ, "MEME": str(ASSET)},
            stdout=sp.PIPE,
        ) as p:
            sp.run(
                [
                    *FF,
                    "-y",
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
                    "-an",
                    "-c:v",
                    "libx264",
                    "-threads",
                    "3",
                    "-bf",
                    "0",
                    "-crf",
                    "13",
                    "-preset",
                    "veryfast",
                    "-pix_fmt",
                    "yuv420p",
                    "-g",
                    "72",
                    temp,
                ],
                stdin=p.stdout,
                check=True,
            )
            assert p.wait() == 0
        (stream,) = json.loads(
            sp.check_output(
                ["ffprobe", "-v", "error", "-of", "json", "-show_streams", temp]
            )
        )["streams"]
        assert (
            stream["width"],
            stream["height"],
            stream["avg_frame_rate"],
            int(stream["nb_frames"]),
        ) == (1920, 1080, "30/1", count)
        check = sp.check_output(
            [*FF, "-i", temp, "-vf", "scale=384:216:flags=area", "-f", "framemd5", "-"],
            text=True,
        )
        rows = [r.split(",") for r in check.splitlines() if not r.startswith("#")]
        assert (
            len(rows) == count
            and all(int(r[2]) == i for i, r in enumerate(rows))
            and len(set(r[-1] for r in rows)) == count
        )
        temp.replace(movie)
    return movie


def proofs(movie, first, frames):
    with batch():
        sheet = Image.new("RGB", (3 * 386, ((len(frames) + 2) // 3) * 238), "#171819")
        label = ImageDraw.Draw(sheet)
        for j, f in enumerate(frames):
            out = movie.parent / f"f{f:03}.png"
            sp.run(
                [
                    *FF,
                    "-y",
                    "-ss",
                    str(f / 30),
                    "-i",
                    movie,
                    "-frames:v",
                    "1",
                    "-threads",
                    "2",
                    out,
                ],
                check=True,
            )
            x, y = j % 3 * 386, j // 3 * 238
            with Image.open(out) as im:
                sheet.paste(im.resize((384, 216), Image.Resampling.LANCZOS), (x, y))
            label.text((x + 3, y + 218), f"f{f}    " + stamp(first + f), fill="white")
        sheet.save(movie.parent / "proof.jpg", quality=95)
    files = [
        movie,
        *sorted(movie.parent.glob("*.csv")),
        *sorted(movie.parent.glob("human.srt")),
        movie.parent / "proof.jpg",
        *sorted(movie.parent.glob("f*.png")),
    ]
    (movie.parent / "SHA256SUMS").write_text(
        "".join(digest(p) + "  " + p.name + "\n" for p in files)
    )
    print(movie, first, stamp(first), digest(movie))


def conform():
    # One complete chapter for local viewing. The editor takes the separate insert.
    clips = (OUT / "clips.txt").read_text().splitlines()
    (index,) = [
        i for i, line in enumerate(clips) if line.startswith("file shots/split-")
    ]
    clips[index] = "file meme-token/meme.mp4"
    manifest = OUT / "token-clips.txt"
    manifest.write_text("\n".join(clips) + "\n")
    temp = MEME / "master.part.mp4"
    with batch():
        sp.run(
            [
                *FF,
                "-y",
                "-f",
                "concat",
                "-i",
                manifest,
                "-c:v",
                "copy",
                "-movflags",
                "+faststart",
                temp,
            ],
            check=True,
        )

        def packets(path):
            data = sp.check_output(
                [
                    "ffprobe",
                    "-v",
                    "error",
                    "-show_entries",
                    "packet=pts,data_hash",
                    "-show_data_hash",
                    "sha256",
                    "-of",
                    "csv=p=0",
                    path,
                ],
                text=True,
            )
            return [r.split(",") for r in data.splitlines()]

        old = packets(OUT / "master.mp4")
        new = packets(temp)
        assert len(new) == len(old) == 11520
        assert new[:2700] == old[:2700] and new[2880:] == old[2880:]
        assert [r[0] for r in new] == [r[0] for r in old]
        assert all(len(r) == 2 and r[1].startswith("SHA256:") for r in new)

        # The concat demuxer inserts SPS/PPS at IDRs. Compare the decoded frames.
        def pictures(path, start, count):
            data = sp.check_output(
                [
                    *FF,
                    "-ss",
                    str(start),
                    "-i",
                    path,
                    "-frames:v",
                    str(count),
                    "-f",
                    "framemd5",
                    "-",
                ],
                text=True,
            )
            frames = [
                row.split(",")[-1]
                for row in data.splitlines()
                if not row.startswith("#")
            ]
            assert len(frames) == count
            return frames

        assert pictures(temp, 89, 240)[30:210] == pictures(MEME / "meme.mp4", 0, 180)
        temp.replace(MEME / "master.mp4")
    (MEME / "master.srt").write_bytes((MEME / "human.srt").read_bytes())
    files = [MEME / "master.mp4", MEME / "master.srt"]
    (MEME / "chapter.sha256").write_text(
        "".join(digest(p) + "  " + p.name + "\n" for p in files)
    )
    print(
        "11520 timestamps and 11340 original packets match, 180 insert frames decoded identically"
    )


if __name__ == "__main__":
    import sys

    if sys.argv[1] == "meme":
        token_tables()
        proofs(
            encode(MEME, "meme", 180),
            START + 2700,
            [0, 18, 30, 45, 72, 82, 116, 157, 179],
        )
    elif sys.argv[1] == "conform":
        conform()
    elif sys.argv[1] == "phone":
        proofs(encode(PHONE, "phone", 72), START - 72, [0, 14, 28, 42, 54, 71])
    else:
        raise SystemExit("choose meme, conform or phone")
