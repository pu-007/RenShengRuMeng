"""Meter the decoded final track against the time-aligned score and dry stems."""

import csv
import json
import sys
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly
from film import (
    RATE,
    STEP,
    END,
    START,
    WORK,
    OUT,
    MASTER,
    REVIEW,
    CREDITS,
    probe,
    srt,
    measure,
    decoded,
    alignment,
    ff,
    render_lock,
    read,
    ZITHER,
    NEWS,
    sha,
    stamp,
)
from music import BODY, SONGS, SUMMARY, HARD, file_bus, KEYS, interval, dry
from score import rms
from listen import transients

POINTS = [
    66,
    118,
    133,
    134,
    175,
    187,
    210,
    260,
    270,
    380,
    402,
    1125,
    1134,
    5409,
    5979,
    7565,
    7575,
    7757,
    7769,
    7867,
    8237,
    11216,
    11415,
    11430,
    11431,
    12194,
    12209,
    15749,
    18089,
    18449,
    18479,
    18521,
    18629,
    19529,
    22934,
    22949,
    24299,
    24659,
    24809,
    25019,
    25199,
    25306,
    25439,
    25559,
    25679,
    25919,
    26399,
    26639,
    26669,
    26789,
    28619,
    28679,
    28799,
]


def raw_source(name):
    return np.memmap(WORK / (name + '.f32'), mode='r', dtype='<f4').reshape(-1, 2)


def compare_sources(pcm):
    # Use decoded R2 and R3 as competing references after removing the original dry stems.
    fx = file_bus('effects')
    comparisons = {}
    for src, frame, skip, times in [
        (SUMMARY, 270, 0, [2, 18, 53, 112, 155, 177.8, 192, 224]),
        (HARD, 22949, 102.2, [2, 6, 16, 27, 42, 55, 63]),
    ]:
        r2 = decoded(src.with_name(src.name.replace('R3', 'R2')), WORK / 'reference.f32')
        r3 = raw_source(src.stem)
        checks = []
        for t in times:
            n = frame * STEP + round(t * RATE)
            idx = round((skip + t) * RATE)
            window = slice(idx, idx + RATE)
            actual = pcm[n : n + RATE] - fx[n : n + RATE]
            results = [alignment(actual, track[window]) for track in (r2, r3)]
            assert results[1]['lag'] == 0, (n, results)
            checks.append(dict(frame=round(n / STEP), R2=results[0], R3=results[1]))
        margin = np.median([c['R3']['r'] - c['R2']['r'] for c in checks])
        assert margin > 0.001, (src, checks)
        comparisons[src.stem] = dict(median_R3_advantage=float(margin), windows=checks)
    splices = json.loads((OUT / 'splices.json').read_text())
    for name, source, origin, skip, times in [
        ('dylan', raw_source('dylan'), 7565, 0, [0.34, 2, 6, 10, 30, 70, 110, 125]),
        ('backing', raw_source('backing'), 12209, 0, [1, 12, 90, 149, 190, 265, 285, 316, 354]),
        ('zither', decoded(ZITHER, WORK / 'zither.f32'), 26789, 199200, [0.1, 7, 29, 43, 60, 64]),
    ]:
        checks = []
        for t in times:
            index = round(t * RATE)
            at = origin * STEP + index
            if name == 'backing':
                index -= sum(
                    s['repeated_samples'] for s in splices if at >= s['film_sample'] + s['overlap']
                )
            index += skip
            result = alignment(pcm[at : at + RATE] - fx[at : at + RATE], source[index : index + RATE])
            assert result['lag'] == 0, (name, t, result)
            checks.append(dict(film_sample=at, source_sample=index, **result))
        comparisons[name] = checks
    return comparisons


def strike_levels(pcm):
    band = butter(4, (1350, 4210), btype='bandpass', fs=RATE, output='sos')

    def attack(data, i):
        return sosfilt(band, data[i - 480 : i + 720].mean(1))[480:]

    keys = read(KEYS)
    strikes = []
    with (NEWS / 'keys.csv').open() as stream:
        for row in csv.DictReader(stream):
            n = int(row['sample_in'])
            key = attack(keys, n)
            whole = attack(pcm, n + STEP * START['news'])
            scale = np.dot(key, whole) / np.dot(key, key)
            strikes.append((n, row['action'], rms(scale * key) - rms(whole - scale * key)))
    july = [diff for n, _, diff in strikes if 3240 * STEP <= n < 3810 * STEP]
    return dict(
        count=len(strikes),
        median_dB=float(np.median([s[2] for s in strikes])),
        july_count=len(july),
        july_median_dB=float(np.median(july)),
    )


def vocal_edges():
    # These are the original MDX estimates, measured before the R3 trims.
    def energy(name, start, stop):
        values, sr = sf.read(
            WORK / (name + '.wav'), start=round(start * RATE), stop=round(stop * RATE), dtype='float32'
        )
        assert sr == RATE and len(values) == round(stop * RATE) - round(start * RATE)
        return rms(values)

    return dict(
        summary_last_phrase=energy('方大同-总结', 241, 243),
        summary_under_pick=energy('方大同-总结', 243.5, 249.941),
        hard_entry=energy('张震岳-很难', 102.2, 102.6),
        hard_last_phrase=energy('张震岳-很难', 173, 176),
        hard_exit=energy('张震岳-很难', 177, 180 + 23 / 30),
    )


def band_check(pcm, a, b):
    # Compare 50 ms sub-band envelopes at the same gain on the master bus
    # and AAC output. The loudest tenth of low-band peaks includes the kicks.
    def levels(signal):
        mono = signal[a * STEP : b * STEP].mean(1)
        stats = []
        for limits in [(35, 110), (110, 400), (400, 2000)]:
            band = sosfilt(butter(3, limits, btype='bandpass', fs=RATE, output='sos'), mono)
            stats.append(rms(band))
            if limits == (35, 110):
                block = band[: len(band) // 2400 * 2400].reshape(-1, 2400)
                peaks = abs(block).max(axis=1)
        return np.array(stats), peaks

    baseline, reference = levels(file_bus('mix'))
    actual, peaks = levels(pcm)
    strong = reference > np.percentile(reference, 90)
    delta = 20 * np.log10(peaks[strong] / reference[strong])
    return dict(
        band_delta_dB=(actual - baseline).round(3).tolist(),
        strong_low_peak_delta_dB=np.percentile(delta, [5, 50, 95]).round(3).tolist(),
    )


def detail(data):
    peak = np.max(abs(resample_poly(data, 4, 1, axis=0)))
    values = [round(float(20 * np.log10(max(peak, 1e-10))), 3)]
    for limits in [(35, 110), (110, 400), (400, 2000)]:
        band = sosfilt(butter(3, limits, btype='bandpass', fs=RATE, output='sos'), data, axis=0)
        values.append(rms(band))
    return values


def joins(label, pcm, short):
    bus = file_bus('mix')
    music = file_bus('music')
    effects = file_bus('effects')
    points = set(POINTS).union(START.values()) - {0}
    marks = {n * STEP: 'f' + str(n) for n in points}
    for k, row in enumerate(json.loads((OUT / 'splices.json').read_text())):
        marks[row['film_sample']] = f'backing-{k + 1}'
    marks[270 * STEP + 11997168] = 'summary-end'
    fields = [
        'transition',
        'sample',
        'seconds',
        'lag',
        'r',
        'side',
        'short_LUFS',
        'TP',
        '35-110',
        '110-400',
        '400-2000',
        'peak10ms_above_5k',
        'attack_ms',
        'music_rms',
        'effects_rms',
    ]
    with (OUT / (label + '-cuts.csv')).open('w', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(fields)
        for i, name in sorted(marks.items()):
            window = slice(i - 12000, i + 12000)
            sync = alignment(pcm[window], bus[window]) if abs(bus[window]).max() > 1e-6 else None
            if sync:
                assert sync['lag'] == 0 and sync['r'] > 0.9, (name, sync)
            onset = transients(pcm, i)
            for side, start in enumerate((i - RATE, i)):
                part = slice(start, start + RATE)
                short_idx = round(i / 4800) - 1 + side * 30
                writer.writerow(
                    [
                        name,
                        i,
                        round(i / RATE, 6),
                        sync and sync['lag'],
                        sync and sync['r'],
                        ('before', 'after')[side],
                        short[short_idx] if 29 <= short_idx < len(short) else '',
                        *detail(pcm[part]),
                        onset[side]['peak10'],
                        onset[side]['attack_ms'],
                        rms(music[part]),
                        rms(effects[part]),
                    ]
                )


def check_score():
    music = file_bus('music')
    for a, b in [(0, 270), (11430, 12209), (22934, 22949), (25306, 26789), (28799, END)]:
        assert not music[a * STEP : b * STEP].any()
    fx = file_bus('effects')
    for name in ('opening', 'human', 'phone', 'credits'):
        assert np.array_equal(fx[interval(name)], dry(name))
    assert not fx[133 * STEP : 134 * STEP].any()
    assert not fx[11430 * STEP : 11431 * STEP].any()
    jump = abs(fx[25919 * STEP] - fx[25919 * STEP - 1]).max()
    assert jump < 0.007
    return float(jump)


def meter(label, path):
    with render_lock():
        pcm = decoded(path, WORK / (label + '.f32'))
        assert 0 <= len(pcm) - END * STEP < 1024, len(pcm)
        pcm = pcm[: END * STEP]
        stats, momentary, short = measure(WORK / (label + '.f32'), 0, END)
        with (OUT / (label + '-100ms.csv')).open('w', newline='') as stream:
            writer = csv.writer(stream)
            writer.writerow(['end_s', 'momentary_LUFS', 'short_LUFS'])
            writer.writerows((i / 10, m, s) for i, (m, s) in enumerate(zip(momentary, short), 1))
        data = dict(
            all=stats,
            water_step=check_score(),
            keyboard=strike_levels(pcm),
            body={},
            use={},
            estimated_vocal_edges_dBFS=vocal_edges(),
            codec={},
        )
        for name, (a, b) in BODY.items():
            vals = short[(a + 2) // 3 + 29 : b // 3]
            data['body'][name] = np.percentile(vals, [10, 50, 90]).round(3).tolist()
        print(label, data, flush=True)
    with render_lock():
        data['alignment'] = compare_sources(pcm)
        joins(label, pcm, short)
    if label.startswith('pilot'):
        return pcm
    for name, (a, b) in {
        **SONGS,
        'overlap': (7575, 7768),
        'sigh': (187, 270),
        'park': (24809, 25306),
        'moon': (25919, 26639),
        'water': (28799, END),
    }.items():
        with render_lock():
            data['use'][name] = measure(WORK / (label + '.f32'), a, b)[0]
            if name in BODY:
                data['codec'][name] = band_check(pcm, *BODY[name])
    (OUT / (label + '-levels.json')).write_text(json.dumps(data, indent=2, ensure_ascii=False))
    assert abs(stats['I'] + 14) < 0.36 and stats['TP'] <= -1, stats
    assert np.ptp([s[1] for s in data['body'].values()]) <= 1
    return pcm


def ending(pcm):
    start = START['credits']
    count = (END - start) * STEP
    output = OUT / '人生如梦-V8-江月与幕后.mp4'
    temp = WORK / output.name
    # Keep the serif team's 720p picture and replace its preview audio with
    # the exact film bus at the same gain as the full release.
    ff(
        '-i',
        CREDITS / 'small.mp4',
        '-f',
        'f32le',
        '-ar',
        str(RATE),
        '-ac',
        '2',
        '-i',
        WORK / 'mix.f32',
        '-map',
        '0:v',
        '-map',
        '1:a',
        '-c:v',
        'copy',
        '-af',
        f'atrim=start_sample={start * STEP}:end_sample={END * STEP},asetpts=PTS-STARTPTS',
        '-c:a',
        'aac',
        '-b:a',
        '224k',
        '-movflags',
        '+faststart',
        temp,
    )
    v, a = probe(temp)['streams']
    assert int(v['nb_frames']) == 3000 and int(a['duration_ts']) == count
    assert temp.stat().st_size < 50_000_000
    ff('-threads', '3', '-i', temp, '-map', '0', '-f', 'null', '-')
    excerpt = decoded(temp, WORK / 'ending.f32')[:count]
    for offset in [0, 28, 45, 68, 96]:
        left = offset * RATE
        actual = excerpt[left : left + RATE]
        reference = pcm[start * STEP + left : start * STEP + left + RATE]
        match = alignment(actual, reference)
        assert match['lag'] == 0 and match['r'] > 0.95, match
    lines = []
    for a, b, line in srt((OUT / MASTER).with_suffix('.srt')):
        if a >= start:
            lines.append(f'{len(lines) + 1}\n{stamp(a - start)} --> {stamp(b - start)}\n{line}\n')
    output.with_suffix('.srt').write_text('\n'.join(lines))
    temp.replace(output)
    print(output, output.stat().st_size, sha(output), flush=True)


def preview(pcm):
    clips = [
        (180, 540),
        (5489, 5789),
        (7230, 7950),
        (11220, 12389),
        (16049, 16499),
        (22709, 23309),
        (24719, 25439),
        (26579, 27089),
        (28559, END),
    ]
    dst = OUT / '人生如梦-V8-五曲试听.flac'
    output = []
    cursor = 0
    with (OUT / '试听片段.csv').open('w', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(['试听入点', '成片入点', '成片出点', '起帧', '出帧不含'])
        for a, b in clips:
            part = pcm[a * STEP : b * STEP].copy()
            fade = np.sin(np.linspace(0, np.pi / 2, 960)) ** 2
            part[:960] *= fade[:, None]
            part[-960:] *= fade[::-1, None]
            output.append(part)
            writer.writerow([stamp(cursor), stamp(a), stamp(b), a, b])
            cursor += b - a
    data = np.concatenate(output)
    sf.write(dst, data, RATE, subtype='PCM_24')
    actual, sr = sf.read(dst, dtype='float32')
    assert sr == RATE and np.max(abs(actual - data)) < 1.3e-7 and dst.stat().st_size < 50_000_000
    print(dst, dst.stat().st_size, sha(dst), flush=True)


if __name__ == '__main__':
    if 'pilot' in sys.argv:
        from music import combine

        combine()
        with render_lock():
            ff(
                '-f',
                'f32le',
                '-ar',
                '48000',
                '-ac',
                '2',
                '-i',
                WORK / 'mix.f32',
                '-c:a',
                'aac',
                '-b:a',
                '96k',
                WORK / 'pilot.m4a',
            )
        meter('pilot2', WORK / 'pilot.m4a')
    else:
        for label, path in [('master', MASTER), ('review', REVIEW)]:
            audio = meter(label, OUT / path)
            if label == 'master':
                with render_lock():
                    preview(audio)
                with render_lock():
                    ending(audio)
