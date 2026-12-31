"""Check decoded deliveries. Evidence is extracted from the exported movie only."""

from pathlib import Path
import json
import hashlib
import re
import sys
import os
from scipy.io import wavfile
import subprocess
import numpy as np

out = Path("out/phrased")
frames = [
    0,
    12,
    52,
    60,
    79,
    96,
    102,
    130,
    162,
    183,
    198,
    209,
    219,
    228,
    252,
    269,
    280,
    293,
    343,
    366,
    372,
    390,
    397,
    405,
    415,
    426,
    429,
    434,
    435,
    442,
    454,
    466,
    480,
    495,
    516,
    581,
    615,
    633,
    663,
    699,
    731,
    754,
    788,
    792,
    839,
    844,
    900,
    912,
    944,
    959,
    972,
    987,
    1006,
    1014,
    1033,
    1054,
    1097,
    1139,
]
ff = [
    "ffmpeg",
    "-hide_banner",
    "-nostdin",
    "-xerror",
    "-y",
    "-threads",
    "1",
    "-filter_threads",
    "1",
]


def probe(file, width, duration=38):
    info = json.loads(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_streams", "-of", "json", file]
        )
    )
    video, audio = info["streams"]
    for stream in (video, audio):
        assert (
            float(stream["start_time"]) == 0 and float(stream["duration"]) == duration
        )
    assert (
        video["codec_name"] == "h264"
        and video["width"] == width
        and video["height"] == width * 9 // 16
    )
    assert video["r_frame_rate"] == video["avg_frame_rate"] == "30/1" and int(
        video["nb_frames"]
    ) == round(duration * 30)
    assert (
        audio["channels"] == 2
        and audio["sample_rate"] == "48000"
        and audio["codec_name"] == "aac"
    )
    if width == 1280:
        assert file.stat().st_size < 50_000_000
    # Decode all frames and both audio channels. A reduced luma stream permits motion checks.
    run = subprocess.run(
        ff
        + [
            "-i",
            file,
            "-map",
            "0:v",
            "-vf",
            "scale=320:180:flags=area,format=gray",
            "-c:v",
            "rawvideo",
            "-threads:v",
            "1",
            "-f",
            "rawvideo",
            "-",
            "-map",
            "0:a",
            "-af",
            "ebur128=peak=true:framelog=verbose",
            "-f",
            "null",
            "-",
        ],
        capture_output=True,
        check=True,
    )
    pixels = np.frombuffer(run.stdout, np.uint8).reshape(round(duration * 30), 180, 320)
    log = run.stderr.decode().split("Summary:")[-1]
    lufs = float(re.search(r"I: +(-?[0-9.]+)", log)[1])
    peak = float(re.search(r"Peak: +(-?[0-9.]+)", log)[1])
    assert peak <= -1 and abs(lufs + 14) <= 1.5
    motion = np.array(
        [
            np.mean(abs(frame.astype("int16") - prev))
            for prev, frame in zip(pixels, pixels[1:])
        ]
    )
    breaks = np.diff(np.r_[-1, np.flatnonzero(motion > 0.025), len(pixels) - 1])
    if duration == 38:
        assert breaks.max() < 30
    by_scene = {}
    cuts = [
        0,
        2,
        4.5,
        6.6,
        8.4,
        10.2,
        12.2,
        14.3,
        18.9,
        23,
        26.4,
        28,
        30.6,
        31.8,
        33.12,
        34.9,
        38,
    ]
    if duration > 38:
        cuts = [
            0,
            3.2,
            21.3,
            25.3,
            27.3,
            28.5,
            31.9,
            32.6,
            33.7,
            37.5,
            39.6,
            41.8,
            63.3,
            66.5,
            69.3,
        ]
        for f in [759, 1899]:
            by_scene[f"f{f-1}_to_f{f}"] = round(float(motion[f - 1]), 3)
        assert motion[758] < 2 and motion[1898] < 3, by_scene
    for a, b in zip(cuts, cuts[1:]):
        by_scene[f"{a}-{b}"] = round(
            float(motion[round(30 * a) : round(30 * b) - 1].mean()), 3
        )
    digest = hashlib.sha256(
        subprocess.check_output(
            ff
            + [
                "-loglevel",
                "error",
                "-i",
                file,
                "-map",
                "0:a",
                "-c:a",
                "copy",
                "-f",
                "adts",
                "-",
            ]
        )
    ).hexdigest()
    return dict(
        name=str(file),
        bytes=file.stat().st_size,
        sha256=hashlib.sha256(file.read_bytes()).hexdigest(),
        pixels=[width, video["height"]],
        frames=len(pixels),
        fps=30,
        seconds=duration,
        audio="AAC 48000 Hz stereo",
        audio_packets=digest,
        LUFS=lufs,
        dBTP=peak,
        max_low_motion_frames=int(breaks.max()),
        mean_abs_luma_change=by_scene,
    )


opening, opening_mix, jan = map(Path, sys.argv[1:])
source = Path(
    "../../../local/assets/audio/times-they-are-a-changin-bob-dylan.mp3"
)


def pcm(path):
    raw = subprocess.check_output(
        ff
        + [
            "-loglevel",
            "error",
            "-i",
            path,
            "-vn",
            "-t",
            "69.3",
            "-ac",
            "2",
            "-ar",
            "48000",
            "-f",
            "f32le",
            "-",
        ]
    )
    return np.frombuffer(raw, "<f4").reshape(-1, 2)


def wav(path):
    rate, data = wavfile.read(path)
    assert rate == 48000 and data.shape[1] == 2
    return data


cut = 759 * 1600
paper = 1899 * 1600
original = pcm(source)
opening_audio = wav(opening_mix)
music = wav(out / "music.wav")
assert np.array_equal(opening_audio[cut : cut + 4800], music[:4800])
assert np.array_equal(original[cut:], music)
expected = np.concatenate((opening_audio[:cut], wav(out / "mix44.wav")))
assert np.array_equal(expected[cut:paper], wav(out / "mix.wav"))
assert np.array_equal(expected[paper:], wav(jan.with_suffix(".wav")))
results = []
for stem, duration in [("continuity", 69.3), ("master", 38)]:
    master = probe(out / (stem + ".mp4"), 1920, duration)
    review_name = "review.mp4" if duration == 38 else "continuity-review.mp4"
    review = probe(out / review_name, 1280, duration)
    assert master["audio_packets"] == review["audio_packets"]
    results.extend([master, review])

actual = pcm(out / "continuity.mp4")
checks = {}
for frame in [
    10,
    96,
    717,
    759,
    819,
    855,
    957,
    978,
    1011,
    1042,
    1125,
    1188,
    1254,
    1899,
    1995,
    2040,
]:
    window = slice(frame * 1600 - 4800, frame * 1600 + 4800)
    audio = actual[window].ravel()
    match = np.corrcoef(audio, expected[window].ravel())[0, 1]
    assert match > 0.98, (frame, match)
    checks[frame] = dict(
        seconds=frame / 30,
        source_sample=frame * 1600,
        mix_correlation=float(match),
        original_correlation=float(np.corrcoef(audio, original[window].ravel())[0, 1]),
        rms_dbfs=float(10 * np.log10(np.mean(audio**2))),
    )
paths = [
    opening,
    opening_mix,
    jan,
    jan.with_suffix(".wav"),
    Path(os.environ["JAN_FOLEY"]),
    source,
    out / "foley.wav",
    out / "mix44.wav",
    out / "music.wav",
]
effects = np.concatenate((wav(out / "foley.wav"), wav(Path(os.environ["JAN_FOLEY"]))))
balance = {}
for start, end in [(31.9, 37.5), (37.5, 39.6), (39.6, 41.8), (66.5, 69.3)]:
    span = slice(round(start * 48000) - cut, round(end * 48000) - cut)
    balance[f"{start}-{end}"] = {
        name: round(float(10 * np.log10(np.mean(track[span] ** 2))), 2)
        for name, track in [("source_dbfs", music), ("foley_dbfs", effects)]
    }
report = dict(
    phrase_balance=balance,
    media=results,
    decoded_windows=checks,
    inputs={str(path): hashlib.sha256(path.read_bytes()).hexdigest() for path in paths},
)
(out / "validation.json").write_text(json.dumps(report, indent=2) + chr(10))
print(json.dumps(report, indent=2), flush=True)

folder = out / "frames"
folder.mkdir(exist_ok=True)
selection = "select=" + "+".join(rf"eq(n\,{i})" for i in frames)
subprocess.run(
    ff
    + [
        "-loglevel",
        "error",
        "-i",
        out / "master.mp4",
        "-an",
        "-vf",
        selection + ",settb=1/30",
        "-fps_mode",
        "passthrough",
        "-enc_time_base",
        "1/30",
        "-frame_pts",
        "1",
        "-threads:v",
        "1",
        "-q:v",
        "2",
        folder / "f%04d.jpg",
    ],
    check=True,
)
assert all((folder / f"f{f:04}.jpg").is_file() for f in frames)
labels = r"drawtext=fontfile=/usr/share/fonts/liberation/LiberationMono-Bold.ttf:timecode='00\:00\:00\:00':r=30:fontsize=19:fontcolor=white:box=1:boxcolor=black@0.84:x=5:y=5"
join_frames = [
    96,
    284,
    357,
    522,
    757,
    758,
    759,
    762,
    819,
    855,
    957,
    978,
    1011,
    1042,
    1125,
    1140,
    1164,
    1188,
    1211,
    1254,
    1898,
    1899,
    1995,
    2078,
]
join_select = "select=" + "+".join(rf"eq(n\,{i})" for i in join_frames)
subprocess.run(
    ff
    + [
        "-loglevel",
        "error",
        "-i",
        out / "continuity.mp4",
        "-an",
        "-vf",
        "scale=560:315," + labels + "," + join_select + ",tile=3x4",
        "-threads:v",
        "1",
        "-fps_mode",
        "passthrough",
        "-q:v",
        "2",
        out / "continuity-%02d.jpg",
    ],
    check=True,
)
subprocess.run(
    ff
    + [
        "-loglevel",
        "error",
        "-i",
        out / "master.mp4",
        "-an",
        "-vf",
        "scale=560:315," + labels + "," + selection + ",tile=3x4",
        "-fps_mode",
        "passthrough",
        "-threads:v",
        "1",
        "-q:v",
        "2",
        out / "proof-%02d.jpg",
    ],
    check=True,
)
