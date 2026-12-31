"""Meter each released stereo stream, its fold-downs and the original sample positions."""

import csv
import json
import sys

from tracks import OUT, RATE, SOURCE, V8, WORK, decode, original, render_lock, sha

# isort: split
import music
import numpy as np
import release
import soundcheck as qc
import soundfile as sf
from film import END, STEP, ZITHER, decoded, measure, srt, stamp
from listen9 import EXCERPTS
from mixdown import EDITS
from publish import FIRST, TITLES, packet_hash
from scipy.signal import butter, correlate, find_peaks, sosfilt
from voices import band, db, rms, target, voice

SONGS = {
    'summary': (270, 7575, 0, music.SUMMARY),
    'dylan': (7565, 11430, 0, target('dylan')),
    'sun': (12209, 22934, EDITS['sun'][0], target('sun')),
    'hard': (22949, 25306, 4905600, music.HARD),
    'zither': (26789, 28799, 199200, ZITHER),
}
BODY = {'sun' if k == 'backing' else k: v for k, v in music.BODY.items()}
SPLICES = json.loads((OUT / 'splices.json').read_text())


def alignment(actual, reference):
    # Normalize each candidate window independently. Raw correlation favors
    # the louder side of a steep fade, even when the clocks agree exactly.
    margin = 1024
    ref = reference[margin:-margin].astype(float)
    data = actual.astype(float)
    sums = np.r_[0, np.cumsum(np.sum(data * data, axis=1))]
    energy = sums[len(ref) :] - sums[: -len(ref)]
    corr = sum(correlate(a, b, mode='valid', method='fft') for a, b in zip(data.T, ref.T))
    scores = corr / np.sqrt(np.maximum(energy * np.sum(ref * ref), 1e-30))
    return {'lag': int(scores.argmax()) - margin, 'r': round(float(scores[margin]), 6)}


def source_position(name, n):
    start, _, offset, _ = SONGS[name]
    for row in SPLICES:
        if row['name'] == name and n >= row['film_sample'] + row['overlap']:
            offset += row['source_in'] - row['source_out']
    return n - start * STEP + offset


def positions(name, width):
    start, stop, _, _ = SONGS[name]
    for n in range(start * STEP, stop * STEP - width + 1, RATE):
        if not any(
            n < r['film_sample'] + r['overlap'] and n + width > r['film_sample'] for r in SPLICES
        ):
            yield n, source_position(name, n)


def texture(section):
    # Arithmetic mono, constant gain. No makeup for a small speaker's passband.
    def loss(x):
        return db(rms(x.mean(axis=1)) / max(rms(x), 1e-12))

    mono = section.mean(axis=1)
    if rms(mono) < 1e-10:
        return {'silent_mono': True}
    result = {
        'fold_dB': loss(section),
        'correlation': round(float(np.corrcoef(section.T)[0, 1]), 4),
        'left_minus_right_dB': db(rms(section[:, 0]) / max(rms(section[:, 1]), 1e-12)),
    }
    for lo, hi in [(35, 110), (110, 400), (400, 2000), (250, 6000)]:
        bandpass = butter(3, (lo, hi), btype='bandpass', fs=RATE, output='sos')
        split = sosfilt(bandpass, section, axis=0)
        result[f'fold_{lo}_{hi}_dB'] = loss(split)
        if lo == 250:
            result['phone_vs_mono_dB'] = db(rms(split.mean(1)) / rms(mono))
    return result


def accents(section):
    # Positive spectral flux in 5 ms steps. Report attacks independently
    # of absolute level, including the quieter pickup after a return.
    x = np.lib.stride_tricks.sliding_window_view(section.mean(1), 2048)[::240]
    spectrum = abs(np.fft.rfft(x * np.hanning(2048)))[:, 50:360]
    flux = np.maximum(0, np.diff(np.sqrt(spectrum), axis=0)).sum(1)
    peaks, _ = find_peaks(flux, distance=30, prominence=np.percentile(flux, 80))
    return [int(i * 5 + 24 - len(section) // 96) for i in peaks]


def return_comparison(label, pcm, short):
    previous = decoded(FIRST / TITLES[label], WORK / (label + '-before.f32'))[: END * STEP]
    first_short = np.loadtxt(FIRST / (label + '-100ms.csv'), delimiter=',', skiprows=1, usecols=2)
    initial = json.loads((FIRST / 'splices.json').read_text())[-1]
    landmarks = {
        'new': (SPLICES[-1]['film_sample'], SPLICES[-1]['overlap']),
        'old': (initial['film_sample'], initial['overlap']),
        'carriage': (18449 * STEP, STEP * 3),
        'shutter': (18479 * STEP, STEP * 3),
    }
    results = {}
    for version, track, levels in [('first', previous, first_short), ('final', pcm, short)]:
        results[version] = {
            key: cut_detail(track, levels, n, width) for key, (n, width) in landmarks.items()
        }
        for key, (n, width) in landmarks.items():
            results[version][key]['one_second_after'] = texture(track[n : n + RATE])
        i = 18479 * STEP
        span = slice(i - STEP, i + 5 * STEP)
        fx = music.file_bus('effects')[span]
        onset = band(fx, 1350, 6000)
        actual = band(track[span], 1350, 6000)
        results[version]['shutter']['attack_ms'] = round((int(abs(onset).argmax()) - STEP) / 48, 2)
        results[version]['shutter']['key_r'] = round(float(np.corrcoef(onset, actual)[0, 1]), 4)
    results['first_aac'] = packet_hash(FIRST / TITLES[label])
    # The only PCM revision is the second pass of Sun, starting with a
    # three-second stereo ride and ending before the fifth question.
    before = music.file_bus('first-mix')
    after = music.file_bus('mix')
    first_change = SPLICES[-1]['film_sample'] - 3 * RATE
    last_change = 22934 * STEP
    assert np.array_equal(before[:first_change], after[:first_change])
    assert np.array_equal(before[last_change:], after[last_change:])
    results['changed_window_samples'] = [first_change, last_change]
    results['decoded_diff_rms_dBFS'] = {}
    for label_name, part in [
        ('before', slice(0, first_change - RATE)),
        ('after', slice(last_change + RATE, None)),
    ]:
        results['decoded_diff_rms_dBFS'][label_name] = db(rms(pcm[part] - previous[part]))
    return results


def cut_detail(pcm, short, n, width):
    parts = {}
    for title, i, j in [
        ('before', n - RATE, n),
        ('through', n, n + width),
        ('after', n + width, n + width + RATE),
    ]:
        current = pcm[i:j]
        parts[title] = dict(rms_dBFS=db(rms(current)), **texture(current))
    k = round(n / 4800) - 1
    return {
        'at': n / RATE,
        'short_before_after': [short[k], short[k + 30]],
        'accents_ms': accents(pcm[n - 2 * RATE : n + 2 * RATE]),
        'parts': parts,
    }


def compare(pcm, name):
    fx = music.file_bus('effects')
    path = SONGS[name][3]
    source = decoded(path, WORK / 'source-qc.f32')
    checks = []
    for n, idx in positions(name, RATE):
        relative = n - SONGS[name][0] * STEP
        if relative % (10 * RATE) and not any(abs(n - r['film_sample']) < 2 * RATE for r in SPLICES):
            continue
        actual = pcm[n : n + RATE] - fx[n : n + RATE]
        match = alignment(actual, source[idx : idx + RATE])
        assert match['lag'] == 0, (name, n, match)
        checks.append(dict(film_sample=n, source_sample=idx, **match))
    return {'file': path.name, 'sha256': sha(path), 'checks': checks}


def vocals(name, cues):
    path = SONGS[name][3]
    if name in EDITS:
        raw = original(name)
        vox = voice(name)
        gain = json.loads((OUT / (name + '.json')).read_text())['gain']
    else:
        stem = path.stem.removesuffix('-V8-R3')
        raw = decode(SOURCE / (stem + '.mp3'))
        vox = sf.read(V8 / 'work' / (stem + '.wav'), dtype='float32')[0]
        gain = json.loads((V8 / 'out/measurements-V8-R3.json').read_text())[stem]['gain_dB']
    bed = raw - vox
    mixed = decode(path) / 10 ** (gain / 20)
    probes = {}
    for low, high in [(35, 110), (110, 400), (400, 2000)]:

        def peaks(x):
            return abs(x[: len(x) // 2400 * 2400].reshape(-1, 2400)).max(1)

        a = band(bed, low, high)
        b = band(mixed, low, high)
        strong = peaks(a) > np.percentile(peaks(a), 90)
        diff = 20 * np.log10(peaks(b)[strong] / peaks(a)[strong])
        probes[f'{low}-{high}'] = {
            'rms_delta': db(rms(b) / rms(a)),
            'strong_peak_delta': np.percentile(diff, [5, 50, 95]).round(3).tolist(),
        }
    instrumental = band(bed, 280, 6000)
    residual = band(mixed - bed, 280, 6000)
    rows = []
    for n, i in positions(name, 3 * RATE):
        span = slice(i, i + 3 * RATE)
        if rms(vox[span]) < 0.035:
            continue
        subs = [
            number
            for number, (a, b, _) in enumerate(cues, 1)
            if a * STEP < n + 3 * RATE and b * STEP > n
        ]
        rows.append(
            {
                'film_sample': n,
                'source_sample': i,
                'subtitles': subs,
                'ratio': db(rms(residual[span]) / rms(instrumental[span])),
            }
        )
    rows.sort(key=lambda x: -x['ratio'])
    return {
        'bed': probes,
        'strongest': rows[0],
        'strongest_with_subtitles': next((x for x in rows if x['subtitles']), None),
        'percentiles': np.percentile([x['ratio'] for x in rows], [10, 50, 90]).round(3).tolist(),
    }


def verify_album(pcm):
    data = decode(OUT / '人生如梦-V9-五曲连听.flac')
    cursor = 0
    for _, a, b in EXCERPTS:
        count = (b - a) * STEP
        err = abs(
            data[cursor + 960 : cursor + count - 960] - pcm[a * STEP + 960 : b * STEP - 960]
        ).max()
        assert err < 1.3e-7, err
        cursor += count
    assert cursor == len(data)
    return cursor


def inspect(folder, label, movie, phrases, cues):
    dest = WORK / (label + '-decoded.f32')
    with render_lock():
        pcm = decoded(movie, dest)
        assert 0 <= len(pcm) - END * STEP < 1024
        pcm = pcm[: END * STEP]
        fingerprint = packet_hash(movie)
        assert fingerprint == packet_hash(release.audio_stream('320k' if label == 'master' else '96k'))
        stats, momentary, short = measure(dest, 0, END)
        assert abs(stats['I'] + 14) < 0.36 and stats['TP'] <= -1
        result = {
            'all': stats,
            'aac': fingerprint,
            'pcm': sha(dest),
            'water_step': qc.check_score(),
            'keyboard': qc.strike_levels(pcm),
            'body': {},
            'sources': {},
            'uses': {},
            'cuts': {},
        }
        if label == 'master':
            result['album_samples'] = verify_album(pcm)
        print(label, stats, result['keyboard'], flush=True)
        with (folder / (label + '-100ms.csv')).open('w', newline='') as stream:
            writer = csv.writer(stream)
            writer.writerow(['end_s', 'momentary_LUFS', 'short_LUFS'])
            writer.writerows((k / 10, m, s) for k, (m, s) in enumerate(zip(momentary, short), 1))
    if folder == OUT:
        with render_lock():
            report = return_comparison(label, pcm, short)
            (folder / (label + '-return.json')).write_text(json.dumps(report, indent=2))
    with render_lock():
        qc.OUT = folder
        if folder == FIRST:
            for item in [
                'splices.json',
                'gains.json',
                'limiter.json',
                '试听片段.csv',
                '人生如梦-V9-五曲连听.flac',
            ]:
                (folder / item).write_bytes((OUT / item).read_bytes())
            (WORK / 'first-mix.f32').write_bytes((WORK / 'mix.f32').read_bytes())
        qc.alignment = alignment
        qc.joins(label, pcm, short)
        cuts = folder / (label + '-cuts.csv')
        text = cuts.read_text()
        for i, row in enumerate(SPLICES, 1):
            title = row['name'] + '-' + str(i)
            text = text.replace('backing-' + str(i) + ',', title + ',')
            result['cuts'][title] = cut_detail(pcm, short, row['film_sample'], row['overlap'])
        cuts.write_text(text)
        for frame in (7575, 11415, 12209, 22949, 25306, 26789):
            result['cuts']['f' + str(frame)] = cut_detail(pcm, short, frame * STEP, STEP * 3)
    for name, (a, b) in BODY.items():
        with render_lock():
            result['sources'][name] = compare(pcm, name)
            vals = short[(a + 2) // 3 + 29 : b // 3]
            result['body'][name] = dict(
                short=np.percentile(vals, [10, 50, 90]).round(3).tolist(),
                **texture(pcm[a * STEP : b * STEP]),
                **qc.band_check(pcm, a, b),
            )
            print(name, result['body'][name], flush=True)
    result['spread'] = round(float(np.ptp([r['short'][1] for r in result['body'].values()])), 3)
    assert result['spread'] <= 1
    for name, (a, b) in {
        **{k: v[:2] for k, v in SONGS.items()},
        'overlap': (7575, 7768),
        'sigh': (187, 270),
        'park': (24809, 25306),
        'moon': (25919, 26639),
        'water': (28799, END),
    }.items():
        with render_lock():
            result['uses'][name] = measure(dest, a, b)[0]
    with render_lock():
        for name, stats in phrases.items():
            for key in ('strongest', 'strongest_with_subtitles'):
                if stats[key] is None:
                    continue
                n = stats[key]['film_sample']
                result['cuts'][name + '-' + key] = dict(
                    **stats[key], short=short[round(n / 4800) + 29], **texture(pcm[n : n + 3 * RATE])
                )
        with (folder / (label + '-captions.csv')).open('w', newline='') as stream:
            w = csv.writer(stream)
            for i, (a, b, line) in enumerate(cues, 1):
                part = pcm[a * STEP : b * STEP]
                row = dict(
                    number=i,
                    start=stamp(a),
                    end=stamp(b),
                    characters_per_s=round(len(line) * 30 / (b - a), 3),
                    short=short[round((a + b) / 6) + 14],
                    **texture(part),
                )
                if i == 1:
                    w.writerow(row)
                w.writerow(row.values())
    (folder / (label + '-levels.json')).write_text(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == '__main__':
    folder = FIRST if 'first' in sys.argv else OUT
    cues = list(srt((folder / TITLES['master']).with_suffix('.srt')))
    phrases = {}
    for name in ('summary', 'dylan', 'sun', 'hard'):
        with render_lock():
            phrases[name] = vocals(name, cues)
    (folder / 'phrases.json').write_text(json.dumps(phrases, indent=2))
    for label, title in TITLES.items():
        inspect(folder, label, folder / title, phrases, cues)
