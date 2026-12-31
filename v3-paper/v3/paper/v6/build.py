"""Assemble the V6 news reel from closed GOPs of the approved V5 picture and local stems."""

import fcntl
import hashlib
import json
import os
from pathlib import Path
import subprocess as sp
import sys
from contextlib import contextmanager

import numpy as np
from scipy.io import wavfile
from scipy.ndimage import maximum_filter1d, uniform_filter1d

out = Path("out/v6")
work = out / "work"
work.mkdir(parents=True, exist_ok=True)
full = (
    Path(os.environ.get("PAPER_V5", "../../../v2-rough-cut/v5/out"))
    / "rsrm-v5-master.mp4"
)
song = Path("../../assets/audio/times-they-are-a-changin-bob-dylan.mp3")
step = 1600
rate = 48000
length = 8262
entry = 1899
ff = [
    "ffmpeg",
    "-y",
    "-v",
    "error",
    "-xerror",
    "-threads",
    "2",
    "-filter_threads",
    "1",
    "-filter_complex_threads",
    "1",
]
# V5 absolute frame addresses. The inserted page also takes the outgoing 32-frame Sora hold.
edits = [(1899, 7669), (None, 182), (7701, 8841), (8991, 10161)]


@contextmanager
def render_lock():
    with open("/tmp/rsrm-121-render.lock", "a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        yield


def digest(p):
    with p.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def probe(p):
    return json.loads(
        sp.check_output(["ffprobe", "-v", "error", "-show_streams", "-of", "json", p])
    )["streams"]


def argon(path, n):
    filters = (
        "scale=1760:990:flags=lanczos:out_color_matrix=bt709:out_range=tv,format=yuv420p[page];"
        "[1:v]scale=1920:1080:out_color_matrix=bt709:out_range=tv,format=yuv420p[margin];"
        "[margin][page]overlay=80:0:shortest=1,setsar=1,settb=1/30,setpts=N"
    )
    args = [
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgba",
        "-framerate",
        "30",
        "-s",
        "1920x1080",
        "-i",
        "-",
        "-loop",
        "1",
        "-framerate",
        "30",
        "-i",
        "out/stock.png",
        "-filter_complex",
        filters,
        "-an",
        "-c:v",
        "libx264",
        "-threads:v",
        "2",
        "-pix_fmt",
        "yuv420p",
        "-colorspace",
        "bt709",
        "-color_primaries",
        "bt709",
        "-color_trc",
        "bt709",
        "-g",
        "120",
        "-preset",
        "veryfast",
        "-crf",
        "15",
        "-video_track_timescale",
        "30000",
        path,
    ]
    with sp.Popen(ff + args, stdin=sp.PIPE) as enc:
        for f in range(0, n, 46):
            with render_lock():
                sp.run(
                    ["node", "v6/argon.mjs", str(f), str(min(n, f + 46))],
                    env=dict(os.environ, DISABLE_SYSTEM_FONTS_LOAD="1"),
                    stdout=enc.stdin,
                    check=True,
                )
        enc.stdin.close()
        if enc.wait():
            raise RuntimeError("argon")


def picture():
    assert (
        digest(full)
        == "a8402733948c027eab32219c4f917af4f8402bad56bf1a516d07d41266ecb893"
    )
    order = []
    for a, b in edits:
        if a is None:
            part = work / "argon.mp4"
            argon(part, b)
            n = b
        else:
            n = b - a
            part = work / f"{a}.mp4"
            with render_lock():
                sp.run(
                    ff
                    + [
                        "-ss",
                        str(a / 30),
                        "-i",
                        full,
                        "-an",
                        "-map",
                        "0:v",
                        "-c:v",
                        "copy",
                        "-frames:v",
                        str(n),
                        part,
                    ],
                    check=True,
                )
        (video,) = probe(part)
        assert int(video["nb_frames"]) == n and float(video["start_time"]) == 0
        order.append(f"file '{part.name}'\nduration {n/30:.9f}\n")
    (work / "order.txt").write_text("".join(order))
    tmp = work / "news.mp4"
    with render_lock():
        sp.run(
            ff
            + [
                "-f",
                "concat",
                "-safe",
                "0",
                "-i",
                work / "order.txt",
                "-c:v",
                "copy",
                "-an",
                "-movflags",
                "+faststart",
                tmp,
            ],
            check=True,
        )
    (video,) = probe(tmp)
    assert int(video["nb_frames"]) == length and video["avg_frame_rate"] == "30/1"
    tmp.replace(out / "news.mp4")


def read(p):
    hz, data = wavfile.read(p, mmap=True)
    assert hz == rate and data.dtype == np.float32 and data.shape[1] == 2
    return data


def audio():
    assert (
        digest(song)
        == "87c4471af443c8d024fac734bc721ba713e25106528e97e612cad7a0464acfe6"
    )
    raw = sp.check_output(
        ff + ["-i", song, "-ac", "2", "-ar", "48000", "-f", "f32le", "-"]
    )
    music = np.frombuffer(raw, "<f4").reshape(-1, 2)
    bed = np.zeros((length * step, 2), "f")
    bed[: 3915 * step] = music[1899 * step : 5814 * step]
    bed[4095 * step :] = music[: 4167 * step]
    for seconds, g0, g1 in [(0.55, 1, 0.78), (0.06, 1, 0)]:
        n = round(rate * seconds)
        bed[-n:] *= np.linspace(g0, g1, n, dtype="f")[:, None]
    old = read("out/year/foley.wav")
    fx = old.copy()
    # Match the existing turn, type strikes and clock. All effects come from the local V5 reels.
    fx[5952 * step : 6432 * step] = read("out/v5/names-foley.wav")
    fx[6432 * step : 7092 * step] = old[6282 * step : 6942 * step]
    fx[7092 * step : 8022 * step] = read("out/math/v2/foley.wav")
    # Carry the September turn into the new page, then return to the original paper at the fold.
    insert = fx[5770 * step : 5952 * step]
    insert[:] = 0
    insert[: 50 * step] = old[5770 * step : 5820 * step]
    taps = read("out/v5/names-foley.wav")
    insert[59 * step : 82 * step] = taps[8 * step : 31 * step]
    insert[151 * step : 181 * step] = taps[88 * step : 118 * step]
    for cut in [50, 59, 82, 151, 181]:
        at = cut * step
        insert[at - 480 : at] *= np.linspace(1, 0, 480, dtype="f")[:, None]
        insert[at : at + 480] *= np.linspace(0, 1, 480, dtype="f")[:, None]
    # A short seam crossfade into the unshifted comparison plate avoids cutting a paper rustle.
    end = 7092 * step
    fx[end - 4000 : end] += (
        old[end - 4000 : end] - fx[end - 4000 : end]
    ) * np.linspace(0, 1, 4000, dtype="f")[:, None]
    # Keep the harmonica clear at the original source seconds after the picture offset.
    fx[6090 * step : 6447 * step] *= 0.42
    combined = bed + fx
    peak = maximum_filter1d(abs(combined).max(axis=1), size=1440)
    gain = uniform_filter1d(np.minimum(1, 0.79 / np.maximum(peak, 1e-6)), size=440)
    mix = combined * gain[:, None]
    original = read("out/year/year.wav")
    assert np.array_equal(original[: 5769 * step], mix[: 5769 * step])
    assert np.array_equal(original[8022 * step :], mix[8022 * step :])
    assert np.array_equal(read("out/math/v2/mix.wav"), mix[7092 * step : 8022 * step])
    for name, track in [("score", bed), ("foley", fx), ("mix", mix)]:
        p = work / (name + ".wav")
        wavfile.write(p, rate, track)
        p.replace(out / p.name)
        print(name, len(track), abs(track).max())


def parse(stamp):
    h, m, s = stamp.split(":")
    return round(30 * (int(h) * 3600 + int(m) * 60 + float(s.replace(",", "."))))


def stamp(frame):
    seconds, ms = divmod(round(frame * 1000 / 30), 1000)
    return f"00:{seconds//60:02d}:{seconds%60:02d},{ms:03d}"


def subtitles():
    src = full.with_suffix(".srt")
    assert (
        digest(src)
        == "a3e81b9bad22557204159f230d4862659a7acc56f9b530d8173e21f4d6b7b6ff"
    )
    copy = json.loads(Path("v6/captions.json").read_text())
    rows = copy["added"]
    changes = copy["reworded_at_v5_frame"]
    for block in src.read_text().strip().split("\n\n"):
        _, times, text = block.split("\n", 2)
        a, b = map(parse, times.split(" --> "))
        if a < entry or a >= entry + length or 8841 <= a < 8991:
            continue
        text = changes.pop(str(a), text)
        offset = 150 if 7701 <= a < 8841 else 0
        rows.append([a - entry + offset, b - entry + offset, text])
    assert not changes, changes
    rows.sort()
    assert len(rows) == 34 and all(a[1] <= b[0] for a, b in zip(rows, rows[1:]))
    with (out / "news.srt").open("w") as stream:
        for i, (a, b, text) in enumerate(rows, 1):
            print(i, stamp(a) + " --> " + stamp(b), text, "", sep="\n", file=stream)


if __name__ == "__main__":
    with (work / "build.lock").open("a") as build_lock:
        fcntl.flock(build_lock, fcntl.LOCK_EX)
        if "picture" in sys.argv or len(sys.argv) == 1:
            picture()
        if "audio" in sys.argv or len(sys.argv) == 1:
            with render_lock():
                audio()
        subtitles()
