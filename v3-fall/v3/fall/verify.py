"""Read the MP4s back. Save evidence from decoded frames, never from the drawing functions."""

import json
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy.signal import butter, sosfilt

OUT = Path("out")
STILLS = OUT / "frames"
STILLS.mkdir(exist_ok=True)
frames = {
    "performance": [
        0,
        60,
        70,
        84,
        88,
        96,
        100,
        103,
        104,
        107,
        111,
        117,
        130,
        157,
        195,
        239,
    ],
    "opening": [
        0,
        18,
        34,
        52,
        65,
        99,
        126,
        150,
        174,
        219,
        278,
        352,
        401,
        447,
        500,
        576,
        646,
        709,
        746,
        779,
    ],
}


def decode(clip, options):
    return subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-xerror",
            "-threads",
            "2",
            "-i",
            OUT / (clip + ".mp4"),
            "-filter_threads",
            "1",
            *options,
            "-",
        ]
    )


def spec(name, frames, width=1920, height=1080):
    path = OUT / (name + ".mp4")
    streams = json.loads(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_streams", "-of", "json", path]
        )
    )["streams"]
    video, audio = streams
    assert (
        video["codec_name"],
        video["width"],
        video["height"],
        video["r_frame_rate"],
        int(video["nb_frames"]),
    ) == ("h264", width, height, "30/1", frames)
    assert (audio["codec_name"], audio["sample_rate"], audio["channels"]) == (
        "aac",
        "48000",
        2,
    )
    for stream in streams:
        assert abs(float(stream["start_time"])) < 0.001
        assert abs(float(stream["duration"]) - frames / 30) < 0.001
    result = subprocess.run(
        [
            "ffmpeg",
            "-hide_banner",
            "-nostats",
            "-xerror",
            "-threads",
            "1",
            "-i",
            path,
            "-vn",
            "-filter_threads",
            "1",
            "-af",
            "loudnorm=print_format=json",
            "-f",
            "null",
            "-",
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    blob = result.stderr[result.stderr.rindex("{") :]
    stats = json.loads(blob[: blob.rindex("}") + 1])
    assert float(stats["input_tp"]) < -1
    return dict(
        bytes=path.stat().st_size,
        frames=frames,
        LUFS=float(stats["input_i"]),
        dBTP=float(stats["input_tp"]),
    )


def stereo(clip):
    raw = decode(clip, ["-vn", "-ar", "48000", "-ac", "2", "-f", "f32le"])
    return np.frombuffer(raw, dtype="<f4").reshape(-1, 2)


def video(clip, count):
    raw = decode(clip, ["-vf", "scale=320:180", "-pix_fmt", "gray", "-f", "rawvideo"])
    return np.frombuffer(raw, dtype="uint8").reshape(count, 180, 320).astype("int16")


def sound(clip):
    raw = decode(clip, ["-vn", "-ac", "1", "-ar", "48000", "-f", "f32le"])
    return np.frombuffer(raw, dtype="<f4")


def stills(clip, wanted):
    sheet = Image.new("RGB", (1600, 250 * ((len(wanted) + 3) // 4)), "#151515")
    draw = ImageDraw.Draw(sheet)
    expr = "select=" + "+".join("eq(n\\," + str(n) + ")" for n in wanted)
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-xerror",
            "-threads",
            "2",
            "-i",
            OUT / (clip + ".mp4"),
            "-filter_threads",
            "1",
            "-vf",
            expr,
            "-fps_mode",
            "vfr",
            "-threads",
            "1",
            "-q:v",
            "2",
            "-start_number",
            "0",
            STILLS / (clip + "-%02d.jpg"),
        ],
        check=True,
    )
    for j, f in enumerate(wanted):
        sec = f // 30
        label = f"00:{sec//60:02d}:{sec%60:02d}:{f%30:02d}"
        path = STILLS / f"{clip}-f{f:03d}.jpg"
        (STILLS / f"{clip}-{j:02d}.jpg").replace(path)
        with Image.open(path) as image:
            assert image.size == (1920, 1080)
            x, y = j % 4 * 400, j // 4 * 250
            sheet.paste(image.resize((400, 225), Image.Resampling.LANCZOS), (x, y))
            draw.text((x + 12, y + 230), f"{label}    f{f:03d}", fill="white")
    sheet.save(OUT / (clip + "-frames.jpg"), quality=94)


def db(x):
    return round(float(10 * np.log10(np.mean(x * x) + 1e-12)), 2)


if __name__ == "__main__":
    review = OUT / "opening-review.part.mp4"
    assert review.stat().st_size < 50_000_000
    assert (OUT / "performance.mp4").stat().st_size < 50_000_000
    p = video("performance", 240)
    o = video("opening", 780)
    r = video("opening-review.part", 780)
    for clip, selected in frames.items():
        stills(clip, selected)
    a = sound("performance")
    b = sound("opening")
    assert np.array_equal(b, sound("opening-review.part"))
    error = np.abs(p[70:123] - o[:53]).mean(axis=(1, 2))
    corr = np.corrcoef(a[71 * 1600 : 122 * 1600], b[1600 : 52 * 1600])[0, 1]
    assert error.max() < 3 and corr > 0.98
    assert np.abs(o[-1] - o[-17]).mean() < 1
    assert db(b[761 * 1600 :]) < -80
    phone = sosfilt(butter(3, [300, 4000], fs=48000, btype="bandpass", output="sos"), a)
    report = {
        "review_bytes": review.stat().st_size,
        "opening_first_53_frames_vs_performance_70_122_max_luma_MAE": float(error.max()),
        "opening_action_mono_correlation": float(corr),
        "review_luma_MAE": float(np.abs(o - r).mean()),
        "opening_final_hold_luma_MAE": float(np.abs(o[-1] - o[-17]).mean()),
        "opening_final_silence_dBFS": db(b[761 * 1600 :]),
        "action_mono_dBFS": {
            f"{f}-{e}": db(a[f * 1600 : e * 1600])
            for f, e in [(70, 83), (88, 92), (103, 104), (104, 108), (132, 155), (183, 218)]
        },
        "mono_300_4000Hz_blast_dBFS": db(phone[88 * 1600 : 92 * 1600]),
        "opening_mean_frame_delta": {
            str(f): float(np.abs(o[f + 1 : e] - o[f : e - 1]).mean())
            for f, e in [
                (0, 53),
                (200, 240),
                (250, 308),
                (317, 375),
                (384, 420),
                (429, 465),
                (474, 533),
                (542, 600),
                (609, 690),
                (690, 759),
            ]
        },
    }
    result = json.dumps(report, indent=2)
    (OUT / "verification.json").write_text(result + "\n")
    print(result)
