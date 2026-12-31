"""Foley-only opening at 48 kHz. Use V7's authorised effect stems, no programme audio."""

import csv
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, resample_poly
from finish import count, exclusive, out

sr = 48000
step = sr // 30
rng = np.random.default_rng(13708)
v7 = Path("../v7/out")


def noise(t, lower, upper):
    sos = butter(3, [lower, upper], fs=sr, btype="bandpass", output="sos")
    signal = sosfilt(sos, rng.standard_normal(t.size))
    return signal / signal.std()


def air():
    # A long, unvoiced exhale. Air rush at the lips, hollow throat and chest
    # resonances, a small catch, then a diffuse reflection off the bookcase.
    t = np.arange(50 * step) / sr
    duration = len(t) / sr
    u = t / duration
    contour = np.interp(
        u,
        [0, 0.02, 0.08, 0.15, 0.19, 0.28, 0.42, 0.57, 0.74, 0.87, 0.94, 1],
        [0, 0.54, 0.96, 1, 0.84, 0.92, 0.68, 0.48, 0.30, 0.14, 0.042, 0],
    )
    flutter = 1 + 0.051 * noise(t, 3, 13) + 0.019 * noise(t, 15, 25)
    noise_core = noise(t, 440, 825) * (0.95 - u) + noise(t, 265, 515) * (0.37 + 0.59 * u)
    mouth = noise(t, 1030, 1690) * (0.40 - 0.22 * u) + noise(t, 2080, 4750) * (0.21 - 0.18 * u)
    # Gradually lose voicing and resonance as air pressure subsides.
    rate = round(sr * 0.022)
    jitter = np.interp(
        np.arange(t.size), np.arange(0, t.size, rate), rng.normal(0, 2.8, len(t[::rate]))
    )
    phase = np.cumsum(126 - 47 * u**0.55 + jitter) * 2 * np.pi / sr
    glottis = (
        np.sin(phase)
        + 0.53 * np.sin(2 * phase + 0.12)
        + 0.33 * np.sin(3 * phase + 0.8)
        + 0.14 * np.sin(5 * phase)
    )
    glottis *= np.clip(1 - u * 1.86, 0, 1) * (0.68 + 0.08 * noise(t, 2, 27))
    sig = (noise_core + mouth + glottis) * contour * flutter
    stereo = np.zeros((len(sig) + step * 10, 2))
    for delay, gain, pan in [
        (0, 1, -0.13),
        (0.014, 0.095, 0.29),
        (0.031, 0.066, -0.43),
        (0.058, 0.046, 0.22),
        (0.104, 0.022, -0.24),
        (0.16, 0.013, 0.27),
    ]:
        i = round(delay * sr)
        stereo[i : i + len(sig)] += sig[:, None] * np.sqrt([1 - pan, 1 + pan]) * gain
    return stereo * 0.047


def foley():
    def read(part):
        rate, sound = wavfile.read(v7 / "stems" / f"opening-{part}.wav")
        assert rate == sr and sound.shape == (180 * step, 2)
        shifted = np.zeros((count * step, 2))
        shifted[30 * step : 210 * step] = sound
        return shifted

    stems = {key: read(key) for key in ("type", "chair", "breath")}
    # Keep the keystrokes and let a muted vehicle pass before the burst.
    room = read("room")
    t = np.arange(count * step) / sr
    ambience = noise(t, 75, 380) * 0.0015 + noise(t, 900, 3800) * 0.00031
    vehicle = (
        (noise(t, 64, 142) + 0.32 * noise(t, 350, 690))
        * 0.0024
        * np.exp(-(((t - 1.45) / 0.63) ** 2))
    )
    room[30 * step : 31 * step] *= np.linspace(0, 1, step)[:, None]
    room += ambience[:, None] + vehicle[:, None] * np.array([1.08, 0.82])

    room[132 * step : 133 * step] *= np.linspace(1, 0, step)[:, None]
    room[133 * step : 134 * step] = 0
    room[134 * step : 135 * step] *= np.linspace(0, 1, step)[:, None]
    room[-2400:] *= np.linspace(1, 0, 2400)[:, None]
    stems["room"] = room
    breath = stems["breath"]
    breath[187 * step : 210 * step] *= 2.65
    breath[210 * step :] = air()
    total = sum(stems.values())
    peak = np.abs(resample_poly(total, 4, 1, axis=0)).max()
    assert peak < 0.81
    (out / "stems").mkdir(exist_ok=True, parents=True)
    for name, data in stems.items():
        wavfile.write(out / "stems" / f"opening-{name}.wav", sr, data.astype("float32"))
    wavfile.write(out / "opening.part.wav", sr, total.astype("float32"))
    (out / "opening.part.wav").replace(out / "opening.wav")


def frame_table():
    with (v7.parent / "cue.csv").open() as old:
        rows = list(csv.DictReader(old))
    actions = {"opening": {}, "climax": {}}
    for row in rows:
        f = int(row["local_frame"])
        if row["shot"] == "climax":
            actions["climax"][f] = row["event"]
        elif f not in (0, 123, 180):
            actions["opening"][f + 30] = row["event"]
    actions["opening"].update(
        {
            0: "无乐静场，邻家窗台与夜路",
            42: "键声",
            113: "眨眼切近景",
            120: "硬切侧面全身",
            163: "切眼镜与肩部近景",
            187: "抬肩吸气",
            207: "屏息",
            210: "闭眼长叹",
            231: "肩胸下沉",
            260: "呼气收尾，留房间余响",
            270: "引文首字起《总结》",
        }
    )
    with Path("cue.csv").open("w") as f:
        writer = csv.writer(f, lineterminator=chr(10))
        writer.writerow(rows[0].keys())
        for shot, start in [("opening", 0), ("climax", 11327)]:
            for n, label in sorted(actions[shot].items()):
                master = start + n
                tc = f"00:{master//1800:02}:{master//30%60:02}:{master%30:02}"
                writer.writerow([shot, n, master, tc, n * step, master * step, label])


if __name__ == "__main__":
    frame_table()
    with exclusive():
        foley()
