"""Run from v9/human. All picture windows are local half-open frame ranges."""

import csv
import shutil
import subprocess as sp
import sys
import av
from PIL import Image, ImageDraw
from pathlib import Path
from review import OUT, V8, DRY, FILM, N, OFFSET, digest, batch

# Keep cuts on V8 IDRs. Small independent render jobs let the other chapters use the lock.
BLOCKS = [
    (7260, 7380),
    (7380, 7500),
    (10380, 10620),
    (10620, 10800),
    (10800, 11040),
    (12000, 12150),
    (12150, 12270),
    (12660, 12780),
    (12780, 12900),
    (12900, 13020),
    (13020, 13140),
    (13140, 13260),
    (13260, 13380),
]
SHOT_LIST = [
    "shots.json",
    "windows.csv",
    "events.csv",
    "sources.csv",
    "actions.csv",
    "sound.csv",
    "reading.csv",
    "beats.csv",
    "cursors.csv",
]
AUDIO = ["chapter-foley.wav", "water-tail.wav"]
FF = ["ffmpeg", "-v", "error", "-nostdin", "-y", "-xerror", "-filter_threads", "2"]


def prepare():
    OUT.mkdir(exist_ok=True)
    # Re-export the V7 scene's private illustration layers for compositing. Pin the read-only original.
    park = Path("../../v7/human/park.mjs")
    assert (
        digest(park)
        == "93228234ef5f42bd71aaf55cfdbec31c88e1c27d7d8210fbba6f1ff1ae1d7507"
    )
    base = (
        park.read_text()
        .split("function stroll(")[0]
        .replace('"../../v3/', '"../../../v3/')
    )
    (OUT / "woodcut.mjs").write_text(base + """
 export {opening,heron,leaf,passenger,cast,poses,eyes};
 export function background(stock){
   parkArt=layer(()=>lake(stock));
   return [parkArt,layer(()=>printLake(stock))];
 }
 """)
    if not (OUT / "cursors").exists():
        (OUT / "cursors").symlink_to(
            "../../../v8/human/out/cursors", target_is_directory=True
        )
    for name in SHOT_LIST:
        shutil.copyfile(V8 / name, OUT / name)
    with (V8 / "bridges.csv").open(encoding="utf-8-sig") as file:
        rows = list(csv.reader(file))
    rows[3][7] = "包饼纸翻面，一支铅笔接着写下歌词"
    rows[4][2] = "10762"
    rows[4][4] = "10921"
    rows[4][7] = "朗诵停下来换气。波形两旁的线落成筷子，筷子搁下，指针点了发送"
    rows[5][4] = "12190"
    rows[5][7] = "脚印走到文字右边，纸页翻过才向左收进飞鹭的翅膀"
    with (OUT / "bridges.csv").open("w", encoding="utf-8-sig") as file:
        csv.writer(file).writerows(rows)


def proof():
    samples = [
        7368,
        7380,
        7394,
        7448,
        10495,
        10590,
        10619,
        10621,
        10662,
        10689,
        10785,
        10800,
        10830,
        10899,
        10920,
        10943,
        12130,
        12149,
        12150,
        12171,
        12662,
        12780,
        12870,
        12940,
        13068,
        13101,
        13127,
        13149,
        13157,
        13165,
        13183,
        13209,
        13234,
        13268,
        13303,
        13379,
    ]
    for j in range(0, len(samples), 20):
        ids = samples[j : j + 20]
        with batch():
            sp.run(["node", "render.mjs", "proof", *map(str, ids)], check=True)
            sheet = Image.new("RGB", (1440, 222 * (len(ids) // 4)))
            for i, f in enumerate(ids):
                x = i % 4 * 360
                y = i // 4 * 222
                sheet.paste(
                    Image.open(OUT / f"proof-{f}.jpg").resize((360, 202)), (x, y)
                )
                ImageDraw.Draw(sheet).text((x, y + 202), str(f))
            sheet.save(OUT / f"sample-{j}.jpg", quality=96)


def render(a, b):
    target = OUT / f"new-{a}.mp4"
    tmp = target.with_suffix(".part.mp4")
    options = [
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
        "-vf",
        "scale=out_color_matrix=bt709:flags=lanczos,setsar=1,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709",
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
        "6",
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
    with batch(), sp.Popen(
        ["node", "render.mjs", "frames", str(a), str(b)], stdout=sp.PIPE
    ) as raw:
        sp.run([*FF, *options, tmp], stdin=raw.stdout, check=True)
        assert raw.wait() == 0
        with av.open(str(tmp)) as file:
            stream = file.streams.video[0]
            assert stream.frames == b - a and stream.time_base.denominator == 30000
            packet = next(file.demux(stream))
            assert packet.is_keyframe and packet.dts == -2000 and packet.pts == 0
            assert (
                stream.codec_context.colorspace
                == stream.codec_context.color_primaries
                == stream.codec_context.color_trc
                == 1
            )
        tmp.replace(target)
    print("rendered", a, b, flush=True)


def parts():
    cursor = 0
    for a, b in BLOCKS:
        if a > cursor:
            yield FILM, OFFSET + cursor, cursor, a
        yield OUT / f"new-{a}.mp4", 0, a, b
        cursor = b
    yield FILM, OFFSET + cursor, cursor, N


def assemble():
    tmp = OUT / "chapter.part.mp4"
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
                    p = next(packets)
                    if i == a:
                        assert p.is_keyframe and p.pts == first * 1000, (
                            source,
                            i,
                            p.pts,
                        )
                    p.pts += (a - first) * 1000
                    p.dts += (a - first) * 1000
                    assert a * 1000 <= p.pts < b * 1000 and p.dts == (i - 2) * 1000, (
                        i,
                        p.pts,
                        p.dts,
                    )
                    p.stream = dest
                    out.mux(p)
    for name in AUDIO:
        shutil.copyfile(DRY / name, OUT / name)
    tmp.replace(OUT / "human.mp4")


if __name__ == "__main__":
    prepare()
    if sys.argv[1:] == ["proof"]:
        proof()
    elif sys.argv[1:] == ["assemble"]:
        assemble()
    else:
        for a, b in BLOCKS:
            if not sys.argv[1:] or str(a) in sys.argv[1:]:
                render(a, b)
        if not sys.argv[1:]:
            assemble()
