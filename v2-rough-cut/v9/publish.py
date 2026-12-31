"""Copy the approved V8 reels, splicing only at closed chapter boundaries."""

import itertools
import json
import sys
import tempfile
from pathlib import Path

from tracks import HERE, OUT, V8, WORK, ff, render_lock, sha

# isort: split
import release
from film import END, MASTER, REVIEW, STEP, TREES, probe, srt

release.WORK = WORK
FIRST = HERE / 'first'
NEWS = TREES / 'v3-paper/v3/paper/out/v9'
HUMAN = TREES / 'v2-human/v9/human/out'
CREDITS = TREES / 'v2-joins/v9/credits/out'
CHAPTERS = {
    'news': (2169, 10067, NEWS / 'news.mp4', [0, 2700, 5400, 7898]),
    'human': (
        12149,
        25919,
        HUMAN / 'human.mp4',
        [0, 1800, 3600, 5940, 7380, 9180, 10800, 12150, 13770],
    ),
    'credits': (25919, 28919, CREDITS / 'master.mp4', [0, 870, 2310, 3000]),
}
TITLES = {'master': '人生如梦-V9-1080p.mp4', 'review': '人生如梦-V9.mp4'}
ORIGINAL = {'master': V8 / 'out' / MASTER, 'review': V8 / 'out' / REVIEW}
SRT_HASH = '411e176f35bd06dda7f5c78175600cd27c721773bc1225c0aea8514cc86c2342'


def packet_hash(path):
    return (
        ff('-i', path, '-map', '0:a', '-c', 'copy', '-f', 'hash', '-hash', 'sha256', '-')
        .decode()
        .strip()
    )


def validate(path, frames, width):
    v = probe(path)['streams'][0]
    assert int(v['nb_frames']) == frames and v['width'] == width and v['height'] == width * 9 // 16, (
        path,
        v,
    )
    assert v['color_space'] == v['color_transfer'] == v['color_primaries'] == 'bt709'
    assert v['time_base'] == '1/30000' and v['r_frame_rate'] == '30/1' and v['pix_fmt'] == 'yuv420p'
    assert v['codec_name'] == 'h264' and v['has_b_frames'] == 2, (path, v)


def keep(label, a, b):
    source = ORIGINAL[label]
    path = WORK / f'{label}-{a}-{b}.mp4'
    if not path.exists():
        with render_lock():
            tmp = path.with_suffix('.part.mp4')
            ff(
                '-ss',
                f'{a / 30:.9f}',
                '-i',
                source,
                '-map',
                '0:v',
                '-an',
                '-c:v',
                'copy',
                '-frames:v',
                str(b - a),
                tmp,
            )
            validate(tmp, b - a, 1920 if label == 'master' else 1280)
            tmp.replace(path)
    return (path, b - a)


def revised(name):
    a, b, src, points = CHAPTERS[name]
    validate(src, b - a, 1920)
    master = [(src, b - a)]
    review = [
        (release.review_block(name, master, x, y - x), y - x) for x, y in itertools.pairwise(points)
    ]
    return {'master': master, 'review': review}


def draft(label):
    card = WORK / 'music.mp4'
    rows = [(card, 195)]
    if label == 'review':
        credits = release.CREDITS / 'shore-parts/credits.mp4'
        if not credits.exists():
            credits = release.CREDITS / 'parts/credits.mp4'
        rows = [(release.review_block('credits', [(card, 195), (credits, 195)], 0, 240), 240)]
    return [keep(label, 0, 28229), *rows, keep(label, 28229 + rows[0][1], END)]


def verify_base():
    status = json.loads((V8 / 'out/audit.json').read_text())
    for label, path in ORIGINAL.items():
        assert sha(path) == status[label]['sha256']
        assert sha(path.with_suffix('.srt')) == SRT_HASH
    clock = (V8 / 'out/timeline.csv').read_bytes()
    if not (OUT / 'timeline.csv').exists():
        (OUT / 'timeline.csv').write_bytes(clock)
    assert (OUT / 'timeline.csv').read_bytes() == clock


def verify_chapters():
    pinned = HERE / 'inputs.json'
    versions = {key: sha(path) for key, (_, _, path, _) in CHAPTERS.items()}
    if pinned.exists():
        assert versions == json.loads(pinned.read_text())['chapters']
    return versions


def publish(first=False):
    folder = FIRST if first else OUT
    folder.mkdir(exist_ok=True)
    verify_base()
    versions = {} if first else verify_chapters()
    change = {} if first else {key: revised(key) for key in CHAPTERS}
    reports = {}
    with tempfile.TemporaryDirectory(dir=WORK) as temp:
        tmp = Path(temp)
        for label, rate in [('master', '320k'), ('review', '96k')]:
            parts = (
                draft(label)
                if first
                else [
                    keep(label, 0, 2169),
                    *change['news'][label],
                    keep(label, 10067, 12149),
                    *change['human'][label],
                    *change['credits'][label],
                ]
            )
            path = tmp / TITLES[label]
            assert sum(n for _, n in parts) == END
            release.mux(parts, path, rate)
            validate(path, END, 1920 if label == 'master' else 1280)
            streams = probe(path)['streams']
            v, a = streams
            assert int(a['duration_ts']) == END * STEP
            assert label == 'master' or path.stat().st_size < 50_000_000
            path.with_suffix('.srt').write_bytes(ORIGINAL[label].with_suffix('.srt').read_bytes())
            assert len(list(srt(path.with_suffix('.srt')))) == 70
            reports[label] = {
                'file': path.name,
                'bytes': path.stat().st_size,
                'sha': sha(path),
                'video': v['bit_rate'],
                'audio': a['bit_rate'],
                'parts': [(str(src), n, sha(src)) for src, n in parts],
            }
            print(label, path.name, path.stat().st_size, flush=True)
        if not first:
            assert versions == verify_chapters(), 'Chapter changed while publishing'
        (tmp / 'delivery.json').write_text(json.dumps(reports, indent=2, ensure_ascii=False))
        for item in tmp.iterdir():
            item.replace(folder / item.name)


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] in CHAPTERS:
        revised(sys.argv[1])
    else:
        publish('first' in sys.argv)
