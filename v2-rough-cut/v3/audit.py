"""Measure both MP4s, verify the edit against the stems and print the actual join frames."""

import fcntl
import json
import subprocess as sp
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.signal import correlate

import cues
from build import (
    BACKING,
    CHAPTERS,
    COFFEE,
    CREDITS,
    CUTS,
    DYLAN,
    END,
    FULL,
    HUMAN,
    JAN,
    LOCK,
    MASTER,
    MOON,
    OUT,
    PAPER,
    PERFORMANCE,
    RATE,
    REVIEW,
    STARTS,
    STEP,
    TIDE,
    TOOLS,
    ZITHER,
    ff,
    probe,
    read,
    sha,
    soundtrack,
    verify_inputs,
)

BLACK = FULL + 2070
BTS = FULL + 2100
LOOPS = [COFFEE + n for n in (5367, 5427, 8214, 8274)]
EDGES = [
    TOOLS,
    JAN,
    JAN + 180,
    5814,
    5994,
    TIDE - 269,
    TIDE,
    TIDE + 1408,
    TIDE + 1423,
    TIDE + 1424,
    COFFEE,
    FULL,
    COFFEE + 12510,
    MOON,
    FULL + 1890,
    BLACK,
    BTS,
    FULL + 3270,
    FULL + 5409,
    FULL + 6936,
    FULL + 7671,
    FULL + 8053,
]
SCENES = [
    0,
    96,
    255,
    757,
    819,
    978,
    1125,
    1188,
    1995,
    3710,
    5990,
    9570,
    9710,
    9850,
    9939,
    9998,
    10053,
    10111,
    10149,
    10201,
    10655,
    11035,
    11585,
    11638,
    11825,
    12700,
    16390,
    18720,
    19800,
    20760,
    FULL + 80,
    FULL + 235,
    FULL + 458,
    FULL + 628,
    FULL + 901,
    FULL + 1290,
    FULL + 1450,
    FULL + 1730,
    FULL + 1840,
    FULL + 1985,
    FULL + 2039,
    FULL + 2085,
    FULL + 2140,
    FULL + 3620,
    FULL + 4980,
    FULL + 6340,
    FULL + 6780,
    FULL + 7380,
    FULL + 7800,
    FULL + 8160,
    FULL + 8360,
    END - 1,
]


def db(data):
    rms = np.sqrt(np.mean(np.square(data, dtype=np.float64)))
    return round(float(20 * np.log10(rms)), 3) if rms else None


def alignment(output, source):
    # Compare a window on the left channel with +/- 1024 samples of search range.
    a = output[:, 0].astype(float)
    b = source[:, 0].astype(float)
    assert len(a) == len(b) and len(a) > 2048
    corr = correlate(a, b[1024:-1024], mode='valid', method='fft')
    return {'lag': int(corr.argmax()) - 1024, 'r': round(float(np.corrcoef(a, b)[0, 1]), 6)}


def decoded(path, dst):
    ff('-threads', '1', '-i', path, '-map', '0:a:0', '-ac', '2', '-ar', str(RATE), '-f', 'f32le', dst)
    return np.memmap(dst, mode='r', dtype='<f4').reshape(-1, 2)


def sources(bus, tmp):
    dylan = decoded(DYLAN, tmp / 'original')
    backing = decoded(BACKING, tmp / 'backing')
    chair = decoded(PERFORMANCE, tmp / 'chair')
    zither = decoded(ZITHER, tmp / 'zither')
    report = {}
    for name, track, windows in [
        (
            'original',
            dylan,
            [
                (23, 23),
                (25.4, 25.4),
                (32.6, 32.6),
                (37, 37),
                (39.6, 39.6),
                (63.3, 63.3),
                (66.5, 66.5),
                (69.3, 69.3),
                (139, 139),
                (185, 185),
                (200.5, 0.7),
                (235, 35.2),
                (332, 132.2),
                (337.7, 137.9),
                (339, 139.2),
                (350, 150.2),
                (383, 183.2),
            ],
        ),
        (
            'backing',
            backing,
            [(393, 0.3), (568.6, 175.9), (571.6, 84), (663.5, 175.9), (666.5, 84), (771.2, 0.5), (800, 29.3)],
        ),
        ('chair', chair, [(TIDE / 30 + 47.45, 3.45), (TIDE / 30 + 49.2, 5.2)]),
        ('zither', zither, [(840.7, 4.15), (879.7, 43.15), (951, 114.45), (1049, 212.45)]),
    ]:
        report[name] = {}
        for at, pos in windows:
            a, b = round(at * RATE), round(pos * RATE)
            value = alignment(bus[a : a + 24000], track[b : b + 24000])
            assert value['lag'] == 0, (name, at, value)
            report[name][str(at)] = dict(source_seconds=pos, **value)
    solo = read(PAPER / 'foley.wav')[(5814 - JAN) * STEP : (5994 - JAN) * STEP]
    report['july_foley_max_delta'] = float(abs(bus[5814 * STEP : 5994 * STEP] - solo).max())
    assert report['july_foley_max_delta'] < 0.00001
    # From the exact cutoff, only the supplied performance goes through the Words limiter.
    tail = chair[103 * STEP : 240 * STEP]
    expected = 0.835 * np.tanh(1.42 * 0.89 * tail) * 10 ** (-0.4 / 20)
    report['chair_max_delta'] = float(abs(bus[(TIDE + 1423) * STEP : COFFEE * STEP] - expected).max())
    assert report['chair_max_delta'] < 0.00001
    # Verify both two-second overlaps using the gain envelope in coffee/mix.py.
    music = read(HUMAN / 'chapter-music.wav')
    fade = np.linspace(0, np.pi / 2, 2 * RATE)[:, None]
    overlap = backing[1769 * 4800 : 1789 * 4800] * np.cos(fade) + backing[82 * RATE : 84 * RATE] * np.sin(
        fade
    )
    report['loop_max_error'] = []
    for start in (5367, 8214):
        samples = music[start * STEP : (start + 60) * STEP]
        # The backing gain rises linearly between 42 and 373 seconds.
        time = (start * STEP + np.arange(len(samples))) / RATE
        gain = np.interp(time, [42, 373], [0.25, 0.26])
        residual = abs(samples - gain[:, None] * overlap).max()
        report['loop_max_error'].append(float(residual))
        assert residual < 0.00001
    assert not music[: 60 * STEP].any() and not music[12360 * STEP :].any()
    ending = read(CREDITS / 'reference/ending-music.wav')
    score = read(CREDITS / 'full-music.wav')
    assert np.array_equal(score[1350 * STEP : 2100 * STEP], ending[420 * STEP : 1170 * STEP])
    assert not score[2070 * STEP : 2100 * STEP].any()
    assert np.array_equal(music[11400 * STEP :], score[: 1350 * STEP])
    assert np.array_equal(
        bus[BLACK * STEP : BTS * STEP], read(CREDITS / 'full-foley.wav')[2070 * STEP : 2100 * STEP]
    )
    report['river_only_dBFS'] = db(bus[BLACK * STEP : BTS * STEP])
    report['join_max_abs_step'] = {
        n: float(abs(bus[n * STEP] - bus[n * STEP - 1]).max()) for n in EDGES + LOOPS
    }
    report['seat_frame_dBFS'] = {
        n: db(bus[n * STEP : (n + 1) * STEP]) for n in (TIDE + 1408, TIDE + 1423, TIDE + 1424)
    }
    return report


def validate(movie, width, bus, tmp):
    path = OUT / movie
    meta = probe(path)
    video, audio = meta['streams'][:2]
    assert video['codec_name'] == 'h264' and video['pix_fmt'] == 'yuv420p'
    assert (video['width'], video['height']) == (width, width * 9 // 16)
    assert video['avg_frame_rate'] == video['r_frame_rate'] == '30/1'
    assert int(video['nb_frames']) == END and len(meta['chapters']) == len(CHAPTERS)
    for chapter, (start, title) in zip(meta['chapters'], CHAPTERS):
        assert round(float(chapter['start_time']) * 30) == start and chapter['tags']['title'] == title
    assert (audio['codec_name'], int(audio['sample_rate']), audio['channels']) == ('aac', RATE, 2)
    assert int(audio['duration_ts']) == END * STEP
    assert all(
        float(st['start_time']) == 0 and abs(float(st['duration']) - END / 30) < 0.000001
        for st in [video, audio]
    )
    if movie == REVIEW:
        assert path.stat().st_size < 50_000_000
    progress = (
        ff(
            '-threads',
            '2',
            '-i',
            path,
            '-map',
            '0:v:0',
            '-map',
            '0:a:0',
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
    assert progress[-1] == 'progress=end' and f'frame={END}' in progress
    audio_data = decoded(path, tmp / (movie + '.pcm'))
    assert 0 <= len(audio_data) - len(bus) < 1024
    metrics = {}
    for frame in sorted(EDGES + LOOPS + [957, 1125, 1188, 1995, COFFEE + 60, COFFEE + 12360, END - 90]):
        window = slice(frame * STEP - 12000, frame * STEP + 12000)
        metrics[frame] = alignment(audio_data[window], bus[window])
        assert metrics[frame]['lag'] == 0 and metrics[frame]['r'] > 0.95, (frame, metrics[frame])
    meter = sp.run(
        [
            'ffmpeg',
            '-hide_banner',
            '-nostats',
            '-xerror',
            '-threads',
            '1',
            '-i',
            path,
            '-map',
            '0:a:0',
            '-filter_threads',
            '1',
            '-af',
            'ebur128=peak=true:framelog=verbose',
            '-f',
            'null',
            '-',
        ],
        check=True,
        text=True,
        capture_output=True,
    )
    summary = meter.stderr.split('Summary:')[-1].split('[out#')[0].strip()
    meta.update(
        bytes=path.stat().st_size,
        sha256=sha(path),
        decoded_frames=END,
        decoded_padding=len(audio_data) - len(bus),
        ebur128=summary,
        pcm_alignment=metrics,
    )
    path.with_suffix('.json').write_text(json.dumps(meta, ensure_ascii=False, indent=2))
    print(
        movie,
        meta['bytes'],
        min(v['r'] for v in metrics.values()),
        {k: v for k, v in metrics.items() if v['lag']},
        summary,
        flush=True,
    )


def sheets():
    joins = [n for edge in EDGES for n in (edge - 1, edge)]
    frames = sorted(set(joins + SCENES + list(range(BLACK, BTS))))
    width, height = 480, 270
    # Group the adjacent pairs and the complete black second to limit FFmpeg expression depth.
    intervals = []
    for n in frames:
        if intervals and intervals[-1][1] == n - 1:
            intervals[-1][1] = n
        else:
            intervals.append([n, n])
    select = '+'.join(f'between(n,{a},{b})' for a, b in intervals)
    raw = ff(
        '-threads',
        '2',
        '-i',
        OUT / MASTER,
        '-an',
        '-vf',
        f"select='{select}',scale={width}:{height}:flags=lanczos",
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
    stride = width * height * 3
    assert len(raw) == stride * len(frames)
    tiles = {
        n: Image.frombytes('RGB', (width, height), raw[i * stride : (i + 1) * stride])
        for i, n in enumerate(frames)
    }
    assert all(max(x[1] for x in tiles[n].getextrema()) <= 2 for n in range(BLACK, BTS))
    errors = {}
    for start, (src, first, stop, *_) in zip(STARTS, CUTS):
        for local in (first, stop - 1):
            actual = start + local - first
            source = ff(
                '-threads',
                '1',
                '-ss',
                f'{local/30:.9f}',
                '-i',
                src,
                '-an',
                '-frames:v',
                '1',
                '-vf',
                f'scale={width}:{height}:flags=lanczos',
                '-threads',
                '1',
                '-pix_fmt',
                'rgb24',
                '-f',
                'rawvideo',
                '-',
            )
            pixels = np.frombuffer(source, np.uint8).reshape(height, width, 3)
            diff = abs(pixels - np.asarray(tiles[actual], dtype=np.int16)).mean()
            assert diff < 5, (src, local, diff)
            errors[actual] = dict(source=src.name, frame=local, rgb_mae=round(float(diff), 4))
    (OUT / 'joins.json').write_text(json.dumps(errors, indent=2))
    font = ImageFont.truetype('/usr/share/fonts/noto-cjk/NotoSansCJK-Regular.ttc', 19)
    for name, order in [('joins', joins), ('overview', SCENES)]:
        sheet = Image.new('RGB', (4 * (width + 8), (len(order) + 3) // 4 * (height + 42)), '#101922')
        draw = ImageDraw.Draw(sheet)
        for i, n in enumerate(order):
            x, y = i % 4 * (width + 8) + 4, i // 4 * (height + 42) + 4
            sheet.paste(tiles[n], (x, y))
            draw.text((x + 6, y + height), f'{cues.stamp(n)}     f{n}', font=font, fill='#ffdb99')
        sheet.save(OUT / (name + '.jpg'), quality=95)
        sheet.thumbnail((1000, 2100))
        sheet.save(OUT / (name + '-small.jpg'), quality=88)


if __name__ == '__main__':
    with open(LOCK, 'a') as lock, tempfile.TemporaryDirectory(dir=OUT) as work:
        fcntl.flock(lock, fcntl.LOCK_EX)
        verify_inputs()
        cues.export()
        tmp = Path(work)
        soundtrack(tmp / 'mix')
        bus = np.memmap(tmp / 'mix', mode='r', dtype='<f4').reshape(-1, 2)
        info = sources(bus, tmp)
        (OUT / 'audio.json').write_text(json.dumps(info, indent=2))
        print('PCM verified', flush=True)
        validate(MASTER, 1920, bus, tmp)
        validate(REVIEW, 1280, bus, tmp)
        sheets()
