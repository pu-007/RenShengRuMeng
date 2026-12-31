"""Level the model voice against its own residual in complete phrases."""

import json
import sys

from tracks import (
    FILES,
    OUT,
    RATE,
    SOURCE,
    V8,
    WORK,
    decode,
    original,
    render_lock,
    sha,
)

# isort: split
import numpy as np
import soundfile as sf
from film import ride
from rebalance import db, level, rms
from scipy import signal

TRIM = {
    'dylan': [
        (0, 22.5),
        (32, 22.5),
        (40, 21.8),
        (55, 22),
        (60, 25),
        (68, 25),
        (78, 24),
        (87, 26),
        (105, 26),
        (112, 25),
        (138, 25),
        (155, 26),
        (189, 26),
    ],
    'sun': [
        (0, 18),
        (18, 18),
        (26, 19),
        (42, 18),
        (59, 17),
        (66, 16.5),
        (75, 15.7),
        (95, 15.7),
        (105, 14.8),
        (155, 14.8),
        (165, 13.6),
        (197, 13.6),
    ],
}
NAMES = {'dylan': 'Bob Dylan-The Times They Are A-Changin', 'sun': '孙燕姿-我要的幸福'}


def voice(name):
    data, sr = sf.read(WORK / (name + '.wav'), dtype='float32')
    assert sr == RATE
    return data


def target(name):
    return OUT / (NAMES[name] + '-V9.flac')


def balance(name, raw, vox):
    # Use the native stereo recording for the bed. The whole pair has one shared
    # gain curve for the centre, with a separate gentle trim for wide harmonies.
    mid = vox.mean(1, keepdims=True)
    side = vox - mid
    delta = mid.copy()
    ride(delta, [(sec, -amount) for sec, amount in TRIM[name]])
    delta -= mid
    delta = delta + side * (10 ** ((-16 if name == 'dylan' else -9) / 20) - 1)
    hp = signal.butter(4, 49 if name == 'dylan' else 69, fs=RATE, btype='highpass', output='sos')
    delta = signal.sosfiltfilt(hp, delta, axis=0).astype('f')
    return raw + delta


def band(x, lo, hi):
    sos = signal.butter(3, (lo, hi), btype='bandpass', output='sos', fs=RATE)
    return signal.sosfilt(sos, x.mean(1))


def levels(raw, vox, mix):
    bed = raw - vox
    residual = mix - bed

    def blocks(y):
        return y[: len(y) // RATE * RATE].reshape(len(y) // RATE, -1)

    active = np.mean(blocks(vox) ** 2, axis=1) >= 0.035**2

    def ratio(y, z):
        return db(rms(blocks(y)[active]) / rms(blocks(z)[active]))

    def bands(lo, hi):
        x = band(raw, lo, hi)
        y = band(mix, lo, hi)
        b = band(bed, lo, hi)
        return {'before': ratio(x - b, b), 'after': ratio(y - b, b), 'mix_change': db(rms(y) / rms(x))}

    a = band(raw, 35, 110)
    b = band(mix, 35, 110)

    def peaks(y):
        return abs(y[: len(y) // 2400 * 2400].reshape(-1, 2400)).max(1)

    idx = peaks(a) > np.percentile(peaks(a), 90)
    quiet = np.mean(blocks(vox) ** 2, axis=1) < 1e-6
    return {
        'active_s': int(active.sum()),
        'before': ratio(vox, bed),
        'after': ratio(residual, bed),
        'quiet_source_delta_dBFS': db(rms(blocks(mix - raw)[quiet])) if quiet.any() else None,
        'mono_dB': db(rms(mix.mean(1)) / rms(mix)),
        'kick_p95_delta_dB': round(
            float(np.percentile(abs(20 * np.log10(peaks(b)[idx] / peaks(a)[idx])), 95)), 3
        ),
        'bands': {
            str(lo) + '-' + str(hi): bands(lo, hi)
            for lo, hi in [(35, 110), (110, 400), (400, 2000), (280, 6000), (5500, 10000)]
        },
    }


def build(name):
    with render_lock():
        x = original(name)
        v = voice(name)
        assert len(x) == len(v)
        raw = balance(name, x, v)
        stats = level(raw)
        gain = min(-20 - stats['LUFS'], -1.8 - stats['dBTP'])
        path = target(name)
        sf.write(path, raw * 10 ** (gain / 20), RATE, subtype='PCM_24')
        data = decode(path)
        assert data.shape == raw.shape
        report = {
            'source': FILES[name],
            'estimate_sha': sha(WORK / (name + '.wav')),
            'samples': len(x),
            'trim': TRIM[name],
            'gain': gain,
            'levels': level(data),
            'sha': sha(path),
        }
    with render_lock():
        report.update(levels(x, v, data / 10 ** (gain / 20)))
    print(name, report, flush=True)
    (OUT / (name + '.json')).write_text(json.dumps(report, indent=2, ensure_ascii=False))


def references():
    old = json.loads((V8 / 'out/measurements-V8-R3.json').read_text())
    ref = {}
    for name, info in old.items():
        with render_lock():
            raw = decode(SOURCE / (name + '.mp3'))
            vox = sf.read(V8 / 'work' / (name + '.wav'), dtype='float32')[0]
            mix = decode(V8 / 'out' / (name + '-V8-R3.flac')) / 10 ** (info['gain_dB'] / 20)
            ref[name] = levels(raw, vox, mix)
            print(name, ref[name], flush=True)
    (OUT / 'reference.json').write_text(json.dumps(ref, indent=2, ensure_ascii=False))


def editions():
    # The instrumental recording has the same opening, but its clock drifts.
    # Compare the versions without adding the backing to the mix.
    with render_lock():
        backing = original('backing').mean(1)
        lead = original('sun').mean(1)
        matches = []
        for second in (0, 3, 6, 10, 20, 48, 80, 110, 140, 172, 190, 200):
            a = second * RATE
            reference = backing[a : a + 3 * RATE]
            search = lead[a : a + 5 * RATE]
            correlation = signal.correlate(search, reference, mode='valid', method='fft')
            lag = int(correlation.argmax())
            r = np.corrcoef(reference, search[lag : lag + len(reference)])[0, 1]
            matches.append({'second': second, 'lag': lag, 'r': round(float(r), 5)})
        report = {'backing_samples': len(backing), 'vocal_samples': len(lead), 'matches': matches}
        (OUT / 'editions.json').write_text(json.dumps(report, indent=2))


if __name__ == '__main__':
    for track in sys.argv[1:] or ['dylan', 'sun', 'references', 'editions']:
        if track == 'references':
            references()
        elif track == 'editions':
            editions()
        else:
            build(track)
