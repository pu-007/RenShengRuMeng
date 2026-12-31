"""Index a fixed-gain sequence from the verified 48 kHz master decode."""

import csv
import json

import numpy as np
import soundfile as sf
from remix import OUT, RATE, WORK, interval, pcm, render_lock, sha

# isort: split
from film import END, stamp
from separate import decode

EXCERPTS = [
    ("长叹、引文与《总结》", 180, 510),
    ("七月打字机", 5505, 5745),
    ("氩首拨、周期表、星辰与诗文", 7350, 8400),
    ("两次口琴接续、爆鸣、六问与预约", 10680, 12449),
    ("《我要的幸福》与字幕", 13950, 14250),
    ("器乐回接与马车毕业照", 17970, 18660),
    ("第四问收句、第五问与三个生活梗", 22770, 23999),
    ("飞鹭、公园、鲸落与江月", 24530, 25979),
    ("纯筝入场", 26669, 27119),
    ("署名与末尾江声", 28559, END),
]


def album():
    source = WORK / "master.f32"
    assert sha(source) == json.loads((OUT / "master-audio.json").read_text())["pcm"]
    audio = pcm(source)
    name = "人生如梦-V10-五曲连听.flac"
    elapsed = 0
    fade = np.sin(np.linspace(0, np.pi / 2, 960))[:, None] ** 2
    pieces = []
    with (WORK / "试听片段.csv").open("w", newline="", encoding="utf-8-sig") as index:
        rows = csv.writer(index, lineterminator="\n")
        rows.writerow(["连听入点", "成片入点", "成片出点", "起帧", "出帧不含", "内容"])
        for label, a, b in EXCERPTS:
            data = audio[interval(a, b)].copy()
            data[: len(fade)] *= fade
            data[-len(fade) :] *= fade[::-1]
            pieces.append(data)
            rows.writerow([stamp(elapsed), stamp(a), stamp(b), a, b, label])
            elapsed += b - a
    raw = np.concatenate(pieces)
    sf.write(WORK / name, raw, RATE, subtype="PCM_24")
    assert np.max(np.abs(decode(WORK / name) - raw)) < 1.3e-7
    assert (WORK / name).stat().st_size < 50_000_000
    for file in (name, "试听片段.csv"):
        (WORK / file).replace(OUT / file)
    print(name, stamp(elapsed), (OUT / name).stat().st_size, sha(OUT / name))


if __name__ == "__main__":
    with render_lock():
        album()
