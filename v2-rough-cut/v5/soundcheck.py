"""Source, boundary and release checks for the V5 audio edit."""

import csv
import json
import tempfile
import subprocess as sp
import re
from pathlib import Path
import numpy as np
from project import (
    base,
    MASTER,
    REVIEW,
    OUT,
    WORK,
    HUMAN,
    NEWS,
    STEP,
    RATE,
    END,
    PRESS,
    TIDE,
    ORBIT,
    BLACK,
    BTS,
    MOON,
    STOP,
)
from levels import survey
from cues import stamp
from verify import EDGES, source_checks, alignment, decoded
from build import DYLAN

EXTRA = [
    18,
    33,
    34,
    ORBIT,
    ORBIT + 480,
    PRESS + 960,
    PRESS + 1320,
    PRESS + 1500,
    PRESS + 2040,
    PRESS + 5670,
    PRESS + 6210,
    PRESS + 6390,
    PRESS + 6570,
    END - 90,
]
EDITS = sorted(set(EDGES + EXTRA))


def meter_release(path, label):
    report = survey(path, label)
    # Scan the full AAC bitstream through EOF, including the last partial 100 ms.
    proc = sp.run(
        [
            'ffmpeg',
            '-nostdin',
            '-xerror',
            '-hide_banner',
            '-nostats',
            '-threads',
            '1',
            '-i',
            path,
            '-map',
            '0:a',
            '-af',
            'ebur128=peak=true:framelog=quiet',
            '-f',
            'null',
            '-',
        ],
        stderr=sp.PIPE,
        check=True,
        text=True,
    )
    summary = proc.stderr.split('Summary:')[-1]
    (OUT / (label + '-r128.txt')).write_text(summary)
    integrated = float(re.search(r'I:\s*([-0-9.]+) LUFS', summary)[1])
    peak = float(re.search(r'Peak:\s*([-0-9.]+) dBFS', summary)[1])
    assert abs(integrated + 14) < 0.35 and peak <= -1.0 and report['全片']['TP'] <= -1
    assert abs(report['第一幕密集']['S50'] - report['第二幕密集']['S50']) < 1
    assert abs(report['词潮末乐句']['S50'] - report['第二幕开头乐句']['S50']) < 1
    return report


def rms(data):
    return round(float(10 * np.log10(max(np.mean(data.astype(float) ** 2), 1e-12))), 3)


def boundaries(path, bus, label, tmp):
    pcm = decoded(path, tmp / label)[: END * STEP]
    short = np.loadtxt(OUT / (label + '-100ms.csv'), delimiter=',', skiprows=1)[:, 2]
    results = []
    for f in EDITS:
        pos = f * STEP
        window = slice(pos - 12000, pos + 12000)
        shift = alignment(pcm[window], bus[window])
        assert shift['lag'] == 0 and shift['r'] > 0.95, (label, f, shift)
        # 3 s windows, wholly to one side of the cut. At most 99 ms rounding outward.
        left = f // 3 - 1
        right = (f + 2) // 3 + 29
        results.append(
            [
                label,
                f,
                stamp(f),
                short[left] if left >= 29 else '',
                short[right] if right < len(short) else '',
                rms(pcm[pos - 4800 : pos]),
                rms(pcm[pos : pos + 4800]),
                float(abs(pcm[pos] - pcm[pos - 1]).max()),
                shift['lag'],
                shift['r'],
            ]
        )
    return results


def audio_report():
    bus = np.memmap(WORK / 'final.f32', dtype='<f4', mode='r').reshape(-1, 2)
    assert len(bus) == END * STEP
    with tempfile.TemporaryDirectory(dir=WORK) as folder:
        tmp = Path(folder)
        base.soundtrack(tmp / 'before.f32')
        old = np.memmap(tmp / 'before.f32', dtype='<f4', mode='r').reshape(-1, 2)
        assert np.array_equal(bus[STOP * STEP : PRESS * STEP], old[STOP * STEP : PRESS * STEP])
        assert np.array_equal(bus[BLACK * STEP : BTS * STEP], old[BLACK * STEP : BTS * STEP])
        for stem in ['chapter-music.wav', 'chapter-foley.wav']:
            assert base.sha(HUMAN / stem) == base.sha(base.HUMAN / stem)
        sources = source_checks(bus, tmp)
        song = decoded(DYLAN, tmp / 'dylan')
        for local in (2, 6, 10, 14):
            pos = ORBIT * STEP + local * RATE
            start = pos - round(199.8 * RATE)
            test = alignment(bus[pos : pos + 24000], song[start : start + 24000])
            assert test['lag'] == 0
            sources['repeat'][pos / RATE] = test
        sources['limiter'] = json.loads((WORK / 'limiter.json').read_text())
        (OUT / 'source-audio.json').write_text(json.dumps(sources, ensure_ascii=False, indent=2))
        entries = []
        levels = {}
        for label, path, reference in [
            ('v4', base.OUT / base.MASTER, old),
            ('master', OUT / MASTER, bus),
            ('review', OUT / REVIEW, bus),
        ]:
            levels[label] = survey(path, label) if label == 'v4' else meter_release(path, label)
            entries.extend(boundaries(path, reference, label, tmp))
    with (OUT / 'audio-cuts.csv').open('w', newline='') as f:
        w = csv.writer(f)
        w.writerow(
            [
                'file',
                'frame',
                'time',
                'before_3s_LUFS',
                'after_3s_LUFS',
                'before_100ms_dBFS',
                'after_100ms_dBFS',
                'sample_delta',
                'lag_samples',
                'corr',
            ]
        )
        w.writerows(entries)
    with (OUT / 'levels.csv').open('w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['版本', '区间', 'I_LUFS', 'S10', 'S50', 'S90', 'Smax', 'dBTP', 'LRA'])
        for version, report in levels.items():
            for name, values in report.items():
                w.writerow([version, name, *values.values()])
    print('alignment', len(entries), min(row[-1] for row in entries))


if __name__ == '__main__':
    audio_report()
