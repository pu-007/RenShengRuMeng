"""Decode both shots, verify the source plates, dry tracks and three cuts."""

from pathlib import Path
import csv, hashlib, json, os, statistics, subprocess as sp
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.io import wavfile
from scipy.signal import resample_poly
from roll import v6_index
from finish import out, count, ffmpeg, exclusive

words = Path(os.environ.get("WORDS_DIR", "../../../../v3-words/v3/words/out/v7"))
plates = out / "stills"
plates.mkdir(exist_ok=True)
reports = Path("reports")
reports.mkdir(exist_ok=True)
proof = {}
marks = {
    "opening": [
        0,
        20,
        35,
        36,
        45,
        58,
        72,
        82,
        83,
        88,
        94,
        99,
        103,
        104,
        107,
        117,
        122,
        123,
        139,
        145,
        149,
        157,
        168,
        179,
    ],
    "climax": [
        0,
        4,
        9,
        12,
        20,
        32,
        46,
        47,
        54,
        61,
        68,
        74,
        83,
        88,
        96,
        102,
        103,
        104,
        107,
        117,
        120,
        128,
        139,
        145,
        157,
        167,
        183,
        209,
    ],
}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def render_stats():
    by_frame = {}
    for path in sorted(out.glob("final-*.json"), key=lambda path: path.stat().st_mtime):
        record = json.loads(path.read_text())
        assert (
            record["device"]["backend"] == "VULKAN"
            and "5070 Ti Laptop GPU" in record["device"]["renderer"]
        )
        assert record["peak_c"] < 78 and record["free_mib"] >= 4096 and record["seconds"] < 60
        (quality,) = [
            json.loads(line[8:])
            for line in path.with_suffix(".log").read_text().splitlines()
            if line.startswith("QUALITY ")
        ]
        assert quality == dict(
            resolution=[1920, 1080],
            depth="16",
            shadow=[4, 10],
            trace="SCREEN",
            screen_quality=0.75,
            fast_gi=True,
        )
        for frame in record["frames"]:
            assert frame["samples"] == 64 and frame["engine"] == "BLENDER_EEVEE"
            with (out / "final" / ("f%03d.png" % frame["f"])).open("rb") as raw:
                assert raw.read(26)[16:26] == bytes.fromhex("00000780000004381002")
            by_frame[frame["f"]] = record
    previous = json.loads(Path("../v6/reports/device.json").read_text())
    assert previous["samples"] == 64 and previous["settings"] == quality
    copied = json.loads((out / "reuse.json").read_text())
    assert not set(by_frame).intersection(map(int, copied))
    assert set(by_frame).union(map(int, copied)) == set(range(390))
    for key, entry in copied.items():
        old = entry["v6"]
        assert v6_index(int(key)) == old and any(
            run["span"][0] <= old < run["span"][1] for run in previous["jobs"]
        )
        plate = out / "final" / f"f{int(key):03d}.png"
        with plate.open("rb") as src:
            assert src.read(26)[16:26] == bytes.fromhex("00000780000004381002")
        assert (
            digest(plate) == entry["sha256"] == digest(Path("../v6/out/final") / f"f{old:03d}.png")
        )
    scene = out / "midnight-v007.blend"
    assert (
        hashlib.sha256(scene.read_bytes() + Path("shoot.py").read_bytes()).hexdigest()
        == (out / "roll.sha256").read_text()
    )
    logs = {record["tag"]: record for record in by_frame.values()}
    runs = list(logs.values())
    elapsed = [frame["sec"] for r in runs for frame in r["frames"]]
    return dict(
        engine="BLENDER_EEVEE",
        samples=64,
        settings=quality,
        device=runs[0]["device"],
        frames=len(by_frame),
        reused=len(copied),
        scene_sha256=digest(scene),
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
    if name in (
        "climax-000",
        "climax-047",
        "climax-088",
        "climax-104",
        "climax-209",
        "opening-000",
        "opening-088",
        "opening-104",
        "opening-145",
        "opening-179",
        "phone-000",
        "title-000",
        "words-1259",
    ):
        im.save(out / (name + ".png"))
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
    assert int(stream["nb_frames"]) == count[name] and stream["codec_name"] == "h264"
    assert stream["time_base"] == "1/30000" and stream["pix_fmt"] == "yuv420p"
    assert all(stream[k] == "bt709" for k in ("color_space", "color_primaries", "color_transfer"))
    first = 0 if name == "opening" else 180
    sequence = out / "graded"
    differences = []
    consecutive = []
    still_region = []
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
                if name == "climax" and n > 104:
                    # The locked camera leaves the bookcase clear of the actor and cursor.
                    still_region.append(
                        float(np.abs(current[45:194, :60] - prev[45:194, :60]).mean())
                    )
            prev = current
            ref = np.asarray(Image.open(sequence / f"f{f:03d}.png"))[::4, ::4, :3]
            differences.append(float(np.mean(np.abs(current - ref))))
            if n in marks[name]:
                save_still(f"{name}-{n:03d}", frame)
        assert proc.stdout.read(1) == b"" and proc.wait() == 0
    assert max(differences) < 6
    if name == "climax":
        assert max(consecutive[175:]) < 2.5
        assert max(still_region) < 3
    else:
        assert max(consecutive) > 7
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
        tail_rgb_step_max=round(max(consecutive[175:]), 3) if still_region else None,
        bookshelf_step_max=round(max(still_region), 3) if still_region else None,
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
            (x + 12, y + 274),
            f"{label}    00:{n//1800:02}:{n//30%60:02}:{n%30:02}",
            fill="#e8d8af",
            font=font,
        )
    dest.save(out / (name + ".jpg"), quality=94)


def sample(src, n, label):
    buf = sp.check_output(
        [
            *ffmpeg,
            "-ss",
            str(n / 30),
            "-i",
            src,
            "-frames:v",
            "1",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-",
        ]
    )
    frame = np.frombuffer(buf, dtype=np.uint8).reshape(1080, 1920, 3)
    save_still(label, frame)
    return frame


def inspect(name):
    with exclusive():
        info = decode(name)
        grid(name + "-frames", [f"{name}-{n:03d}" for n in marks[name]], 4)
    print(name, info, flush=True)
    return info


def sound_check(name):
    target = out / (name + ".wav")

    def load(path):
        rate, signal = wavfile.read(path)
        assert (
            rate == 48000 and signal.dtype == np.float32 and signal.shape == (count[name] * 1600, 2)
        )
        assert np.isfinite(signal).all() and not signal[103 * 1600 : 104 * 1600].any()
        return signal

    mix = load(target)
    parts = {
        key: load(out / "stems" / f"{name}-{key}.wav")
        for key in ["room", "type", "chair", "breath"]
    }
    error = float(np.abs(mix - sum(parts.values())).max())
    assert error < 2e-7
    first = 36 if name == "opening" else 12
    assert not parts["type"][: first * 1600].any()
    assert not parts["type"][103 * 1600 :].any()
    assert np.argmax(np.abs(parts["type"])) // 3200 == 88
    assert np.abs(parts["chair"][104 * 1600 : 105 * 1600]).max() > 0.25
    peak = float(20 * np.log10(np.max(np.abs(resample_poly(mix, 4, 1, axis=0)))))
    assert peak < -2
    levels = {}
    for f in (0, first, 88, 103, 104, 145, 157):
        value = np.max(np.abs(mix[f * 1600 : (f + 1) * 1600]))
        levels[f] = round(float(value), 6)
    return dict(
        sha256=digest(target),
        samples=len(mix),
        peak_4x_dbtp=round(peak, 3),
        stem_sum_error=error,
        frame_peak=levels,
    )


def verify_cues():
    poses = json.loads((out / "motion.json").read_text())
    assert [p["index"] for p in poses] == list(range(390))
    assert [p["frame"] for p in poses] == list(range(180)) + list(range(210))
    assert all(p["origin"] == poses[284]["origin"] for p in poses[284:])
    previous = json.loads(Path("../v6/reports/verification.json").read_text())
    anchors = {a["frame"]: a for a in previous["anchors"]}
    for index in (104, 274):
        assert anchors[index - 1]["hip_z"] - 0.108 > anchors[index - 1]["pad_z"]
        assert anchors[index]["hip_z"] - 0.108 <= anchors[index]["pad_z"]
        assert abs(anchors[index]["pad_z"] - anchors[index + 3]["pad_z"] - 0.036) < 0.0001
    assert anchors[120]["hinge"] < anchors[128]["hinge"]
    start = {"opening": 0, "climax": 11601}
    with Path("cue.csv").open() as cues:
        for cue in csv.DictReader(cues):
            shot = cue["shot"]
            local = int(cue["local_frame"])
            master = int(cue["master_frame"])
            assert master == local + start[shot] and 0 <= local <= count[shot]
            assert int(cue["master_48k_sample"]) == master * 1600
            assert int(cue["local_48k_sample"]) == local * 1600
            assert (
                cue["master_timecode_30"]
                == f"00:{master//1800:02}:{master//30%60:02}:{master%30:02}"
            )
    with Path("../../../../v2-rough-cut/v7/out/timeline.csv").open() as timeline:
        windows = {
            r["chapter"]: [int(r["in"]), int(r["out_exclusive"])] for r in csv.DictReader(timeline)
        }
    for name in count:
        assert windows[name] == [start[name], start[name] + count[name]]
    assert windows["titles"][0] == 180 and windows["words"][1] == 11601
    assert windows["phone"] == [11811, 11883] and windows["questions"][0] == 11883
    return {k: windows[k] for k in ("opening", "titles", "words", "climax", "phone", "questions")}


if __name__ == "__main__":
    with exclusive():
        stats = render_stats()
    (reports / "device.json").write_text(json.dumps(stats, indent=2) + '\n')
    (reports / "scene-health.json").write_text(
        (out / "scene-report.json").read_text().strip() + '\n'
    )
    results = {"timeline": verify_cues()}
    for name in count:
        with exclusive():
            results[name + "_wav"] = sound_check(name)
        results[name] = inspect(name)
    with exclusive():
        sample("../../../../v2-rough-cut/v7/work/titles.mp4", 0, "title-000")
        before = sample(words / "words.mp4", 1259, "words-1259")
        after = np.asarray(Image.open(out / "climax-000.png"))
        error = round(float(np.abs(before.astype(np.int16) - after).mean()), 4)
        results["cut_rgb_mae"] = error
        assert error < 6
        results["word_source"] = digest(words / "last.png")
        sample("../../../../v2-human/v7/human/out/phone.mp4", 0, "phone-000")
        grid(
            "cuts",
            [
                "opening-000",
                "opening-036",
                "opening-072",
                "opening-088",
                "opening-104",
                "opening-145",
                "opening-179",
                "title-000",
                "words-1259",
                "climax-000",
                "climax-012",
                "climax-047",
                "climax-061",
                "climax-088",
                "climax-103",
                "climax-104",
                "climax-145",
                "climax-183",
                "climax-209",
                "phone-000",
            ],
            4,
        )
    (reports / "verification.json").write_text(json.dumps(results, indent=2) + '\n')
