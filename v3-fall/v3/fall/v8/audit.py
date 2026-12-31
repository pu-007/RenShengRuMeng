"""Decode both shots, verify the source plates, dry tracks and three cuts."""

from pathlib import Path
import csv, hashlib, json, os, statistics, subprocess as sp
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.io import wavfile
from scipy.signal import resample_poly
from roll import fingerprint
from finish import out, count, ffmpeg, exclusive

words = Path(os.environ.get("WORDS_DIR", "../../../../v3-words/v3/words/out/v8"))
plates = out / "stills"
plates.mkdir(exist_ok=True)
reports = Path("reports")
reports.mkdir(exist_ok=True)
proof = {}
v7 = Path("../v7/out")
edit = Path("../../../../v2-rough-cut/v8")
phone = Path("../../../../v2-human/v8/human/out/phone.mp4")
marks = [
    0,
    18,
    36,
    55,
    65,
    66,
    78,
    96,
    112,
    113,
    118,
    119,
    120,
    126,
    129,
    132,
    133,
    134,
    137,
    142,
    147,
    150,
    158,
    162,
    163,
    169,
    175,
    182,
    187,
    198,
    207,
    210,
    216,
    224,
    231,
    240,
    250,
    259,
    264,
    269,
]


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
    assert set(by_frame) == set(range(count))
    scene = out / "midnight-v008.blend"
    assert fingerprint() == (out / "roll.sha256").read_text()
    logs = {record["tag"]: record for record in by_frame.values()}
    runs = list(logs.values())
    elapsed = [frame["sec"] for r in runs for frame in r["frames"]]
    return dict(
        engine="BLENDER_EEVEE",
        samples=64,
        settings=quality,
        device=runs[0]["device"],
        frames=len(by_frame),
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
    im.save(plates / (name + ".png"))
    proof[name] = im.resize((480, 270), Image.Resampling.LANCZOS)


def decode(name):
    opening = name == "opening"
    folder = out if opening else v7
    length = count if opening else 210
    video = folder / (name + ".mp4")
    (stream,) = json.loads(
        sp.check_output(["ffprobe", "-v", "error", "-show_streams", "-of", "json", video])
    )["streams"]
    assert (
        stream["width"] == 1920 and stream["height"] == 1080 and stream["avg_frame_rate"] == "30/1"
    )
    assert int(stream["nb_frames"]) == length and stream["codec_name"] == "h264"
    assert stream["time_base"] == "1/30000" and stream["pix_fmt"] == "yuv420p"
    assert all(stream[k] == "bt709" for k in ("color_space", "color_primaries", "color_transfer"))
    consecutive = []
    source_mae = []
    bookshelf = []
    previous = None
    with sp.Popen(
        [*ffmpeg, "-i", video, "-map", "0:v", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"],
        stdout=sp.PIPE,
    ) as proc:
        for n in range(length):
            rgb = np.frombuffer(proc.stdout.read(1920 * 1080 * 3), dtype=np.uint8).reshape(
                1080, 1920, 3
            )
            small = rgb[::4, ::4].astype(np.int16)
            if previous is not None:
                step = np.abs(previous - small)
                consecutive.append(float(step.mean()))
                if opening and 134 <= n <= 162:
                    bookshelf.append(float(step[25:172, :60].mean()))
            previous = small
            if opening:
                with Image.open(out / "graded" / f"f{n:03}.png") as ref:
                    source_mae.append(float(np.abs(np.asarray(ref)[::4, ::4, :3] - small).mean()))
            if n in (marks if opening else [0, 47, 88, 104, 183, 209]):
                save_still(f"{name}-{n:03}", rgb)
        assert proc.stdout.read(1) == b"" and proc.wait() == 0
    report = dict(
        sha256=digest(video),
        frames=length,
        frame_rate=stream["avg_frame_rate"],
        size=video.stat().st_size,
        bt709=True,
    )
    if opening:
        assert max(source_mae) < 6 and max(bookshelf) < 3
        assert all(consecutive[n - 1] > 12 for n in (113, 120, 163))
        report.update(
            rgb_mae_max=round(max(source_mae), 4),
            bookcase_mae_max=round(max(bookshelf), 4),
            cuts={f: round(consecutive[f - 1], 2) for f in (113, 120, 163)},
        )
    else:
        assert (
            report["sha256"]
            == json.loads(Path("../v7/reports/verification.json").read_text())["climax"]["sha256"]
        )
    return report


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


def dry_track(name):
    opening = name == "opening"
    folder = out if opening else v7
    length = count if opening else 210
    mute = 133 if opening else 103
    step = 1600

    def read(path):
        rate, sound = wavfile.read(path)
        assert rate == 48000 and sound.shape == (length * step, 2) and sound.dtype == np.float32
        assert np.isfinite(sound).all()
        assert not np.any(sound[mute * step : (mute + 1) * step])
        return sound

    target = folder / (name + ".wav")
    mix = read(target)
    stems = {
        part: read(folder / "stems" / f"{name}-{part}.wav")
        for part in ["room", "type", "chair", "breath"]
    }
    peak = float(np.max(np.abs(resample_poly(mix, 4, 1, axis=0))))
    error = float(np.max(np.abs(mix - sum(stems.values()))))
    assert peak < 0.81 and error < 2e-7
    assert int(np.argmax(abs(stems["type"])) // 3200) == mute - 15
    assert np.abs(stems["chair"][step * (mute + 1) : step * (mute + 2)]).max() > 0.3
    assert not np.any(stems["type"][: step * (66 if opening else 12)])
    info = dict(
        samples=len(mix),
        sha256=digest(target),
        peak_4x_dbtp=round(20 * np.log10(peak), 3),
        stem_error=error,
        mute=mute,
    )
    if opening:
        info["stems"] = {
            path.stem: digest(path) for path in sorted((out / "stems").glob("opening-*.wav"))
        }
        levels = []
        for first, last in ((0, 66), (187, 207), (210, 226), (226, 245), (245, 260), (260, 270)):
            rms = np.sqrt(np.mean(mix[first * step : last * step] ** 2))
            levels.append(dict(span=[first, last], rms_dbfs=round(float(20 * np.log10(rms)), 2)))
        quiet, inhale, attack, body, end, tail = [level["rms_dbfs"] for level in levels]
        assert attack > inhale + 4 and attack > body > end > tail and end > quiet + 6
        info["levels"] = levels
    else:
        assert (
            info["sha256"]
            == json.loads(Path("../v7/reports/verification.json").read_text())["climax_wav"][
                "sha256"
            ]
        )
    return info


def choreography():
    p = json.loads((out / "motion.json").read_text())
    assert [row["frame"] for row in p] == list(range(-30, 240))
    assert all(row["index"] == i for i, row in enumerate(p))
    wide = p[120:163]
    assert all(
        row["origin"] == wide[0]["origin"] and row["shoe"] == wide[0]["shoe"] for row in wide
    )
    assert all(0 < row["eye"][1] < 380 and 950 < row["shoe"][1] < 1080 for row in wide)
    assert next(row["index"] for row in wide if row["hip_z"] - 0.108 <= row["seat_z"]) == 134
    compression = round(1000 * (p[134]["seat_z"] - p[137]["seat_z"]), 2)
    assert compression == 36 and p[150]["hinge"] < p[158]["hinge"]
    assert p[175]["glasses"] < p[170]["glasses"] and p[175]["glasses"] < p[178]["glasses"]
    assert p[207]["shoulder_z"] > p[187]["shoulder_z"] + 0.025
    assert p[216]["lips"] > p[240]["lips"] > p[260]["lips"]
    assert all(row["origin"] == p[207]["origin"] for row in p[207:])
    descent = round(p[260]["shoulder"][1] - p[210]["shoulder"][1], 2)
    assert descent > 50
    with (edit / "out/timeline.csv").open() as source:
        timeline = {
            r["chapter"]: [int(r["in"]), int(r["out_exclusive"])] for r in csv.DictReader(source)
        }
    assert timeline["opening"] == [0, 270] and timeline["titles"][0] == 270
    assert timeline["climax"] == [11327, 11537] and timeline["phone"][0] == 11537
    with Path("cue.csv").open() as source:
        for r in csv.DictReader(source):
            start, end = timeline[r["shot"]]
            n = int(r["local_frame"])
            master = int(r["master_frame"])
            assert start + n == master <= end and master * 1600 == int(r["master_48k_sample"])
            assert int(r["local_48k_sample"]) == n * 1600
            assert (
                r["master_timecode_30"] == f"00:{master//1800:02}:{master//30%60:02}:{master%30:02}"
            )
    return dict(
        compression_mm=compression,
        shoulder_drop_px=descent,
        side=[120, 163],
        sigh=[210, 260],
        motion=[p[i] for i in (120, 134, 137, 150, 158, 175, 187, 207, 210, 216, 231, 260)],
    )


def joins():
    before = sample(words / "words.mp4", 1259, "words-1259")
    after = np.asarray(Image.open(plates / "climax-000.png"))
    mae = round(float(np.abs(before.astype(np.int16) - after).mean()), 4)
    assert mae < 6
    sample(phone, 0, "phone-000")
    labels = ["words-1259", "climax-000", "climax-088", "climax-104", "climax-209", "phone-000"]
    title = edit / "work/titles.mp4"
    sample(title, 0, "title-000")
    labels = ["opening-269", "title-000"] + labels
    grid("cuts", labels, 2)
    return dict(word_rgb_mae=mae, phone_sha256=digest(phone), title_sha256=digest(title))


def report(name, data):
    (reports / (name + ".json")).write_text(json.dumps(data, indent=2) + chr(10))


if __name__ == "__main__":
    report("scene-health", json.loads((out / "scene-report.json").read_text()))
    report("device", render_stats())
    results = {"choreography": choreography()}
    for name in ("opening", "climax"):
        with exclusive():
            results[name + "_wav"] = dry_track(name)
            results[name] = decode(name)
            print(name, results[name], flush=True)
    with exclusive():
        results["joins"] = joins()
        for first in (0, 20):
            grid(
                f"frames-{first//20+1}", [f"opening-{n:03d}" for n in marks[first : first + 20]], 4
            )
        grid(
            "small",
            [
                f"opening-{n:03d}"
                for n in (
                    0,
                    55,
                    96,
                    118,
                    120,
                    126,
                    134,
                    137,
                    150,
                    175,
                    187,
                    207,
                    216,
                    231,
                    250,
                    269,
                )
            ],
            4,
        )
    report("verification", results)
