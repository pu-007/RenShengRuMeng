"""Merge the supplied lyric cues into the approved V9 B sidecar at 30 fps."""

import argparse
from hashlib import sha256
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
BASE = ROOT.parents[1] / 'v8/subtitles'
APPROVED = '411e176f35bd06dda7f5c78175600cd27c721773bc1225c0aea8514cc86c2342'
SUPPLIED = '谁不希望像飞鸟一样自由自在，谁不希望啊，只是很难'

sys.path.insert(0, str(ROOT.parents[1]))
from v8.subtitles.build import FPS, csv_text, require, stamp, table, width


def compile_track():
    base = (BASE / 'film.srt').read_bytes()
    require(sha256(base).hexdigest() == APPROVED, 'V9 B SRT')
    old = base.decode().strip().split('\n\n')
    require(len(old) == 70 and old[-1].startswith('70\n00:15:36,700'), 'V9 B credits')
    rows = table(ROOT / 'lyrics.tsv', '\t')
    require(''.join(row['text'] for row in rows) == SUPPLIED.replace('，', ''), 'Supplied text')
    blocks = old[:-1]
    timings = [['id', 'in', 'out_exclusive', 'start', 'stop', 'human_in', 'human_stop',
                'source_start_s', 'source_stop_s', 'duration_s', 'cps', 'text']]
    previous = 24299
    for row in rows:
        a, b = int(row['in']), int(row['out_exclusive'])
        text = row['text']
        size = width(text)
        seconds = (b - a) / FPS
        require(previous + 3 <= a and a + 54 <= b <= 25199, row)
        require(0 < size <= 18 and size / seconds <= 6 and len(text.splitlines()) == 1, row)
        number = len(blocks) + 1
        blocks.append(f'{number}\n{stamp(a)} --> {stamp(b)}\n{text}')
        timings.append([number, a, b, stamp(a), stamp(b), a - 12149, b - 12149,
                        f'{102.2 + (a - 22949) / FPS:.3f}', f'{102.2 + (b - 22949) / FPS:.3f}',
                        f'{seconds:.3f}', f'{size / seconds:.3f}', text])
        previous = b
    credits = old[-1].split('\n', 1)[1]
    blocks.append(f'{len(blocks) + 1}\n{credits}')
    return '\n\n'.join(blocks) + '\n', csv_text(timings)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    film, timings = compile_track()
    for name, data in [('film.srt', film), ('timing.csv', timings)]:
        path = ROOT / name
        if args.check:
            require(path.read_bytes() == data.encode(), name)
        else:
            path.write_text(data, encoding='utf-8')
    print(sha256(film.encode()).hexdigest(), film.count(' --> '), 'cues')
