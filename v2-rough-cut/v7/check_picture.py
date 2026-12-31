"""Inspect actual release frames with the shipped captions at a 480 px screen width."""

import csv
import json
import subprocess
from fontTools.ttLib import TTFont
from PIL import Image
from edit import (
    TREES,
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
    HUMAN,
    CREDITS,
    FALL,
    TOOLS,
    RIVER,
    QUESTIONS,
    ff,
    frame,
    probe,
    render_lock,
    sha,
    sheet,
    srt,
    stamp,
    table,
    length,
)
from export import PICTURES, source_manifest
from audit_v6 import error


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
    assert all(float(t['start_time']) == 0 and float(t['duration']) == END / 30 for t in (v, a))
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
    expr = '+'.join(f'eq(n,{n-start})' for n in nums)
    style = "force_style='FontName=Noto Sans CJK SC,FontSize=18'"
    sub = f"subtitles={path.with_suffix('.srt')}:{style}," if subtitles else ''
    vf = f"settb=1/30,setpts=N+{start},select='{expr}',{sub}scale=480:270:flags=lanczos"
    with render_lock():
        raw = ff(
            '-threads',
            '3',
            '-ss',
            f'{start/30:.9f}',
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


def references():
    groups = {
        'opening': [0, 35, 36, 62, 82, 88, 103, 104, 107, 145, 157, 179],
        'titles': [0, 14, 54, 109, 110, 131, 132, 149, 194],
        'montage': [0, 55, 175, 220, 378, 495, 563],
        'tools': [
            0,
            9,
            36,
            66,
            89,
            95,
            96,
            104,
            105,
            145,
            197,
            198,
            250,
            348,
            428,
            510,
            618,
            650,
            674,
            728,
            812,
            966,
            989,
            990,
            991,
            1060,
            1139,
        ],
        'news': [
            0,
            96,
            260,
            324,
            420,
            1610,
            1634,
            1656,
            1662,
            1705,
            3915,
            3948,
            4010,
            4091,
            4092,
            4095,
            6000,
            6054,
            8010,
            8261,
        ],
        'words': [0, 645, 842, 976, 1043, 1106, 1125, 1133, 1149, 1150, 1151, 1168, 1191, 1200, 1240, 1259],
        'climax': [0, 12, 46, 47, 61, 77, 88, 103, 104, 107, 145, 157, 190, 209],
        'phone': [0, 26, 50, 71],
        'questions': [0, 23, 24, 114, 195, 261, 330, 423, 529, 539],
        'human': [0, 45, 60, 1710, 1830, 12870, 13050, 13152, 13360, 13409, 13410, 13529, 13530, 13769],
        'credits': [
            0,
            479,
            480,
            630,
            719,
            720,
            749,
            750,
            869,
            870,
            960,
            1005,
            1038,
            1176,
            1345,
            1492,
            1552,
            1612,
            1672,
            3533,
            3582,
            3650,
            3775,
            3859,
            4102,
            4218,
            4315,
            4390,
            4488,
            4552,
            5100,
            5124,
            5172,
            5210,
            5280,
            5340,
            5358,
            5370,
            5399,
        ],
    }
    for key, f, x, tc, sample, absolute, event in table(FALL.parent / 'cue.csv'):
        assert (
            int(x) == START[key] + int(f)
            and int(absolute) == int(x) * STEP
            and int(sample) == int(f) * STEP
        )
        if int(f) < LENGTHS[key]:
            groups[key].append(int(f))
    for a, b, v6a, v6b, x, y, start, stop, s1, s2, *_ in table(TOOLS / 'frames.csv'):
        assert int(x) == START['tools'] + int(a) == START['titles'] + round(float(start) * 30)
        assert int(y) == START['tools'] + int(b) == START['titles'] + round(float(stop) * 30)
        if int(a) >= 198:
            assert (int(v6a), int(v6b)) == (int(a) + 759, int(b) + 759)
        assert int(s1) == int(a) * STEP and int(s2) == int(b) * STEP
        groups['tools'].append((int(a) + int(b)) // 2)
    news = table(NEWS / 'events.csv')
    assert len(news) == 53
    for a, b, *_, x, y in news:
        assert [START['news'] + int(a), START['news'] + int(b)] == [int(x), int(y)]
        groups['news'].append((int(a) + int(b)) // 2)
    for key in ('words', 'questions'):
        entries = table(WORDS / (key + '.csv'))
        for row in entries:
            assert int(row[9]) == START[key] + int(row[1]) and int(row[10]) == START[key] + int(row[2])
            groups[key].append(int(row[5]))
    assert [row[6] for row in entries[1:]] == list(QUESTIONS.values())
    for row in entries[1:]:
        point, wait, press, clear = map(int, row[14:18])
        groups['questions'].extend([point, wait + 5, press + 3, clear])
    for key, a, b, _, x, y, *_ in table(CREDITS / 'cuts.csv'):
        assert [START['credits'] + int(a), START['credits'] + int(b)] == [int(x), int(y)]
        groups['credits'].append((int(a) + int(b)) // 2)
    questions = {}
    windows = table(HUMAN / 'windows.csv')
    events = table(HUMAN / 'events.csv')
    with (SUBS / 'human.tsv').open(encoding='utf-8-sig') as f:
        subs = list(csv.DictReader(f, delimiter='\t'))
    for row, w, t in zip(events, windows, subs, strict=True):
        question, name, a, b = row[:4]
        assert [name, a, b] == w[:3] == [t['shot'], t['in'], t['out_exclusive']]
        assert int(w[3]) == START['human'] + int(a) and int(w[4]) == START['human'] + int(b)
        questions.setdefault(question, int(a))
        assert name != 'cover'
        if name in ('marks', 'meme-token') or int(a) >= 12150:
            assert not t['text']
    assert list(questions) == list(QUESTIONS.values()) and list(questions.values()) == [
        0,
        3600,
        5940,
        7380,
        10800,
        12150,
    ]
    cursors = table(HUMAN / 'cursors.csv')
    assert len(set(row[1] for row in cursors)) == 6
    for q, theme, key, a, wait, click, reset, fade, end, x, tc in cursors:
        assert START['human'] + int(a) == int(x) and stamp(int(x)) == tc
        groups['human'].extend([int(wait) + 8, int(click) + 10, int(reset) + 11])
    return groups


def shot_list(key):
    """Yield a local shot window, proof frame, V6 reference, text and source."""
    tab = SUBS / (key + '.tsv')
    if tab.exists():
        with tab.open(encoding='utf-8-sig') as f:
            for row in csv.DictReader(f, delimiter='\t'):
                first, last = int(row['in']), int(row['out_exclusive'])
                mark = (first + last) // 2
                if row['text']:
                    mark = (int(row['start']) + int(row['stop'])) // 2
                yield row['shot'], first, last, mark, int(row['v6_frame'] or -1), row['text'], row['basis']
    elif key in ('opening', 'climax'):
        # The V6 opening began at action frame 70. Its interlude cut away at 168.
        for take, f, *_, event in table(FALL.parent / 'cue.csv'):
            n = int(f)
            if take != key or n >= LENGTHS[key]:
                continue
            prior = -1
            if key == 'opening' and n in (83, 88, 96, 103, 104, 107, 117):
                prior = n - 70
            if key == 'climax' and (n == 0 or 84 <= n < 168):
                prior = n + 11481
            yield event, n, n + 1, n, prior, '', 'cue.csv'
    elif key == 'questions':
        for row in table(WORDS / 'questions.csv'):
            yield row[6], int(row[1]), int(row[2]), int(row[5]), -1, '', row[13]
    elif key == 'titles':
        yield '双城记', 0, 110, 0, 53, '', '画内'
        yield '眩晕瘫坐', 110, 132, 110, 143, '', '画内'
        yield '人生如梦', 132, 195, 132, 153, '', '画内'
    else:
        assert key == 'phone'
        yield '红果', 0, 72, 26, 11649, '', '画内'


def evidence(rows):
    shots = references()
    with (OUT / 'feedback.csv').open('w', encoding='utf-8-sig', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(['chapter', 'shot', 'V6', 'V7_start', 'V7_end', 'frame', 'time', 'SRT', 'basis'])
        for key, start in START.items():
            for name, first, last, mark, prior, caption, basis in shot_list(key):
                assert 0 <= first <= mark < last <= LENGTHS[key]
                shots[key].append(mark)
                n = start + mark
                actual = next((text for a, b, text in rows if a <= n < b), '')
                assert actual == caption, (n, name, actual, caption)
                writer.writerow(
                    [
                        key,
                        name,
                        stamp(prior) if prior >= 0 else '',
                        stamp(start + first),
                        stamp(start + last),
                        n,
                        stamp(n),
                        caption,
                        basis,
                    ]
                )
            if key in ('words', 'human'):
                for chapter, topic, _, a, b, *_ in table(TREES / 'langouste/research/v7/windows.csv'):
                    if topic == 'dsh' and chapter == key:
                        n = int(a) if key == 'words' else int(a) + 120
                        assert int(a) <= n < int(b) and n in (11490, 14253)
                        shots[key].append(n - start)
                        caption = next(text for x, y, text in rows if x <= n < y)
                        writer.writerow(
                            [key, 'DSH Go', '', stamp(int(a)), stamp(int(b)), n, stamp(n), caption, 'c-303']
                        )
    with (OUT / 'same-frame.csv').open('w', encoding='utf-8-sig', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['chapter', 'frame', 'time', 'SRT', 'proof', 'cell'])
        for key, marks in shots.items():
            assert min(marks) >= 0 and max(marks) < LENGTHS[key]
            shots[key] = sorted({START[key] + i for i in marks})
            for j, n in enumerate(shots[key]):
                line = next((text for a, b, text in rows if a <= n < b), '')
                writer.writerow([key, n, stamp(n), line, f'review-{key}-{j//12+1}.jpg', j % 12 + 1])
    return shots


def digest(path, start, count):
    with render_lock():
        return (
            ff(
                '-threads',
                '2',
                '-ss',
                f'{start/30:.9f}',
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
        ('human', [0, 1790, 4061, 6900, 10390, 13157, 13769]),
        ('tools', [36, 105, 250, 510, 650, 1100, 1139]),
    ]:
        for n in marks:
            crop = 'crop=1260:708:330:240,' if name == 'tools' and 618 <= n < 674 else ''
            with render_lock():
                src = frame(PICTURES[name], n, 480, crop)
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
                sheet(OUT / f'{label}-{key}-{i//12+1}.jpg', marks[i : i + 12], images, 3)
        diffs = {n: error(views[0][n], views[1][n]) for n in marks}
        measurements[key] = diffs
        print(key, len(marks), max(diffs.items(), key=lambda pair: pair[1]), flush=True)
    return measurements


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
    for label, path in zip(['master', 'review'], files):
        for key, marks in [
            ('opening', [36, 104]),
            ('words', [1106, 1149, 1150, 1168]),
            ('human', [1710, 1830]),
            ('climax', [61, 104]),
            ('credits', [480, 1176, 5210, 5280]),
        ]:
            for mark in marks:
                n = START[key] + mark
                with render_lock():
                    im = frame(path, n, 1920 if label == 'master' else 1280)
                im.save(OUT / f'{label}-{n}.png')
    (OUT / 'audit.json').write_text(json.dumps(report, indent=2))
    (OUT / 'SHA256SUMS').write_text(''.join(f'{sha(p)}  {p.name}\n' for p in [*files, *subs]))


if __name__ == '__main__':
    run()
