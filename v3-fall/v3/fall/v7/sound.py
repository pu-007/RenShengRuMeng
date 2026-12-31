"""Isolated effects for the two silent-picture handoffs. No score or speech."""

from pathlib import Path
import csv, sys
import numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly
from finish import out, count

sys.path.insert(0, str(Path("..").resolve()))
import foley as fx

starts = {"opening": 0, "climax": 11601}
common = {
    83: "眨眼",
    84: "手掌拍桌",
    88: "爆鸣",
    96: "滑脱",
    103: "词潮和尾响抽空",
    104: "髋部触椅",
    107: "坐垫压底与椅脚擦地",
    117: "后背靠上椅背",
    120: "椅背后仰最深",
    128: "回弹",
    139: "试图坐直",
    145: "镜架滑落",
    157: "吸气",
}
cues = {
    "opening": {0: "无乐静场", 36: "屏幕喷词", 123: "切眼镜近景", 180: "接双城记起乐"},
    "climax": {
        0: "接词潮 f1259 夜窗",
        12: "屏幕喷词",
        47: "黎曼猜想与待核说明出屏",
        183: "呼气",
        210: "接红果 72 帧再六问",
    },
}


def track(name):
    n = count[name]
    opening = name == "opening"
    first = 36 if opening else 12
    fx.rng = np.random.default_rng(2607 + first)
    stems = {}

    def layer(key):
        fx.sound = np.zeros((n * 1600, 2))
        stems[key] = fx.sound

    layer("room")
    fx.rub(0, n / 30, 55, 470, 0.003, 0.13, 0.26)
    fx.rub(0, n / 30, 1000, 3900, 0.00075, -0.23, 0.32)
    for f in ([12, 21, 23] if opening else [5, 9]):
        fx.knock(f, 510, 0.009, 0.018, 0.26)
    layer("type")
    fx.rub(first, (89 - first) / 30, 130, 1220, 0.052, 0.16, 0.86)
    for j in range(40 if opening else 55):
        f = first + (87 - first) * (1 - (1 - j / (40 if opening else 55)) ** 1.35)
        pan = 0.54 - 0.99 * (j % 6) / 5
        fx.knock(f, fx.rng.uniform(390, 950), 0.008, 0.065, pan)
        fx.rub(f, 0.09, 1800, 6000, 0.012, pan, 0.38)
    for f in ([36, 51, 66, 76] if opening else [12, 32, 47, 62, 78]):
        fx.rub(f, 0.26, 190, 1500, 0.048, 0.48, 0.5)
        fx.rub(f + 3, 0.22, 710, 4400, 0.028, -0.5, 0.37)
    fx.blast()
    layer("chair")
    fx.knock(84, 181, 0.036, 0.21, 0.23)
    fx.rub(89, 0.33, 650, 3200, 0.058, 0.11, 0.68)
    fx.rub(95, 0.254, 140, 790, 0.066, -0.16, 0.82)
    fx.knock(104, 74, 0.105, 0.62, -0.21)
    fx.knock(104.23, 137, 0.052, 0.32, -0.23)
    fx.knock(105, 246, 0.038, 0.16, -0.27)
    fx.rub(105, 0.31, 160, 1900, 0.082, -0.31, 0.21)
    t = fx.time(0.295)
    phase = np.cumsum(390 + 116 * np.sin(19 * t) + 42 * np.sin(109 * t)) * 2 * np.pi / fx.SR
    fx.put(
        106, np.sin(np.pi * t / 0.295) * (np.sin(phase) + 0.34 * np.sin(2 * phase)), 0.075, -0.34
    )
    fx.knock(117, 179, 0.054, 0.14, -0.3)
    fx.rub(122, 0.22, 620, 2650, 0.019, -0.42)
    fx.rub(130, 0.28, 185, 1150, 0.016, -0.19, 0.5)
    layer("breath")
    fx.rub(141, 0.114, 800, 4350, 0.016, -0.14, 0.76)
    fx.knock(145, 1770, 0.014, 0.078, -0.07)
    fx.knock(147.15, 1250, 0.011, 0.035, -0.1)
    fx.rub(157, 0.64, 580, 2250, 0.019, -0.15, 0.52)
    if not opening:
        fx.rub(183, 0.83, 360, 1350, 0.022, -0.18, 0.29)
        fx.rub(185, 0.7, 1250, 5100, 0.007, -0.17, 0.31)
    for stem in stems.values():
        stem[102 * 1600 : 103 * 1600] *= np.linspace(1, 0, 1600)[:, None]
        stem[103 * 1600 : 104 * 1600] = 0
        stem[-960:] *= np.linspace(1, 0, 960)[:, None]
    mix = sum(stems.values())
    gain = 0.779 / np.max(np.abs(resample_poly(mix, 4, 1, axis=0)))
    for key, value in stems.items():
        wavfile.write(out / "stems" / f"{name}-{key}.wav", fx.SR, (value * gain).astype("float32"))
    wavfile.write(out / f"{name}.part.wav", fx.SR, (mix * gain).astype("float32"))
    (out / f"{name}.part.wav").replace(out / f"{name}.wav")


if __name__ == "__main__":
    (out / "stems").mkdir(exist_ok=True)
    with Path("cue.csv").open("w") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(
            [
                "shot",
                "local_frame",
                "master_frame",
                "master_timecode_30",
                "local_48k_sample",
                "master_48k_sample",
                "event",
            ]
        )
        for name, start in starts.items():
            track(name)
            for f, label in sorted((common | cues[name]).items()):
                m = start + f
                writer.writerow(
                    [
                        name,
                        f,
                        m,
                        f"00:{m//1800:02}:{m//30%60:02}:{m%30:02}",
                        1600 * f,
                        1600 * m,
                        label,
                    ]
                )
