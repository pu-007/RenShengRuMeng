"""Compare the rendered opening and 69.3 s assembly to the dated edit and the PCM splice."""

from datetime import date, datetime
from hashlib import sha256
import json
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
from scipy.io import wavfile

import verify
from dylan import CUT, STEP, SR, recording

out = Path("out/chronology")
swarm = Path("../../../v3-swarm/v3/swarm/out/phrased")
verify.OUT = out
verify.STILLS = out / "frames"
verify.STILLS.mkdir(exist_ok=True)
shots = json.loads(Path("chronology.json").read_text())
dates = [date.fromisoformat(e["date"]) for e in shots]
starts = [e["frame"] for e in shots]
assert dates == sorted(dates) and starts == sorted(set(starts))
assert len(shots) == 13 and starts[0] == 195 and starts[-1] < 690
for entry in shots:
    if "timestamp" in entry:
        local = datetime.fromisoformat(entry["timestamp"]).astimezone(
            ZoneInfo("Asia/Shanghai")
        )
        assert local.date().isoformat() == entry["date"]
report = {"dates_non_decreasing": True, "shots": shots}
for name, count in [("opening", 780), ("continuity", 2079)]:
    for variant in (name, name + "-review"):
        dimensions = (1280, 720) if variant == "continuity-review" else (1920, 1080)
        media = verify.spec(variant, count, *dimensions)
        media["sha256"] = sha256((out / (variant + ".mp4")).read_bytes()).hexdigest()
        if variant.endswith("-review"):
            assert media["bytes"] < 50_000_000
        report[variant] = media
    audio = verify.stereo(name)
    assert np.array_equal(audio, verify.stereo(name + "-review"))


def read(path, count):
    rate, pcm = wavfile.read(path, mmap=True)
    assert rate == SR and pcm.shape == (count * STEP, 2)
    return pcm


opening = read(out / "mix.wav", 780)
fx = read(out / "foley.wav", 780)
continuation = read(swarm / "mix44.wav", 1320)
assert np.array_equal(
    recording()[CUT : CUT + 4800], read(swarm / "music.wav", 1320)[:4800]
)
assert np.all(opening[147 * STEP : 153 * STEP] == 0)
assert verify.db(fx[324 * STEP : 327 * STEP]) > -22
assert verify.db(fx[757 * STEP : CUT]) > -30 and not fx[CUT:].any()
full = np.concatenate((opening[:CUT], continuation))
report["audio_correlation"] = {}
for frame in [18, 34, 324, 757, 759, 957, 1125, 1188, 1899, 1995]:
    window = slice(frame * STEP - 4800, frame * STEP + 4800)
    corr = float(np.corrcoef(full[window].ravel(), audio[window].ravel())[0, 1])
    assert corr > 0.98
    report["audio_correlation"][frame] = corr


def mae(x, y):
    return round(float(np.abs(x - y).mean()), 4)


a = verify.video("opening", 780)
old = verify.video("../hotspots/opening", 780)
report["prior_opening_mae"] = {
    "before_montage": mae(a[:195], old[:195]),
    "final_wall": mae(a[757:], old[757:]),
}
assert max(report["prior_opening_mae"].values()) < 1
report["shot_movement"] = {}
for first, last in zip(starts, starts[1:] + [690]):
    delta = mae(a[first : last - 1], a[first + 1 : last])
    assert delta > 0.25
    report["shot_movement"][first] = delta
joined = verify.video("continuity", 2079)
report["opening_vs_join_mae"] = mae(a[:759], joined[:759])
assert report["opening_vs_join_mae"] < 1.5
report["cut_mae"] = {i: mae(joined[i - 1], joined[i]) for i in (759, 1899)}
assert report["cut_mae"][759] < 2 and report["cut_mae"][1899] < 4
verify.stills(
    "opening-review",
    [
        18,
        34,
        53,
        149,
        214,
        237,
        270,
        312,
        347,
        382,
        412,
        469,
        498,
        535,
        567,
        581,
        588,
        602,
        610,
        622,
        633,
        644,
        652,
        664,
        678,
        689,
        690,
        710,
        742,
        757,
        758,
        779,
    ],
)
verify.stills(
    "continuity",
    [
        588,
        622,
        652,
        678,
        689,
        690,
        710,
        757,
        758,
        759,
        764,
        802,
        819,
        855,
        957,
        1011,
        1125,
        1188,
        1898,
        1899,
        1934,
        1995,
        2022,
        2078,
    ],
)
(out / "verification.json").write_text(
    json.dumps(report, indent=2, ensure_ascii=False) + "\n"
)
print(json.dumps({k: v for k, v in report.items() if k != "shots"}, indent=2))
