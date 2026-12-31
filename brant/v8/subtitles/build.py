"""Export the UTF-8 sidecar for both V8 cuts. Frame ends are exclusive."""

import argparse
import csv
from io import StringIO
from pathlib import Path
import unicodedata

ROOT = Path(__file__).resolve().parent
FPS = 30
SILENT = {'opening', 'titles', 'climax', 'phone', 'questions'}
CHAPTERS = SILENT | {'montage', 'tools', 'news', 'words', 'human', 'credits'}
SILENT_SHOTS = {
    'human': {'carriage', 'course', 'marks', 'meme-token', 'pancake1', 'pancake2', 'pancake3',
              'artwork', 'idea', 'street', 'town', 'question', 'walk', 'view',
              'whale', 'leaf', 'ripple', 'brush'},
    'credits': {'river', 'poem', 'slate', 'orca', 'music', 'credits', 'author'},
    'words': {'desktop', 'night'},
    'tools': {'index'},
}


def stamp(frame):
    total_ms = (frame * 1000 + FPS // 2) // FPS
    minutes, millis = divmod(total_ms, 60_000)
    hours, minutes = divmod(minutes, 60)
    seconds, millis = divmod(millis, 1000)
    return f'{hours:02}:{minutes:02}:{seconds:02},{millis:03}'


def width(text):
    return sum(1 if unicodedata.east_asian_width(c) in 'WF' else 0.5
               for c in text if not c.isspace())


def table(path, delimiter=','):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream, delimiter=delimiter))


def csv_text(rows):
    out = StringIO()
    writer = csv.writer(out, lineterminator='\n')
    writer.writerows(rows)
    return out.getvalue()


def require(condition, label):
    if not condition:
        raise ValueError(label)


def compile_track(timeline):
    reading = [['id', 'chapter', 'shot', 'v6_frame', 'v6_time', 'shot_in', 'shot_out',
                'offset_in', 'offset_out', 'in', 'out_exclusive', 'start', 'stop',
                'seconds', 'width', 'cps', 'gap_frames', 'text', 'basis',
                'v7_frame', 'v7_time', 'local_in', 'local_out_exclusive']]
    sources = [['id', 'chapter', 'shot', 'start', 'text', 'basis', 'source']]
    blocks = []
    end = prev_stop = 0
    seen = set()
    for section in timeline:
        name = section['chapter']
        begin = int(section['in'])
        end_frame = int(section['out_exclusive'])
        require(name in CHAPTERS and name not in seen and end == begin < end_frame, section)
        seen.add(name)
        end = end_frame
        if name in SILENT:
            continue
        local_end = 0
        shots = set()
        for row in table(ROOT / f'{name}.tsv', '\t'):
            shot = row['shot']
            key = f'{name}/{shot}'
            first, last = int(row['in']), int(row['out_exclusive'])
            require(shot and shot not in shots and local_end == first < last, key)
            shots.add(shot)
            local_end = last
            text = row['text']
            if not text:
                require(not row['start'] and not row['stop'], key)
                continue
            a, b = int(row['start']), int(row['stop'])
            require(first <= a < b <= last, key)
            start, stop = begin + a, begin + b
            duration = (b - a) / FPS
            size = width(text)
            rate = size / duration
            gap = start - prev_stop
            require(text == text.strip() and len(text.splitlines()) == 1 and row['basis'], key)
            require(row['source'].strip() not in ('', '-'), key)
            require(0 < size <= 18 and rate <= 6 and duration >= 1.8 and gap >= 3,
                    f'{key}: {size=} {rate=:.2f} {duration=:.3f} {gap=}')
            require(shot not in SILENT_SHOTS.get(name, ()), key)
            number = len(blocks) + 1
            old = row['v6_frame']
            old_time = stamp(int(old)) if old else ''
            previous = row['v7_frame']
            previous_time = stamp(int(previous)) if previous else ''
            reading.append([number, name, shot, old, old_time, begin + first, begin + last,
                            a - first, b - first, start, stop, stamp(start), stamp(stop),
                            f'{duration:.3f}', size, f'{rate:.3f}', gap, text, row['basis'],
                            previous, previous_time, a, b])
            sources.append([number, name, shot, stamp(start), text, row['basis'], row['source']])
            blocks.append(f'{number}\n{stamp(start)} --> {stamp(stop)}\n{text}\n\n')
            prev_stop = stop
        require(begin + local_end == end, f'{name}: {local_end} != {end - begin}')
    require(seen == CHAPTERS, CHAPTERS - seen)
    return ''.join(blocks).rstrip() + '\n', reading, sources


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--timeline', type=Path, default=ROOT / 'timeline.csv')
    parser.add_argument('--check', action='store_true', help='compare bytes, do not write')
    args = parser.parse_args()
    timeline = table(args.timeline)
    srt, reading, sources = compile_track(timeline)
    outputs = {'film.srt': srt, 'reading.csv': csv_text(reading), 'sources.csv': csv_text(sources)}
    for filename, content in outputs.items():
        path = ROOT / filename
        if args.check:
            require(path.read_bytes() == content.encode(), f'outdated {path}')
        else:
            path.write_text(content, encoding='utf-8')
    print('frames', timeline[-1]['out_exclusive'], 'cues', len(reading) - 1,
          'min seconds', min(float(r[13]) for r in reading[1:]),
          'max width', max(r[14] for r in reading[1:]),
          'max cps', max(float(r[15]) for r in reading[1:]))


if __name__ == '__main__':
    main()
