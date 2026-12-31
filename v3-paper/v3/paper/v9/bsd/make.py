"""Render the two final dispatches on the V9 chapter clock. Run from v3/paper."""

import csv
import json
from pathlib import Path
import subprocess as sp
import sys

sys.path.insert(0, str(Path("v9").resolve()))
from build import ff, node_env, entry, length, verify, digest, lock, metadata
from check import payloads

root = Path("out/v9")
base = root / "news.mp4"
out = root / "bsd"
work = out / "work"
movie = out / "news.mp4"
work.mkdir(exist_ok=True, parents=True)
plan = json.loads(Path("v9/bsd/cuts.json").read_text())
start = plan["start"]
end = plan["end"]
strong = plan["strong"]["at"]
late = plan["anonymous"]["at"]
turn = plan["turn"]
reads = [[strong + plan["lift"], late], [late + plan["lift"], turn]]
base_sha = "ff708b1a954d8a5d4e3bd551da4c945d57722c567234dd46f8d0eeebf2497e8a"
srt_sha = "411e176f35bd06dda7f5c78175600cd27c721773bc1225c0aea8514cc86c2342"


def render():
    # Original V7 paper inset and stock. One 1080p canvas, no decoded V9 imagery fed to x264.
    graph = (
        "[0:v]scale=1632:918:flags=lanczos:out_color_matrix=bt709:out_range=tv,format=yuv420p[page];"
        "[1:v]scale=1920:1080:out_color_matrix=bt709:out_range=tv,format=yuv420p[stock];"
        "[stock][page]overlay=144:0:shortest=1,setsar=1,settb=1/30,setpts=N"
    )
    keys = ",".join(str((f - start) / 30) for f in [strong, late])
    temp = work / "insert.mp4"
    cmd = ff + [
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
        "-loop",
        "1",
        "-framerate",
        "30",
        "-i",
        "out/stock.png",
        "-filter_complex",
        graph,
        "-frames:v",
        str(end - start),
        "-an",
        "-c:v",
        "libx264",
        "-threads:v",
        "3",
        "-preset",
        "medium",
        "-crf",
        "12",
        "-g",
        "120",
        "-x264-params",
        "open-gop=0:scenecut=0",
        "-force_key_frames",
        keys,
        "-color_primaries",
        "bt709",
        "-colorspace",
        "bt709",
        "-color_trc",
        "bt709",
        "-video_track_timescale",
        "30000",
        temp,
    ]
    with lock(), sp.Popen(cmd, stdin=sp.PIPE) as encoder:
        for first in range(start, end, 60):
            sp.run(
                ["node", "v9/bsd/cards.mjs", str(first), str(min(first + 60, end))],
                env=node_env,
                stdout=encoder.stdin,
                check=True,
            )
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError("Insert encoding failed")
    verify(temp, end - start)
    tag_insert(temp)


color = [
    "-bsf:v",
    metadata,
    "-color_primaries",
    "bt709",
    "-color_trc",
    "bt709",
    "-colorspace",
    "bt709",
]


def tag_insert(source):
    temp = work / "tagged.mp4"
    with lock():
        sp.run(ff + ["-i", source, "-c:v", "copy", *color, temp], check=True)
    verify(temp, end - start)
    temp.replace(out / "insert.mp4")


def check_color(path, count):
    with lock():
        frames = json.loads(
            sp.check_output(
                [
                    "ffprobe",
                    "-v",
                    "error",
                    "-threads",
                    "3",
                    "-show_entries",
                    "frame=pts,color_space,color_transfer,color_primaries",
                    "-of",
                    "json",
                    path,
                ]
            )
        )["frames"]
    assert len(frames) == count
    for i, row in enumerate(frames):
        assert row["pts"] == i * 1000 and all(
            row[k] == "bt709"
            for k in ["color_space", "color_transfer", "color_primaries"]
        ), row
    return len(frames)


def assemble():
    files = []
    for first, last in [(0, start), (start, end), (end, length)]:
        clip = out / "insert.mp4" if first == start else work / f"{first}.mp4"
        if first != start:
            with lock():
                sp.run(
                    ff
                    + [
                        "-ss",
                        str(first / 30),
                        "-i",
                        base,
                        "-map",
                        "0:v",
                        "-frames:v",
                        str(last - first),
                        "-c:v",
                        "copy",
                        clip,
                    ],
                    check=True,
                )
        verify(clip, last - first)
        files.append(f"file '{clip.resolve()}'\nduration {(last-first)/30:.9f}\n")
    order = work / "order.txt"
    order.write_text("".join(files))
    temp = work / "news.mp4"
    with lock():
        sp.run(
            ff
            + [
                "-f",
                "concat",
                "-safe",
                "0",
                "-i",
                order,
                "-c:v",
                "copy",
                *color,
                "-an",
                "-movflags",
                "+faststart",
                temp,
            ],
            check=True,
        )
    verify(temp, length)
    with lock():
        original = payloads(base)
        updated = payloads(temp)
        assert original[:start] == updated[:start] and original[end:] == updated[end:]
    (stream,) = json.loads(
        sp.check_output(
            ["ffprobe", "-v", "error", "-show_streams", "-of", "json", temp]
        )
    )["streams"]
    assert stream["color_primaries"] == stream["color_transfer"] == "bt709"
    assert stream["has_b_frames"] == 2 and stream["pix_fmt"] == "yuv420p"
    pts = json.loads(
        sp.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_entries",
                "packet=flags,pts,pos,size",
                "-of",
                "json",
                temp,
            ]
        )
    )["packets"]
    keyframes = [
        p["pts"] // 1000
        for p in pts
        if "K" in p["flags"] and start * 1000 <= p["pts"] <= end * 1000
    ]
    assert keyframes == [start, strong, late, end], keyframes
    with temp.open("rb") as stream:
        for packet in pts:
            if packet["pts"] // 1000 not in keyframes:
                continue
            stream.seek(int(packet["pos"]))
            data = stream.read(int(packet["size"]))
            units = []
            while data:
                size = int.from_bytes(data[:4], "big")
                units.append(data[4] & 31)
                data = data[4 + size :]
            assert 5 in units, packet
    check_color(temp, length)
    temp.replace(movie)
    return keyframes


def events():
    with (root / "events.csv").open() as fp:
        rows = list(csv.DictReader(fp))
    draft, anon = rows[-3:-1]
    assert int(draft["in"]) == strong and int(anon["out"]) == end
    draft.update(
        out=late,
        film_out=late + entry,
        picture="强 BSD　12.25 版宣称给出首项系数公式",
        source_ids="c-064 c-080",
        detail="12 月 27 日 OpenAI 提交 25 日版手稿，有理数域上的椭圆曲线，尚待核验",
    )
    anon.update(
        {
            "in": late,
            "film_in": late + entry,
            "source_ids": "c-091 c-092 c-093 c-094 math-gln",
            "detail": "constantterm/gln 自述，数学结论、作者身份、AI 是否参与均待核。机检见简介来源表。",
        }
    )
    assert len(rows) == 44 and all(
        int(a["out"]) == int(b["in"]) for a, b in zip(rows, rows[1:])
    )
    with (out / "events.csv").open("w") as fp:
        writer = csv.DictWriter(fp, fieldnames=list(rows[0]), lineterminator=chr(10))
        writer.writeheader()
        writer.writerows(rows)


def main():
    assert digest(base) == base_sha
    assert (
        digest(root / "film.srt") == srt_sha
        and (root / "film.srt").read_text().count("-->") == 70
    )
    assert all(b - a >= 90 for a, b in reads)
    if "--retag" in sys.argv:
        tag_insert(out / "insert.mp4")
    else:
        render()
    decoded = {"insert.mp4": check_color(out / "insert.mp4", end - start)}
    keys = assemble()
    decoded["news.mp4"] = length
    events()
    files = ["news.mp4", "insert.mp4", "events.csv"]
    source = ["news.mp4", "film.srt", "typewriter.wav", "foley.wav", "keys.csv"]
    report = dict(
        decoded_bt709=decoded,
        entry=entry,
        frames=length,
        insert=[start, end],
        IDR=keys,
        stable=reads,
        film_stable=[[a + entry, b + entry] for a, b in reads],
        copy_vcl=length - (end - start),
        sha256={k: digest(out / k) for k in files},
        origin={k: digest(root / k) for k in source},
    )
    (out / "manifest.json").write_text(json.dumps(report, indent=2) + chr(10))
    print(report, flush=True)


if __name__ == "__main__":
    main()
