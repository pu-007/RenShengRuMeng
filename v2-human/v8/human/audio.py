"""Dry V7 originals. Spot the new taps, retaining the two identical appointment cues."""

import fcntl
import json
import shutil
import numpy as np
from scipy.io import wavfile
from timeline import BASE, OUT, read, table

STEP = 1600


def read_dry(file):
    fs, x = wavfile.read(file, mmap=True)
    assert fs == 48000 and x.dtype == np.float32 and x.shape[1] == 2
    return x


def paste(source, src, dest, frames, level):
    a, b, n = round(src * 48000), dest * STEP, frames * STEP
    clip = source[a : a + n].copy()
    fade = np.linspace(0, 1, 240)[:, None]
    clip[:240] *= fade
    clip[-240:] *= fade[::-1]
    track[b : b + n] += clip * np.float32(level)


with open("/tmp/rsrm-121-render.lock", "a") as lock:
    fcntl.flock(lock, fcntl.LOCK_EX)
    v6 = read_dry("../../v6/human/out/chapter-foley.wav")
    track = read_dry(BASE / "chapter-foley.wav").copy()
    room = read_dry("../../v3/human/coffee/out/chapter-foley.wav")
    # Undo only V7's added interface taps. Preserve all underlying ambience.
    for shot in json.loads((BASE / "shots.json").read_text()):
        if shot["q"] < 6 and shot["pointer"] is not None:
            paste(v6, 1.5, shot["start"] + shot["pointer"] + 36, 6, -0.66)
    cues = []
    for action in read(OUT / "actions.csv"):
        f = int(action["点按"])
        if f != 45:
            paste(v6, 1.5, f, 6, 0.60)
        cues.append([f, action["镜头"], "双响" if f == 45 else "点按"])
    for bank, src, f, n, gain, tag in [
        (room, 28.83, 3597, 9, 1.07, "纸片落桌"),
        (room, 36, 5933, 21, 0.87, "划纸"),
        (v6, 4.5, 7368, 28, 0.71, "包纸翻面"),
        (room, 343.99, 12121, 29, 0.9, "脚步"),
    ]:
        paste(bank, src, f, n, gain)
        cues.append([f, "转场", tag])
    # A pause leads into the editor’s first downbeat at 10800.
    track[10770 * STEP : 10785 * STEP] *= np.linspace(1, 0, 15 * STEP)[:, None]
    track[10785 * STEP : 10800 * STEP] = 0
    track[10800 * STEP : 10801 * STEP] *= np.linspace(0, 1, STEP)[:, None]
    cues.extend(
        [
            [10785, "换气", "留白至第五问"],
            [12870, "湖边", "预约双响重现"],
            [13157, "鲸", "落水"],
            [13290, "江面", "水声入"],
            [13410, "落叶", "触水"],
            [13770, "江月", "续接四秒水尾"],
        ]
    )
    table("sound", "帧 镜头 声音", sorted(cues))
    assert abs(track).max() < 0.95
    wavfile.write(OUT / "temp.wav", 48000, track)
    (OUT / "temp.wav").replace(OUT / "chapter-foley.wav")
    for file in ["phone-foley.wav", "phone.mp4", "water-tail.wav"]:
        shutil.copyfile(BASE / file, OUT / file)
    for f, _, desc in sorted(cues):
        if f < 13770:
            print(f, desc, abs(track[f * STEP : (f + 10) * STEP]).max())
