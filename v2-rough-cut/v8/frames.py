"""Crosswalk the V7 locate points and the current chapter sheets to both final decodes."""

import csv
import json
import subprocess
import numpy as np
from fontTools.ttLib import TTFont
from PIL import Image
from film import (
    prior,
    START,
    LENGTHS,
    END,
    STEP,
    RATE,
    OUT,
    SUBS,
    MASTER,
    REVIEW,
    NEWS,
    WORDS,
    ESSAY,
    CREDITS,
    FALL,
    RIVER,
    ff,
    frame,
    probe,
    render_lock,
    sha,
    sheet,
    srt,
    stamp,
    length,
)
from release import PICTURES, source_manifest
from audit_v6 import error


def records(path):
    with path.open(encoding='utf-8-sig') as stream:
        return list(csv.DictReader(stream, delimiter='\t' if path.suffix == '.tsv' else ','))


def evidence(rows):
    marks = {key: {start, start + LENGTHS[key] - 1} for key, start in START.items()}

    def caption(n):
        return next((text for a, b, text in rows if a <= n < b), '')

    windows = {
        'human': [(int(r['章内入']), int(r['章内出不含'])) for r in records(ESSAY / 'windows.csv')],
        'news': [(int(r['in']), int(r['out'])) for r in records(NEWS / 'events.csv')],
        'credits': [(int(r['in']), int(r['out_exclusive'])) for r in records(CREDITS / 'cuts.csv')],
    }
    with (OUT / 'feedback.csv').open('w', encoding='utf-8-sig', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['chapter', 'shot', 'V7', 'V8_in', 'V8_out', 'frame', 'time', 'SRT', 'basis'])

        def register(key, name, a, b, n, old='', basis=''):
            assert START[key] <= a <= n < b <= START[key] + LENGTHS[key], (key, a, b, n)
            marks[key].add(n)
            writer.writerow(
                [
                    key,
                    name,
                    stamp(int(old)) if old != '' else '',
                    stamp(a),
                    stamp(b),
                    n,
                    stamp(n),
                    caption(n),
                    basis,
                ]
            )

        for key, start in START.items():
            path = SUBS / (key + '.tsv')
            if not path.is_file():
                continue
            for row in records(path):
                a, b = int(row['in']), int(row['out_exclusive'])
                if key in windows:
                    assert any(left <= a < b <= right for left, right in windows[key]), (key, a, b)
                if row['start']:
                    n = (int(row['start']) + int(row['stop'])) // 2
                    assert caption(start + n) == row['text']
                else:
                    n = (a + b) // 2
                register(
                    key, row['shot'], start + a, start + b, start + n, row['v7_frame'], row['basis']
                )
        old_cues = {
            (r['shot'], r['event']): int(r['master_frame'])
            for r in records(prior.FALL.parent / 'cue.csv')
        }
        for row in records(FALL.parent / 'cue.csv'):
            key = row['shot']
            n = int(row['master_frame'])
            assert n == START[key] + int(row['local_frame'])
            if n < START[key] + LENGTHS[key]:
                old = old_cues.get((key, row['event']), '')
                if key == 'opening' and n in (0, 113, 163, 187):
                    old = {0: 0, 113: 83, 163: 123, 187: 157}[n]
                register(key, row['event'], n, n + 1, n, old, 'cue.csv')
        for name, a, b in [('双城记', 270, 380), ('眩晕瘫坐', 380, 402), ('人生如梦', 402, 465)]:
            register('titles', name, a, b, a, a - 90, '画内排印')
        for row in records(CREDITS / 'cuts.csv'):
            a, b = int(row['film_in']), int(row['film_out_exclusive'])
            assert (a, b) == (
                START['credits'] + int(row['in']),
                START['credits'] + int(row['out_exclusive']),
            )
            register('credits', row['scene'] + ' 画内', a, b, (a + b) // 2, basis=row['words'])
        assert not any(a < 18809 and b > 18449 for a, b, _ in rows)
        register('human', '马车与汽车同读', 18485, 18629, 18485, 18723, 'c-055 题意转述')
        register('human', '追问', 18521, 18629, 18521, basis='片中提问')
        for key in ['words', 'questions']:
            for row in records(WORDS / (key + '.csv')):
                a, b = int(row['full_start']), int(row['full_end'])
                n = START[key] + int(row['frame'])
                register(key, row['text'], a, b, n, basis=row['action'])
                if row['stmc']:
                    marks[key].update(
                        START[key] + int(row[k]) for k in ['point', 'wait', 'press', 'reset']
                    )
        for r in records(ESSAY / 'actions.csv'):
            for k in ['指向', '等待', '点按', '复位', '首跳峰', '次跳峰']:
                if r[k]:
                    marks['human'].add(START['human'] + int(r[k]))
        for r in records(ESSAY / 'bridges.csv'):
            n = int(r['全片接点'])
            register('human', r['画面接力'], n - 45, n + 45, n, basis=r['拟音'])
            marks['human'].update((n - 25, n - 1, n + 1, n + 25))
            assert not any(a < n + 45 and b > n - 45 for a, b, _ in rows), n
        for key, source in {
            'titles': [0, 21, 40, 55, 90, 110, 132, 174],
            'phone': [15, 43, 70],
            'tools': [36, 96, 105, 510, 627, 673, 1139],
            'news': [5406, 5496, 5588, 5640, 5698, 5760, 6068, 7658],
            'words': [1106, 1148, 1149, 1150, 1168],
            'human': [10800, 12150, 12510, 12660, 12870, 13050, 13156, 13157, 13410, 13530],
            'credits': [
                480,
                719,
                720,
                750,
                870,
                904,
                983,
                1053,
                1115,
                1139,
                1140,
                1164,
                1206,
                1251,
                1299,
                1437,
                1510,
                1557,
                1624,
                1705,
                1793,
                1905,
                2060,
                2274,
                2450,
                2640,
                2700,
                2820,
                2880,
            ],
        }.items():
            for local in source:
                n = START[key] + local
                register(key, key + '+' + str(local), n, n + 1, n)
    with (OUT / 'same-frame.csv').open('w', encoding='utf-8-sig', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(['chapter', 'frame', 'time', 'SRT', 'review_sheet', 'cell'])
        for key in START:
            marks[key] = sorted(marks[key])
            for index, n in enumerate(marks[key]):
                writer.writerow(
                    [key, n, stamp(n), caption(n), f'review-{key}-{index // 12 + 1}.jpg', index % 12 + 1]
                )
    return marks


def glyphs(rows):
    path, index = subprocess.check_output(
        ['fc-match', 'Noto Sans CJK SC', '-f', '%{file}\n%{index}'], text=True
    ).splitlines()
    required = {ord(c) for _, _, line in rows for c in line if not c.isspace()}
    with TTFont(path, fontNumber=int(index)) as font:
        missing = required.difference(font.getBestCmap())
    assert not missing, sorted(map(chr, missing))
    return dict(font=path, index=int(index), covered=len(required))


def decode(path, width):
    v, a = probe(path)['streams']
    assert v['color_transfer'] == v['color_space'] == v['color_primaries'] == 'bt709'
    assert (v['width'], v['height'], v['pix_fmt'], v['codec_name']) == (
        width,
        width * 9 // 16,
        'yuv420p',
        'h264',
    )
    assert v['avg_frame_rate'] == v['r_frame_rate'] == '30/1' and int(v['nb_frames']) == END
    assert (a['codec_name'], int(a['duration_ts']), a['channels'], int(a['sample_rate'])) == (
        'aac',
        END * STEP,
        2,
        RATE,
    )
    assert all(
        float(t['start_time']) == 0 and abs(float(t['duration']) - END / 30) < 1e-6 for t in (v, a)
    )
    size = path.stat().st_size
    if width == 1280:
        assert size < 50000000
    with render_lock():
        lines = (
            ff(
                '-threads',
                '3',
                '-i',
                path,
                '-map',
                '0:v',
                '-map',
                '0:a',
                '-vf',
                "settb=1/30,select='eq(pts,n)'",
                '-fps_mode',
                'passthrough',
                '-progress',
                'pipe:1',
                '-nostats',
                '-f',
                'null',
                '-',
            )
            .decode()
            .splitlines()
        )
    assert lines[-1] == 'progress=end' and f'frame={END}' in lines, lines[-10:]
    print(path.name, 'decoded', size, flush=True)
    return dict(
        frames=END,
        samples=END * STEP,
        seconds=END / 30,
        width=width,
        bytes=size,
        sha256=sha(path),
        video_rate=int(v['bit_rate']),
        audio_rate=int(a['bit_rate']),
    )


def sample(path, marks, subtitles):
    # Start each scan at the chapter's first frame. Reset to the film's clock
    # before libass runs, even when selecting only a few frames for proof sheets.
    nums = sorted(set(marks))
    start = nums[0]
    expr = '+'.join(f'eq(n,{n - start})' for n in nums)
    style = "force_style='FontName=Noto Sans CJK SC,FontSize=18'"
    sub = f'subtitles={path.with_suffix(".srt")}:{style},' if subtitles else ''
    vf = f"settb=1/30,setpts=N+{start},select='{expr}',{sub}scale=480:270:flags=lanczos"
    with render_lock():
        raw = ff(
            '-threads',
            '3',
            '-ss',
            f'{start / 30:.9f}',
            '-i',
            path,
            '-an',
            '-vf',
            vf,
            '-frames:v',
            str(len(nums)),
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
    assert len(raw) == len(nums) * stride, (len(raw), len(nums), path)
    return {
        n: Image.frombytes('RGB', (480, 270), raw[j * stride : (j + 1) * stride])
        for j, n in enumerate(nums)
    }


def digest(path, start, count):
    with render_lock():
        return (
            ff(
                '-threads',
                '2',
                '-ss',
                f'{start / 30:.9f}',
                '-i',
                path,
                '-an',
                '-frames:v',
                str(count),
                '-pix_fmt',
                'yuv420p',
                '-threads',
                '1',
                '-f',
                'hash',
                '-hash',
                'sha256',
                '-',
            )
            .decode()
            .strip()
        )


def copies():
    checks = {}
    for name in ['opening', 'climax', 'words', 'questions', 'phone', 'credits', 'news', 'human']:
        p = PICTURES[name]
        if probe(p)['streams'][0].get('color_space') != 'bt709':
            continue
        count = LENGTHS[name]
        checks[name] = digest(p, 0, count)
        assert checks[name] == digest(OUT / MASTER, START[name], count), name
    checks['river'] = digest(RIVER / 'jiangyue.mp4', 0, 480)
    assert checks['river'] == digest(OUT / MASTER, START['credits'], 480)
    # Human and phone are RGB-derived, encoded as BT.601. The master converts
    # their matrices, so compare the two decoded RGB images instead of raw YUV.
    for name, marks in [
        ('phone', [0, 35, 71]),
        ('human', [0, 1790, 4061, 6299, 6300, 6336, 6372, 6440, 6479, 6480, 6900, 10390, 13157, 13769]),
        ('tools', [36, 105, 250, 510, 650, 1100, 1139]),
    ]:
        for n in marks:
            crop = 'crop=1260:708:330:240,' if name == 'tools' and 618 <= n < 674 else ''
            with render_lock():
                source = ESSAY / 'human.mp4' if name == 'human' else PICTURES[name]
                src = frame(source, n, 480, crop)
                actual = frame(OUT / MASTER, START[name] + n, 480)
            checks[f'{name}-{n}'] = error(src, actual)
            assert error(src, actual) < 5, (name, n, error(src, actual))
    return checks


def inspect(shots):
    measurements = {}
    for key, marks in shots.items():
        views = []
        for label, path in [('master', OUT / MASTER), ('review', OUT / REVIEW)]:
            images = {}
            for i in range(0, len(marks), 45):
                images.update(sample(path, marks[i : i + 45], True))
            views.append(images)
            for i in range(0, len(marks), 12):
                sheet(OUT / f'{label}-{key}-{i // 12 + 1}.jpg', marks[i : i + 12], images, 3)
        diffs = {n: error(views[0][n], views[1][n]) for n in marks}
        measurements[key] = diffs
        print(key, len(marks), max(diffs.items(), key=lambda pair: pair[1]), flush=True)
    return measurements


def typecheck(files):
    info = json.loads((CREDITS / 'type.json').read_text())
    assert info['revision']['name'] == 'Noto Serif CJK SC SemiBold'
    assert info['revision']['size'] == 53
    result = {}
    for row in info['proof']:
        for key, index in [('frame', 1), ('next_frame', 2)]:
            local = row[key]
            if str(local) in result:
                continue
            label = row['labels'][index]
            assert label['ink_iou'] > 0.95
            with render_lock():
                images = [frame(CREDITS / 'master.mp4', local, 1280)]
                images.extend(frame(path, START['credits'] + local, 1280) for path in files)
            masks = [np.asarray(im.crop((240, 46, 1040, 98)).convert('L')) > 152 for im in images]
            scores = [float((mask & masks[0]).sum() / (mask | masks[0]).sum()) for mask in masks[1:]]
            assert min(scores) > 0.75, (local, scores)
            result[str(local)] = dict(
                label=label['title'], source=label['ink_iou'], master=scores[0], review=scores[1]
            )
    return result


def run():
    files = [OUT / MASTER, OUT / REVIEW]
    subs = [p.with_suffix('.srt') for p in files]
    assert subs[0].read_bytes() == subs[1].read_bytes() == (SUBS / 'film.srt').read_bytes()
    source = json.loads((OUT / 'inputs.json').read_text())
    assert source_manifest()['sha256'] == source['sha256']
    rows = list(srt(subs[0]))
    shots = evidence(rows)
    report = dict(
        glyphs=glyphs(rows),
        cues=len(rows),
        max_cps=max(length(line) * 30 / (b - a) for a, b, line in rows),
        max_width=max(length(line) for _, _, line in rows),
        min_seconds=min((b - a) / 30 for a, b, _ in rows),
    )
    for path, label, width in zip(files, ['master', 'review'], [1920, 1280]):
        report[label] = decode(path, width)
    report['mae'] = inspect(shots)
    assert max(max(section.values()) for section in report['mae'].values()) < 18
    report['copies'] = copies()
    report['type'] = typecheck(files)
    paired = [26823, 26902, 26965, 27034, 27058, 27059, 27083, 27218, 27356]
    for label, path in zip(['master', 'review'], files):
        sheet(OUT / (label + '-Orca.jpg'), paired, sample(path, paired, True), 3)
        carriage = [18378, 18448, 18449, 18473, 18479, 18485, 18512, 18521, 18565, 18628, 18629, 18719]
        sheet(OUT / (label + '-carriage.jpg'), carriage, sample(path, carriage, True), 3)
    for label, path in zip(['master', 'review'], files):
        for key, marks in [
            ('opening', [66, 134, 210]),
            ('titles', [0, 90, 132]),
            ('news', [5406, 5588, 5698]),
            ('words', [1106, 1149, 1150, 1168]),
            ('human', [56, 1710, 1830, 6299, 6300, 6336, 6372, 6440, 6479, 6480, 10800, 13157]),
            ('climax', [61, 104]),
            ('credits', [480, 983, 1115, 1206, 2450, 2640, 2820, 2880]),
        ]:
            for mark in marks:
                n = START[key] + mark
                with render_lock():
                    im = frame(path, n, 1920 if label == 'master' else 1280)
                im.save(OUT / f'{label}-{n}.png')
    (OUT / 'audit.json').write_text(json.dumps(report, indent=2))
    extras = [
        OUT / '人生如梦-V8-江月与幕后.mp4',
        OUT / '人生如梦-V8-江月与幕后.srt',
        OUT / '人生如梦-V8-五曲试听.flac',
        OUT / '试听片段.csv',
    ]
    (OUT / 'SHA256SUMS').write_text(''.join(f'{sha(p)}  {p.name}\n' for p in [*files, *subs, *extras]))


if __name__ == '__main__':
    run()
