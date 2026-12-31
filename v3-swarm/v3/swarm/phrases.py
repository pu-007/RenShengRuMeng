"""Measure the handoffs on the local recording with 10 ms hops."""

from pathlib import Path
import subprocess

import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator
import numpy as np
from scipy.signal import stft

source = Path(
    "../../../local/assets/audio/times-they-are-a-changin-bob-dylan.mp3"
)
raw = subprocess.check_output(
    [
        "ffmpeg",
        "-v",
        "error",
        "-threads",
        "1",
        "-filter_threads",
        "1",
        "-i",
        source,
        "-t",
        "69.3",
        "-ac",
        "1",
        "-ar",
        "16000",
        "-f",
        "f32le",
        "-",
    ]
)
audio = np.frombuffer(raw, dtype="<f4")
fig, axes = plt.subplots(3, 1, figsize=(17, 9), layout="constrained")
for ax, (a, b) in zip(axes, [(0, 6), (28, 42), (62, 69.3)]):
    freq, time, values = stft(
        audio[round(a * 16000) : round(b * 16000)], 16000, nperseg=1280, noverlap=1120
    )
    ax.pcolormesh(
        time + a,
        freq[:225],
        20 * np.log10(np.abs(values[:225]) + 1e-7),
        shading="auto",
        cmap="magma",
        vmin=-63,
        vmax=-25,
    )
    ax.xaxis.set_major_locator(MultipleLocator(0.5))
    ax.xaxis.set_minor_locator(MultipleLocator(0.1))
    ax.set_ylabel("Hz")
    ax.grid(axis="x", alpha=0.25)
axes[-1].set_xlabel("Decoded source / master time (s)")
fig.savefig("out/phrased/phrases.png", dpi=110)
