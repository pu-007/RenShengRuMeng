"""Render 6–8 s batches under the shared lock and atomically roll the chapter."""

from pathlib import Path
import fcntl, hashlib, json, subprocess as sp, sys
from tables import prepare, OUT

prepare()
old = Path("../../v5/human/out/master.mp4")
assert (
    hashlib.file_digest(old.open("rb"), "sha256").hexdigest()
    == "cf2279352fd09e83dbc4148165521c67cd5d104909dd372e849d81cb0bd70804"
)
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
    if s["old"] is not None:
        sp.run(
            [
                *ff,
                "-ss",
                str(s["old"] / 30),
                "-i",
                old,
                "-frames:v",
                str(stop - start),
                *encoded,
                part,
            ],
            check=True,
        )
    else:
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
for s in json.loads((OUT / "shots.json").read_text()):
    dep = ["build.py"]
    if s["old"] is None:
        dep += ["render.mjs", "park.mjs" if s["q"] == 6 else "plates.mjs"]
    tag = hashlib.sha256(json.dumps(s, sort_keys=True).encode())
    for name in dep:
        tag.update(Path(name).read_bytes())
    clip = cache / (s["kind"] + "-" + tag.hexdigest()[:14] + ".mp4")
    clips.append(clip)
    if clip.exists() or (len(sys.argv) > 1 and s["kind"] not in sys.argv[1:]):
        continue
    fcntl.flock(lock, fcntl.LOCK_EX)
    print("render", s["start"], s["kind"], flush=True)
    render(s).replace(clip)
    fcntl.flock(lock, fcntl.LOCK_UN)
if len(sys.argv) > 1:
    sys.exit()
(OUT / "clips.txt").write_text(
    "".join("file " + str(clip.relative_to(OUT)) + "\n" for clip in clips)
)
fcntl.flock(lock, fcntl.LOCK_EX)
sp.run(
    [
        *ff,
        "-f",
        "concat",
        "-i",
        OUT / "clips.txt",
        "-c:v",
        "copy",
        "-movflags",
        "+faststart",
        OUT / "master.tmp.mp4",
    ],
    check=True,
)
(OUT / "master.tmp.mp4").replace(OUT / "master.mp4")
print("assembled", len(clips), "shots")
