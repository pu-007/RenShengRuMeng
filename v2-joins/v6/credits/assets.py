"""Input paths and locally supplied visual evidence for the V6 closing reel."""

import functools
from contextlib import contextmanager
import fcntl
import hashlib
import io
import os
from pathlib import Path
import subprocess
import xml.etree.ElementTree as ET

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
TREES = ROOT.parent
OUT = HERE / "out"
OUT.mkdir(exist_ok=True)
RIVER = TREES / "v2-finale/blender/finale/v6"
DELIVERY = RIVER / "delivery"
HUMAN = TREES / "v2-human/v6/human/out"
ZITHER = TREES / "local/assets/audio/纯筝版-在水一方-玉面小嫣然.mp3"
SCREEN = Path(
    os.getenv(
        "ORCA_SCREENSHOT",
        TREES / "local/screen.png",
    )
)
HERO = Path(os.getenv("PROFILE_HERO", TREES / "local/hero.svg"))
OLD = TREES / "local/dist/video/2026-ai-year-in-review.mp4"
RETAKE = Path("/var/tmp/rsrm-prologue/v2/out/prologue-v2-full.mp4")
PAIR = RIVER.parent / "distance/ab-150.png"
SEAT = TREES / "v3-fall/v3/fall/v5/out/motion"
EVIDENCE = [
    TREES / p
    for p in [
        "v3-swarm/v3/swarm/out/phrased/frames/f0198.jpg",
        "v3-paper/v3/paper/out/v5/frames/4956.png",
        "v3-words/v3/words/out/v5/frame-562.jpg",
        "v3-fall/v3/fall/v5/out/motion/f104.png",
    ]
]
MASKS = [(5, 553, 265, 740), (6, 784, 265, 821)]
SIZE = (1920, 1080)


@contextmanager
def render_lock():
    with open("/tmp/rsrm-121-render.lock", "a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        yield


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


@functools.cache
def font(size, face="serif"):
    if face == "mono":
        return ImageFont.truetype(str(ROOT / "assets/fonts/jetbrains-mono/JetBrainsMono.ttf"), size)
    if face == "italic":
        return ImageFont.truetype("/mnt/c/Windows/Fonts/georgiai.ttf", size)
    if face == "ink":
        return ImageFont.truetype("/mnt/c/Windows/Fonts/STXINGKA.TTF", size)
    weight = {
        "serif": "SerifCJK-SemiBold",
        "light": "SerifCJK-Regular",
        "sans": "SansCJK-Regular",
        "bold": "SansCJK-Bold",
    }[face]
    return ImageFont.truetype("/usr/share/fonts/noto-cjk/Noto" + weight + ".ttc", size, index=2)


@functools.cache
def desktop():
    assert sha(SCREEN) == "495e5302eb19cc9fe2ea547f23b91a9e4c86ef7aa60d590c1fdbb99e3ae06cf7"
    im = Image.open(SCREEN).convert("RGB")
    assert im.size == (1308, 905)
    for box in MASKS:
        im.paste("#272727", box)
    im.save(OUT / "orca-safe.png")
    return im


@functools.cache
def signature():
    # The hero's script lettering is one vector path. Keep its ink and trails.
    assert sha(HERO) == "e9c698090345e724b21191fd3677518fb2356bc7c8fbc318826b408aebddd004"
    svg = ET.parse(HERO).getroot()
    group = svg.find("{*}g")
    for node in list(group):
        if node.tag.endswith(("text", "rect", "ellipse")) or node.get("class") == "light":
            group.remove(node)
    word = group.find("{*}path[@transform]")
    word.set("transform", "translate(-63 0) " + word.get("transform"))
    for path in group.findall("{*}path"):
        if path.get("opacity"):
            path.set("opacity", ".64")
    raw = subprocess.check_output(["rsvg-convert", "-w", "1680"], input=ET.tostring(svg))
    art = Image.open(io.BytesIO(raw)).convert("RGBA")
    d = ImageDraw.Draw(art)
    d.text((1162, 335), "（", font=font(99, "light"), fill="#b1e5f3", anchor="ls")
    d.text((1254, 335), "ZP", font=font(114, "italic"), fill="#cef3fa", anchor="ls")
    d.text((1406, 335), "）", font=font(99, "light"), fill="#b1e5f3", anchor="ls")
    return art


@functools.cache
def delta():
    raw = subprocess.check_output(
        [
            "git",
            "--no-pager",
            "diff",
            "--no-color",
            "-U2",
            "e72881e",
            "037bb2e",
            "--",
            "blender/finale/build.py",
        ],
        cwd=ROOT,
    )
    (OUT / "build.diff").write_bytes(raw)
    lines = raw.decode().splitlines()
    i = next(
        i for i, line in enumerate(lines) if line.startswith("-") and "st.key(move.inputs" in line
    )
    return [lines[i - 1], lines[i], lines[i + 2], lines[i + 3]]


@functools.cache
def evidence(path, w):
    im = Image.open(path).convert("RGB")
    return im.resize((w, round(w * im.height / im.width)), Image.Resampling.LANCZOS)


def proof_stills():
    for source, frame, filename in [(OLD, 943, "first"), (RETAKE, 808, "retake")]:
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-v",
                "error",
                "-threads",
                "1",
                "-ss",
                str(frame / 30),
                "-i",
                source,
                "-frames:v",
                "1",
                "-threads",
                "1",
                OUT / (filename + ".png"),
            ],
            check=True,
        )
