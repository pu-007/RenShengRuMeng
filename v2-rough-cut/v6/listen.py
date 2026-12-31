"""File-based A/B, release metering and phase tests. This does not play to a device."""

import csv
import json
import tempfile
from pathlib import Path
import numpy as np
from scipy.signal import butter, sosfilt
from config import (
    V5,
    MASTER,
    REVIEW,
    OUT,
    WORK,
    NEWS,
    WORDS,
    HUMAN,
    CREDITS,
    WATER,
    JAN,
    TIDE,
    ACTOR,
    STOP,
    PRESS,
    MOON,
    BLACK,
    BTS,
    END,
    STEP,
    RATE,
    DYLAN,
    PERFORMANCE,
    BACKING,
    ZITHER,
    read,
    alignment,
    decoded,
    render_lock,
)
from levels import measure
from sound import rms

OLD_CUT = PRESS + 8550
EDGES = [
    18,
    33,
    34,
    53,
    143,
    195,
    759,
    957,
    1377,
    1433,
    JAN,
    7669,
    7851,
    8991,
    9921,
    TIDE,
    ACTOR,
    STOP - 15,
    STOP,
    STOP + 1,
    ACTOR + 168,
    PRESS,
    PRESS + 45,
    PRESS + 60,
    PRESS + 2520,
    PRESS + 2700,
    PRESS + 2880,
    PRESS + 4320,
    PRESS + 5760,
    PRESS + 8460,
    PRESS + 10080,
    PRESS + 10440,
    PRESS + 10800,
    PRESS + 11040,
    PRESS + 11160,
    PRESS + 11280,
    MOON,
    MOON + 120,
    BLACK,
    BLACK + 30,
    BTS,
    END - 240,
    END - 120,
    END - 60,
]
SECTIONS = {
    '全片': (0, END),
    '冷开场': (0, 759),
    '工具史': (759, JAN),
    '新闻': (JAN, TIDE),
    '词潮与落座': (TIDE, PRESS),
    '第一幕': (0, PRESS),
    '第二幕': (PRESS, MOON),
    '江月': (MOON, BLACK),
    '黑场与声明': (BLACK, BTS),
    '幕后': (BTS, END),
    '密集一': (2100, 3600),
    '密集二': (PRESS + 3900, PRESS + 5340),
    '词潮末乐句': (TIDE + 960, TIDE + 1398),
    '第二幕起奏': (PRESS + 270, PRESS + 540),
    '原断点前后': (OLD_CUT - 60, OLD_CUT + 120),
    '末尾江声': (END - 120, END),
}


def sources(bus, folder, edits):
    result = {}

    def match(name, path, points):
        track = decoded(path, folder / name)
        for start, offset in points:
            w = alignment(bus[start : start + 24000], track[offset : offset + 24000])
            assert w['lag'] == 0, (name, start, w)
            result.setdefault(name, []).append(dict(sample=start, original=offset, **w))

    early = [
        23,
        25.4,
        32.6,
        37,
        39.6,
        63.3,
        66.5,
        69.3,
        139,
        185,
        200.5,
        235,
        256,
        299.9,
        305.2,
        311,
        321,
        326,
        332,
        337.7,
        339,
        350,
        383,
    ]
    match('dylan', DYLAN, [(round(t * RATE), round((t if t < 190 else t - 199.8) * RATE)) for t in early])
    match(
        'room', PERFORMANCE, [(ACTOR * STEP + round(t * RATE), round(t * RATE)) for t in (3.45, 4.2, 5.2)]
    )
    points = []
    for t in [2.3, 12, 90, 147, 149, 181, 262, 264, 284, 285, 286, 287.3, 295, 336, 353]:
        i = round(t * RATE)
        repeated = sum(e['repeated_samples'] for e in edits if i > e['at'])
        points.append((PRESS * STEP + i, i - 60 * STEP - repeated))
    match('backing', BACKING, points)
    match('zither', ZITHER, [(BTS * STEP + t * RATE, 199200 + t * RATE) for t in (0, 8, 39, 98, 135, 144)])
    assert len(read(WORDS / 'music.wav')) == 1423 * STEP and len(read(WORDS / 'room.wav')) == 240 * STEP
    assert len(read(WORDS / 'foley.wav')) == 1320 * STEP
    assert len(read(NEWS / 'mix.wav')) == 8262 * STEP
    human = read(HUMAN / 'chapter-foley.wav')
    assert np.array_equal(human[45 * STEP : 57 * STEP], human[10800 * STEP : 10812 * STEP])
    assert np.array_equal(human[11160 * STEP :], bus[(PRESS + 11160) * STEP : MOON * STEP])
    river = read(CREDITS / 'foley.wav')
    tail = read(HUMAN / 'water-tail.wav')
    water = read(WATER)
    w = (0.5 - 0.5 * np.cos(np.linspace(0, np.pi, len(tail), dtype=np.float32)))[:, None]
    assert np.allclose(
        river[: len(tail)], tail * np.sqrt(1 - w) + water[: len(tail)] * np.sqrt(w), atol=1e-7
    )
    assert np.array_equal(river[: 870 * STEP], bus[MOON * STEP : BTS * STEP])
    assert np.array_equal(river[-120 * STEP :], bus[-120 * STEP :]) and not bus[-1].any()
    result['water_delta'] = float(abs(bus[MOON * STEP] - bus[MOON * STEP - 1]).max())
    assert result['water_delta'] < 0.01
    return result


def transients(pcm, center):
    # 10 ms moving energy and the filtered percussive band. Report the weakest
    # 10 ms interval and strongest attack on either side of every join.
    data = pcm[center - RATE : center + RATE]
    high = sosfilt(butter(3, 5000, 'highpass', fs=RATE, output='sos'), data, axis=0)
    stats = []
    for half in [slice(0, RATE), slice(RATE, None)]:
        raw = data[half].astype(float)
        edges = high[half]
        env = np.mean(raw.reshape(100, -1) ** 2, axis=1)
        accent = np.mean(edges.reshape(100, -1) ** 2, axis=1)
        stats.append(
            dict(
                rms=rms(raw),
                floor10=round(float(10 * np.log10(max(1e-14, min(env)))), 2),
                high_rms=rms(edges),
                attack_ms=int(accent.argmax()) * 10,
                peak10=rms(edges.reshape(100, -1)[accent.argmax()]),
            )
        )
    return stats


def meter(path, label, bus, folder, centers):
    with render_lock():
        pcm = decoded(path, folder / label)
    assert 0 <= len(pcm) - len(bus) < 1024
    result = {}
    for title, (a, b) in SECTIONS.items():
        with render_lock():
            stats, m, s = measure(path, a, b)
        result[title] = stats
        if title == '全片':
            short = s
            with (OUT / (label + '-100ms.csv')).open('w', newline='') as file:
                w = csv.writer(file)
                w.writerow(['end_s', 'momentary_lufs', 'short_term_lufs'])
                w.writerows((round(i * 0.1, 1), x, y) for i, (x, y) in enumerate(zip(m, s), 1))
    print(label, result, flush=True)
    (OUT / (label + '-levels.json')).write_text(json.dumps(result, ensure_ascii=False, indent=2))
    assert abs(result['全片']['I'] + 14) < 0.35 and result['全片']['TP'] <= -1
    for a, b in [('密集一', '密集二'), ('词潮末乐句', '第二幕起奏')]:
        assert abs(result[a]['S50'] - result[b]['S50']) < 1, (a, b)
    rows = []
    for i in sorted([n * STEP for n in EDGES] + list(centers.values())):
        win = slice(i - 12000, i + 12000)
        if abs(bus[win]).max() < 1e-7:
            assert abs(pcm[win]).max() < 1e-5
            lag, r = None, None
        else:
            check = alignment(pcm[win], bus[win])
            lag, r = check['lag'], check['r']
            assert lag == 0 and r > 0.95, (i, check)
        left = i // 4800 - 1
        right = (i + 4799) // 4800 + 29
        rows.append(
            [
                label,
                i,
                round(i / RATE, 6),
                short[left] if left >= 29 else '',
                short[right] if right < len(short) else '',
                rms(pcm[i - 4800 : i]),
                rms(pcm[i : i + 4800]),
                float(abs(pcm[i] - pcm[i - 1]).max()),
                lag,
                r,
            ]
        )
    return rows, {k: transients(pcm, i) for k, i in centers.items()}


def run():
    bus = np.memmap(WORK / 'mix.f32', mode='r', dtype='<f4').reshape(-1, 2)
    assert len(bus) == END * STEP
    edits = json.loads((OUT / 'splices.json').read_text())
    centers = {'old': OLD_CUT * STEP, 'old_end': 20340 * STEP}
    for j, e in enumerate(edits):
        centers[f'loop{j+1}'] = PRESS * STEP + e['at']
        centers[f'loop{j+1}_end'] = PRESS * STEP + e['at'] + e['overlap']
    with tempfile.TemporaryDirectory(dir=WORK) as folder:
        tmp = Path(folder)
        with render_lock():
            original = sources(bus, tmp, edits)
            old = decoded(V5 / 'rsrm-v5-master.mp4', tmp / 'v5')
        before = {'V5': {k: transients(old, i) for k, i in centers.items()}}
        before['V6'] = {k: transients(bus, i) for k, i in centers.items()}
        (OUT / 'source-audio.json').write_text(json.dumps(original, indent=2))
        with (OUT / 'audio-cuts.csv').open('w', newline='') as file:
            w = csv.writer(file)
            w.writerow(
                [
                    'version',
                    'sample',
                    'seconds',
                    'prev_3s',
                    'next_3s',
                    'prev_100ms_dBFS',
                    'next_100ms_dBFS',
                    'max_step',
                    'lag',
                    'correlation',
                ]
            )
            for movie, label in [(MASTER, 'master'), (REVIEW, 'review')]:
                rows, before[label] = meter(OUT / movie, label, bus, tmp, centers)
                w.writerows(rows)
        (OUT / 'attacks.json').write_text(json.dumps(before, indent=2))


if __name__ == '__main__':
    run()
