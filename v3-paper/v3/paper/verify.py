"""Decode the deliverables, check sound and motion, and index actual decoded frames."""

import hashlib
import json
from pathlib import Path
import subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.io.wavfile import read
from scipy.signal import correlate

out = Path("out")
frames = out / "frames"
frames.mkdir(exist_ok=True)
shots = [
    0,
    28,
    68,
    140,
    192,
    259,
    293,
    369,
    449,
    500,
    547,
    606,
    641,
    712,
    749,
    786,
    818,
    853,
    900,
    943,
    976,
    1036,
    1095,
    1140,
    1181,
]
ff = [
    "ffmpeg",
    "-xerror",
    "-nostdin",
    "-hide_banner",
    "-nostats",
    "-threads",
    "2",
    "-filter_threads",
    "1",
]
font = ImageFont.truetype("/usr/share/fonts/liberation/LiberationMono-Regular.ttf", 18)
contact = Image.new("RGB", (5 * 384, 5 * 244), "#25211a")
draw = ImageDraw.Draw(contact)
report = {}
for file, dimensions in [("february", (1920, 1080)), ("review", (1280, 720))]:
    path = out / (file + ".mp4")
    if file == "review":
        assert path.stat().st_size < 50_000_000
    probe = json.loads(
        subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_entries",
                "stream=codec_name,width,height,r_frame_rate,nb_frames,duration,sample_rate,channels,start_time",
                "-of",
                "json",
                path,
            ]
        )
    )
    video, audio = probe["streams"]
    assert (video["width"], video["height"]) == dimensions
    assert video["r_frame_rate"] == "30/1" and video["nb_frames"] == "1182"
    assert audio["channels"] == 2 and int(audio["sample_rate"]) == 48000
    for stream in (video, audio):
        assert float(stream["start_time"]) == 0 and float(stream["duration"]) == 39.4
    measurement = subprocess.run(
        ff
        + [
            "-i",
            path,
            "-map",
            "0:v",
            "-map",
            "0:a",
            "-af",
            "loudnorm=I=-14:TP=-1:print_format=json",
            "-f",
            "null",
            "-",
        ],
        capture_output=True,
        check=True,
        text=True,
    )
    info = measurement.stderr
    loudness = json.loads(info[info.rindex("{") : info.rindex("}") + 1])
    level, peak = float(loudness["input_i"]), float(loudness["input_tp"])
    assert abs(level + 14) < 1 and peak <= -1, (level, peak)
    raw = subprocess.check_output(
        ff
        + [
            "-loglevel",
            "error",
            "-i",
            path,
            "-an",
            "-vf",
            "scale=320:180",
            "-pix_fmt",
            "gray",
            "-f",
            "rawvideo",
            "-",
        ]
    )
    decoded = np.frombuffer(raw, np.uint8).reshape(1182, 180, 320)
    diffs = np.array(
        [np.mean(abs(a.astype("int16") - b)) for a, b in zip(decoded, decoded[1:])]
    )
    # Compute a one-second moving average rather than relying on codec noise to detect motion.
    avgs = np.convolve(diffs, np.ones(30) / 30, "valid")
    assert avgs.min() > 0.01
    wave = subprocess.check_output(
        ff
        + [
            "-v",
            "error",
            "-i",
            path,
            "-vn",
            "-ac",
            "1",
            "-ar",
            "48000",
            "-f",
            "f32le",
            "-",
        ]
    )
    pcm = np.frombuffer(wave, "<f4")
    rate, ref = read(out / "mix.wav")
    offsets = []
    for s in [2.27, 11.2, 23.73, 26.21, 32.65, 37.65]:
        start = int((s - 0.25) * rate)
        region = slice(start, start + 24000)
        offsets.append(
            int(
                np.argmax(
                    correlate(pcm[region], ref[region].mean(axis=1), method="fft")
                )
            )
            - 23999
        )
    assert max(map(abs, offsets)) <= 48
    report[file] = dict(
        bytes=path.stat().st_size,
        sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
        streams=probe["streams"],
        lufs=level,
        dBTP=peak,
        offset_samples=offsets,
        minimum_1s_mean_abs_luma_change=round(float(avgs.min()), 4),
        slowest_start_frame=int(avgs.argmin()),
        median_change=round(float(np.median(diffs)), 4),
    )
    print(file, report[file], flush=True)

select = "+".join("eq(n\\," + str(i) + ")" for i in shots)
subprocess.run(
    ff
    + [
        "-v",
        "error",
        "-y",
        "-i",
        out / "february.mp4",
        "-vf",
        "select=" + select,
        "-fps_mode",
        "passthrough",
        "-q:v",
        "1",
        "-threads",
        "1",
        frames / "%02d.jpg",
    ],
    check=True,
)
for index, n in enumerate(shots):
    x = 384 * (index % 5)
    y = 244 * (index // 5)
    with Image.open(frames / f"{index+1:02}.jpg") as picture:
        contact.paste(picture.resize((384, 216), Image.Resampling.LANCZOS), (x, y))
    draw.text(
        (x + 8, y + 218),
        f"{index+1:02}   00:{n//30:02}:{n%30:02}   f{n:04}",
        font=font,
        fill="#f5e7cb",
    )
contact.save(out / "contact.jpg", quality=94)
report["frames"] = shots
(out / "checks.json").write_text(json.dumps(report, indent=2) + "\n")
