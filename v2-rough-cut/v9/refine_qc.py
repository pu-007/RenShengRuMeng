"""Check the published files against the untouched V9 and revised news reel."""

import csv
import hashlib
import itertools
import json
import sys
from pathlib import Path

import av
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from tracks import ff, render_lock, sha

# isort: split
from film import END, STEP, decoded, frame, sheet, srt, stamp
from frames import glyphs, sample
from publish import packet_hash
from refine import (
    CACHE,
    DEST,
    MASTER,
    NEWS_START,
    ORIGINAL,
    OUT,
    REVIEW,
    SOURCE,
    SRT_HASH,
    TITLES,
)
from vision_qc import decode, pictures

WINDOWS = {
    'night': (11293, 11326, 11295),
    'question': (12032, 12062, 12045),
    'river': (25995, 26116, 26025),
}


def ssim(reference, movie, start, stop, name):
    log = CACHE / f'{name}.log'
    source = ['-threads', '3', '-ss', f'{start / 30:.9f}']
    filters = (
        f'[0:v]trim=end_frame={stop - start},scale=1280:720:flags=lanczos,settb=1/30,setpts=N[hd];'
        f'[1:v]trim=end_frame={stop - start},settb=1/30,setpts=N[review];'
        f'[review][hd]ssim=stats_file={log}'
    )
    with render_lock():
        ff(
            *source,
            '-i',
            reference,
            *source,
            '-i',
            movie,
            '-filter_complex',
            filters,
            '-frames:v',
            str(stop - start),
            '-an',
            '-f',
            'null',
            '-',
        )
    values = [float(row.split()[1].split(':')[1]) for row in log.read_text().splitlines()]
    assert len(values) == stop - start
    return np.array(values)


def quality(folder):
    rows = [['scene', 'frame', 'time', 'old_ssim_y', 'new_ssim_y']]
    results = {}
    for name, (a, b, mark) in WINDOWS.items():
        before, after = [
            ssim(folder / TITLES['master'], directory / TITLES['review'], a, b, name)
            for directory in (OUT, folder)
        ]
        for i, (old, new) in enumerate(zip(before, after, strict=True), a):
            rows.append([name, i, stamp(i), old, new])
        result = {
            'interval': [a, b],
            'frame': mark,
            'mean': [round(v.mean(), 6) for v in (before, after)],
            'at_frame': [v[mark - a] for v in (before, after)],
            'min': [v.min() for v in (before, after)],
            'improved_frames': int(np.sum(after > before)),
        }
        print(name, result, flush=True)
        results[name] = result
        assert after.mean() > before.mean() and after[mark - a] > before[mark - a]
    with (folder / 'ssim.csv').open('w', newline='') as f:
        csv.writer(f, lineterminator='\n').writerows(rows)
    return results


def stream_check(label, path, record):
    baseline = OUT / TITLES[label]
    assert sha(baseline) == record['base'] == ORIGINAL[label]['sha']
    assert sha(path) == record['sha'] and path.stat().st_size == record['bytes']
    before, after = pictures(baseline), pictures(path)
    expected = before.copy()
    edits = []
    for a, b, src, offset, checksum in record['edits']:
        assert sha(Path(src)) == checksum
        expected[a:b] = pictures(src)[a - offset : b - offset]
        edits.append([a, b])
    assert expected == after and len(after) == END
    if label == 'master':
        assert after[NEWS_START:10067] == pictures(SOURCE)
        assert edits == [[9587, 9827]]
    else:
        assert edits == [[a, b] for a, b, _ in REVIEW.values()]
    levels = json.loads((OUT / f'{label}-levels.json').read_text())
    assert record['aac'] == levels['aac'] == packet_hash(path)
    with render_lock():
        dest = CACHE / f'{label}-decoded.f32'
        pcm = decoded(path, dest)
        assert sha(dest) == levels['pcm']
    assert 0 <= len(pcm) - END * STEP < 1024
    quiet = pcm[40510464:40700928]
    assert not quiet.any()
    onset = 432000 + int(np.flatnonzero(abs(pcm[432000:480000]).max(1) > 10 ** (-55 / 20))[0])
    audio = hashlib.sha256()
    with av.open(str(path)) as src:
        cursor = -1024
        for pkt in src.demux(audio=0):
            if not pkt.size:
                continue
            assert pkt.pts == pkt.dts == cursor and pkt.duration > 0
            cursor += pkt.duration
            audio.update(pkt)
        # The final 1024-sample AAC packet contains 64 padding samples in both cuts.
        assert src.streams.audio[0].duration == END * STEP
        assert cursor == END * STEP + 64
    assert record['aac'] == 'SHA256=' + audio.hexdigest()
    subs = path.with_suffix('.srt')
    assert sha(subs) == sha(baseline.with_suffix('.srt')) == SRT_HASH
    rows = list(srt(subs))
    assert len(rows) == 70 and all(b <= 9467 or a >= 9827 for a, b, text in rows)
    assert all(x[1] + 3 <= y[0] for x, y in itertools.pairwise(rows))
    return {
        'vcl_sha256': hashlib.sha256(b''.join(after)).hexdigest(),
        'changed_vcl': sum(x != y for x, y in zip(before, after, strict=True)),
        'edits': edits,
        'aac': record['aac'],
        'aac_decoded_f32': levels['pcm'],
        'first_above_minus55': onset,
        'silent_sample_frames': len(quiet),
        'levels_from_identical_pcm': levels['all'],
        'font': glyphs(rows),
        'captions': len(rows),
    }


def proof(folder, key, path):
    marks = [
        9586,
        9587,
        9620,
        9621,
        9623,
        9624,
        9640,
        9678,
        9716,
        9717,
        9719,
        9720,
        9750,
        9812,
        9813,
        9826,
        9827,
        9906,
    ]
    images = sample(path, marks, True)
    sheet(folder / f'{key}-math.jpg', marks, images, cols=3)
    marks = [3820, 5752, 6020]
    images = {}
    for mark in marks:
        images.update(sample(path, [mark], True))
    sheet(folder / f'{key}-subtitles.jpg', marks, images, cols=1)


def comparison(folder, name, marks, paths):
    size = 640 if name == 'motion' else 480
    surface = Image.new('RGB', (size * len(paths), (size * 9 // 16 + 32) * len(marks)), '#14161b')
    pen = ImageDraw.Draw(surface)
    font = ImageFont.truetype('/usr/share/fonts/noto-cjk/NotoSansCJK-Regular.ttc', 18, index=2)
    for j, (label, path) in enumerate(paths.items()):
        for i, n in enumerate(marks):
            with render_lock():
                img = frame(path, n, size)
            x, y = size * j, (img.height + 32) * i
            surface.paste(img, (x, y))
            pen.text((x + 8, y + img.height + 2), f'{label}   f{n}   {stamp(n)[3:]}', font=font)
    surface.save(folder / f'{name}.png')


def audit():
    data = json.loads((DEST / 'delivery.json').read_text())
    results = {}
    for label in TITLES:
        path = DEST / TITLES[label]
        checks = stream_check(label, path, data[label])
        print(label, checks, flush=True)
        results[label] = checks
        proof(DEST, label, path)
    results['review_ssim'] = quality(DEST)
    results['math_ssim'] = {}
    manifest = json.loads(SOURCE.with_name('manifest.json').read_text())
    assert manifest['sha256']['events.csv'] == sha(SOURCE.with_name('events.csv'))
    for start, stop in manifest['film_stable']:
        scores = ssim(DEST / TITLES['master'], DEST / TITLES['review'], start, stop, 'cards')
        assert stop - start == 93 and scores.min() > 0.85
        results['math_ssim'][str(start)] = {
            'frames': len(scores),
            'min': scores.min(),
            'mean': scores.mean(),
        }
    comparison(
        DEST,
        'motion',
        [11293, 11295, 12045, 26025],
        {
            '原评审': OUT / TITLES['review'],
            '新评审': DEST / TITLES['review'],
            '高清参考': DEST / TITLES['master'],
        },
    )
    comparison(
        DEST,
        'cards',
        [9624, 9640, 9690, 9716, 9720, 9750, 9812, 9827],
        {
            '原母版': MASTER,
            '新母版': DEST / TITLES['master'],
            '新评审': DEST / TITLES['review'],
        },
    )
    for label, width in [('master', 1920), ('review', 1280)]:
        info = decode(DEST / TITLES[label], width)
        assert info['sha256'] == data[label]['sha']
        results[label]['full_decode'] = info
    (DEST / 'audit.json').write_text(json.dumps(results, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    if 'trial' in sys.argv:
        quality(CACHE / 'trial')
    else:
        audit()
