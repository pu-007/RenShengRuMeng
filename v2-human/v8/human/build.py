"""Render 6–8 s batches under the shared lock and atomically roll the chapter."""

from pathlib import Path
import os, fcntl, hashlib, json, subprocess as sp, sys
from timeline import prepare, OUT, BASE

shots = prepare()
previous = [
    BASE / line.split()[1] for line in (BASE / "clips.txt").read_text().splitlines()
]
lock = open("/tmp/rsrm-121-render.lock", "a")
ff = [
    "ffmpeg",
    "-y",
    "-nostdin",
    "-v",
    "error",
    "-xerror",
    "-threads",
    "2",
    "-filter_threads",
    "2",
]
encoded = [
    "-an",
    "-c:v",
    "libx264",
    "-bf",
    "0",
    "-threads",
    "3",
    "-preset",
    "veryfast",
    "-crf",
    "14",
    "-pix_fmt",
    "yuv420p",
    "-g",
    "90",
]


def render(s):
    start, stop = s["start"], s["stop"]
    part = OUT / (s["kind"] + ".tmp.mp4")
    with sp.Popen(
        ["node", "render.mjs", "frames", str(start), str(stop)], stdout=sp.PIPE
    ) as p:
        sp.run(
            [
                *ff,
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
                *encoded,
                part,
            ],
            stdin=p.stdout,
            check=True,
        )
        assert p.wait() == 0
    count = sp.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "v:0",
            "-show_entries",
            "stream=nb_frames",
            "-of",
            "csv=p=0",
            part,
        ]
    )
    assert int(count) == stop - start
    return part


cache = OUT / "shots"
cache.mkdir(exist_ok=True)
clips = []
for s, original in zip(shots, previous, strict=True):
    kind = s["kind"]
    assert original.exists() and (
        kind == "meme-token" or original.name.startswith(kind + "-")
    ), original
    if not s["replace"]:
        clips.append(original)
        continue
    dep = [
        "build.py",
        "render.mjs",
        "relay.mjs",
        "actors.mjs",
        "out/cursors/manifest.json",
    ]
    if kind == "dsh":
        dep.append("../../../v3-words/v3/words/out/v7/phone.png")
    if len(sys.argv) > 1 and kind not in sys.argv[1:]:
        continue
    tag = hashlib.sha256(json.dumps(s, sort_keys=True).encode())
    for name in dep:
        tag.update(Path(name).read_bytes())
    clip = cache / (s["kind"] + "-" + tag.hexdigest()[:14] + ".mp4")
    clips.append(clip)
    if clip.exists():
        continue
    fcntl.flock(lock, fcntl.LOCK_EX)
    print("render", s["start"], s["kind"], flush=True)
    render(s).replace(clip)
    fcntl.flock(lock, fcntl.LOCK_UN)
if len(sys.argv) > 1:
    sys.exit()
(OUT / "clips.txt").write_text(
    "".join("file " + os.path.relpath(clip, OUT) + "\n" for clip in clips)
)
fcntl.flock(lock, fcntl.LOCK_EX)
sp.run(
    [
        *ff,
        "-f",
        "concat",
        "-safe",
        "0",
        "-i",
        OUT / "clips.txt",
        "-c:v",
        "copy",
        "-movflags",
        "+faststart",
        OUT / "human.tmp.mp4",
    ],
    check=True,
)
(OUT / "human.tmp.mp4").replace(OUT / "human.mp4")
print("assembled", len(clips), "shots")
