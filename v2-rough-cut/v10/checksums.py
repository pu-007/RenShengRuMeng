"""Freeze the reviewed media and supporting tables in a relative SHA-256 list."""

import json

from assemble10 import FILES, OUT, WORK, render_lock, sha


def release():
    locked = {}
    for label, filename in FILES.items():
        video = json.loads((OUT / f"{label}-video.json").read_text())
        movie = OUT / filename
        locked[movie] = video["sha256"]
        locked[movie.with_suffix(".srt")] = video["srt"]
        assert movie.stat().st_size == video["bytes"]
    for name in (
        "names-final",
        "dylan",
        "sun",
        "hard",
        "ashes",
        "acts",
        "triangle-final",
        "birds",
    ):
        path = OUT / f"{name}-preview.mp4"
        report = json.loads(path.with_suffix(".json").read_text())
        locked[path] = report["sha256"]
        assert path.stat().st_size == report["bytes"] < 50_000_000
    album = OUT / "人生如梦-V10-五曲连听.flac"
    assert album.stat().st_size < 50_000_000
    files = [
        *locked,
        album,
        *sorted(OUT.glob("*.csv")),
        OUT / "inputs.json",
        OUT / "captions.json",
    ]
    target = WORK / "SHA256SUMS"
    with target.open("w") as stream:
        for path in files:
            digest = sha(path)
            if path in locked:
                assert digest == locked[path], path
            stream.write(f"{digest}  {path.name}\n")
    target.replace(OUT / target.name)


if __name__ == "__main__":
    with render_lock():
        release()
