"""Mix the project recording on the locked 88418f3 timeline."""

import hashlib
from pathlib import Path
import subprocess
import sys

import numpy as np
from scipy.io import wavfile
from scipy.ndimage import maximum_filter1d, uniform_filter1d

import foley
from foley import SR, STEP

OUT = Path("out/dylan")
SOURCE = Path("../../../local/assets/audio/times-they-are-a-changin-bob-dylan.mp3")
EXPECTED = "87c4471af443c8d024fac734bc721ba713e25106528e97e612cad7a0464acfe6"
CUT = 759 * STEP
END = 780 * STEP


def recording():
    assert hashlib.sha256(SOURCE.read_bytes()).hexdigest() == EXPECTED
    # Decode from sample zero, including FFmpeg's MP3 delay compensation.
    raw = subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-xerror",
            "-threads",
            "1",
            "-i",
            SOURCE,
            "-map",
            "0:a:0",
            "-t",
            "26",
            "-filter_threads",
            "1",
            "-ar",
            str(SR),
            "-ac",
            "2",
            "-f",
            "f32le",
            "-",
        ]
    )
    return np.frombuffer(raw, dtype="<f4").reshape(END, 2)


def mix(ordered=False):
    directory = Path("out/chronology") if ordered else OUT
    source = recording()
    foley.performance()
    foley.opening(foley.sound, effects_only=True, ordered=ordered)
    effects = np.tanh(foley.sound * 1.9)
    effects *= 0.79 / np.abs(effects).max()
    # Keep the chair and blast up front. Scale the movement and word-wall cues separately.
    attack = np.arange(18 * STEP) / STEP
    effects[: 18 * STEP] *= np.interp(
        attack, [0, 7, 9, 16, 18], [1, 0.75, 0.27, 0.27, 1]
    )[:, None]
    effects[195 * STEP : 681 * STEP] *= 0.63
    effects[681 * STEP : 757 * STEP] *= 1.55
    effects[757 * STEP : CUT] *= 1.35
    effects[CUT - 240 : CUT] *= np.linspace(1, 0, 240)[:, None]
    # Ride the level through the black beat, never stop the source transport.
    # Unity on both sides of the cut. The fade belongs only to the 21-frame review handle.
    frames = np.arange(END) / STEP
    landing = 324.4 if ordered else 455
    envelope = [
        (0, 1.8),
        (15, 1.8),
        (18, 0.34),
        (39, 0.34),
        (48, 1),
        (54, 0.68),
        (62, 1),
        (144, 1),
        (147, 0),
        (153, 0),
        (158, 1),
        (landing - 4, 1),
        (landing, 0.66),
        (landing + 6, 1),
        (710, 1),
        (717, 0.83),
        (746, 0.83),
        (752, 1),
        (757, 0.73),
        (758, 0.73),
        (759, 1),
        (766, 1),
        (779, 0),
    ]
    gain = np.interp(frames, *zip(*envelope))
    music = source * gain[:, None]
    peak = maximum_filter1d(np.abs(effects + music).max(axis=1), size=1440)
    limit = uniform_filter1d(np.minimum(1, 0.79 / np.maximum(peak, 1e-6)), size=440)
    stem = (effects * limit[:, None]).astype("float32")
    full = (stem + music * limit[:, None]).astype("float32")
    assert np.array_equal(full[CUT : 766 * STEP], source[CUT : 766 * STEP])
    directory.mkdir(parents=True, exist_ok=True)
    for name, data in [("foley", stem), ("mix", full)]:
        path = directory / (name + ".part.wav")
        wavfile.write(path, SR, data)
        path.replace(directory / (name + ".wav"))


if __name__ == "__main__":
    mix(sys.argv[1:] == ["chronology"])
