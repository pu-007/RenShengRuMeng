"""Confirm the editor ingested the corrected stream, dry stem and sidecars."""

import av
import numpy as np
from scipy.io import wavfile
from reference import EDITOR, OFFSET, OUT, N, batch, digest, sheet
from verify import MASTER

film = EDITOR / "v10/out/人生如梦-V10-1080p.mp4"
review = film.with_name("人生如梦-V10.mp4")
with batch(), av.open(str(film)) as movie, av.open(str(MASTER)) as chapter:
    st = movie.streams.video[0]
    movie.seek(OFFSET * 1000, stream=st)
    master = movie.demux(st)
    source = chapter.demux(video=0)
    for i in range(N):
        p, q = next(master), next(source)
        assert p.pts - q.pts == p.dts - q.dts == OFFSET * 1000
        assert bytes(p) == bytes(q), i
    print(N, "V10 1080p video packets, PTS, DTS matched", digest(MASTER))
    _, dry = wavfile.read(OUT / "chapter-foley.wav", mmap=True)
    bus = np.memmap(
        EDITOR / "v10/work/effects.f32", dtype=np.float32, mode="r"
    ).reshape(-1, 2)
    assert np.array_equal(bus[OFFSET * 1600 : (OFFSET + N) * 1600], dry)
    print(
        "V10 dry track matches",
        len(dry),
        "samples. Alternate water sound is in final mix.",
    )
    expected = (OUT / "sidecar.sha256").read_text().split()[0]
    for path in (film, review):
        assert digest(path.with_suffix(".srt")) == expected
    print("Both V10 sidecars match", expected)
sheet(
    "joined.jpg",
    [
        (label, src, ids, 0)
        for ids in ([16002, 16696, 16714, 16763], [23691, 23753, 23814, 23894])
        for label, src in [("1080p", film), ("review", review)]
    ],
    352,
)
print("PASS")
