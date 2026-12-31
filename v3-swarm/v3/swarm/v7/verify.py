"""Verify decoded pictures, dry stems, shared cut points and the reading window."""

import csv
import hashlib
import json
from pathlib import Path
import subprocess

import numpy as np
from scipy.io import wavfile

out = Path("out")
previous = Path("../out/phrased")
trees = Path("../../../..")
picture = out / "picture-aligned.mp4"
foley = out / "foley.wav"
subtitles = trees / "brant/v7/subtitles"
source = Path(
    "../../../../local/assets/audio/times-they-are-a-changin-bob-dylan.mp3"
)


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def ff(path, *args):
    return subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-xerror",
            "-nostdin",
            "-y",
            "-threads",
            "1",
            "-filter_threads",
            "1",
            "-i",
            path,
            *args,
        ]
    )


def frame_hashes(path):
    frames = ff(
        path,
        "-map",
        "0:v",
        "-threads:v",
        "1",
        "-fps_mode",
        "passthrough",
        "-f",
        "framemd5",
        "-",
    )
    rows = [
        line.split(",")
        for line in frames.decode().splitlines()
        if not line.startswith("#")
    ]
    assert [int(row[2]) for row in rows] == list(range(1140))
    return [row[-1].strip() for row in rows]


def thumbnail(path, index):
    raw = ff(
        path,
        "-an",
        "-vf",
        f"select=eq(n\\,{index}),scale=320:180:flags=area,format=gray",
        "-frames:v",
        "1",
        "-threads:v",
        "1",
        "-f",
        "rawvideo",
        "-",
    )
    return np.frombuffer(raw, np.uint8).astype(np.float32)


def rms(data):
    return round(float(10 * np.log10(max(1e-14, np.mean(data.astype(float) ** 2)))), 3)


(video,) = json.loads(
    subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_streams", "-of", "json", picture]
    )
)["streams"]
assert (
    video["width"],
    video["height"],
    video["avg_frame_rate"],
    video["time_base"],
) == (1920, 1080, "30/1", "1/30000")
assert (
    video["color_space"] == "bt709"
    and float(video["duration"]) == 38
    and float(video["start_time"]) == 0
)
frames = frame_hashes(picture)
base = frame_hashes(previous / "master.mp4")
assert frames[250:990] == base[250:990]
rate, dry = wavfile.read(foley)
assert rate == 48000 and dry.shape == (1824000, 2) and dry.dtype == np.float32
assert np.isfinite(dry).all() and np.max(np.abs(dry)) < 1
assert np.array_equal(
    dry[198 * 1600 :], wavfile.read(previous / "foley.wav")[1][198 * 1600 :]
)
assert not dry[48 * 1600 : 96 * 1600].any()
assert rms(dry[96 * 1600 : 97 * 1600]) > -30
assert sha(source) == "87c4471af443c8d024fac734bc721ba713e25106528e97e612cad7a0464acfe6"
original = np.frombuffer(
    ff(source, "-ar", "48000", "-ac", "2", "-t", "63.3", "-f", "f32le", "-"), "<f4"
).reshape(-1, 2)
assert np.array_equal(
    original[1214400:], wavfile.read(previous / "music.wav")[1][:1824000]
)

# Global coordinates follow the current assembly. Both cuts are sampled from the actual neighbours.
with (trees / "v2-rough-cut/v7/out/timeline.csv").open() as stream:
    chapters = {row["chapter"]: int(row["in"]) for row in csv.DictReader(stream)}
assert [chapters[key] for key in ("titles", "tools", "news")] == [180, 939, 2079]
with (subtitles / "tools.tsv").open() as stream:
    cues = list(csv.DictReader(stream, delimiter="\t"))
cue = cues[0]
assert int(cues[1]["v6_frame"]) == 820 and int(cues[1]["in"]) == 105
a, b = int(cue["start"]), int(cue["stop"])
assert 0 <= a < b < 96 and b - a >= 72
opening = trees / "v3-fall/v3/fall/out/chronology/opening.mp4"
news = trees / "v3-paper/v3/paper/out/v7/news.mp4"
luma = np.frombuffer(
    ff(
        picture,
        "-vf",
        "scale=320:180:flags=area,format=gray",
        "-threads:v",
        "1",
        "-f",
        "rawvideo",
        "-",
    ),
    np.uint8,
).reshape(1140, -1)
changes = {
    f: round(float(np.mean(abs(luma[f].astype(float) - luma[f - 1]))), 3)
    for f in [36, 96, 105, 110, 198, 250, 510, 989, 990, 991, 1003, 1036, 1139]
}
news_first = thumbnail(news, 0)
seams = [
    float(np.mean(abs(luma[0] - thumbnail(opening, 758)))),
    float(np.mean(abs(luma[-1] - news_first))),
]
assert max(seams) < 4 and changes[250] < 4 and changes[990] < 4, (seams, changes)
old_mae = float(np.mean(abs(thumbnail(out / "picture.mp4", 1139) - news_first)))
assert seams[1] < old_mae

proof = [
    9,
    36,
    65,
    88,
    89,
    96,
    104,
    105,
    111,
    120,
    129,
    140,
    153,
    183,
    198,
    249,
    250,
    366,
    429,
    510,
    618,
    674,
    919,
    962,
    988,
    989,
    990,
    991,
    994,
    1003,
    1014,
    1024,
    1036,
    1044,
    1100,
    1139,
]
select = "select=" + "+".join(f"eq(n\\,{i})" for i in proof)
label = r"drawtext=fontfile=/usr/share/fonts/liberation/LiberationMono-Bold.ttf:text='f%{n}':fontsize=18:fontcolor=white:box=1:boxcolor=black@0.75:x=5:y=5"
# Composite the separate subtitle file only for the inspection sheet.
filters = (
    f"settb=1/1000,setpts=round((N+939)*1000/30),subtitles={subtitles}/film.srt:force_style='Fontname=Noto Sans CJK SC,Fontsize=16,MarginV=24',"
    f"scale=560:315,{label},{select},tile=3x4"
)
ff(
    picture,
    "-vf",
    filters,
    "-fps_mode",
    "passthrough",
    "-threads:v",
    "1",
    "-q:v",
    "2",
    out / "proof-%02d.jpg",
)
assert (out / "proof-03.jpg").exists()
report = dict(
    frames=len(frames),
    identical_decoded_middle=[250, 990],
    flywheel_frame_510_md5=frames[510],
    identical_dry_tail=[198, 1140],
    foley_samples_per_channel=len(dry),
    sample_rate=rate,
    foley_peak=float(abs(dry).max()),
    foley_dbfs={
        str(k): rms(dry[k * 1600 : (k + 1) * 1600])
        for k in [9, 36, 65, 96, 105, 110, 129]
    },
    dylan_samples=[1214400, 3038400],
    global_frames=[939, 2079],
    subtitle=cue,
    reading_seconds=(b - a) / 30,
    hold_until_enter=96 - b,
    hold_until_swarm=105 - 96,
    cut_mae=seams,
    old_january_mae=old_mae,
    local_mae=changes,
    sha256={
        str(path): sha(path)
        for path in [
            picture,
            foley,
            out / "frames.csv",
            previous / "master.mp4",
            previous / "foley.wav",
            source,
            opening,
            news,
            news.parent.parent / "stock.png",
            subtitles / "tools.tsv",
            subtitles / "film.srt",
        ]
    },
)
(out / "validation.json").write_text(
    json.dumps(report, ensure_ascii=False, indent=2) + "\n"
)
print(json.dumps(report, ensure_ascii=False, indent=2))
