"""Render independent, audio-free shots with the original newspaper frame numbers."""

from pathlib import Path
import fcntl
import hashlib
import json
import subprocess as sp

from PIL import Image, ImageDraw

out = Path("out/portraits")
out.mkdir(exist_ok=True, parents=True)
source = Path("out/year/paper-1080p.mp4")
plan = json.loads(Path("portraits/cues.json").read_text())


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


plan["base_sha256"] = digest(source)
assert (
    plan["base_sha256"]
    == "caf481a851353e52de609cfea0f60f2687d4e2ec377c7bc5f867c16a5a4d63d3"
)
plan["fps"] = 30
shots = plan["cues"]
contact = Image.new("RGB", (390 * 4, 220 * len(shots)))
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
lock = open("/tmp/rsrm-121-render.lock", "a")
previous = 0
for index, cue in enumerate(shots):
    a, b = cue["in"], cue["out"]
    assert previous <= a < b <= 8262
    previous = b
    assert all(
        b <= left or a >= right
        for left, right in [(1932, 2082), (6792, 7092), (7092, 8022)]
    )
    name = f"{cue['model']}-{a}-{b}.mp4"
    temp = out / "render.part.mp4"
    overlay = f"[0:v][1:v]overlay=x={cue['x']-256}:y={cue['y']-442}:shortest=1:format=yuv420[v]"
    fcntl.flock(lock, fcntl.LOCK_EX)
    with sp.Popen(
        ["node", "portraits/actors.mjs", str(index)], stdout=sp.PIPE
    ) as actor:
        sp.run(
            ff
            + [
                "-ss",
                f"{a/30:.8f}",
                "-i",
                source,
                "-f",
                "image2pipe",
                "-framerate",
                "30",
                "-vcodec",
                "png",
                "-i",
                "-",
                "-filter_complex",
                overlay,
                "-map",
                "[v]",
                "-an",
                "-frames:v",
                str(b - a),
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
                temp,
            ],
            stdin=actor.stdout,
            check=True,
        )
        if actor.wait():
            raise RuntimeError(name)
    stream = json.loads(
        sp.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-count_frames",
                "-show_entries",
                "stream=width,height,r_frame_rate,nb_read_frames",
                "-of",
                "json",
                temp,
            ]
        )
    )["streams"]
    assert stream == [
        dict(width=1920, height=1080, r_frame_rate="30/1", nb_read_frames=str(b - a))
    ], stream
    temp.replace(out / name)
    cue.update(file=name, frames=b - a, sha256=digest(out / name))
    for col, offset in enumerate([14, 28, round((b - a) * 0.65), b - a - 14]):
        dest = out / f"f{a+offset}.png"
        sp.run(
            ff + ["-ss", str(offset / 30), "-i", out / name, "-frames:v", "1", dest],
            check=True,
        )
        with Image.open(dest) as image:
            phone = image.resize((390, 220), Image.Resampling.LANCZOS)
            ImageDraw.Draw(phone).text(
                (2, 0), str(a + offset), fill="#ad2820", font_size=12
            )
            contact.paste(phone, (col * 390, index * 220))
    print(name, cue["frames"], cue["sha256"], flush=True)
    fcntl.flock(lock, fcntl.LOCK_UN)
contact.save(out / "phone.jpg", quality=96)
(out / "manifest.part.json").write_text(
    json.dumps(plan, ensure_ascii=False, indent=2) + "\n"
)
(out / "manifest.part.json").replace(out / "manifest.json")
