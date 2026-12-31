"""Read back the delivered MP4. Retain the film's subtitle clock through libass."""

import json
from pathlib import Path
import subprocess as sp
import unicodedata
import numpy as np
from PIL import Image, ImageDraw
from scipy.io import wavfile
from make import (
    base,
    root,
    out,
    work,
    movie,
    entry,
    reads,
    plan,
    start,
    end,
    lock,
    ff,
    digest,
    srt_sha,
)

mix = Path("../../../v2-rough-cut/v9/work/mix.f32")
sub = root / "film.srt"
first, stop = 7280, 7780
marks = [
    7406,
    7417,
    7418,
    7451,
    7452,
    7454,
    7455,
    7509,
    7547,
    7548,
    7550,
    7551,
    7643,
    7644,
    7650,
    7657,
    7658,
    7732,
    7734,
    7760,
]
frames = out / "frames"
frames.mkdir(exist_ok=True)


def width(text):
    return sum(
        1 if unicodedata.east_asian_width(c) in "WF" else 0.5
        for c in text
        if not c.isspace()
    )


def decode(path, subs=False):
    vf = f"settb=1/30,setpts=N+{entry+first},"
    if subs:
        vf += f"subtitles={sub}:force_style='FontName=Noto Sans CJK SC,FontSize=18,Alignment=2',"
    vf += "scale=360:202:flags=lanczos,format=rgb24"
    with lock():
        raw = sp.check_output(
            ff
            + [
                "-ss",
                str(first / 30),
                "-i",
                path,
                "-vf",
                vf,
                "-frames:v",
                str(stop - first),
                "-fps_mode",
                "passthrough",
                "-threads:v",
                "1",
                "-f",
                "rawvideo",
                "-",
            ]
        )
    return np.frombuffer(raw, "u1").reshape(stop - first, 202, 360, 3)


def full_size():
    points = [7417, 7418, 7451, 7455, 7515, 7547, 7551, 7643, 7657, 7658, 7734]
    select = "+".join(f"eq(n,{n-first})" for n in points)
    with lock():
        sp.run(
            ff
            + [
                "-ss",
                str(first / 30),
                "-i",
                movie,
                "-vf",
                f"select='{select}'",
                "-frames:v",
                str(len(points)),
                "-fps_mode",
                "passthrough",
                "-threads:v",
                "1",
                "-start_number",
                "0",
                work / "capture-%d.png",
            ],
            check=True,
        )
    for i, n in enumerate(points):
        (work / f"capture-{i}.png").replace(frames / f"{n+entry}.png")


def proofsheet(name, columns, points):
    image = Image.new("RGB", (360 * len(columns), 225 * len(points)), "#272421")
    for i, n in enumerate(points):
        for j, (caption, data) in enumerate(columns):
            x, y = 360 * j, 225 * i
            ImageDraw.Draw(image).text(
                (x + 5, y + 4), f"f{entry+n}    {caption}", fill="white", font_size=13
            )
            image.paste(Image.fromarray(data[n - first]), (x, y + 23))
    image.save(out / name)


def sample(name, ab):
    count = stop - first
    args = []
    graph = []
    for i, path in enumerate([base, movie] if ab else [movie]):
        args += ["-ss", str(first / 30), "-threads", "2", "-i", path]
        filters = f"[{i}:v]trim=end_frame={count},settb=1/30,setpts=N,setsar=1"
        if ab:
            tag = "V9" if i == 0 else "V9  BSD"
            filters += f",scale=960:540:flags=lanczos,drawtext=text='{tag}':x=12:y=498:fontsize=24:fontcolor=white:box=1:boxcolor=black@0.74:boxborderw=4"
        graph.append(filters + f"[v{i}]")
    if ab:
        graph.append("[v0][v1]hstack=inputs=2[pair]")
    args += [
        "-f",
        "f32le",
        "-ar",
        "48000",
        "-ac",
        "2",
        "-ss",
        str((entry + first) / 30),
        "-i",
        mix,
    ]
    graph.append(
        f"[{2 if ab else 1}:a]atrim=end_sample={count*1600},asetpts=PTS-STARTPTS[a]"
    )
    tmp = work / name
    with lock():
        sp.run(
            ff
            + args
            + [
                "-filter_complex",
                ";".join(graph),
                "-map",
                "[pair]" if ab else "[v0]",
                "-map",
                "[a]",
                "-c:a",
                "aac",
                "-b:a",
                "256k",
                "-c:v",
                "libx264",
                "-threads:v",
                "3",
                "-crf",
                "14",
                "-preset",
                "fast",
                "-pix_fmt",
                "yuv420p",
                "-video_track_timescale",
                "30000",
                "-movflags",
                "+faststart",
                tmp,
            ],
            check=True,
        )
    with lock():
        video, audio = json.loads(
            sp.check_output(
                ["ffprobe", "-v", "error", "-show_streams", "-of", "json", tmp]
            )
        )["streams"]
        assert (
            int(video["nb_frames"]) == count
            and int(audio["duration_ts"]) == count * 1600
        )
        sp.run(ff + ["-i", tmp, "-map", "0", "-f", "null", "-"], check=True)
    tmp.replace(out / name)


def main():
    meta = json.loads((out / "manifest.json").read_text())
    assert digest(movie) == meta["sha256"]["news.mp4"]
    assert digest(sub) == srt_sha
    assert meta["origin"] == {k: digest(root / k) for k in meta["origin"]}
    previous = decode(base)
    clean = decode(movie)
    bottom = decode(movie, True)
    visible = np.flatnonzero(np.any(clean != bottom, axis=(1, 2, 3))) + first
    assert (
        visible[0] >= 7733 and visible[0] <= 7734 and visible[-1] == stop - 1
    ), visible
    assert np.array_equal(previous[: start - first], clean[: start - first])
    assert np.array_equal(previous[end - first :], clean[end - first :])
    # Compare the top of the pressed sheet, both baselines and red status,
    # excluding only the animated accent below the copy.
    rows = []
    for (a, b), kind in zip(reads, ["strong", "anonymous"]):
        roi = clean[
            a - first : b - first, 47 : 149 if kind == "strong" else 157, 45:315
        ].astype("f4")
        error = abs(roi - roi[0]).mean(axis=(1, 2, 3))
        assert error.max() < 2, error.max()
        words = plan[kind]
        body = width("".join(value for key, value in words.items() if key != "at"))
        rows.append(
            dict(
                card=kind,
                chapter=[a, b],
                film=[a + entry, b + entry],
                frames=b - a,
                seconds=(b - a) / 30,
                body_width=body,
                width_per_second=round(30 * body / (b - a), 2),
                max_mean_difference=round(float(error.max()), 4),
            )
        )
    proofsheet(
        "phone.png",
        [("SRT OFF", clean), ("SRT ON / bottom", bottom)],
        [7451, 7455, 7515, 7547, 7551, 7643, 7657, 7658, 7732, 7734],
    )
    proofsheet(
        "compare.png",
        [("V9", previous), ("V9  BSD", clean)],
        [7417, 7418, 7451, 7455, 7509, 7547, 7551, 7643, 7657, 7658],
    )
    proofsheet("seams.png", [("V9  BSD", clean)], marks)
    full_size()
    mix_sha = digest(mix)
    foley = wavfile.read(root / "foley.wav", mmap=True)[1]
    assert foley.shape == (7898 * 1600, 2)
    hits = [7457, 7509, 7515, 7650]
    levels = {
        f: round(float(np.abs(foley[f * 1600 : (f + 1) * 1600]).max()), 4) for f in hits
    }
    assert min(levels.values()) > 0.15
    sample("continuous.mp4", False)
    sample("compare.mp4", True)
    assert mix_sha == digest(mix)
    files = ["continuous.mp4", "compare.mp4", "phone.png", "compare.png", "seams.png"]
    report = dict(
        clip_film=[entry + first, entry + stop],
        clip_samples=(stop - first) * 1600,
        stable=rows,
        visible_from=int(visible[0] + entry),
        mix_sha256=mix_sha,
        foley_peaks=levels,
        proofs={p: digest(out / p) for p in files},
    )
    (out / "proof.json").write_text(json.dumps(report, indent=2) + chr(10))
    print(report)


if __name__ == "__main__":
    main()
