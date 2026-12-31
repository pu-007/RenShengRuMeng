"""From v3/paper run python v5/render.py [cast | names | publish]."""

import fcntl
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess as sp
import sys

from PIL import Image

out = Path("out/v5")
out.mkdir(exist_ok=True, parents=True)
old = Path("out/portraits")
source = Path("out/year/paper-1080p.mp4")
cast = Path(os.environ.get("PAPER_CAST", "../../../v3-words/v3/words/out/cast"))
manifest = json.loads((old / "manifest.json").read_text())
actors = {row["in"]: row for row in json.loads(Path("v5/cast.json").read_text())}
lock = open("/tmp/rsrm-121-render.lock", "a")
os.environ["DISABLE_SYSTEM_FONTS_LOAD"] = "1"
ff = [
    "ffmpeg",
    "-v",
    "error",
    "-xerror",
    "-y",
    "-threads",
    "2",
    "-filter_threads",
    "1",
    "-filter_complex_threads",
    "1",
]
raw = ["-f", "rawvideo", "-pix_fmt", "rgba", "-framerate", "30", "-s"]
codec = [
    "-an",
    "-c:v",
    "libx264",
    "-threads:v",
    "2",
    "-preset",
    "veryfast",
    "-crf",
    "15",
    "-pix_fmt",
    "yuv420p",
]


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def encode(name, args, commands):
    tmp = out / (name + ".part.mp4")
    with sp.Popen(ff + args + codec + [tmp], stdin=sp.PIPE) as enc:
        for cmd in commands:
            sp.run(cmd, stdout=enc.stdin, check=True)
        enc.stdin.close()
        if enc.wait():
            raise RuntimeError(name)
    tmp.replace(out / name)


def render_actor(cue):
    a = cue["in"]
    geom = actors[a]
    with Image.open(cast / (geom["actor"] + ".png")) as image:
        crop = list(image.getbbox())
    if cue["pose"] == "bust" and geom["actor"] == "claude":
        crop[3] = 846
    cue.update(geom, crop=crop, blink=a + round(cue["frames"] * 0.67))
    cue.pop("scale")
    args = (
        ["-ss", str(a / 30), "-i", source]
        + raw
        + [
            "512x512",
            "-i",
            "-",
            "-filter_complex",
            f"[0:v][1:v]overlay={cue['x']-256}:{cue['y']-430}:shortest=1:format=yuv420[v]",
            "-map",
            "[v]",
        ]
    )
    encode(cue["file"], args, [["node", "v5/cast.mjs", cast, json.dumps(cue)]])


def render_cast():
    assert digest(source) == manifest["base_sha256"]
    for cue in manifest["cues"]:
        name = cue["file"]
        if cue["in"] in actors:
            fcntl.flock(lock, fcntl.LOCK_EX)
            render_actor(cue)
            fcntl.flock(lock, fcntl.LOCK_UN)
            cue["sha256"] = digest(out / name)
        else:
            assert digest(old / name) == cue["sha256"]
            shutil.copyfile(old / name, out / name)
        print(name, cue["frames"], flush=True)
    manifest.pop("palette")
    manifest["source"] = "V5 作者提供六张角色图，其他角色沿用 V4 报纸插画"
    manifest["cast_sha256"] = {
        p.name: digest(p)
        for p in [
            cast / "eyes.json",
            *(cast / (row["actor"] + ".png") for row in actors.values()),
        ]
    }
    (out / "cast.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n"
    )


def render_names():
    fcntl.flock(lock, fcntl.LOCK_EX)
    commands = [
        ["node", "v5/names.mjs", str(i), str(i + 48)] for i in range(0, 480, 48)
    ]
    encode("names.mp4", raw + ["1920x1080", "-i", "-"], commands)
    sp.run([sys.executable, "v5/audio.py"], check=True)
    fcntl.flock(lock, fcntl.LOCK_UN)


def publish():
    data = json.loads((out / "cast.json").read_text())
    data["cues"].append(
        {
            "in": 5802,
            "out": 6282,
            "frames": 480,
            "file": "names.mp4",
            "model": "names",
            "topic": "元素、星辰、诗文与社区轨道梗",
            "sha256": digest(out / "names.mp4"),
        }
    )
    data["cues"].sort(key=lambda cue: cue["in"])
    data["names_sha256"] = {
        name: digest(out / name)
        for name in ["names-mix.wav", "names-foley.wav", "names.srt"]
    }
    (out / "manifest.part.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    )
    sp.run([sys.executable, "v5/check.py", out / "manifest.part.json"], check=True)
    (out / "manifest.part.json").replace(out / "manifest.json")
    print("manifest.json", digest(out / "manifest.json"))


if __name__ == "__main__":
    tasks = {"cast": render_cast, "names": render_names, "publish": publish}
    with (out / "build.lock").open("a") as build:
        fcntl.flock(build, fcntl.LOCK_EX)
        for name in sys.argv[1:] or tasks:
            tasks[name]()
