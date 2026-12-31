"""Check each H.264 access unit against the B release and decode in display order."""

import av
import numpy as np
import shutil
from PIL import Image, ImageDraw
from scipy.io import wavfile
from reference import OUT, ORIGINAL, FILM, OFFSET, N, batch, digest, EDITOR, sheet
from build import BLOCKS, SCORE, MEME

MASTER = OUT / "human.mp4"
FRAMES = OUT / "frames"


def packets():
    with batch(), av.open(str(FILM)) as base, av.open(str(MASTER)) as output:
        track = base.streams.video[0]
        base.seek(OFFSET * 1000, stream=track)
        old = base.demux(track)
        (stream,) = output.streams
        assert (
            stream.width == 1920
            and stream.height == 1080
            and stream.format.name == "yuv420p"
        )
        assert stream.codec_context.name == "h264" and stream.average_rate == 30
        assert stream.time_base * 30000 == 1 and stream.frames == N
        assert (
            stream.codec_context.color_primaries
            == stream.codec_context.color_trc
            == stream.codec_context.colorspace
            == 1
        )
        direct = 0
        keys = []
        for i, p in enumerate(output.demux(stream)):
            if not p.size:
                break
            q = next(old)
            assert p.dts == (i - 2) * 1000 and p.duration == 1000
            if p.is_keyframe:
                keys.append(i)
                assert p.pts == i * 1000
                data = bytes(p)
                units = set()
                while data:
                    count = int.from_bytes(data[:4], "big")
                    units.add(data[4] & 31)
                    data = data[4 + count :]
                assert {5, 7, 8} <= units
            if not any(a <= i < b for a, b in BLOCKS):
                assert bytes(p) == bytes(q) and q.pts - p.pts == OFFSET * 1000, i
                direct += 1
        assert i == N and direct == N - sum(b - a for a, b in BLOCKS)
        assert set(
            [0, 1800, 3600, 5940, 7380, 9180, 10800, 12150, 12660, 13380]
        ).issubset(keys)
        assert max(np.diff(keys + [N])) <= 120
        print("1920x1080 H.264 30p yuv420p BT709 x3 video only, time base 1/30000")
        print(
            len(keys),
            "closed GOPs <=120, IDR with SPS/PPS,",
            direct,
            "V9 B packets identical,",
            N - direct,
            "rendered",
        )


def decode():
    FRAMES.mkdir(exist_ok=True)
    samples = [
        3828,
        3853,
        3864,
        3880,
        4517,
        4534,
        4547,
        4565,
        4581,
        11542,
        11604,
        11665,
        11745,
        11789,
        11790,
    ]
    joins = [3720, 3780, 3840, 3960, 4500, 4620, 11520, 11640, 11760, 11790, 11880]
    selected = set(
        samples + [f + d for f in joins for d in (-1, 0)] + list(range(4553, 4577))
    )
    with av.open(str(MASTER)) as m:
        st = m.streams.video[0]
        st.thread_count = 4
        pictures = m.decode(st)
        for start in range(0, N, 1600):
            with batch():
                for f in range(start, min(N, start + 1600)):
                    pic = next(pictures)
                    assert pic.pts * pic.time_base * 30 == f and not pic.is_corrupt
                    assert pic.width == 1920 and pic.height == 1080
                    assert pic.colorspace == pic.color_primaries == pic.color_trc == 1
                    if f in selected:
                        pic.to_image().save(
                            FRAMES / f"{f+OFFSET}.png", compress_level=1
                        )
                print("decoded", f + 1, flush=True)
        assert next(pictures, None) is None
    with batch():
        strip = Image.new("RGB", (6 * 240, 4 * 210))
        for i, f in enumerate(range(16702, 16726)):
            x, y = i % 6 * 240, i // 6 * 210
            strip.paste(
                Image.open(FRAMES / f"{f}.png").crop((920, 891, 1160, 1080)), (x, y)
            )
            ImageDraw.Draw(strip).text((x + 4, y + 191), str(f))
        strip.save(OUT / "drop.jpg", quality=96, subsampling=0)
        board = Image.new("RGB", (4 * 320, 6 * 200))
        for i, f in enumerate([f + d for f in joins for d in (-1, 0)]):
            x, y = i % 4 * 320, i // 4 * 200
            board.paste(
                Image.open(FRAMES / f"{f+OFFSET}.png").resize((320, 180)), (x, y)
            )
            ImageDraw.Draw(board).text((x + 4, y + 180), str(f + OFFSET))
        board.save(OUT / "cuts.jpg", quality=96, subsampling=0)
    rows = []
    for i in range(0, 12, 4):
        ids = samples[i : i + 4]
        rows.extend([("V9 B local", FILM, ids, OFFSET), ("V10 local", MASTER, ids, 0)])
    sheet("compare.jpg", rows, 384)


def inputs():
    with batch():
        sources = [
            FILM,
            FILM.with_suffix(".srt"),
            ORIGINAL / "human.mp4",
            ORIGINAL / "shots.json",
            OUT / "cursors/manifest.json",
            MEME,
            SCORE,
            EDITOR / "v10/out/timeline.csv",
        ]
        sums = {path: digest(path) for path in sources}
        assert (
            sums[FILM]
            == "02fba9c00e1b495f1e8d1e45b8c24b41ee37af14626eadc369705f6b91df31a6"
        )
        assert (
            sums[ORIGINAL / "human.mp4"]
            == "cb7df79c7e98c1d1f9708a142bc30ad2a410485f8095aeacac6361f83105d4ff"
        )
        (OUT / "inputs.sha256").write_text(
            "".join(f"{value}  {path.resolve()}\n" for path, value in sums.items())
        )
        for name in ("chapter-foley.wav", "water-tail.wav"):
            shutil.copyfile(ORIGINAL / name, OUT / name)
            assert digest(OUT / name) == digest(ORIGINAL / name)
            fs, a = wavfile.read(OUT / name, mmap=True)
            assert (
                fs == 48000
                and a.dtype == np.float32
                and a.shape == ((120 if name.startswith("water") else N) * 1600, 2)
            )
        _, dry = wavfile.read(OUT / "chapter-foley.wav", mmap=True)
        bus = np.memmap(
            EDITOR / "v9/work/effects.f32", dtype=np.float32, mode="r"
        ).reshape(-1, 2)
        assert np.array_equal(dry, bus[OFFSET * 1600 : (OFFSET + N) * 1600])
        print(
            "Original dry stem matches editor effects, 22032000 stereo samples. Tail exact. B landing is in editor mix."
        )
    print("master", digest(MASTER), flush=True)


if __name__ == "__main__":
    inputs()
    packets()
    decode()
    print("PASS")
