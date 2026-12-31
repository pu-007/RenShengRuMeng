"""Read-only integration check after the editor has staged V9."""

import csv
import av
import numpy as np
from scipy.io import wavfile
from review import OFFSET, N, OUT, EDIT, SUBS, batch, digest
from verify import MASTER


def buses():
    def bus(name):
        return np.memmap(
            EDIT / "v9/work" / (name + ".f32"), mode="r", dtype="<f4"
        ).reshape(-1, 1600, 2)

    music = bus("music")
    effects = bus("effects")
    _, track = wavfile.read(OUT / "chapter-foley.wav", mmap=True)
    _, water = wavfile.read(OUT / "water-tail.wav", mmap=True)
    assert np.array_equal(effects[OFFSET : OFFSET + N].reshape(-1, 2), track)
    assert np.array_equal(effects[OFFSET + N, 0], water[0])
    for a, b in [(OFFSET, 12209), (22934, 22949), (25306, OFFSET + N)]:
        assert not music[a:b].any()
    for f in [12209, 22933, 22949, 24809, 25305]:
        assert music[f].any()
    with (OUT / "mix-points.csv").open("w") as file:
        rows = csv.writer(file)
        rows.writerow(["film", "chapter", "music_peak", "fx_peak"])
        for f in [
            12149,
            12194,
            12208,
            12209,
            22933,
            22934,
            22948,
            22949,
            24809,
            25019,
            25305,
            25306,
            25559,
            25918,
            25919,
        ]:
            rows.writerow(
                [
                    f,
                    f - OFFSET,
                    float(abs(music[f]).max()),
                    float(abs(effects[f]).max()),
                ]
            )
    print(
        "Dry bus 22032000 samples matched, next first sample equals tail. Music windows and gaps checked."
    )


def joined():
    film = EDIT / "v9/out/人生如梦-V9-1080p.mp4"
    for name in [film, EDIT / "v9/out/人生如梦-V9.mp4"]:
        assert digest(name.with_suffix(".srt")) == digest(SUBS)
    with av.open(str(film)) as full, av.open(str(MASTER)) as chapter:
        st = full.streams.video[0]
        full.seek((OFFSET - 1) * 1000, stream=st)
        packets = full.demux(st)
        other = chapter.demux(chapter.streams.video[0])
        first = next(p for p in packets if p.pts == OFFSET * 1000)
        for i in range(N):
            a = first if i == 0 else next(packets)
            b = next(other)
            assert a.pts - OFFSET * 1000 == b.pts and bytes(a) == bytes(b), i
        assert next(packets).pts == (OFFSET + N) * 1000
    print(
        "V9 full 1080p master [12149,25919) 13770 packets matched, both SRTs matched."
    )


if __name__ == "__main__":
    with batch():
        buses()
        joined()
