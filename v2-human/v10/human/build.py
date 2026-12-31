"""Reopen two native drawing modules and cut only on closed GOP boundaries."""

import csv
import os
import subprocess as sp
import sys
import av
from PIL import Image, ImageDraw
from reference import OUT, ORIGINAL, FILM, N, OFFSET, batch, digest, EDITOR
from pathlib import Path

MEME = Path(
    os.environ.get(
        "MEME",
        "../../../local/meme.jpg",
    )
)
FF = ["ffmpeg", "-v", "error", "-nostdin", "-y", "-xerror", "-filter_threads", "2"]
BLOCKS = [
    (3720, 3840),
    (3840, 3960),
    (4500, 4620),
    (11520, 11640),
    (11640, 11760),
    (11760, 11880),
]
CONTEXT = [(3750, 3990), (4470, 4710), (11475, 11835)]


def prepare():
    OUT.mkdir(exist_ok=True)
    assert (
        digest(MEME)
        == "57a29e01bf3e4bc16da64979d6b95737ce55031a07f765ab3269eb3631a808ba"
    )
    if not (OUT / "cursors").exists():
        (OUT / "cursors").symlink_to(
            "../../../v8/human/out/cursors", target_is_directory=True
        )
    # Extract just the native page and ASCII drawing functions, avoiding the legacy CLI entry points.
    page = (
        Path("../../v8/human/render.mjs").read_text().split("const [mode, ...args]")[0]
    )
    page = page.replace('"./actors.mjs"', '"../../../v8/human/actors.mjs"').replace(
        '"./relay.mjs"', '"../../../v8/human/relay.mjs"'
    )
    page = page.replace('"out/shots.json"', '"../../v9/human/out/shots.json"')
    portrait = (
        Path("../../v6/human/meme.mjs")
        .read_text()
        .split("if (process.argv.length > 2)")[0]
    )
    portrait = portrait.replace("mkdirSync(out, { recursive: true });", "")
    for name, contents, exports in [
        ("page", page, "page,stock"),
        ("portrait", portrait, "draw"),
    ]:
        assert "function " + name + "(" in contents
        (OUT / (name + ".mjs")).write_text(
            contents.replace('from "../../v', 'from "../../../v')
            + "\nexport {"
            + exports
            + "};\n"
        )


def node(*args):
    return ["env", "MEME=" + str(MEME), "node", "render.mjs", *map(str, args)]


def proof():
    frames = [
        3828,
        3853,
        3864,
        3880,
        4517,
        4534,
        4547,
        4565,
        11542,
        11604,
        11665,
        11745,
    ]
    board = Image.new("RGB", (4 * 416, 3 * 254))
    with batch():
        sp.run(node("proof", *frames), check=True)
        for i, f in enumerate(frames):
            x, y = i % 4 * 416, i // 4 * 254
            board.paste(Image.open(OUT / f"test-{f}.jpg").resize((416, 234)), (x, y))
            ImageDraw.Draw(board).text((x + 5, y + 236), str(f + OFFSET))
        board.save(OUT / "test.jpg", quality=96, subsampling=0)


CODEC = [
    "-an",
    "-c:v",
    "libx264",
    "-pix_fmt",
    "yuv420p",
    "-preset",
    "veryfast",
    "-crf",
    "12",
    "-threads:v",
    "5",
    "-g",
    "120",
    "-x264-params",
    "open-gop=0:repeat-headers=1",
    "-colorspace",
    "bt709",
    "-color_trc",
    "bt709",
    "-color_primaries",
    "bt709",
    "-video_track_timescale",
    "30000",
]
RAW = [
    "-f",
    "rawvideo",
    "-s",
    "1920x1080",
    "-pix_fmt",
    "rgba",
    "-framerate",
    "30",
    "-i",
    "-",
]
SCORE = EDITOR / "v10/out/hard-score.wav"


def excerpt(a, b, output):
    with av.open(str(ORIGINAL / "human.mp4")) as source:
        st = source.streams.video[0]
        st.thread_count = 3
        source.seek(a * 1000, stream=st)
        for pic in source.decode(st):
            if pic.pts < a * 1000:
                continue
            if pic.pts >= b * 1000:
                break
            output.write(pic.to_ndarray(format="rgba").tobytes())


def pilot():
    import numpy as np
    from scipy.io import wavfile

    rate, dry = wavfile.read(ORIGINAL / "chapter-foley.wav", mmap=True)
    fs, music = wavfile.read(SCORE, mmap=True)
    assert fs == rate == 48000 and music.shape == (2357 * 1600, 2)
    audio = []
    with (OUT / "preview.csv").open("w") as file:
        rows = csv.writer(file)
        rows.writerow(["preview", "end", "chapter", "end", "film", "end"])
        cursor = 0
        for i, ((a, b), (start, stop)) in enumerate(
            zip(CONTEXT, [(3780, 3960), (4500, 4680), (11520, 11790)])
        ):
            rows.writerow([cursor, cursor + b - a, a, b, a + OFFSET, b + OFFSET])
            cursor += b - a
            sound = dry[a * 1600 : b * 1600].copy()
            if a >= 10800:
                sound += music[(a - 10800) * 1600 : (b - 10800) * 1600]
            sound[:2400] *= np.linspace(0, 1, 2400)[:, None]
            sound[-2400:] *= np.linspace(1, 0, 2400)[:, None]
            audio.append(sound)
            target = OUT / f"pilot-{i}.mp4"
            with batch(), sp.Popen(
                [
                    *FF,
                    *RAW,
                    "-vf",
                    "scale=1280:720:out_color_matrix=bt709,setsar=1",
                    *CODEC,
                    target,
                ],
                stdin=sp.PIPE,
            ) as enc:
                excerpt(a, start, enc.stdin)
                enc.stdin.flush()
                sp.run(node("frames", start, stop), stdout=enc.stdin, check=True)
                excerpt(stop, b, enc.stdin)
                enc.stdin.close()
                assert enc.wait() == 0
            print("pilot", a, b, flush=True)
    wavfile.write(OUT / "pilot.wav", 48000, np.concatenate(audio))
    (OUT / "playlist.txt").write_text(
        "".join(f"file pilot-{i}.mp4\n" for i in range(3))
    )
    with batch():
        sp.run(
            [
                *FF,
                "-f",
                "concat",
                "-i",
                OUT / "playlist.txt",
                "-i",
                OUT / "pilot.wav",
                "-c:v",
                "copy",
                "-c:a",
                "aac",
                "-b:a",
                "224k",
                "-video_track_timescale",
                "30000",
                OUT / "preview.mp4",
            ],
            check=True,
        )
        sp.run([*FF, "-i", OUT / "preview.mp4", "-f", "null", "-"], check=True)
        with av.open(str(OUT / "preview.mp4")) as m:
            assert m.streams.video[0].frames == 840
            assert m.streams.audio[0].duration == 840 * 1600


def render(a, b):
    tmp = OUT / f"part-{a}.tmp.mp4"
    with batch(), sp.Popen(node("frames", a, b), stdout=sp.PIPE) as raw:
        sp.run(
            [
                *FF,
                *RAW,
                "-vf",
                "scale=out_color_matrix=bt709:flags=lanczos,setsar=1",
                *CODEC,
                tmp,
            ],
            stdin=raw.stdout,
            check=True,
        )
        assert raw.wait() == 0
        with av.open(str(tmp)) as video:
            stream = video.streams.video[0]
            assert stream.frames == b - a
            assert stream.time_base.denominator == 30000
            head = next(video.demux(stream))
            assert head.is_keyframe and head.pts == 0 and head.dts == -2000
        tmp.replace(OUT / f"part-{a}.mp4")
    print("drawn", a, b, flush=True)


def parts():
    cursor = 0
    for a, b in BLOCKS:
        if a > cursor:
            yield FILM, OFFSET + cursor, cursor, a
        yield OUT / f"part-{a}.mp4", 0, a, b
        cursor = b
    yield FILM, OFFSET + cursor, cursor, N


def tag(a):
    source = OUT / f"part-{a}.mp4"
    tmp = OUT / f"tag-{a}.mp4"
    with batch():
        sp.run(
            [
                *FF,
                "-i",
                source,
                "-c:v",
                "copy",
                "-bsf:v",
                "h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1",
                "-video_track_timescale",
                "30000",
                tmp,
            ],
            check=True,
        )
        with av.open(str(tmp)) as m:
            pic = next(m.decode(video=0))
            assert pic.color_primaries == pic.color_trc == pic.colorspace == 1
        tmp.replace(source)


def assemble():
    tmp = OUT / "human.tmp.mp4"
    with av.open(str(FILM)) as ref, av.open(
        str(tmp), "w", options={"video_track_timescale": "30000"}
    ) as out:
        dest = out.add_stream_from_template(ref.streams.video[0])
        dest.time_base = ref.streams.video[0].time_base
        for source, first, a, b in parts():
            with batch(), av.open(str(source)) as file:
                st = file.streams.video[0]
                assert st.time_base == dest.time_base
                file.seek(first * 1000, stream=st)
                packets = file.demux(st)
                for i in range(a, b):
                    packet = next(packets)
                    if i == a:
                        assert packet.is_keyframe and packet.pts == first * 1000
                    packet.pts += (a - first) * 1000
                    packet.dts += (a - first) * 1000
                    assert (
                        a * 1000 <= packet.pts < b * 1000
                        and packet.dts == (i - 2) * 1000
                    )
                    packet.stream = dest
                    out.mux(packet)
    tmp.replace(OUT / "human.mp4")


if __name__ == "__main__":
    prepare()
    if sys.argv[1:] == ["pilot"]:
        pilot()
    elif sys.argv[1:] == ["master"]:
        for a, b in BLOCKS:
            render(a, b)
            tag(a)
        assemble()
    else:
        proof()
