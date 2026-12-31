"""Compare the finished films against the edit and render the actual SRT at phone scale."""

import csv
import json
from pathlib import Path
import numpy as np
from PIL import Image
from config import (
    OUT,
    HERE,
    PATCH,
    TOKEN,
    MASTER,
    REVIEW,
    NEWS,
    WORDS,
    HUMAN,
    CREDITS,
    SCREEN,
    RIVER,
    THREE,
    STEP,
    RATE,
    JAN,
    TIDE,
    ACTOR,
    STOP,
    PRESS,
    MOON,
    BLACK,
    BTS,
    END,
    frame,
    sheet,
    ff,
    probe,
    sha,
    srt,
    table,
    stamp,
    render_lock,
)
from picture import verify_inputs, segments
from titles import check_human, length
from verify import MATH_FRAMES

FOCUS = {
    7715: '氩，化学课上见过',
    7807: '到了十月，开发者能付费调用了',
    8970: '接不接受，由员工自己决定',
    PRESS + 100: '他和朋友推动加上了这个功能',
    PRESS + 280: '',
}
DESKTOP = [24240, 24453, 24581, 24670]
SIGN = [END - 165, END - 120, END - 50]


def landmarks(rows):
    def active(n):
        return next((line for a, b, line in rows if a <= n < b), '')

    assert all(active(n) == wanted for n, wanted in FOCUS.items())
    assert all('手机报路' not in line and '知识属于谁' not in line for _, _, line in rows)
    manifest = json.loads((NEWS / 'manifest.json').read_text())
    assert [JAN + n for n in manifest['argon_frames']] == [7669, 7851]
    groups = {
        'opening': [
            0,
            18,
            34,
            52,
            53,
            98,
            142,
            148,
            184,
            195,
            395,
            481,
            519,
            759,
            978,
            1125,
            1377,
            1433,
            JAN - 1,
            JAN,
        ],
        'argon': [*FOCUS, 8991],
        'token': [TOKEN + i for i in (-1, 0, 33, 65, 96, 117, 147, 163, 179, 180)],
        'math': MATH_FRAMES,
        'cast': [JAN + (x['start'] + x['stop']) // 2 for x in manifest['actors']],
        'performance': [
            9920,
            9921,
            TIDE - 1,
            TIDE,
            TIDE + 1240,
            ACTOR - 1,
            ACTOR,
            ACTOR + 41,
            ACTOR + 46,
            ACTOR + 54,
            ACTOR + 58,
            ACTOR + 72,
            STOP - 15,
            STOP,
            STOP + 1,
            STOP + 4,
            ACTOR + 167,
            ACTOR + 168,
            ACTOR + 212,
            PRESS - 1,
            PRESS,
        ],
        'ending': [
            PRESS + 10080,
            PRESS + 10197,
            PRESS + 10294,
            PRESS + 10400,
            PRESS + 10510,
            PRESS + 10720,
            PRESS + 10830,
            PRESS + 11068,
            PRESS + 11210,
            PRESS + 11460,
            MOON - 1,
            MOON,
            MOON + 90,
            MOON + 300,
            MOON + 478,
            MOON + 642,
            BLACK - 1,
            BLACK,
            BLACK + 66,
            BTS - 1,
            BTS,
            BTS + 60,
        ],
        'author': DESKTOP + SIGN + [END - 1],
    }
    for name in ['cues', 'poses']:
        with (WORDS / (name + '.csv')).open(encoding='utf-8-sig') as f:
            for entry in csv.DictReader(f):
                n = int(entry['actual_frame'])
                assert int(entry['in']) <= n < int(entry['out_exclusive'])
                groups.setdefault('words', []).append(TIDE + n)
    for row in check_human():
        n = PRESS + (int(row[2]) + int(row[3])) // 2
        groups.setdefault('human', []).append(n)
        assert active(n) == row[9], (n, row, active(n))
    for take, local, action, full, sample, full_sample, event in table(THREE.parent / 'cue.csv'):
        start = 0 if take == 'opening' else ACTOR
        assert start + int(local) == int(full) and int(full_sample) == int(
            full
        ) * STEP == start * STEP + int(sample)
    prev = 0
    for name, a, b, _, start, end, tc, src, _ in table(CREDITS / 'cuts.csv'):
        assert prev == int(a) < int(b) and (MOON + int(a), MOON + int(b), stamp(MOON + int(a))) == (
            int(start),
            int(end),
            tc,
        )
        groups.setdefault('credits', []).append((int(start) + int(end)) // 2)
        prev = int(b)
    assert MOON + prev == END
    groups['subs'] = [(a + b) // 2 for a, b, _ in rows]
    with (OUT / 'same-frame.csv').open('w', newline='', encoding='utf-8-sig') as stream:
        w = csv.writer(stream)
        w.writerow(['组', '帧', '实帧时间', '同帧字幕'])
        for name, marks in groups.items():
            for n in marks:
                w.writerow([name, n, stamp(n), active(n)])
    return groups


def decode(path, width):
    v, a = probe(path)['streams']
    assert v['color_transfer'] == v['color_primaries'] == 'bt709'
    assert (v['width'], v['height'], v['pix_fmt'], v['codec_name'], v['color_space']) == (
        width,
        width * 9 // 16,
        'yuv420p',
        'h264',
        'bt709',
    )
    assert v['avg_frame_rate'] == v['r_frame_rate'] == '30/1' and int(v['nb_frames']) == END
    assert a['codec_name'] == 'aac' and (int(a['duration_ts']), a['channels'], int(a['sample_rate'])) == (
        END * STEP,
        2,
        RATE,
    )
    assert all(float(t['start_time']) == 0 and float(t['duration']) == END / 30 for t in [v, a])
    if width == 1280:
        assert path.stat().st_size < 50000000
    with render_lock():
        log = (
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
    assert log[-1] == 'progress=end' and f'frame={END}' in log, log[-10:]
    print(path.name, 'decoded', END, flush=True)
    return dict(
        frames=END,
        samples=END * STEP,
        seconds=END / 30,
        width=width,
        bytes=path.stat().st_size,
        sha256=sha(path),
    )


def sample(path, marks, captions=False):
    nums = sorted(set(marks))
    terms = [f'eq(n,{n})' for n in nums]
    expr = '+'.join('(' + '+'.join(terms[i : i + 16]) + ')' for i in range(0, len(terms), 16))
    style = "force_style='FontName=Noto Sans CJK SC,FontSize=18'"
    sub = f"subtitles={path.with_suffix('.srt')}:{style}," if captions else ''
    with render_lock():
        raw = ff(
            '-threads',
            '3',
            '-i',
            path,
            '-an',
            '-vf',
            f"select='{expr}',{sub}scale=480:270:flags=lanczos",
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
    assert len(raw) == len(nums) * stride, (len(raw), len(nums))
    return {
        n: Image.frombytes('RGB', (480, 270), raw[j * stride : (j + 1) * stride])
        for j, n in enumerate(nums)
    }


def error(a, b):
    return round(float(abs(np.asarray(a, dtype=np.int16) - np.asarray(b)).mean()), 4)


def direct_copies(master):
    # Compare the decoded YUV planes to ignore MP4 headers added at IDRs.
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

    copied = {}
    for path, start, count in [
        (THREE / 'opening.mp4', 0, 53),
        (THREE / 'climax.mp4', ACTOR, 168),
        (RIVER / 'jiangyue.mp4', MOON, 480),
        (CREDITS / 'shore-parts/orca.mp4', MOON + 960, 510),
        (CREDITS / 'shore-parts/author.mp4', MOON + 5100, 300),
    ]:
        source = digest(path, 0, count)
        assert source == digest(master, start, count), (path, start)
        copied[path.name] = dict(start=start, frames=count, decoded_yuv=source)
    return copied


def details(path, label):
    screen = Image.open(SCREEN).convert('RGB')
    for box in [(5, 553, 265, 740), (6, 784, 265, 821)]:
        screen.paste('#272727', box)
    assert error(screen, Image.open(CREDITS / 'orca-safe.png')) == 0
    diffs = {}
    for n in (
        DESKTOP
        + SIGN
        + list(FOCUS)
        + [TOKEN + 117, TOKEN + 147, ACTOR + 212, ACTOR + 41, ACTOR + 54, ACTOR + 167, MOON + 460]
    ):
        with render_lock():
            image = frame(path, n, 1920)
        image.save(OUT / f'{label}-{n}.png')
        if n in DESKTOP:
            diff = error(image.crop((306, 40, 1614, 945)), screen)
            assert diff < 12, (label, n, diff)
            diffs[n] = diff
        if n == END - 120:
            cursor = image.crop((1525, 633, 1595, 712))
        if n == END - 50:
            diffs['cursor'] = error(cursor, image.crop((1525, 633, 1595, 712)))
            assert diffs['cursor'] < 10, diffs
    return diffs


def compare(master, review):
    diff = {}
    for at, s in segments():
        for n, local in [(at, s.first), (at + s.frames - 1, s.stop - 1)]:
            with render_lock():
                ref = frame(s.src, local, effect=s.effect)
            d = error(ref, master[n])
            r = error(master[n], review[n])
            assert d < 6 and r < 18, (n, d, r)
            diff[n] = [d, r]
    for n in list(FOCUS) + [MOON, MOON + 90, MOON + 300, MOON + 478]:
        path, origin = (
            (NEWS / 'news.mp4', JAN)
            if n < TIDE
            else ((HUMAN / 'master.mp4', PRESS) if n < MOON else (RIVER / 'jiangyue.mp4', MOON))
        )
        with render_lock():
            ref = frame(path, n - origin)
        d = error(ref, master[n])
        r = error(ref, review[n])
        diff[n] = [d, r]
        assert d < 6 and r < 14, (n, d, r)
    for n in [TOKEN + 117, TOKEN + 147]:
        with render_lock():
            ref = frame(PATCH / 'meme.mp4', n - TOKEN)
        diff[n] = [error(ref, master[n]), error(ref, review[n])]
        assert diff[n][0] < 6 and diff[n][1] < 14, (n, diff[n])
    return diff


def run():
    verify_inputs()
    entry = json.loads((OUT / 'entry.json').read_text())
    assert (
        Path(entry['picture']) == HERE / 'picture.py'
        and Path(entry['titles']) == HERE / 'titles.py'
        and entry['news'] == sha(NEWS / 'manifest.json')
    )
    files = [OUT / MASTER, OUT / REVIEW]
    subs = [p.with_suffix('.srt') for p in files]
    assert subs[0].read_bytes() == subs[1].read_bytes()
    rows = list(srt(subs[0]))
    groups = landmarks(rows)
    report = {
        'entry': entry,
        'cues': len(rows),
        'max_cps': max(30 * length(line) / (b - a) for a, b, line in rows),
        'groups': groups,
    }
    edges = [n for a, s in segments() for n in (a, a + s.frames - 1)]
    marks = sum(groups.values(), []) + edges + list(range(BLACK, BLACK + 30))
    films = []
    for path, label, width in zip(files, ['master', 'review'], [1920, 1280]):
        report[label] = decode(path, width)
        report[label]['screen_error'] = details(path, label)
        images = sample(path, marks)
        assert all(max(e[1] for e in images[n].getextrema()) <= 3 for n in range(BLACK, BLACK + 30))
        sheet(OUT / (label + '-joins.jpg'), edges, images, 4)
        for name in ['argon', 'author', 'ending', 'performance', 'opening', 'token']:
            sheet(OUT / (label + '-' + name + '.jpg'), groups[name], images, 3 if name == 'argon' else 4)
        films.append(images)
    report['source_errors'] = compare(*films)
    report['direct_copies'] = direct_copies(files[0])
    captions = sample(files[1], marks, True)
    for n in [53, 98, 142, 148, 184, TOKEN + 117, *DESKTOP, *SIGN]:
        assert error(captions[n], films[1][n]) == 0, n
    for n in groups['subs']:
        assert error(captions[n], films[1][n]) > 0.01, n
    for name, frames in groups.items():
        for j in range(0, len(frames), 24):
            sheet(OUT / f'phone-{name}-{j//24+1}.jpg', frames[j : j + 24], captions, 3)
    (OUT / 'audit.json').write_text(json.dumps(report, indent=2, ensure_ascii=False))
    (OUT / 'SHA256SUMS').write_text(''.join(f'{sha(p)}  {p.name}\n' for p in files + subs))


if __name__ == '__main__':
    run()
