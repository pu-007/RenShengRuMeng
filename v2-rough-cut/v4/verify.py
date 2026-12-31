"""Decode both releases, check PCM alignment and compare exact exported cut frames."""

import csv
import fcntl
import json
from pathlib import Path
import tempfile

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import assemble as edit
from assemble import (
    WORK,
    OUT,
    LOCK,
    HUMAN,
    CREDITS,
    JAN,
    BULLETIN,
    TIDE,
    PRESS,
    MOON,
    FULL,
    END,
    RATE,
    STEP,
    MASTER,
    REVIEW,
    credit,
    sha,
    read,
    ff,
    probe,
)
from subtitles import export, stamp, srt
from audit import decoded, alignment, db
from build import DYLAN, BACKING, PERFORMANCE, ZITHER

BLACK = FULL + 2070
BTS = FULL + 2100
MATH_FRAMES = [BULLETIN + i for i in (91, 229, 384, 525, 605, 690, 752, 815, 900)]
EDGES = [
    53,
    395,
    481,
    519,
    759,
    957,
    978,
    1125,
    1188,
    1377,
    1433,
    JAN,
    1995,
    2079,
    3831,
    3981,
    5814,
    5994,
    8691,
    8841,
    BULLETIN,
    BULLETIN + 570,
    BULLETIN + 656,
    BULLETIN + 724,
    BULLETIN + 777,
    BULLETIN + 930,
    TIDE,
    TIDE + 1320,
    TIDE + 1408,
    TIDE + 1423,
    TIDE + 1424,
    TIDE + 1477,
    PRESS,
    PRESS + 60,
    PRESS + 2430,
    PRESS + 3330,
    PRESS + 5367,
    PRESS + 5427,
    PRESS + 8160,
    PRESS + 8550,
    PRESS + 9510,
    PRESS + 9660,
    MOON,
    FULL + 1890,
    BLACK,
    BTS,
    credit(3270),
    credit(4035),
    credit(4473),
    credit(5193),
    credit(5409),
    credit(6936),
    credit(7671),
    credit(8053),
]


def source_checks(bus, tmp):
    info = {}
    dylan = decoded(DYLAN, tmp / 'song')
    backing = decoded(BACKING, tmp / 'backing')
    chair = decoded(PERFORMANCE, tmp / 'actor')
    zither = decoded(ZITHER, tmp / 'zither')
    for name, src, points in [
        ('opening', dylan, [(t, t) for t in [23, 25.4, 32.6, 37, 39.6, 63.3, 66.5, 69.3, 139, 185]]),
        (
            'repeat',
            dylan,
            [(t, t - 199.8) for t in [200.5, 235, 299.9, 305.2, 311, 321, 326, 332, 337.7, 339, 350, 383]],
        ),
        (
            'backing',
            backing,
            [
                (PRESS / 30 + t, p)
                for t, p in [
                    (2.3, 0.3),
                    (177.9, 175.9),
                    (180.9, 84),
                    (269, 172.1),
                    (285.5, 0.5),
                    (314.3, 29.3),
                ]
            ],
        ),
        ('seat', chair, [(TIDE / 30 + 47.45, 3.45), (TIDE / 30 + 49.2, 5.2)]),
        ('zither', zither, [(BTS / 30 + t, 4.15 + t) for t in (0, 39, 98, 135, 196)]),
    ]:
        info[name] = {}
        for at, orig in points:
            i, j = round(at * RATE), round(orig * RATE)
            result = alignment(bus[i : i + 24000], src[j : j + 24000])
            assert result['lag'] == 0, (name, at, result)
            info[name][at] = result
    music = read(HUMAN / 'chapter-music.wav')
    assert not music[: 60 * STEP].any() and not music[9510 * STEP :].any()
    sweep = np.linspace(0, np.pi / 2, 2 * RATE)[:, None]
    loop = backing[1769 * 4800 : 1789 * 4800] * np.cos(sweep) + backing[82 * RATE : 84 * RATE] * np.sin(
        sweep
    )
    time = (5367 * STEP + np.arange(2 * RATE)) / RATE
    gain = np.interp(time, [42, 278], [0.25, 0.26])
    info['loop_error'] = float(abs(music[5367 * STEP : 5427 * STEP] - gain[:, None] * loop).max())
    assert info['loop_error'] < 1e-5
    tail = chair[103 * STEP : 240 * STEP]
    expected = 0.835 * np.tanh(1.42 * 0.89 * tail) * 10 ** (-0.4 / 20)
    info['seat_error'] = float(abs(bus[(TIDE + 1423) * STEP : PRESS * STEP] - expected).max())
    assert info['seat_error'] < 1e-5
    river = read(CREDITS / 'full-foley.wav')[2070 * STEP : 2100 * STEP]
    assert np.array_equal(bus[BLACK * STEP : BTS * STEP], river)
    info['river_dBFS'] = db(river)
    score = read(CREDITS / 'full-music.wav')
    assert np.array_equal(music[8550 * STEP :], score[: 1350 * STEP])
    assert np.array_equal(
        score[1350 * STEP : 2100 * STEP],
        read(CREDITS / 'reference/ending-music.wav')[420 * STEP : 1170 * STEP],
    )
    info['jumps'] = {n: float(abs(bus[n * STEP] - bus[n * STEP - 1]).max()) for n in EDGES}
    return info


def decode(path, width, bus, tmp):
    video, audio = probe(path)['streams']
    assert (video['width'], video['height']) == (width, width * 9 // 16)
    assert video['avg_frame_rate'] == video['r_frame_rate'] == '30/1'
    assert video['codec_name'] == 'h264' and video['pix_fmt'] == 'yuv420p'
    assert int(video['nb_frames']) == END
    assert int(audio['duration_ts']) == END * STEP and int(audio['sample_rate']) == RATE
    assert audio['codec_name'] == 'aac' and audio['channels'] == 2
    assert all(
        float(s['start_time']) == 0 and abs(float(s['duration']) - END / 30) < 1e-6 for s in (video, audio)
    )
    if width == 1280:
        assert path.stat().st_size < 50_000_000
    progress = (
        ff(
            '-threads',
            '2',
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
    assert progress[-1] == 'progress=end' and f'frame={END}' in progress, progress[-12:]
    pcm = decoded(path, tmp / 'decoded')
    assert 0 <= len(pcm) - len(bus) < 1024
    stats = {}
    for n in EDGES + [END - 90]:
        w = slice(n * STEP - 12000, n * STEP + 12000)
        if abs(bus[w]).max() < 1e-7:
            assert abs(pcm[w]).max() < 1e-5
            continue
        r = alignment(pcm[w], bus[w])
        assert r['lag'] == 0 and r['r'] > 0.95, (n, r)
        stats[n] = r
    print(
        path.name,
        path.stat().st_size,
        'alignment',
        len(stats),
        min(v['r'] for v in stats.values()),
        flush=True,
    )
    return dict(
        sha256=sha(path),
        bytes=path.stat().st_size,
        frames=END,
        duration=video['duration'],
        samples=audio['duration_ts'],
        alignment=stats,
    )


def frame(path, n, width=480, effect=''):
    raw = ff(
        '-threads',
        '1',
        '-ss',
        f'{n/30:.9f}',
        '-i',
        path,
        '-an',
        '-frames:v',
        '1',
        '-vf',
        effect + f'scale={width}:{width*9//16}:flags=lanczos',
        '-threads',
        '1',
        '-pix_fmt',
        'rgb24',
        '-f',
        'rawvideo',
        '-',
    )
    return Image.frombytes('RGB', (width, width * 9 // 16), raw)


def sheet(dest, frames, images, cols=4):
    width, height = images[frames[0]].size
    result = Image.new('RGB', (width * cols, ((len(frames) + cols - 1) // cols) * (height + 30)), '#101922')
    pen = ImageDraw.Draw(result)
    font = ImageFont.truetype('/usr/share/fonts/noto-cjk/NotoSansCJK-Regular.ttc', 18)
    for j, n in enumerate(frames):
        x, y = j % cols * width, j // cols * (height + 30)
        result.paste(images[n], (x, y))
        pen.text((x + 6, y + height), f'{stamp(n)}   f{n}', font=font, fill='#ffdc90')
    result.save(dest, quality=94)


def appearance_checks(rows):
    manifest = json.loads((edit.PORTRAITS / 'manifest.json').read_text())
    colors = (edit.WORDS.parent / 'margins.hpp').read_text().lower()
    for model in ['claude', 'gpt', 'deepseek']:
        for color in manifest['palette'][model][:3]:
            assert color.lower().replace('#', '0x') in colors
    checks = []
    for cue in manifest['cues']:
        a, b = JAN + cue['in'], JAN + cue['out']
        captions = [line for x, y, _, line in rows if x < b and y > a]
        assert not captions or cue['y'] < 710, (cue, captions)
        checks.append([cue['topic'], cue['pose'], stamp(a), stamp(b), a, b, (a + b) // 2])
    assert len(checks) == 16
    with (edit.WORDS / 'twelve/cues.csv').open() as f:
        for row in csv.DictReader(f):
            a, b = TIDE + int(row['in']), TIDE + int(row['out_exclusive'])
            assert a == int(row['full_in']) and b == int(row['full_out_exclusive'])
            assert all(y <= a or x >= b for x, y, *_ in rows), row
            checks.append([row['word'], '词潮', stamp(a), stamp(b), a, b, TIDE + int(row['actual_frame'])])
    assert len(checks) == 28
    return checks


def subtitled(dest, checks, ada_frames):
    path = dest / REVIEW
    marks = (
        [row[-1] for row in checks]
        + MATH_FRAMES
        + ada_frames
        + [
            0,
            18,
            34,
            TIDE + 1320,
            TIDE + 1408,
            TIDE + 1423,
            TIDE + 1424,
            TIDE + 1477,
            TIDE + 1515,
            PRESS - 1,
            PRESS,
            PRESS + 8168,
            PRESS + 8957,
            PRESS + 9710,
            PRESS + 9810,
            MOON,
            MOON + 556,
            BTS + 78,
            credit(7850),
            END - 1,
        ]
    )
    tiles = {}
    for n in marks:
        vf = (
            f"setpts=PTS+{n}/30/TB,subtitles={path.with_suffix('.srt')}:"
            "force_style='FontName=Noto Sans CJK SC,FontSize=18',"
        )
        tiles[n] = frame(path, n, 640, vf)
    sheet(dest / 'caption-proof.jpg', marks, tiles, 3)


def frames(dest, extra):
    path = dest / MASTER
    joins = [n for i in EDGES for n in (i - 1, i)]
    cuts = []
    at = 0
    for shot in edit.shots():
        cuts.extend((at, at + shot.frames - 1))
        at += shot.frames
    actor = [0, 18, 26, 33, 34, 37, 49, 52]
    repeats = [TIDE + 1390 + n for n in actor]
    all_frames = sorted(set(actor + repeats + cuts + joins + MATH_FRAMES + list(range(BLACK, BTS)) + extra))
    groups = []
    for n in all_frames:
        if groups and groups[-1][1] + 1 == n:
            groups[-1][1] = n
        else:
            groups.append([n, n])
    # Bound FFmpeg expression depth even with hundreds of cut points.
    terms = [f'between(n,{a},{b})' for a, b in groups]
    expr = '+'.join('(' + '+'.join(terms[i : i + 16]) + ')' for i in range(0, len(terms), 16))
    raw = ff(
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
    assert len(raw) == len(all_frames) * stride
    images = {
        n: Image.frombytes('RGB', (480, 270), raw[j * stride : (j + 1) * stride])
        for j, n in enumerate(all_frames)
    }
    assert all(max(x[1] for x in images[n].getextrema()) <= 2 for n in range(BLACK, BTS))
    for opening, climax in zip(actor, repeats):
        error = np.asarray(images[opening], dtype=np.int16) - np.asarray(images[climax])
        assert abs(error).mean() < 6, (opening, climax)
    sheet(dest / 'performance.jpg', actor + repeats, images)
    sheet(dest / 'joins.jpg', [0, 18, 34] + joins + [END - 1], images)
    sheet(dest / 'math.jpg', MATH_FRAMES, images, 3)
    sheet(dest / 'models.jpg', extra, images, 3)
    diffs = {}
    at = 0
    for shot in edit.shots():
        probes = [(shot.first, at), (shot.stop - 1, at + shot.frames - 1)]
        if shot.length == 0:
            probes.extend(
                (shot.first + n - at, n) for n in extra + MATH_FRAMES if at <= n < at + shot.frames
            )
        for local, global_frame in probes:
            control = frame(shot.src, local, effect=shot.effect)
            err = float(abs(np.asarray(control, dtype=np.int16) - np.asarray(images[global_frame])).mean())
            diffs[global_frame] = (shot.src.name, local, round(err, 4))
            assert err < 6, (global_frame, local, err)
        at += shot.frames
    assert at == END
    return diffs


def verify():
    dest = OUT
    edit.verify()
    rows = export(dest)
    checks = appearance_checks(rows)
    words = [row[-1] for row in checks]
    ada_frames = [(a + b) // 2 for a, b, *_ in rows if PRESS + 2430 <= a < PRESS + 3330]
    assert len(ada_frames) == 5
    with tempfile.TemporaryDirectory(dir=WORK) as wd:
        tmp = Path(wd)
        edit.soundtrack(tmp / 'bus')
        bus = np.memmap(tmp / 'bus', mode='r', dtype='<f4').reshape(-1, 2)
        report = {
            'audio': source_checks(bus, tmp),
            'srt': len(rows),
            'math': [],
            'ada': [],
            'appearances': checks,
        }
        print('PCM checked', flush=True)
        emitted = list(srt((dest / REVIEW).with_suffix('.srt')))
        for chapter, marks in [('math', MATH_FRAMES), ('ada', ada_frames)]:
            for n in marks:
                a, b, text = next(row for row in emitted if row[0] <= n < row[1])
                report[chapter].append([n, stamp(a), stamp(b), text])
        with open(LOCK, 'a') as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            report['joins'] = frames(dest, words + ada_frames)
        with open(LOCK, 'a') as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            subtitled(dest, checks, ada_frames)
        print('Picture and caption checks passed', flush=True)
        for movie, width in [(MASTER, 1920), (REVIEW, 1280)]:
            with open(LOCK, 'a') as lock:
                fcntl.flock(lock, fcntl.LOCK_EX)
                report[movie] = decode(dest / movie, width, bus, tmp)
        (dest / 'audit.json').write_text(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    verify()
