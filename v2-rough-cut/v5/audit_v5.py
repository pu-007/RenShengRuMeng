"""Verify both delivery files and collect picture evidence from the exports."""

import csv
import json
import tempfile
from pathlib import Path
import numpy as np
from PIL import Image
from project import (
    base,
    MASTER,
    REVIEW,
    OUT,
    WORK,
    STEP,
    JAN,
    TIDE,
    PRESS,
    MOON,
    ORBIT,
    BLACK,
    BTS,
    END,
    HUMAN,
    THREE,
    credit,
    render_lock,
)
from picture import shots, news_cues, check_sources
from titles import export, table, word_windows, stamp, srt
from soundcheck import EDITS
from verify import decode, sheet, frame, MATH_FRAMES


def landmarks(rows):
    groups = {}
    checks = []

    def mark(section, name, a, b, n):
        assert a <= n < b
        groups.setdefault(section, []).append(n)
        line = next((line for x, y, line in rows if x <= n < y), '')
        checks.append([section, name, stamp(a), stamp(b), a, b, n, line])

    for cue in news_cues():
        a, b = JAN + cue['in'], JAN + cue['out']
        if a != ORBIT:
            mark('news', cue['topic'], a, b, (a + b) // 2)
    for a, b, line in rows:
        if ORBIT <= a < ORBIT + 480:
            mark('names', line, a, b, (a + b) // 2)
    for name, a, b, n in word_windows():
        mark('words', name, a, b, n)
    for name, n in [('4/26 Sora', 4430), ('9/24 Sora', 7577)]:
        mark('sora', name, n, n + 1, n)
    for n in MATH_FRAMES:
        a, b, line = next(row for row in rows if row[0] <= n < row[1])
        mark('math', line, a, b, n)
    for name, _, _, start, end, _, _ in table(HUMAN / 'windows.csv'):
        a, b = int(start), int(end)
        if 2430 <= a - PRESS < 3330:
            group = 'ada'
        elif 960 <= a - PRESS < 2040 or 5670 <= a - PRESS < 6570:
            group = 'models'
        else:
            group = 'human'
        mark(group, name, a, b, (a + b) // 2)
    assert [len(groups[k]) for k in ('news', 'names', 'words', 'math', 'ada', 'models')] == [
        16,
        4,
        15,
        9,
        5,
        11,
    ]
    assert all(row[-1] for row in checks if row[0] in ('ada', 'models', 'math', 'names'))
    assert all(line.count(chr(10)) <= 1 for _, _, line in rows)
    with (OUT / 'appearances.csv').open('w', newline='', encoding='utf-8-sig') as file:
        writer = csv.writer(file)
        writer.writerow(['组', '镜头', '入点', '出点', '帧入', '帧出不含', '实帧', '同帧外挂'])
        writer.writerows(checks)
    performance = {4, 42, 52, TIDE + 1319, TIDE + 1360, TIDE + 1390, PRESS - 1, PRESS + 30}
    for take, local, action, full, sample, full_sample, event in table(THREE.parent / 'cue.csv'):
        start = {'opening': 0, 'climax': TIDE + 1320}[take]
        assert int(full) == start + int(local), event
        assert int(full_sample) == int(full) * STEP == start * STEP + int(sample), event
        if action:
            assert int(action) == int(local) + (70 if take == 'opening' else 0), event
        performance.add(int(full))
    groups['performance'] = sorted(performance)
    groups['ending'] = [
        PRESS + 8168,
        PRESS + 8960,
        PRESS + 9120,
        PRESS + 9659,
        PRESS + 9700,
        MOON - 1,
        MOON,
        MOON + 550,
        BLACK - 1,
        BLACK,
        BTS - 1,
        BTS,
        BTS + 78,
        credit(7850),
        END - 1,
    ]
    return groups


def extract(path, marks):
    nums = sorted(set(marks))
    terms = [f'eq(n,{n})' for n in nums]
    expr = '+'.join('(' + '+'.join(terms[i : i + 16]) + ')' for i in range(0, len(terms), 16))
    raw = base.ff(
        '-threads',
        '2',
        '-i',
        path,
        '-an',
        '-vf',
        f"select='{expr}',scale=480:270:flags=lanczos",
        '-fps_mode',
        'passthrough',
        '-threads',
        '1',
        '-pix_fmt',
        'rgb24',
        '-f',
        'rawvideo',
        '-',
    )
    stride = 480 * 270 * 3
    assert len(raw) == len(nums) * stride
    return {
        n: Image.frombytes('RGB', (480, 270), raw[j * stride : (j + 1) * stride])
        for j, n in enumerate(nums)
    }


def compare(groups):
    joins = [n for edge in EDITS for n in (edge - 1, edge)]
    marks = set(sum(groups.values(), []))
    refs = {}
    at = 0
    for s in shots():
        refs[at] = (s, s.first)
        refs[at + s.frames - 1] = (s, s.stop - 1)
        if not s.length:
            for n in marks:
                if at <= n < at + s.frames:
                    refs[n] = (s, s.first + n - at)
        at += s.frames
    assert at == END
    with render_lock():
        images = extract(OUT / MASTER, list(refs) + joins + list(range(BLACK, BTS)))
    assert all(max(x[1] for x in images[n].getextrema()) <= 2 for n in range(BLACK, BTS))
    sheet(OUT / 'joins.jpg', [0, 4] + joins + [END - 1], images)
    for group in ('performance', 'ending', 'math', 'words', 'models'):
        sheet(OUT / (group + '.jpg'), groups[group], images, 3)
    diffs = {}
    for n, (s, local) in sorted(refs.items()):
        with render_lock():
            control = frame(s.src, local, effect=s.effect)
        err = float(abs(np.asarray(control, dtype=np.int16) - np.asarray(images[n])).mean())
        diffs[n] = (s.src.name, local, round(err, 4))
        assert err < 6, (n, s.src, local, err)
    print('Source frames', len(diffs), max(x[-1] for x in diffs.values()), flush=True)
    return diffs


def proof(groups):
    path = OUT / REVIEW
    for label, keys in [
        ('news', ['news', 'names', 'sora']),
        ('caption', ['math', 'ada', 'models']),
        ('cast', ['words', 'performance', 'ending']),
        ('human', ['human']),
    ]:
        marks = sum((groups[k] for k in keys), [])
        tiles = {}
        for n in marks:
            vf = (
                f"setpts=PTS+{n}/30/TB,subtitles={path.with_suffix('.srt')}:"
                "force_style='FontName=Noto Sans CJK SC,FontSize=18',"
            )
            with render_lock():
                tiles[n] = frame(path, n, 640, vf)
        sheet(OUT / (label + '-proof.jpg'), marks, tiles, 3)


def run():
    check_sources()
    rows = export()
    assert rows == list(srt((OUT / REVIEW).with_suffix('.srt')))
    marks = landmarks(rows)
    report = {'cues': len(rows), 'groups': marks, 'source_frames': compare(marks)}
    proof(marks)
    bus = np.memmap(WORK / 'final.f32', mode='r', dtype='<f4').reshape(-1, 2)
    assert len(bus) == STEP * END
    with tempfile.TemporaryDirectory(dir=WORK) as folder:
        for name, width in [(MASTER, 1920), (REVIEW, 1280)]:
            with render_lock():
                report[name] = decode(OUT / name, width, bus, Path(folder))
    (OUT / 'audit.json').write_text(json.dumps(report, ensure_ascii=False, indent=2))
    files = [MASTER, REVIEW, MASTER.replace('.mp4', '.srt'), REVIEW.replace('.mp4', '.srt'), 'voice.csv']
    (OUT / 'SHA256SUMS').write_text(''.join(f'{base.sha(OUT/name)}  {name}\n' for name in files))


if __name__ == '__main__':
    run()
