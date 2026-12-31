"""Move isolated foley cues, retaining the original stem from the bow drill onward."""

from pathlib import Path
import hashlib
import numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly

out = Path("out")
source = Path("../out/phrased/foley.wav")
assert (
    hashlib.sha256(source.read_bytes()).hexdigest()
    == "787c1bdf9d9b7c502fe10c76b17eafdb82e35948d770355bf8782be32bdbd9c4"
)
rate, previous = wavfile.read(source)
step = 1600
assert rate == 48000 and previous.shape == (1140 * step, 2)
fx = np.zeros_like(previous)


def place(at, start, stop, fade_in=0, fade_out=144):
    # Millisecond handles prevent clicks around the cut tails of the old keystrokes.
    cue = previous[round(start * rate) : round(stop * rate)].copy()
    if fade_in:
        cue[:fade_in] *= np.linspace(0, 1, fade_in)[:, None]
    cue[-fade_out:] *= np.linspace(1, 0, fade_out)[:, None]
    offset = at * step
    fx[offset : offset + len(cue)] += cue


place(0, 0, 0.41)
old = [0.63, 0.71, 0.81, 0.93, 1.04, 1.12, 1.21, 1.32, 1.41, 1.54, 1.86]
for i, frame in enumerate([9, 11, 14, 18, 21, 23, 26, 29, 32, 36]):
    place(frame, old[i], old[i + 1], fade_in=24)
place(96, 2, 2.55, fade_in=18, fade_out=4800)
# Start the sweep after the return stroke. Compress only the paper and pen noises.
place(105, 2.16, 3.02, fade_in=2200, fade_out=3600)
start, stop = 126 * step, 198 * step
sweep = resample_poly(previous[3 * rate : stop], 2, 3, axis=0)
fade = np.linspace(0, 1, 1920)[:, None]
sweep[: len(fade)] *= fade
sweep[-len(fade) :] += (previous[stop - len(fade) : stop] - sweep[-len(fade) :]) * fade
fx[start:stop] += sweep
fx[stop:] = previous[stop:]
assert np.array_equal(fx[stop:], previous[stop:])
wavfile.write(out / "foley.part.wav", rate, fx)
(out / "foley.part.wav").replace(out / "foley.wav")
