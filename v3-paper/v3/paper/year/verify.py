"""Run under the shared render lock. Decode every stream and extract the displayed chapter frames."""

import csv
import hashlib
import json
import os
from pathlib import Path
import subprocess as sp
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.io import wavfile
from scipy.signal import correlate

out = Path("out/year")
master = out / "paper-1080p.mp4"
frames = out / "frames"
frames.mkdir(exist_ok=True)
plan = json.loads(Path("year/plan.json").read_text())
months = plan["months"]
claims = json.loads(Path("year/claims.json").read_text())["claims"]
source_ids = {
    row["id"]
    for row in json.loads(Path("../../../content/claims.json").read_text())["claims"]
}
comments = {
    row[0] for row in csv.reader(Path("../../research/bilibili/comments.csv").open())
}
for name, duration, subject, sources, messages in months:
    assert all("c-" + code in source_ids for code in sources.split()), name
    assert all("bc-" + code in comments for code in messages.split()), name
assert {"paper-%02d" % n for items in plan["supplement"].values() for n in items} == {
    c["id"] for c in claims
}
assert len({c["id"] for c in claims}) == len(claims)
for row in claims:
    assert (
        row["source_url"].startswith("https://") and row["value"] and row["verified_by"]
    )

shots = [
    [0, 3.2, 6.3, 14],
    [5.8, 18.6, 26.2, 33.9],
    [3.6, 5.4, 7.67, 12.3],
    [4.4, 7.6, 11.9, 16.1],
    [3.3, 6.8, 7.9, 12.7],
    [2.6, 5.3, 9.9, 13.2],
    [3.3, 10.8, 14.6, 18.6],
    [3.5, 8.9, 13.4, 16.2],
    [12.4, 16.8, 21.2, 31.4],
    [6.6, 12.6, 17.7, 21.1],
    [4.3, 10.1, 17.4, 20.04],
    [9.9, 14.1, 19.2, 23.9],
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
report = {}
for name, seconds in [
    ("paper-1080p", 275.4),
    ("review-01-02", 55.4),
    ("review-03-06", 61),
    ("review-07-08", 44),
    ("review-09-10", 55),
    ("review-11-12", 60),
    ("harmonica", 15),
    ("march", 14),
    ("september", 33),
    ("to-words", 28),
    ("ashes-to-words", 36),
    ("jan6-633", 6),
]:
    file = out / (name + ".mp4")
    data = json.loads(
        sp.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_entries",
                "stream=codec_name,width,height,r_frame_rate,nb_frames,duration,sample_rate,channels,start_time",
                "-of",
                "json",
                file,
            ]
        )
    )["streams"]
    v, a = data
    count = round(seconds * 30)
    assert int(v["nb_frames"]) == count and v["r_frame_rate"] == "30/1"
    assert (v["width"], v["height"]) == (
        (1920, 1080) if file == master or name == "jan6-633" else (1280, 720)
    )
    assert a["sample_rate"] == "48000" and a["channels"] == 2
    assert all(
        float(s["start_time"]) == 0 and float(s["duration"]) == seconds for s in data
    ), data
    assert file == master or file.stat().st_size < 50000000
    meta = dict(
        bytes=file.stat().st_size,
        sha256=hashlib.file_digest(file.open("rb"), "sha256").hexdigest(),
        streams=data,
    )
    check = sp.run(
        ff
        + [
            "-i",
            file,
            "-map",
            "0:v",
            "-vf",
            "scale=160:90,format=gray",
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
        check=True,
        capture_output=True,
    )
    meta["audio"] = (
        check.stderr.decode().split("Summary:")[-1].split("[out#")[0].strip()
    )
    raw = np.frombuffer(check.stdout, "uint8").reshape(count, 90, 160)
    deltas = np.array([np.abs(x.astype("i2") - y).mean() for x, y in zip(raw[1:], raw)])
    meta["motion"] = {
        "identicalPairs": int(np.count_nonzero(deltas == 0)),
        "minimumSecond": float(np.convolve(deltas, np.ones(30) / 30, "valid").min()),
        "median": float(np.median(deltas)),
    }
    report[name] = meta
    print(name, meta["bytes"], meta["motion"], flush=True)
    del raw, check
    if file == master:
        (out / "loudness.txt").write_text(meta["audio"])

font = ImageFont.truetype("/usr/share/fonts/liberation/LiberationMono-Regular.ttf", 17)
index = {}


def capture(n):
    stamp = f"{n//1800:02}-{(n//30)%60:02}-{n%30:02}"
    file = frames / (stamp + ".jpg")
    pixels = sp.check_output(
        ff
        + [
            "-v",
            "error",
            "-ss",
            str(n / 30),
            "-i",
            master,
            "-frames:v",
            "1",
            "-pix_fmt",
            "rgb24",
            "-threads:v",
            "1",
            "-f",
            "rawvideo",
            "-",
        ]
    )
    image = Image.frombytes("RGB", (1920, 1080), pixels)
    image.save(file, quality=93)
    index[stamp] = n
    return image, stamp


start = 0
for number in range(3):
    contact = Image.new("RGB", (4 * 448, 4 * 279), "#211f19")
    draw = ImageDraw.Draw(contact)
    for row in range(4):
        i = 4 * number + row
        for col, s in enumerate(shots[i]):
            frame = start + round(30 * s)
            image, stamp = capture(frame)
            contact.paste(image.resize((448, 252)), (448 * col, 279 * row))
            draw.text(
                (448 * col + 9, 279 * row + 254),
                months[i][0].upper()
                + "    "
                + stamp.replace("-", ":")
                + "   f"
                + str(frame),
                "#f5e2bd",
                font,
            )
        start += round(30 * months[i][1])
    contact.save(out / f"contact-{number+1}.jpg", quality=91)
for n, reference in [(0, "continuous"), (8261, "words")]:
    actual, stamp = capture(n)
    original = Image.open(out / (reference + ".png")).convert("RGB")
    error = np.abs(np.asarray(original, dtype="i2") - np.asarray(actual)).mean()
    report[reference + "EdgeMAE"] = float(error)
    assert error < 5, error
# Check the full frame at 390 px including the name, follow-up and attribution.
phone = Image.new("RGB", (390 * 3, 220 * 8))
for i, seconds in enumerate(
    [
        32.91,
        34.82,
        67.7,
        79.1,
        79.6,
        80.8,
        88.8,
        94,
        98.3,
        149.8,
        152.6,
        177.2,
        179.2,
        182.1,
        250.5,
        255.6,
        260.3,
        265.1,
        268,
        269.03,
        269.95,
        271.8,
        273.75,
        274.6,
    ]
):
    picture, _ = capture(round(seconds * 30))
    phone.paste(
        picture.resize((390, 220), Image.Resampling.LANCZOS),
        (390 * (i % 3), 220 * (i // 3)),
    )
phone.save(out / "phone.jpg", quality=95)
report["frames"] = index
pcm = np.frombuffer(
    sp.check_output(ff + ["-v", "error", "-i", master, "-vn", "-f", "f32le", "-"]),
    "<f4",
).reshape(-1, 2)
_, reference = wavfile.read(out / "year.wav", mmap=True)
_, foley = wavfile.read(out / "foley.wav", mmap=True)
report["lags"] = {}
for t in [0.72, 3.2, 42.21, 75.6, 119.4, 130.4, 136.5, 168.4, 203, 242, 274.3]:
    a = round(t * 48000)
    cut = pcm[a : a + 24000, 0]
    orig = reference[a : a + 24000, 0]
    lag = int(correlate(cut, orig).argmax() + 1 - len(cut))
    report["lags"][str(t)] = [lag, float(np.corrcoef(cut, orig)[0, 1])]
    assert lag == 0


def decode(file, seconds):
    data = sp.check_output(
        ff
        + [
            "-v",
            "error",
            "-i",
            file,
            "-vn",
            "-t",
            str(seconds),
            "-ar",
            "48000",
            "-ac",
            "2",
            "-f",
            "f32le",
            "-",
        ]
    )
    return np.frombuffer(data, "<f4").reshape(-1, 2)


def alignment(left, right, minimum=0.93):
    # Half-second PCM windows around the edit and across each harmonica break.
    a, b = left[:24000, 0], right[:24000, 0]
    lag = int(correlate(a, b).argmax() + 1 - len(a))
    coeff = float(np.corrcoef(a, b)[0, 1])
    assert lag == 0 and coeff > minimum, (lag, coeff)
    return [lag, coeff]


swarm = Path(
    os.getenv("SWARM_MASTER", "../../../v3-swarm/v3/swarm/out/continuous/master.mp4")
)
words = Path(
    os.getenv("WORDS_MASTER", "../../../v3-words/v3/words/out/words-1080p.mp4")
)
rate, upstream = wavfile.read(swarm.with_name("mix44.wav"), mmap=True)
assert rate == 48000 and np.array_equal(upstream[-6 * rate :], reference[: 6 * rate])
report["upstreamIdenticalSamples"] = 6 * rate
join = decode(out / "to-words.mp4", 28)
downstream = decode(words, 19)
report["join"] = {}
for sec in [0, 8, 9, 11, 26]:
    target = (
        reference[round((266.4 + sec) * rate) :]
        if sec < 9
        else downstream[(sec - 9) * rate :]
    )
    report["join"][sec] = alignment(join[sec * rate :], target)
recording = decode(
    Path("../../assets/audio/times-they-are-a-changin-bob-dylan.mp3"), 194
)
report["musicAlignment"] = {}
for sec in [4.5, 43, 80, 121, 171, 206, 244, 274.1]:
    source = sec + 63.3 if sec < 130.5 else sec - 136.5
    report["musicAlignment"][sec] = alignment(
        pcm[round(sec * rate) :], recording[round(source * rate) :]
    )
# Frames 38 and 43 contain type strikes. Also test the clean passage after the three-frame fade.
report["musicAlignment"]["wordsClean"] = alignment(
    downstream[rate // 4 :], recording[round(139.15 * rate) :]
)
report["musicAlignment"]["wordsWithFoley"] = alignment(
    downstream[rate:], recording[round(139.9 * rate) :], minimum=0.9
)
sample = decode(out / "ashes-to-words.mp4", 36)
report["ashesJoin"] = {}
for sec in [1, 21, 27, 28.5, 29, 30, 35]:
    target = (
        reference[round((246.4 + sec) * rate) :]
        if sec < 29
        else downstream[(sec - 29) * rate :]
    )
    report["ashesJoin"][sec] = alignment(sample[round(sec * rate) :], target)
report["songWindows"] = []
sections = json.loads(Path("../../script/music-map.json").read_text())["sections"]
for base, left, right in json.loads(Path("year/plan.json").read_text())["song"]:
    for section in sections:
        a, b = section["songSeconds"]
        if a >= right or b <= left:
            continue
        p, q = round(base + max(a, left) - left, 1), round(
            base + min(right, b) - left, 1
        )
        window = slice(round(p * 48000), round(q * 48000))
        levels = [
            round(float(10 * np.log10(np.mean(x[window] ** 2))), 2)
            for x in [pcm, foley]
        ]
        report["songWindows"].append(
            [section["id"], p, q, round(p + 63.3, 1), round(q + 63.3, 1), *levels]
        )
(out / "checks.json").write_text(
    json.dumps(report, ensure_ascii=False, indent=2) + "\n"
)
print(report["lags"], report["songWindows"])
