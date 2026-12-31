"""Check the edit, then sample each delivery with its actual external SRT."""

import argparse
import csv
import fcntl
import json
from pathlib import Path
import subprocess

from build import ROOT, FPS, require, stamp, table

WORKSPACES = ROOT.parents[2]
EDIT = WORKSPACES / 'v2-rough-cut/v8/out'
HUMAN = WORKSPACES / 'v2-human/v8/human/carriage/out'
NEWS = WORKSPACES / 'v3-paper/v3/paper/out/v8'
WORDS = WORKSPACES / 'v3-words/v3/words/out/v8'
CREDITS = WORKSPACES / 'v2-joins/v8/credits/out'
SIZE = (390, 220)


def check_windows(cues, timeline):
    require(timeline == table(EDIT / 'timeline.csv'), 'Timeline differs from editor')
    offsets = {row['chapter']: int(row['in']) for row in timeline}
    specs = [
        ('news', NEWS / 'events.csv', 'in', 'out', 'film_in', 'film_out', None),
        ('human', HUMAN / 'windows.csv', '章内入', '章内出不含', '全片入', '全片出不含', '镜头'),
        ('credits', CREDITS / 'cuts.csv', 'in', 'out_exclusive', 'film_in', 'film_out_exclusive', 'scene'),
    ]
    for name, path, first, last, absolute_in, absolute_out, key in specs:
        rows = table(ROOT / (name + '.tsv'), '	')
        for ours, theirs in zip(rows, table(path), strict=True):
            require(ours['in'] == theirs[first] and ours['out_exclusive'] == theirs[last], ours)
            require(offsets[name] + int(ours['in']) == int(theirs[absolute_in]), ours)
            require(offsets[name] + int(ours['out_exclusive']) == int(theirs[absolute_out]), ours)
            if key:
                require(ours['shot'] == theirs[key], ours)
        print(name, len(rows), 'windows')
    # The word clouds overlap. Keep the full Desktop citation and phone takeover clear.
    for name in ('words', 'questions'):
        rows = table(WORDS / (name + '.csv'))
        for row in rows:
            require(offsets[name] + int(row['start']) == int(row['full_start']), row)
            require(offsets[name] + int(row['end']) == int(row['full_end']), row)
        print(name, len(rows), 'layers')
    spans = [(int(r['in']), int(r['out_exclusive'])) for r in cues]
    empty = [(0, 465), (960, 1029), (7561, 8237), (10670, 10754), (11216, 12149),
             (18449, 18809), (18989, 19529), (24299, 28079), (28229, 28919)]
    for row in table(HUMAN / 'bridges.csv'):
        a = offsets['human'] + int(row['起帧'])
        b = offsets['human'] + int(row['止帧不含'])
        empty.append((a, b))
    for a, b in empty:
        require(all(stop <= a or start >= b for start, stop in spans), (a, b))
    print('Clear spans', empty)
    require(all(r['text'] == s['text'] and r['id'] == s['id'] and s['source']
                for r, s in zip(cues, table(ROOT / 'sources.csv'), strict=True)), 'Source table')
    packets = probe(ROOT / 'film.srt', 'packet=pts,duration,size')['packets']
    for packet, (a, b), cue in zip(packets, spans, cues, strict=True):
        ms = int(packet['pts'])
        require(round(ms * FPS / 1000) == a and round((ms + int(packet['duration'])) * FPS / 1000) == b,
                cue['id'])
        require(int(packet['size']) == len(cue['text'].encode()), cue['id'])
    print('SRT packets', len(packets), 'minimum gap', min(int(r['gap_frames']) for r in cues))


def probe(path, fields):
    return json.loads(subprocess.check_output([
        'ffprobe', '-v', 'error', '-show_entries', fields, '-of', 'json', path]))


def sample(path, start, marks, subtitle, source_frame=None):
    from PIL import Image
    # Reset the presentation time to the film clock before libass lays out the line.
    select = '+'.join(f'eq(n,{n - start})' for n in marks)
    vf = (f"settb=1/{FPS},setpts=N+{start},select='{select}',"
          f"subtitles={subtitle}:force_style='FontName=Noto Sans CJK SC,FontSize=18',"
          f"scale={SIZE[0]}:{SIZE[1]}:flags=lanczos")
    seek = start if source_frame is None else source_frame
    with open('/tmp/rsrm-121-render.lock', 'a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        raw = subprocess.check_output([
            'ffmpeg', '-nostdin', '-v', 'error', '-xerror', '-threads', '2', '-filter_threads', '1',
            '-ss', f'{seek / FPS:.9f}', '-i', path, '-an', '-vf', vf, '-frames:v', str(len(marks)),
            '-fps_mode', 'passthrough', '-threads', '1', '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-'])
    stride = SIZE[0] * SIZE[1] * 3
    require(len(raw) == stride * len(marks), (path, marks))
    return [Image.frombytes('RGB', SIZE, raw[i:i + stride]) for i in range(0, len(raw), stride)]


def review(path, timeline, cues):
    from PIL import Image, ImageDraw
    subtitle = path.with_suffix('.srt')
    require(subtitle.read_bytes() == (ROOT / 'film.srt').read_bytes(), subtitle)
    video = probe(path, 'stream=codec_type,nb_frames,avg_frame_rate,start_time')['streams']
    stream, = (s for s in video if s['codec_type'] == 'video')
    require(stream['avg_frame_rate'] == '30/1' and float(stream['start_time']) == 0
            and int(stream['nb_frames']) == int(timeline[-1]['out_exclusive']), stream)
    # Cue centres, plus the print, music, comedy and signature beats without captions.
    beats = [210, 270, 464, 960, 1125, 1134, 7575, 7757, 7867, 10712, 11216, 11250, 11431,
             11572, 11640, 15749, 16739, 18089, 18194, 18448, 18449, 18485, 18521,
             18580, 18628, 18629, 18712, 19080, 19230, 19350, 19470,
             19529, 22949, 23429, 24299, 25199, 25919, 26420, 28619, 28918]
    active = {(int(r['in']) + int(r['out_exclusive'])) // 2: r['id'] for r in cues}
    marks = sorted(set(beats) | set(active))
    count = 0
    folder = ROOT / 'out' / path.stem
    folder.mkdir(parents=True, exist_ok=True)
    with (folder / 'frames.csv').open('w', newline='') as log:
        writer = csv.writer(log)
        writer.writerow(['frame', 'time', 'cue', 'sheet', 'cell'])
        while marks:
            start = marks[0]
            batch = [n for n in marks if n < start + 900]
            pictures = sample(path, start, batch, subtitle)
            for n, pic in zip(batch, pictures, strict=True):
                current = next((r['id'] for r in cues if int(r['in']) <= n < int(r['out_exclusive'])), '')
                require(current == active.get(n, ''), n)
                name = f'phone-{count // 12 + 1:02}.jpg'
                cell = count % 12
                if cell == 0:
                    sheet = Image.new('RGB', (1170, 960), '#161616')
                    draw = ImageDraw.Draw(sheet)
                x, y = (cell % 3) * 390, (cell // 3) * 240
                sheet.paste(pic, (x, y))
                draw.text((x + 5, y + 221), f'f{n}   {stamp(n)}   {current}', font_size=13)
                count += 1
                writer.writerow([n, stamp(n), current, name, cell + 1])
                if cell == 11:
                    sheet.save(folder / name, quality=96, subsampling=0)
            del marks[:len(batch)]
        if count % 12:
            sheet.save(folder / name, quality=96, subsampling=0)
    print(path, count, 'frames', folder)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('movies', type=Path, nargs='*')
    args = parser.parse_args()
    timeline = table(ROOT / 'timeline.csv')
    cues = table(ROOT / 'reading.csv')
    check_windows(cues, timeline)
    for movie in args.movies:
        review(movie.resolve(), timeline, cues)
