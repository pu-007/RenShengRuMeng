"""Check the B delivery against both original cuts and the selected audition."""

import csv
import hashlib
import json

import numpy as np
import whale_ab as ab
from scipy.signal import resample_poly
from water_b import (
    BEGIN,
    FRAME,
    LIMIT,
    OUTPUT,
    REFERENCE,
    WORK,
    N,
    selected,
    validate_file,
)

# isort: split
from film import END, RATE, STEP, decoded, measure, render_lock, sha
from publish import TITLES
from vision_qc import decode

SILENCE = slice(40510464, 40700928)
EXCERPT = slice(ab.FIRST, ab.FIRST + ab.N)
WATER = slice(ab.START, ab.STOP)
MOON = 25919 * STEP
EDGES = {
    'aac_in': BEGIN,
    'blend_in': ab.START,
    'splash_end': ab.LAND,
    'old_silence_start': SILENCE.start,
    'old_silence_stop': SILENCE.stop,
    'river_in': ab.RISE,
    'blend_out': ab.STOP,
    'aac_out': LIMIT,
    'overlap_end': LIMIT + FRAME,
    'moon': MOON,
}


def checksum(track):
    return hashlib.sha256(track).hexdigest()


def compare(track, reference):
    x, y = track.flatten().astype(float), reference.flatten().astype(float)
    return {
        'correlation': round(float(np.corrcoef(x, y)[0, 1]), 8),
        'rms_delta_db': ab.db(ab.rms(x) / ab.rms(y)),
        'gain_fit': round(float(np.sum(x * y) / np.sum(y * y)), 6),
    }


def windows(label, pcm):
    for name, center in EDGES.items():
        # Keep 20 ms of context for both ends of the oversampling filter.
        audio = pcm[center - 5760 : center + 5760]
        oversampled = resample_poly(audio, 4, 1, axis=0)
        for side, i in [('before', 960), ('after', 5760)]:
            data = audio[i : i + 4800]
            peaks = oversampled[4 * i : 4 * (i + 4800)]
            yield [
                label,
                name,
                center,
                round(center / RATE, 6),
                side,
                ab.db(ab.rms(data)),
                ab.db(abs(peaks).max()),
                ab.db(ab.rms(data.mean(1))),
                ab.db(abs(peaks.mean(1)).max()),
                ab.db(ab.rms(data[:, 0])),
                ab.db(ab.rms(data[:, 1])),
                ab.db(abs(pcm[center] - pcm[center - 1]).max()),
                int(np.sum(~data.any(1))),
            ]


def inspect_audio(label, track, base, material, audition):
    assert len(track) == len(base) and N <= len(track) < N + FRAME
    # Include the AAC overlap-add tail. Check even the retained padding samples.
    outside = {}
    for part, span in [
        ('head', slice(None, BEGIN)),
        ('tail', slice(LIMIT + FRAME, None)),
        ('through_moon', slice(LIMIT + FRAME, MOON + RATE)),
    ]:
        assert np.array_equal(base[span], track[span])
        outside[part] = checksum(track[span])
    assert not base[SILENCE].any()
    assert track[ab.LAND : ab.STOP].any(1).all()
    mono = track[ab.LAND : ab.STOP].mean(axis=1)
    assert np.isfinite(mono).all()
    levels = np.array([ab.db(ab.rms(mono[i : i + 4800])) for i in range(0, len(mono) - 4799, 480)])
    assert levels.min() > -60 and np.diff(levels).min() > -2
    result = {
        'pcm_sha256': checksum(track),
        'outside_equal_sha256': outside,
        'old_silence_zero_pairs': int(np.sum(~track[SILENCE].any(1))),
        'mono_min_100ms': levels.min(),
        'mono_worst_drop_10ms': round(float(np.diff(levels).min()), 3),
    }
    for name, span in [('excerpt', EXCERPT), ('overlay', WATER), ('old_silence', SILENCE)]:
        relative = slice(span.start - ab.FIRST, span.stop - ab.FIRST)
        result[name] = {
            'vs_mix': compare(track[span], material[relative]),
            'vs_selected_clip': compare(track[span], audition[relative]),
        }
    fit = result['old_silence']['vs_selected_clip']
    assert fit['correlation'] > 0.999 and abs(fit['rms_delta_db']) < 0.1
    assert abs(fit['gain_fit'] - 1) < 0.01
    print(label, result, flush=True)
    return result


def main():
    WORK.mkdir(exist_ok=True)
    material = selected()
    with render_lock():
        audition = decoded(ab.CLIP, WORK / 'reference.f32')[ab.N : 2 * ab.N]
    report = {
        'reference': REFERENCE,
        'water_sha256': sha(ab.RIVER),
        'mix_sha256': sha(ab.WORK / 'mix.f32'),
        'selected_float_sha256': checksum(material[ab.START - ab.FIRST : ab.STOP - ab.FIRST]),
        'sample_range': [ab.START, ab.STOP],
        'decoded_range': [BEGIN, LIMIT + FRAME],
    }
    rows = [
        [
            'delivery',
            'edge',
            'sample',
            'seconds',
            'window_100ms',
            'rms',
            'true_peak',
            'mono_rms',
            'mono_true_peak',
            'left_rms',
            'right_rms',
            'step_dbfs',
            'zero_pairs',
        ]
    ]
    manifest = json.loads((OUTPUT / 'delivery.json').read_text())
    original = json.loads((ab.DEST / 'audit.json').read_text())
    for label, name in TITLES.items():
        movie = OUTPUT / name
        with render_lock():
            assert validate_file(label, OUTPUT) == manifest[label]
            base = decoded(ab.DEST / name, WORK / (label + '-A.f32'))
            assert checksum(base) == original[label]['aac_decoded_f32']
            dest = WORK / (label + '.f32')
            pcm = decoded(movie, dest)
        with render_lock():
            entry = inspect_audio(label, pcm, base, material, audition)
            rows.extend(windows(label + '-A', base))
            rows.extend(windows(label + '-B', pcm))
            entry['levels'] = measure(dest, 0, END)[0]
            assert abs(entry['levels']['I'] + 14) < 0.2 and entry['levels']['TP'] <= -1
        entry['video'] = decode(movie, 1920 if label == 'master' else 1280)
        assert entry['video']['sha256'] == manifest[label]['sha256']
        report[label] = entry
    (OUTPUT / 'audit.json').write_text(json.dumps(report, indent=2) + '\n')
    with (OUTPUT / 'edges.csv').open('w', newline='') as stream:
        csv.writer(stream, lineterminator='\n').writerows(rows)


if __name__ == '__main__':
    main()
