"""Decode every frame. Check both edits against the render sequence and press."""

from pathlib import Path
import hashlib, json, os, statistics, subprocess as sp
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from finish import out, count, ffmpeg, exclusive

words = Path(os.environ.get("WORDS_DIR", "../../../../v3-words/v3/words/out"))
plates = out / "stills"
plates.mkdir(exist_ok=True)
reports = Path("reports")
reports.mkdir(exist_ok=True)
proof = {}
marks = [
    0,
    24,
    54,
    70,
    78,
    83,
    88,
    91,
    96,
    99,
    102,
    103,
    104,
    107,
    111,
    117,
    122,
    130,
    136,
    157,
    195,
    221,
    225,
    239,
]


def render_stats():
    by_frame = {}
    for path in sorted(out.glob("final-*.json"), key=lambda path: path.stat().st_mtime):
        record = json.loads(path.read_text())
        assert (
            record["device"]["backend"] == "VULKAN"
            and "5070 Ti Laptop GPU" in record["device"]["renderer"]
        )
        assert record["peak_c"] < 78 and record["free_mib"] >= 4096 and record["seconds"] < 60
        for frame in record["frames"]:
            assert frame["samples"] == 32 and frame["engine"] == "BLENDER_EEVEE"
            by_frame[frame["f"]] = record
    assert set(by_frame) == set(range(240))
    logs = {record["tag"]: record for record in by_frame.values()}
    runs = list(logs.values())
    elapsed = [frame["sec"] for r in runs for frame in r["frames"]]
    return dict(
        engine="BLENDER_EEVEE",
        samples=32,
        device=runs[0]["device"],
        frames=len(by_frame),
        batches=len(logs),
        max_c=max(r["peak_c"] for r in runs),
        min_free_mib=min(r["free_mib"] for r in runs),
        median_frame_s=statistics.median(elapsed),
        max_batch_s=max(r["seconds"] for r in runs),
        wall_in_jobs_s=round(sum(r["seconds"] for r in runs), 2),
        jobs=[
            {k: v for k, v in r.items() if k != "frames"}
            | dict(span=[r["frames"][0]["f"], r["frames"][-1]["f"] + 1])
            for r in runs
        ],
    )


def save_still(name, frame):
    im = Image.fromarray(frame)
    im.save(plates / (name + ".jpg"), quality=95, subsampling=0)
    proof[name] = im.resize((480, 270), Image.Resampling.LANCZOS)


def decode(name):
    video = out / (name + ".mp4")
    (stream,) = json.loads(
        sp.check_output(["ffprobe", "-v", "error", "-show_streams", "-of", "json", video])
    )["streams"]
    assert (
        stream["width"] == 1920 and stream["height"] == 1080 and stream["avg_frame_rate"] == "30/1"
    )
    assert int(stream["nb_frames"]) == count[name]
    first = 70 if name == "opening" else 0
    sequence = out / ("final" if name == "clean" else "edited")
    differences = []
    consecutive = []
    prev = None
    with sp.Popen(
        [*ffmpeg, "-i", video, "-map", "0:v", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"],
        stdout=sp.PIPE,
    ) as proc:
        for n in range(count[name]):
            f = first + n
            frame = np.frombuffer(proc.stdout.read(1920 * 1080 * 3), dtype=np.uint8).reshape(
                (1080, 1920, 3)
            )
            current = frame[::4, ::4].astype(np.int16)
            if prev is not None:
                consecutive.append(float(np.mean(np.abs(current - prev))))
            prev = current
            if name == "opening" or f in marks or (name == "climax" and f < 123 and f >= 70):
                ref = np.asarray(Image.open(sequence / f"f{f:03d}.png"))[::4, ::4, :3]
                differences.append(float(np.mean(np.abs(current - ref))))
            if (
                name == "climax"
                and f in marks
                or name == "opening"
                and n in [0, 18, 33, 34, 52]
                or name == "clean"
                and f in [70, 88, 104, 220]
            ):
                save_still(f"{name}-{n:03d}", frame)
        assert proc.stdout.read(1) == b"" and proc.wait() == 0
    assert max(differences) < 6
    if name == "climax":
        press = np.asarray(Image.open(out / "press.png"))[::4, ::4, :3]
        assert float(np.mean(np.abs(current - press))) < 5
    return dict(
        sha256=hashlib.sha256(video.read_bytes()).hexdigest(),
        size_bytes=video.stat().st_size,
        decoded=len(consecutive) + 1,
        stream=stream["codec_name"],
        fps=stream["avg_frame_rate"],
        pixel=stream["pix_fmt"],
        source_rgb_mae_max=round(max(differences), 4),
        compared=len(differences),
        largest_rgb_step=round(max(consecutive), 3),
        largest_change_at=int(np.argmax(consecutive)) + 1,
        tail_rgb_step_max=round(max(consecutive[175:205]), 3) if first == 0 else None,
    )


def grid(name, names, cols):
    dest = Image.new("RGB", (480 * cols, 300 * ((len(names) + cols - 1) // cols)), "#07141e")
    pen = ImageDraw.Draw(dest)
    font = ImageFont.load_default(size=16)
    for i, label in enumerate(names):
        x = i % cols * 480
        y = i // cols * 300
        dest.paste(proof[label], (x, y))
        n = int(label.rsplit("-", 1)[1])
        pen.text(
            (x + 12, y + 274), f"{label}    00:00:{n//30:02}:{n%30:02}", fill="#e8d8af", font=font
        )
    dest.save(out / (name + ".jpg"), quality=94)


stats = render_stats()
(reports / "device.json").write_text(json.dumps(stats, indent=2) + "\n")
(reports / "scene-health.json").write_text((out / "scene-report.json").read_text().strip() + "\n")
results = {}
for name in count:
    with exclusive():
        results[name] = decode(name)
    print(name, results[name], flush=True)
with exclusive():
    raw = sp.check_output(
        [
            *ffmpeg,
            "-i",
            "../out/chronology/opening.mp4",
            "-vf",
            r"select=eq(n\,53)",
            "-frames:v",
            "1",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-",
        ]
    )
    save_still("title-053", np.frombuffer(raw, dtype=np.uint8).reshape(1080, 1920, 3))
    for label, path in [("words-1319", words / "frame-1319.png"), ("press-000", out / "press.png")]:
        save_still(label, np.asarray(Image.open(path).convert("RGB")))
    grid("contact", [f"climax-{n:03d}" for n in marks], 4)
    grid(
        "cuts",
        [
            "opening-000",
            "opening-018",
            "opening-033",
            "opening-034",
            "opening-052",
            "title-053",
            "words-1319",
            "climax-000",
            "climax-088",
            "climax-104",
            "climax-117",
            "climax-195",
            "climax-221",
            "climax-225",
            "climax-239",
            "press-000",
        ],
        4,
    )
    grid("clean", ["clean-070", "clean-088", "clean-104", "clean-220"], 2)
poses = json.loads((out / "motion.json").read_text())
assert min(range(240), key=lambda i: poses[i]["pad_z"]) == 107
assert next(i for i, p in enumerate(poses) if p["hip_z"] - 0.108 <= p["pad_z"]) == 104
assert abs(poses[104]["pad_z"] - poses[107]["pad_z"] - 0.036) < 0.0001
results["motion"] = [poses[f] for f in (0, 70, 88, 96, 103, 104, 107, 117, 120, 128, 157, 195, 239)]
(reports / "verification.json").write_text(json.dumps(results, indent=2) + "\n")
