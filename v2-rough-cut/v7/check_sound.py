"""Measure the final encoded tracks against the supplied recordings and dry buses."""

import csv
import json
import numpy as np
from scipy.signal import butter, sosfilt
from edit import (
    END,
    START,
    RATE,
    STEP,
    OUT,
    WORK,
    MASTER,
    REVIEW,
    NEWS,
    HUMAN,
    WATER,
    ZITHER,
    read,
    decoded,
    alignment,
    render_lock,
    table,
    measure,
)
from score import rms
from bus import KEYS, dry, interval, title_effects
from listen import transients

QUOTE = START['titles']
PAPER = START['news']
TIDE = START['words']
ACTOR = START['climax']
PRESS = START['human']
MOON = START['credits']
SECTIONS = {
    'all': (0, END),
    'opening': (0, QUOTE),
    'titles': (QUOTE, QUOTE + 195),
    'montage': (START['montage'], START['tools']),
    'tools': (START['tools'], PAPER),
    'news': (PAPER, TIDE),
    'July': (PAPER + 3915, PAPER + 4095),
    'words': (TIDE, ACTOR),
    'actor': (ACTOR, ACTOR + 210),
    'phone': (START['phone'], START['questions']),
    'questions': (START['questions'], PRESS),
    'act1': (QUOTE, ACTOR + 103),
    'act2': (PRESS, MOON),
    'river': (MOON, MOON + 720),
    'black': (MOON + 720, MOON + 870),
    'ending': (MOON + 870, END),
    'last': (END - 120, END),
    'dense1': (QUOTE + 2100, QUOTE + 3600),
    'dense2': (PRESS + 3900, PRESS + 5340),
    'refrain': (TIDE + 960, ACTOR + 60),
    'backing': (PRESS + 270, PRESS + 540),
    'V6 repaired': (PRESS + 8490, PRESS + 8670),
    '11m18s': (20250, 20430),
}


def music_alignment(pcm, edits, bridge):
    results = {}

    def check(name, track, at, original):
        corr = alignment(pcm[at : at + 24000], track[original : original + 24000])
        assert corr['lag'] == 0, (name, at, corr)
        results.setdefault(name, []).append(dict(sample=at, source=original, **corr))

    dylan = np.memmap(WORK / 'dylan.f32', mode='r', dtype='<f4').reshape(-1, 2)
    for sec in [
        0,
        0.3,
        0.6,
        1,
        1.8,
        2.5,
        3.4,
        3.67,
        4.4,
        4.9,
        5.1,
        6,
        6.5,
        25.3,
        31.9,
        32.6,
        37.5,
        39.6,
        63.3,
        66.5,
        69.3,
        139,
        185,
        187,
        190,
        192,
        193.8,
        195,
        196,
        197,
        198,
        199,
        199.8,
        200.7,
        202.3,
        205,
        235,
        299.9,
        337.7,
        338.7,
        350,
        380,
    ]:
        i = round(sec * RATE)
        offsets = [e['source_out'] - e['source_in'] for e in bridge if i >= e['at'] + e['overlap']]
        check('dylan', dylan, QUOTE * STEP + i, i - sum(offsets))
    song = np.memmap(WORK / 'backing.f32', mode='r', dtype='<f4').reshape(-1, 2)
    for sec in [
        2.1,
        12,
        90,
        147,
        149,
        181,
        261.6,
        262,
        263.9,
        264,
        284,
        285,
        286,
        287.3,
        295,
        313,
        316,
        336,
        353,
        410,
        435,
        444,
    ]:
        i = round(sec * RATE)
        offset = sum(e['repeated_samples'] for e in edits if i >= e['at'] + e['overlap'])
        check('backing', song, PRESS * STEP + i, i - 60 * STEP - offset)
    zither = decoded(ZITHER, WORK / 'zither.f32')
    for sec in (0, 8, 39, 98, 135, 144):
        check('zither', zither, (MOON + 870) * STEP + sec * RATE, 199200 + sec * RATE)
    return results


def effects(bus):
    # Before the quote, throughout the change of song and after the leaf,
    # compare against dry signals. Only the strongest transients reach the limiter.
    for name in ('opening', 'climax'):
        part = bus[interval(name)]
        assert not part[103 * STEP : 104 * STEP].any()
        src = dry(name)
        a = 0 if name == 'opening' else 103 * STEP
        assert np.corrcoef(src[a:].ravel(), part[a:].ravel())[0, 1] > 0.99
    for name in ('phone', 'questions'):
        assert np.array_equal(bus[interval(name)], dry(name))
    title = bus[interval('titles')]
    original = np.memmap(WORK / 'dylan.f32', mode='r', dtype='<f4').reshape(-1, 2)
    assert np.array_equal(title, original[: len(title)] + title_effects())
    human = dry('human')
    assert np.array_equal(human[45 * STEP : 57 * STEP], human[12870 * STEP : 12882 * STEP])
    assert np.array_equal(human[13410 * STEP :], bus[(PRESS + 13410) * STEP : MOON * STEP])
    assert np.array_equal(human[: 60 * STEP], bus[PRESS * STEP : (PRESS + 60) * STEP])
    river = dry('credits')
    tail = read(HUMAN / 'water-tail.wav')
    water = read(WATER)
    w = (0.5 - 0.5 * np.cos(np.linspace(0, np.pi, len(tail), dtype=np.float32)))[:, None]
    assert np.allclose(
        river[: len(tail)], tail * np.sqrt(1 - w) + water[: len(tail)] * np.sqrt(w), atol=1e-7
    )
    assert np.array_equal(river[: 870 * STEP], bus[MOON * STEP : (MOON + 870) * STEP])
    assert np.array_equal(river[-120 * STEP :], bus[-120 * STEP :]) and not bus[-1].any()
    delta = float(abs(bus[MOON * STEP] - bus[MOON * STEP - 1]).max())
    assert delta < 0.01
    return delta


def typewriter(pcm):
    band = butter(4, (1350, 4210), btype='bandpass', fs=RATE, output='sos')

    def filtered(data):
        return sosfilt(band, data.mean(axis=1))

    keys = read(KEYS)
    rows = []
    for _, _, start, _, action, *_ in table(NEWS / 'keys.csv'):
        i = int(start)
        a = i + PAPER * STEP
        key = filtered(keys[i - 480 : i + 720])[480:]
        actual = filtered(pcm[a - 480 : a + 720])[480:]
        # Project the encoded sound onto the known dry transient, allowing
        # for limiter and AAC level changes. The rest contains paper and music.
        scale = np.dot(actual, key) / np.dot(key, key)
        diff = rms(key * scale) - rms(actual - key * scale)
        rows.append((i, action, round(diff, 3), round(float(scale), 4)))
    july = [r[2] for r in rows if 3690 * STEP <= r[0] < 4200 * STEP]
    gap = pcm[(PAPER + 3915) * STEP : (PAPER + 4095) * STEP]
    weakest = min(rms(x) for x in gap.reshape(-1, 4800, 2))
    assert weakest > -35 and np.median(july) > 0, (weakest, np.median(july))
    return (
        dict(
            strikes=len(rows),
            july_count=len(july),
            median_db=round(float(np.median(july)), 3),
            positive=sum(v > 0 for v in july),
            gap_rms=rms(gap),
            weakest_100ms=weakest,
        ),
        rows,
    )


def meter(label, path, bus, edits, bridge):
    with render_lock():
        pcm = decoded(path, WORK / (label + '.f32'))
        assert 0 <= len(pcm) - len(bus) < 1024
        sources = music_alignment(pcm, edits, bridge)
        impact, rows = typewriter(pcm)
    with (OUT / (label + '-keys.csv')).open('w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['local_sample', 'action', 'attack_over_rest_db', 'factor'])
        w.writerows(rows)
    levels = {}
    for key, (a, b) in SECTIONS.items():
        with render_lock():
            stats, momentary, short = measure(path, a, b)
        levels[key] = stats
        if key == 'all':
            with (OUT / (label + '-100ms.csv')).open('w', newline='') as f:
                w = csv.writer(f)
                w.writerow(['end_s', 'momentary_lufs', 'short_lufs'])
                w.writerows((i / 10, x, y) for i, (x, y) in enumerate(zip(momentary, short), 1))
    (OUT / (label + '-levels.json')).write_text(json.dumps(levels, indent=2))
    print(label, levels['all'], impact, flush=True)
    assert abs(levels['all']['I'] + 14) < 0.35 and levels['all']['TP'] <= -1
    for left, right in [('dense1', 'dense2'), ('refrain', 'backing')]:
        assert abs(levels[left]['S50'] - levels[right]['S50']) < 1, (left, right)
    frames = set(START.values()) - {0}
    frames.update(
        [
            36,
            88,
            103,
            104,
            145,
            157,
            QUOTE + 18,
            QUOTE + 54,
            QUOTE + 110,
            QUOTE + 132,
            QUOTE + 149,
            QUOTE + 855,
            QUOTE + 864,
            QUOTE + 957,
            PAPER + 96,
            PAPER + 3915,
            PAPER + 3948,
            PAPER + 4092,
            PAPER + 4095,
            ACTOR + 88,
            ACTOR + 103,
            ACTOR + 104,
            ACTOR + 157,
            PRESS + 45,
            PRESS + 60,
            PRESS + 8550,
            PRESS + 8619,
            PRESS + 12870,
            PRESS + 13410,
            PRESS + 13530,
            MOON + 120,
            MOON + 480,
            MOON + 720,
            MOON + 750,
            MOON + 870,
            END - 300,
            END - 240,
            END - 120,
            END - 60,
        ]
    )
    centers = {f'f{n}': n * STEP for n in sorted(frames)}
    for name, start, joins in [('july', QUOTE, bridge), ('backing', PRESS, edits)]:
        for n, join in enumerate(joins, 1):
            mid = start * STEP + join['at']
            centers[f'{name}{n}'] = mid
            centers[f'{name}{n}-end'] = mid + join['overlap']
    with (OUT / (label + '-cuts.csv')).open('w', newline='') as f:
        w = csv.writer(f)
        w.writerow(
            ['point', 'sample', 'seconds', 'prev_100ms', 'next_100ms', 'max_step', 'lag', 'correlation']
        )
        for name, i in sorted(centers.items(), key=lambda p: p[1]):
            win = slice(i - 12000, i + 12000)
            if abs(bus[win]).max() < 1e-7:
                assert abs(pcm[win]).max() < 1e-5
                lag = corr = None
            else:
                check = alignment(pcm[win], bus[win])
                lag, corr = check['lag'], check['r']
                assert lag == 0 and corr > 0.94, (name, check)
            w.writerow(
                [
                    name,
                    i,
                    round(i / RATE, 6),
                    rms(pcm[i - 4800 : i]),
                    rms(pcm[i : i + 4800]),
                    float(abs(pcm[i] - pcm[i - 1]).max()),
                    lag,
                    corr,
                ]
            )
    return dict(
        sources=sources, typewriter=impact, transients={k: transients(pcm, i) for k, i in centers.items()}
    )


def run():
    bus = np.memmap(WORK / 'mix.f32', mode='r', dtype='<f4').reshape(-1, 2)
    assert len(bus) == END * STEP
    edits = json.loads((OUT / 'splices.json').read_text())
    bridge = json.loads((OUT / 'july.json').read_text())
    report = dict(water_delta=effects(bus))
    for label, movie in [('master', MASTER), ('review', REVIEW)]:
        report[label] = meter(label, OUT / movie, bus, edits, bridge)
        (OUT / 'audio.json').write_text(json.dumps(report, indent=2))


if __name__ == '__main__':
    run()
