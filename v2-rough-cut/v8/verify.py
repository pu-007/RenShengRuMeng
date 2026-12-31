"""Verify decoded audio, the exact video frame count and block boundaries."""

from pathlib import Path
import json
import subprocess
import numpy as np
import soundfile as sf
from scipy import signal
from separate import HASHES, OUT, WORK, STEP, RATE, SOURCE, sha, decode
from audition import V7
from rebalance import db, rms, arguments


def compare(name, record, raw, voice, lossless, r3):
    prior = 'measurements-V8-R2.json' if r3 else 'measurements.json'
    old = json.loads((OUT / prior).read_text())[name]
    for key in ('lossless', 'portable', 'ab'):
        assert sha(Path(old[key]['path'])) == old[key]['sha256']
    for key in ('v7_in_frame', 'v7_out_frame', 'v7_srt', 'song_in', 'song_out'):
        assert old['ab'][key] == record['ab'][key]
    first = decode(Path(old['lossless']['path'])) / 10 ** (old['gain_dB'] / 20)
    bed = raw - voice
    v1, v2 = first - bed, lossless - bed
    change = dict(
        voice_to_bed_dB=[db(rms(x) / rms(bed)) for x in (voice, v1, v2)],
        previous_dB=db(rms(v2) / rms(v1)),
        mid_change_dB=db(rms(v2.mean(1)) / rms(v1.mean(1))),
        side_change_dB=db(rms(v2[:, 0] - v2[:, 1]) / rms(v1[:, 0] - v1[:, 1])),
    )
    if r3:
        change.update(detail(raw, bed, first, lossless))
    else:
        assert abs(change['mid_change_dB'] + 4) < 0.01
    # Compare low-end transient peaks after removing fixed full-track gains.
    sos = signal.butter(3, [40, 110], fs=RATE, btype='bandpass', output='sos')

    def bass(x):
        filtered = signal.sosfilt(sos, x.mean(1))
        return abs(filtered[: len(x) // 2400 * 2400].reshape(-1, 2400)).max(1)

    before, after = bass(first), bass(lossless)
    loud = before > np.percentile(before, 90)
    change['strong_bass_peaks_abs_delta_p95_dB'] = float(
        np.percentile(abs(20 * np.log10(after[loud] / before[loud])), 95)
    )
    # Fit the decoded audition against the accompaniment and model voice separately.
    start = round(record['ab']['song_in'] * RATE)
    window = slice(start + RATE, start + 23 * RATE)
    ref = np.column_stack((bed[window].mean(1), voice[window].mean(1))).astype(float)
    fitted = []
    for half in np.split(decode(Path(record['ab']['path'])), 2):
        music, vocal = np.linalg.lstsq(ref, half[RATE:-RATE].mean(1), rcond=None)[0]
        fitted.append(db(vocal / music))
    change['decoded_AB_mid_vs_bed_gain_dB'] = fitted
    assert abs(fitted[1] - fitted[0] - change['mid_change_dB']) < 0.2, fitted
    print(name, change, flush=True)
    return change


def detail(raw, bed, first, last):
    def blocks(x):
        return x[: len(x) // RATE * RATE].reshape(-1, RATE, 2)

    active = (blocks(raw - bed) ** 2).mean(axis=(1, 2)) >= 0.035**2
    ratios = [db(rms(blocks(x - bed)[active]) / rms(blocks(bed)[active])) for x in (raw, first, last)]
    result = dict(active_ratios_dB=ratios, active_change_dB=round(ratios[2] - ratios[1], 3))
    for label, data in [('original', raw), ('residual', bed), ('R2', first), ('R3', last)]:
        mono = data.mean(1)
        row = dict(
            mono_fold_dB=db(rms(mono) / rms(data)), side_dBFS=db(rms(data[:, 0] - data[:, 1]) / 2)
        )
        for low, high in [(35, 110), (110, 400), (400, 2000), (2000, 5000), (5500, 10000)]:
            sos = signal.butter(3, [low, high], fs=RATE, btype='bandpass', output='sos')
            band = signal.sosfilt(sos, mono)
            row[f'{low}-{high}Hz_dBFS'] = db(rms(band))
            if low == 35:
                block = band[: len(band) // 2400 * 2400].reshape(-1, 2400)
                row['kick_p95_dBFS'] = db(np.percentile(abs(block).max(1), 95))
                row['bass_p50_dBFS'] = db(np.median(np.sqrt((block**2).mean(1))))
        result[label] = row
    return result


def inspect(name, suffix):
    stem = name + suffix
    record = json.loads((WORK / (stem + '.json')).read_text())
    record['ab'] = json.loads((WORK / (stem + '-AB.json')).read_text())
    for key in ('source', 'portable', 'lossless', 'ab'):
        path = record[key]['path']
        assert sha(Path(path)) == record[key]['sha256']
    assert record['source']['sha256'] == HASHES[name]
    frames = subprocess.check_output(
        [
            'ffmpeg',
            '-v',
            'error',
            '-xerror',
            '-i',
            record['ab']['path'],
            '-map',
            '0:v',
            '-f',
            'framehash',
            '-hash',
            'md5',
            '-',
        ]
    ).splitlines()
    pts = [int(row.split(b',')[2]) for row in frames if not row.startswith(b'#')]
    assert pts == list(range(1440))
    raw = decode(SOURCE / (name + '.mp3'))
    lossless = decode(Path(record['lossless']['path'])) / 10 ** (record['gain_dB'] / 20)
    voice, rate = sf.read(WORK / (name + '.wav'), dtype='float32')
    assert rate == RATE and len(voice) == len(raw) == len(lossless)
    if suffix:
        record['comparison'] = compare(name, record, raw, voice, lossless, suffix == '-V8-R3')
    delta = lossless - raw
    boundaries = np.rint(np.arange(STEP, len(raw) * 44100 / RATE - 100, STEP) * RATE / 44100).astype(int)
    across = abs(delta[boundaries] - delta[boundaries - 1])
    # Check against the distribution of all adjacent sample steps, at the exact overlap hops.
    step = abs(np.diff(delta, axis=0))
    assert across.max() < np.percentile(step, 99.999)
    energy = (voice[: len(voice) // 4800 * 4800].reshape(-1, 4800, 2) ** 2).mean(axis=(1, 2))
    quiet = energy < 1e-6
    changed = delta[: len(energy) * 4800].reshape(-1, 4800, 2)[quiet]
    assert rms(changed) < 0.0005
    record['extra'] = dict(
        decoded_video_frames=len(pts),
        checked_hops=len(boundaries),
        max_removed_step_at_hops=db(across.max()),
        max_removed_step_all=db(step.max()),
        vocal_below_minus60_seconds=round(float(quiet.sum()) / 10, 1),
        rms_change_quiet_voice_pre_gain_dBFS=db(rms(changed)),
        removed_per_channel_dBFS=[db(rms(c)) for c in delta.T],
    )
    print(name, record['extra'])
    return record


if __name__ == '__main__':
    suffix = arguments(song=False).suffix
    data = {name: inspect(name, suffix) for name in HASHES}
    assert sha(V7) == '9e21da83bf46789e3c5c440a6f500f446954d6e91fc7864ed72fd96499a83b5b'
    if suffix:
        assert (
            sha(OUT / 'timeline.csv')
            == '68b37fc852f0acb5730fc88fca105a4ed3903aa3c972429c80d85b991af15383'
        )
    file = 'measurements' + suffix + '.json'
    (OUT / file).write_text(json.dumps(data, ensure_ascii=False, indent=2))
