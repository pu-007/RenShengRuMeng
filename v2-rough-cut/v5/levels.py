"""Meter decoded releases with independent EBU R128 gating at each section."""

import csv
import json
import re
import numpy as np
from project import base, OUT, JAN, TIDE, PRESS, MOON, BLACK, BTS, END, RATE, STEP

SECTIONS = {
    '全片': (0, END),
    '冷开场': (0, 759),
    '工具史': (759, JAN),
    '新闻': (JAN, TIDE),
    '词潮与落座': (TIDE, PRESS),
    '第一幕': (0, PRESS),
    '第二幕': (PRESS, MOON),
    '江月': (MOON, BLACK),
    '黑场江声': (BLACK, BTS),
    '幕后': (BTS, END),
    '第一幕密集': (70 * 30, 120 * 30),
    '词潮末乐句': (TIDE + 960, TIDE + 1398),
    '第二幕开头乐句': (PRESS + 270, PRESS + 540),
    '第二幕密集': (PRESS + 3900, PRESS + 5340),
    '第二幕再现': (PRESS + 8550, PRESS + 9510),
}


def measure(path, a, b):
    opts = ['-f', 'f32le', '-ar', RATE, '-ac', 2] if path.suffix == '.f32' else []
    seek = max(0, a // 30 - 1)
    filt = (
        f'atrim=start_sample={a*STEP-seek*RATE}:end_sample={b*STEP-seek*RATE},'
        'asetpts=PTS-STARTPTS,ebur128=metadata=1:peak=true,ametadata=print:file=-'
    )
    cmd = [*opts, '-threads', '1', '-ss', seek, '-i', path, '-map', '0:a', '-af', filt, '-f', 'null', '-']
    logs = base.ff(*map(str, cmd)).decode()

    def series(key):
        values = np.asarray(re.findall(r'lavfi[.]r128[.]' + key + r'=([^\s]+)', logs), float)
        # FFmpeg reports NaN on numerical underflow in digital silence.
        return np.nan_to_num(values, nan=-120.691, neginf=-120.691)

    short = series('S')[29:]
    assert len(series('M')) >= (b - a) // 3, (path, a, b, len(series('M')))
    p = np.percentile(short, [10, 50, 90, 100]).round(2).tolist() if len(short) else [None] * 4
    metrics = {
        'I': float(series('I')[-1]),
        'S10': p[0],
        'S50': p[1],
        'S90': p[2],
        'Smax': p[3],
        'TP': round(float(20 * np.log10(series('true_peak').max())), 2),
        'LRA': float(series('LRA')[-1]),
    }
    return metrics, series('M'), series('S')


def survey(path, label):
    results = {}
    for name, (a, b) in SECTIONS.items():
        stats, m, s = measure(path, a, b)
        results[name] = stats
        if name == '全片':
            with (OUT / (label + '-100ms.csv')).open('w', newline='') as f:
                w = csv.writer(f)
                w.writerow(['end_s', 'momentary_LUFS', 'short_term_LUFS'])
                w.writerows((round((i + 1) * 0.1, 1), x, y) for i, (x, y) in enumerate(zip(m, s)))
        print(label, name, stats['I'], stats['S50'], stats['TP'], flush=True)
    (OUT / (label + '-levels.json')).write_text(json.dumps(results, ensure_ascii=False, indent=2))
    return results


if __name__ == '__main__':
    survey(base.OUT / base.MASTER, 'v4')
