"""Uninterrupted previews at film gain, and matched active-voice auditions."""

import sys

import numpy as np
import soundfile as sf
from remix import (
    BASE,
    HUMAN,
    NEWS,
    OUT,
    RATE,
    STEP,
    V9,
    WORK,
    interval,
    pcm,
    render_lock,
    save,
    sha,
)

# isort: split
from film import alignment, ff, probe
from publish import TITLES
from rebalance import level
from separate import decode

MASTER = BASE / TITLES["master"]
PAIRS = {
    "names": (7350, 8400),
    "dylan": (8270, 8990),
    "sun": (13769, 14489),
    "hard": (23009, 23729),
}
FINAL = {
    "ashes": (9930, 10200),
    "acts": (11270, 12305),
    "triangle-final": (23624, 24059),
}


def make(name, a, b, paths, captions, match=False):
    samples = (b - a) * STEP
    pieces, args, filters, sources = [], [], [], []
    for i, (path, offset, label) in enumerate(paths):
        sources.append([str(path), sha(path), offset])
        old = label == "V9 B"
        data = pcm(V9 / "work/water-B/master.f32" if old else WORK / "mix.f32")[
            interval(a, b)
        ].copy()
        fade = np.sin(np.linspace(0, np.pi / 2, 480))[:, None] ** 2
        data[:480] *= fade
        data[-480:] *= fade[::-1]
        if match:
            data *= 10 ** ((-16 - level(data)["LUFS"]) / 20)
        pieces.append(data)
        args.extend(
            [
                "-threads",
                "3",
                "-ss",
                f"{(a - offset) / 30:.9f}",
                "-t",
                f"{(b - a) / 30:.9f}",
                "-i",
                path,
            ]
        )
        graph = (
            f"[{i}:v]trim=end_frame={b - a},settb=1/30,setpts=N+{a},"
            f"subtitles={captions}:force_style='FontName=Noto Sans CJK SC,FontSize=17,MarginV=6',"
            "scale=1280:720:flags=lanczos,setpts=PTS-STARTPTS"
        )
        if label:
            graph += (
                f",drawtext=font='Noto Sans CJK SC':text='{label}':fontsize=21:fontcolor=white:"
                "x=14:y=8:box=1:boxcolor=black@0.8:boxborderw=4"
            )
        filters.append(graph + f"[v{i}]")
    filters.append(
        "".join(f"[v{i}]" for i in range(len(paths)))
        + f"concat=n={len(paths)}:v=1:a=0[v]"
    )
    wav = WORK / f"{name}-preview.wav"
    sf.write(wav, np.concatenate(pieces), RATE, subtype="FLOAT")
    target = WORK / f"{name}-preview.mp4"
    ff(
        *args,
        "-i",
        wav,
        "-filter_complex",
        ";".join(filters),
        "-map",
        "[v]",
        "-map",
        f"{len(paths)}:a",
        "-c:v",
        "libx264",
        "-threads",
        "5",
        "-crf",
        "18",
        "-preset",
        "veryfast",
        "-r",
        "30",
        "-g",
        "120",
        "-pix_fmt",
        "yuv420p",
        "-c:a",
        "aac",
        "-b:a",
        "320k",
        "-movflags",
        "+faststart",
        target,
    )
    video, audio = probe(target)["streams"]
    assert int(video["nb_frames"]) == len(paths) * (b - a)
    assert abs(int(audio["duration_ts"]) - samples * len(paths)) < 49
    decoded = decode(target)[: samples * len(paths)].reshape(len(paths), samples, 2)
    metrics = [level(part) for part in decoded]
    if match:
        assert abs(metrics[0]["LUFS"] - metrics[1]["LUFS"]) < 0.1
    sync = [
        alignment(x[RATE : 2 * RATE], y[RATE : 2 * RATE])
        for x, y in zip(decoded, pieces)
    ]
    assert all(s["lag"] == 0 for s in sync)
    assert target.stat().st_size < 50_000_000 and max(m["dBTP"] for m in metrics) < -1
    ff("-threads", "3", "-i", target, "-f", "null", "-")
    path = OUT / target.name
    target.replace(path)
    report = {
        "sources": sources,
        "frames": [a, b],
        "captions": sha(captions),
        "sha256": sha(path),
        "bytes": path.stat().st_size,
        "metrics": metrics,
        "sync": sync,
    }
    save(path.with_suffix(".json"), report)
    print(
        path.name,
        report["bytes"],
        report["sha256"],
        [m["LUFS"] for m in metrics],
        flush=True,
    )


if __name__ == "__main__":
    for name in sys.argv[1:] or PAIRS:
        with render_lock():
            if name in FINAL:
                make(
                    name,
                    *FINAL[name],
                    [(OUT / "人生如梦-V10-1080p.mp4", 0, "")],
                    OUT / "人生如梦-V10.srt",
                )
            elif name == "names-final":
                make(
                    name,
                    7350,
                    8400,
                    [(MASTER, 0, "V9 B"), (OUT / "人生如梦-V10-1080p.mp4", 0, "V10")],
                    OUT / "人生如梦-V10.srt",
                )
            elif name == "triangle":
                make(
                    name,
                    23624,
                    23984,
                    [(HUMAN / "preview.mp4", 23624 - 480, "")],
                    MASTER.with_suffix(".srt"),
                )
            elif name == "birds":
                make(
                    name,
                    24299,
                    25559,
                    [(HUMAN / "human.mp4", 12149, "")],
                    OUT / "人生如梦-V10.srt",
                )
            else:
                a, b = PAIRS[name]
                picture, offset = (
                    (NEWS / "names.mp4", a) if name == "names" else (MASTER, 0)
                )
                make(
                    name,
                    a,
                    b,
                    [(MASTER, 0, "V9 B"), (picture, offset, "V10")],
                    MASTER.with_suffix(".srt"),
                    name != "names",
                )
