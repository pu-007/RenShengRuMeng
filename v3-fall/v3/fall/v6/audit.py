"""Decode the two shots and prove the edit to the phone at f168."""

from pathlib import Path
import csv, hashlib, json, os, statistics, subprocess as sp
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from finish import out, count, ffmpeg, exclusive, verify_idr

words = Path(os.environ.get("WORDS_DIR", "../../../../v3-words/v3/words/out"))
plates = out / "stills"
plates.mkdir(exist_ok=True)
reports = Path("reports")
reports.mkdir(exist_ok=True)
proof = {}
marks = {
    "opening": [0, 4, 7, 9, 11, 13, 15, 18, 21, 24, 27, 30, 33, 34, 37, 40, 44, 48, 51, 52],
    "climax": [
        0,
        4,
        8,
        11,
        14,
        19,
        24,
        35,
        41,
        54,
        68,
        74,
        81,
        85,
        88,
        91,
        95,
        99,
        102,
        103,
        104,
        107,
        110,
        117,
        120,
        128,
        135,
        139,
        145,
        157,
        167,
        168,
        195,
        216,
        239,
    ],
}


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
    assert set(by_frame) == set(range(293))
    logs = {record["tag"]: record for record in by_frame.values()}
    runs = list(logs.values())
    elapsed = [frame["sec"] for r in runs for frame in r["frames"]]
    return dict(
        engine="BLENDER_EEVEE",
        samples=64,
        settings=quality,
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
    if name in ["climax-041", "climax-054", "climax-068", "climax-167", "climax-168"]:
        im.save(out / ("f" + name[-3:] + ".png"))
    if name == "climax-239":
        im.save(out / "end.jpg", quality=96, subsampling=0)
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
    assert stream["time_base"] == "1/30000" and stream["pix_fmt"] == "yuv420p"
    assert all(stream[k] == "bt709" for k in ("color_space", "color_primaries", "color_transfer"))
    first = 240 if name == "opening" else 0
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
        assert max(consecutive[175:235]) < 2.5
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
        tail_rgb_step_max=round(max(consecutive[175:235]), 3) if first == 0 else None,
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
            (x + 12, y + 274), f"{label}    00:00:{n//30:02}:{n%30:02}", fill="#e8d8af", font=font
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


def phone_boundary():
    src = out / "climax.mp4"
    units = verify_idr(src)
    copied = out / "phone-cut.mp4"
    sp.run(
        [
            *ffmpeg,
            "-i",
            src,
            "-map",
            "0:v:0",
            "-c:v",
            "copy",
            "-frames:v",
            "168",
            "-video_track_timescale",
            "30000",
            copied,
        ],
        check=True,
    )

    def frame_hashes(path):
        decoded = sp.check_output([*ffmpeg, "-i", path, "-f", "framemd5", "-"], text=True)
        return [
            row.split(",")[-1].strip() for row in decoded.splitlines() if not row.startswith("#")
        ]

    prefix = frame_hashes(copied)
    assert len(prefix) == 168 and prefix == frame_hashes(src)[:168]
    return dict(idr=168, nal_types=units, copied_and_matched=len(prefix), last_md5=prefix[-1])


def inspect(name):
    with exclusive():
        info = decode(name)
        grid(name + "-frames", [f"{name}-{n:03d}" for n in marks[name]], 4)
    print(name, info, flush=True)
    return info


if __name__ == "__main__":
    import sys

    if sys.argv[1:] == ["opening"]:
        inspect("opening")
        raise SystemExit
    stats = render_stats()
    (reports / "device.json").write_text(json.dumps(stats, indent=2) + "\n")
    (reports / "scene-health.json").write_text(
        (out / "scene-report.json").read_text().strip() + "\n"
    )
    results = {name: inspect(name) for name in count}
    with exclusive():
        results["phone_boundary"] = phone_boundary()
        sample("../../../../v2-rough-cut/v6/work/titles.mp4", 0, "title-053")
        before = sample(words / "v6/words.mp4", 1319, "words-1319")
        after = sample(out / "climax.mp4", 0, "climax-000")
        results["cut_rgb_mae"] = round(float(np.abs(before.astype(np.int16) - after).mean()), 4)
        assert results["cut_rgb_mae"] < 6
        sample("../../../../v2-human/v6/human/out/phone/phone.mp4", 0, "phone-000")
        grid(
            "cuts",
            [
                "opening-000",
                "opening-013",
                "opening-018",
                "opening-027",
                "opening-033",
                "opening-034",
                "opening-052",
                "title-053",
                "words-1319",
                "climax-000",
                "climax-008",
                "climax-014",
                "climax-041",
                "climax-054",
                "climax-068",
                "climax-088",
                "climax-103",
                "climax-104",
                "climax-117",
                "climax-157",
                "climax-167",
                "phone-000",
                "climax-168",
                "climax-239",
            ],
            4,
        )
    poses = json.loads((out / "motion.json").read_text())
    with Path("cue.csv").open() as cues:
        for cue in csv.DictReader(cues):
            shot = cue["shot"]
            local = int(cue["local_frame"])
            master = int(cue["master_frame"])
            assert master == local + (11481 if shot == "climax" else 0)
            assert int(cue["master_48k_sample"]) == master * 1600
            assert int(cue["local_48k_sample"]) == local * 1600
            if local == count[shot]:
                assert not cue["action_frame"]
            else:
                i = local + (240 if shot == "opening" else 0)
                assert poses[i]["action"] == int(cue["action_frame"])
    assert [p["frame"] for p in poses] == list(range(293))
    assert [p["action"] for p in poses[240:]] == list(range(70, 123))
    assert all(p["origin"] == poses[104]["origin"] for p in poses[104:240])
    assert max(p["origin"][2] for p in poses[:104]) > 2.36 and poses[104]["origin"][2] < 0.65
    assert abs(poses[240]["clock"][2] - poses[240]["focus"]) < 0.02
    assert abs(poses[258]["eye"][2] - poses[258]["focus"]) < 0.02
    for start, impact, end in [(0, 104, 240), (240, 274, 293)]:
        first_touch = next(
            p["frame"] for p in poses[start:end] if p["hip_z"] - 0.108 <= p["pad_z"]
        )
        assert first_touch == impact
        assert min(range(start, end), key=lambda i: poses[i]["pad_z"]) == impact + 3
        assert abs(poses[impact]["pad_z"] - poses[impact + 3]["pad_z"] - 0.036) < 0.0001
    assert poses[120]["hinge"] < poses[128]["hinge"]
    results["anchors"] = [
        poses[f]
        for f in (
            240,
            254,
            258,
            273,
            274,
            277,
            292,
            0,
            41,
            54,
            68,
            88,
            103,
            104,
            107,
            120,
            128,
            139,
            145,
            157,
            167,
            168,
            195,
            239,
        )
    ]
    (reports / "verification.json").write_text(json.dumps(results, indent=2) + "\n")
