"""Check the review cut against its locked picture, dry effects and decoded local source."""

import json
import subprocess
import sys

import numpy as np
from scipy.io import wavfile

import verify
from dylan import CUT, END, EXPECTED, OUT, SR, STEP, recording


def video_hash(path):
    digest = subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-threads",
            "1",
            "-i",
            path,
            "-map",
            "0:v:0",
            "-c:v",
            "copy",
            "-f",
            "hash",
            "-hash",
            "sha256",
            "-",
        ]
    )
    return digest.decode().strip()


def read(name):
    rate, data = wavfile.read(OUT / name)
    assert rate == SR and data.shape == (END, 2)
    return data


def corr(a, b):
    return float(np.corrcoef(a.ravel(), b.ravel())[0, 1])


hotspots = sys.argv[1:] == ["hotspots"]
if hotspots:
    OUT = OUT.parent / "hotspots"
verify.OUT = OUT
verify.STILLS = OUT / "frames"
verify.STILLS.mkdir(exist_ok=True)
report = dict(
    source_sha256=EXPECTED,
    cut_frame=759,
    cut_source_sample_48000=CUT,
    cut_source_sample_44100=759 * 1470,
)
for name in ["opening", "opening-review"]:
    mp4 = OUT / (name + ".mp4")
    report[name] = verify.spec(name, 780)
    digest = video_hash(mp4)
    if not hotspots:
        assert digest == video_hash(OUT.parent / "recut" / mp4.name)
    report[name]["video"] = digest
assert report["opening-review"]["bytes"] < 50_000_000
source = recording()
fx = read("foley.wav")
mix = read("mix.wav")
aac = verify.stereo("opening")
assert np.array_equal(aac, verify.stereo("opening-review"))
assert np.all(fx[CUT:] == 0)
assert np.array_equal(mix[CUT : CUT + STEP], source[CUT : CUT + STEP])
assert np.all(mix[147 * STEP : 153 * STEP] == 0)
assert np.all(fx[195 * STEP : 240 * STEP] == 0)
assert verify.db(aac[148 * STEP : 152 * STEP]) < -70
report["mix_vs_aac"] = corr(mix, aac[:END])
report["source_vs_aac_after_cut_100ms"] = corr(
    source[CUT : CUT + 4800], aac[CUT : CUT + 4800]
)
report["source_vs_aac_first_strum"] = corr(
    source[10 * STEP : 15 * STEP], aac[10 * STEP : 15 * STEP]
)
assert report["mix_vs_aac"] > 0.99 and report["source_vs_aac_after_cut_100ms"] > 0.99
report["two_frame_rms_dbfs"] = {}
for f in [10, 18, 34, 53, 148, 153, 195, 455, 717, 757, 759]:
    window = slice(f * STEP, (f + 2) * STEP)
    report["two_frame_rms_dbfs"][f] = {
        name: verify.db(signal[window])
        for name, signal in [("fx", fx), ("aac", aac), ("source", source)]
    }
for f in [18, 34, 717, 757]:
    assert report["two_frame_rms_dbfs"][f]["fx"] > -42
selected = [10, 18, 34, 53, 99, 126, 149, 153, 195, 441, 455, 533, 639, 717, 757, 779]
if hotspots:
    assert np.array_equal(aac, verify.stereo("../dylan/opening"))
    original = verify.video("../dylan/opening", 780)
    video = verify.video("opening", 780)
    errors = np.abs(original - video).mean(axis=(1, 2))
    report["max_luma_mae_head_and_wall"] = float(
        max(errors[:195].max(), errors[690:].max())
    )
    assert report["max_luma_mae_head_and_wall"] < 1.5
    report["motion_mae"] = {}
    for first, end in [(266, 303), (336, 374), (508, 584)]:
        movement = np.abs(np.diff(video[first:end], axis=0))
        assert movement.mean() > 0.5
        report["motion_mae"][first] = float(movement.mean())
    selected = [
        10,
        18,
        34,
        53,
        99,
        149,
        153,
        195,
        236,
        266,
        279,
        302,
        315,
        336,
        346,
        364,
        394,
        441,
        455,
        482,
        508,
        519,
        530,
        563,
        583,
        610,
        639,
        681,
        712,
        757,
        758,
        779,
    ]
verify.stills("opening-review", selected)
result = json.dumps(report, indent=2)
(OUT / "verification.json").write_text(result + "\n")
print(result)
