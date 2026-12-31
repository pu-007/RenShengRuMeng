"""Check released SRTs, local song alignment and phone-size caption placement."""

import fcntl
import json
import subprocess

import numpy as np
from PIL import Image, ImageDraw
from scipy.signal import correlate

from build import BASE, EDIT, ROOT, compile_track, require, sha256, stamp, table
from v8.subtitles.review import probe, sample

OUT = ROOT / 'out'
DELIVERY = EDIT / 'v10/out'
HUMAN = EDIT.parent / 'v2-human/v10/human/out/human.mp4'
BEGIN, END = 24299, 25306
STEP = 1600
MARKS = [24299, 24389, 24479, 24543, 24586, 24640, 24658, 24666, 24710,
         24755, 24791, 24815, 24854, 24941, 25080, 25130, 25172, 25199,
         25306, 25559, 25667, 25919]


def audio_window(path, start, count):
    with open('/tmp/rsrm-121-render.lock', 'a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        raw = subprocess.check_output([
            'ffmpeg', '-v', 'error', '-ss', f'{start / 48000:.9f}', '-i', path,
            '-vn', '-af', f'atrim=end_sample={count}', '-ac', '1', '-ar', '48000',
            '-f', 'f32le', '-'])
    require(len(raw) == count * 4, path)
    return np.frombuffer(raw, dtype='<f4')


def sync(signal, reference, frame):
    # Centre a short window inside the phrase. Report offsets in 48 kHz samples.
    start = (frame - BEGIN) * STEP
    window = slice(start, start + 24000)
    x, y = signal[window], reference[window]
    corr = correlate(x, y, mode='same', method='fft') / (np.linalg.norm(x) * np.linalg.norm(y))
    peak = int(np.argmax(corr))
    return peak - len(corr) // 2, round(float(corr[peak]), 5)


def check_audio(movies, rows):
    count = (END - BEGIN) * STEP
    mix = np.memmap(EDIT / 'v10/work/mix.f32', mode='r', dtype='<f4').reshape(-1, 2)
    reference = mix[BEGIN * STEP:END * STEP].mean(1)
    offset = (BEGIN - 22949) * STEP
    stem = audio_window(EDIT / 'v8/work/张震岳-很难.wav', 4905600 + offset, count)
    score = audio_window(DELIVERY / 'hard-score.wav', offset, count)
    checks = [('stem-score', stem, score), ('score-mix', score, reference)]
    for path in movies:
        checks.append((path.stem, audio_window(path, BEGIN * STEP, count), reference))
    preview = DELIVERY / 'birds-preview.mp4'
    checks.append((preview.stem, audio_window(preview, 0, count), reference))
    for name, track, target in checks:
        tests = [sync(track, target, int(row['in']) + 9) for row in rows]
        print(name, tests, flush=True)
        # The isolated voice accounts for only part of the full mix.
        threshold = 0.1 if name == 'stem-score' else 0.9
        require(all(abs(lag) <= 1 and r > threshold for lag, r in tests), name)
    levels = 10 * np.log10(np.mean(stem.reshape(-1, STEP) ** 2, axis=1) + 1e-12)
    print('Vocal stem after last caption, peak frame RMS dBFS',
          round(float(levels[int(rows[-1]['out_exclusive']) - BEGIN:].max()), 2))


def sheet(path, name, subtitle, offset=0):
    board = Image.new('RGB', (390 * 3, 240 * ((len(MARKS) + 2) // 3)), '#171717')
    draw = ImageDraw.Draw(board)
    visible = [n for n in MARKS if n < offset + 13770 or not offset]
    for i in range(0, len(visible), 6):
        group = visible[i:i + 6]
        frames = sample(path, group[0], group, subtitle, source_frame=group[0] - offset)
        for j, (n, pic) in enumerate(zip(group, frames, strict=True), i):
            x, y = (j % 3) * 390, (j // 3) * 240
            board.paste(pic, (x, y))
            draw.text((x + 6, y + 221), f'{name}   f{n}   {stamp(n)}', font_size=13)
    board.save(OUT / (name + '.jpg'), quality=96, subsampling=0)


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    srt, timing = compile_track()
    require(srt.encode() == (ROOT / 'film.srt').read_bytes(), 'film.srt')
    require(timing.encode() == (ROOT / 'timing.csv').read_bytes(), 'timing.csv')
    rows = table(ROOT / 'timing.csv')
    require(json.loads((DELIVERY / 'birds-preview.json').read_text())['captions'] ==
            sha256(srt.encode()).hexdigest(), 'preview')
    movies = [DELIVERY / '人生如梦-V10-1080p.mp4', DELIVERY / '人生如梦-V10.mp4']
    for path in movies:
        subtitle = path.with_suffix('.srt')
        require(subtitle.read_bytes() == srt.encode(), path)
        stream = probe(path, 'stream=codec_type,avg_frame_rate,nb_frames,start_time')['streams'][0]
        require(stream['codec_type'] == 'video' and stream['avg_frame_rate'] == '30/1'
                and int(stream['nb_frames']) == 28919 and float(stream['start_time']) == 0, path)
        packets = probe(subtitle, 'packet=pts,duration')['packets']
        require(len(packets) == 70 + len(rows), path)
        for row in rows:
            pkt = packets[int(row['id']) - 1]
            start = int(pkt['pts'])
            end = start + int(pkt['duration'])
            require(round(start * .03) == int(row['in']) and
                    round(end * .03) == int(row['out_exclusive']), row)
    check_audio(movies, rows)
    sheet(BASE / '人生如梦-V9-1080p.mp4', 'V9-B', ROOT / 'film.srt')
    sheet(HUMAN, 'V10-human', ROOT / 'film.srt', 12149)
    for path, name in zip(movies, ['V10-1080p', 'V10-720p'], strict=True):
        sheet(path, name, path.with_suffix('.srt'))
    print('PASS', sha256(srt.encode()).hexdigest())
