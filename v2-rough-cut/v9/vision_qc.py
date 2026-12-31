"""Check slice payloads, frame clocks and captioned small-screen decodes."""

import csv
import hashlib
import itertools
import json
import sys
from pathlib import Path

from tracks import OUT, RATE, render_lock, sha

# isort: split
import av
import numpy as np
from film import END, LENGTHS, START, STEP, frame, length, probe, sheet, srt, stamp
from frames import error, glyphs, records, sample, typecheck
from publish import CREDITS, FIRST, HUMAN, NEWS, ORIGINAL, SRT_HASH, TITLES, validate

# Report both sides of every actual hand-off; numbers denote display frames.
MARKS = {
    'opening': [0, 66, 118, 134, 175, 210, 259, 269, 270, 355, 402, 464],
    'tools': [904, 1028, 1065, 1125, 1134, 1539, 1660, 2100, 2168, 2169, 2170, 2214],
    'news': [2450, 2780, 3300, 4050, 4400, 4600, 5180, 5409, 5690, 5910, 6020, 6600],
    'names': [7564, 7565, 7575, 7620, 7756, 7757, 7790, 7867, 7915, 8007, 8190, 8237],
    'words': [8290, 8490, 9110, 9677, 9827, 10066, 10067, 10560, 11178, 11216, 11217, 11250],
    'chair': [11326, 11327, 11415, 11430, 11431, 11536, 11537, 11575, 11609, 11795, 11970, 12148],
    'human': [12149, 12194, 12209, 12550, 13980, 14126, 14430, 15749, 16038, 16990, 18089, 18102],
    'carriage': [18269, 18324, 18448, 18449, 18479, 18485, 18521, 18580, 18628, 18629, 18769, 18808],
    'creation': [19517, 19529, 19543, 19597, 20510, 21587, 22243, 22644, 22739, 22768, 22811, 22838],
    'lunch': [22911, 22934, 22948, 22949, 22979, 23048, 23069, 23092, 24279, 24298, 24299, 24320],
    'park': [24659, 24811, 24929, 25019, 25089, 25217, 25250, 25276, 25298, 25306, 25314, 25332],
    'moon': [25358, 25383, 25417, 25452, 25528, 25679, 25889, 25918, 25919, 26166, 26473, 26690],
    'orca': [26819, 26885, 26963, 27029, 27059, 27139, 27296, 27473, 27599, 27758, 27989, 28160],
    'credits': [28228, 28229, 28289, 28397, 28423, 28424, 28520, 28618, 28619, 28679, 28799, 28918],
}


def slices(packet):
    # Muxing may emit fresh SPS/PPS and SEI. Compare all coded picture NALs.
    payload = memoryview(packet)
    pos = 0
    digest = hashlib.sha256()
    found = False
    while pos < len(payload):
        size = int.from_bytes(payload[pos : pos + 4], 'big')
        assert 0 < size <= len(payload) - pos - 4
        if 1 <= payload[pos + 4] & 31 <= 5:
            digest.update(payload[pos : pos + size + 4])
            found = True
        pos += size + 4
    assert found
    return digest.digest()


def pictures(path):
    with av.open(str(path)) as container:
        video = container.streams.video[0]
        hashes = [None] * video.frames
        assert video.time_base.denominator == 30000 and video.codec_context.extradata[4] & 3 == 3
        with render_lock():
            for i, pkt in enumerate(container.demux(video)):
                if not pkt.size:
                    continue
                assert pkt.pts % 1000 == 0 and pkt.dts == (i - 2) * 1000, (i, pkt.dts, path)
                n = pkt.pts // 1000
                assert hashes[n] is None
                hashes[n] = slices(pkt)
    assert all(hashes)
    return hashes


def compare(label, output, reference, parts):
    actual = pictures(output)
    old = pictures(reference)
    cursor = 0
    for path, count, digest in parts:
        path = Path(path)
        assert sha(path) == digest
        assert actual[cursor : cursor + count] == pictures(path), (path, cursor)
        cursor += count
    assert cursor == END
    diff = np.array([a != b for a, b in zip(actual, old, strict=True)])
    assert not diff[:2169].any() and not diff[10067:12149].any()
    if label == 'master':
        assert not diff[18449:18809].any()
        assert not diff[25919:27059].any() and not diff[28424:].any()
    bounds = np.flatnonzero(np.diff(np.r_[False, diff, False])).reshape(-1, 2).tolist()
    with (OUT / (label + '-changes.csv')).open('w', newline='') as stream:
        w = csv.writer(stream)
        w.writerow(['in', 'out_exclusive', 'start', 'end', 'count'])
        for a, b in bounds:
            w.writerow([a, b, stamp(a), stamp(b), b - a])
    print(label, 'all source slices matched', int(diff.sum()), 'changed', flush=True)
    return {
        'vcl_sha256': hashlib.sha256(b''.join(actual)).hexdigest(),
        'changed_vs_v8': int(diff.sum()),
        'ranges': bounds,
    }


def decode(path, width):
    validate(path, END, width)
    v, a = probe(path)['streams']
    assert v['avg_frame_rate'] == '30/1'
    assert int(a['duration_ts']) == END * STEP and a['time_base'] == '1/48000'
    assert a['codec_name'] == 'aac' and a['channels'] == 2 and int(a['sample_rate']) == RATE
    assert all(
        float(t['start_time']) == 0 and abs(float(t['duration']) - END / 30) < 1e-6 for t in (v, a)
    )
    assert width == 1920 or path.stat().st_size < 50_000_000
    with av.open(str(path)) as container:
        video = container.streams.video[0]
        video.thread_count = 4
        video.codec_context.options = {'err_detect': 'explode'}
        frames = container.decode(video)
        for start in range(0, END, 1500):
            with render_lock():
                for i in range(start, min(start + 1500, END)):
                    image = next(frames)
                    assert image.pts * image.time_base * 30 == i and not image.is_corrupt, (path, i)
                    assert image.width == width and image.height == width * 9 // 16
                    assert image.colorspace == image.color_trc == image.color_primaries == 1, (
                        i,
                        image.colorspace,
                        image.color_trc,
                        image.color_primaries,
                    )
        assert next(frames, None) is None
    print(path.name, 'decoded', END, flush=True)
    return {
        'frames': END,
        'samples': END * STEP,
        'bytes': path.stat().st_size,
        'sha256': sha(path),
        'rate': [int(t['bit_rate']) for t in [v, a]],
    }


def stills(cues):
    # Cover all caption midpoints and every chapter event as well as the cut sheets.
    groups = dict(MARKS)
    for name, path, begin, end in [
        ('news', NEWS / 'events.csv', 'in', 'out'),
        ('human', HUMAN / 'windows.csv', '章内入', '章内出不含'),
        ('credits', CREDITS / 'cuts.csv', 'in', 'out_exclusive'),
    ]:
        rows = records(path)
        spans = [(int(r[begin]), int(r[end])) for r in rows]
        assert spans[0][0] == 0 and spans[-1][1] == LENGTHS[name]
        assert all(a[1] == b[0] for a, b in itertools.pairwise(spans))
        groups[name + '-pages'] = [START[name] + (a + b) // 2 for a, b in spans]
    groups['srt'] = [(a + b) // 2 for a, b, _ in cues]
    marks = sorted({n for group in groups.values() for n in group})
    images = {}
    for label, title in TITLES.items():
        path = OUT / title
        view = {}
        for i in range(0, END, 1600):
            block = [n for n in marks if i <= n < i + 1600]
            if block:
                view.update(sample(path, block, True))
        images[label] = view
        for name, group in groups.items():
            for i in range(0, len(group), 12):
                sheet(OUT / f'{label}-{name}-{i // 12 + 1}.jpg', group[i : i + 12], view, 3)
        for n in (
            270,
            2169,
            7620,
            7790,
            7915,
            11217,
            18580,
            22979,
            25314,
            25919,
            26885,
            28397,
            28520,
            28799,
        ):
            with render_lock():
                frame(path, n, 1920 if label == 'master' else 1280).save(OUT / f'{label}-{n}.png')
        print(label, len(marks), 'decoded thumbnails', flush=True)
    delta = {n: error(images['master'][n], images['review'][n]) for n in marks}
    with (OUT / 'same-frame.csv').open('w', encoding='utf-8-sig', newline='') as stream:
        w = csv.writer(stream)
        w.writerow(['frame', 'time', 'SRT', 'difference', 'sheet', 'cell'])
        for name, group in groups.items():
            for j, n in enumerate(group):
                text = next((s for a, b, s in cues if a <= n < b), '')
                w.writerow(
                    [n, stamp(n), text, delta[n], f'review-{name}-{j // 12 + 1}.jpg', j % 12 + 1]
                )
    return {'count': len(marks), 'max_difference': max(delta.items(), key=lambda pair: pair[1])}


def region_score(image, reference, box):
    # The outgoing paper moves up to 10 native pixels horizontally or 6
    # vertically. Register its date against a frame outside the turn.
    left, top, right, bottom = box
    patch = np.asarray(image.crop(box).convert('L'), dtype=float)
    patch -= patch.mean()
    search = (left - 3, top - 2, right + 3, bottom + 2)
    area = np.asarray(reference.crop(search).convert('L'), dtype=float)
    windows = np.lib.stride_tricks.sliding_window_view(area, patch.shape)
    centered = windows - windows.mean(axis=(-1, -2), keepdims=True)
    dots = (centered * patch).sum(axis=(-1, -2))
    norm = np.linalg.norm(centered, axis=(-1, -2)) * np.linalg.norm(patch)
    return round(float(np.max(dots / norm)), 4)


def turns():
    # Compare outgoing and incoming dates independently in both film decodes.
    pages = [270, 480, 720, 1200, 1740, 1940, 2280, 2600, 2760, 3240, 3810, 4500]
    header = (333, 11, 462, 38)
    footer = (22, 229, 458, 242)
    dates = {int(row['in']): row['date_2026'] for row in records(NEWS / 'events.csv')}
    rows = []
    for label, title in TITLES.items():
        marked = {}
        for section, marks in {
            'may-june': [4448,4449,4524,4761,4768,4769,4921,4928,4929,5099,5408,5409],
            'elements': [7574,7575,7650,7756,7757,7828,7866,7867,7950,7976,7977,8050],
            'h3': [5978,5979,5992,5993,6002,6024],
        }.items():
            samples = sample(OUT / title, marks, True)
            sheet(OUT / f'{label}-{section}.jpg', marks, samples, 3)
        for local in pages:
            edge = START['news'] + local
            marks = list(range(edge - 16, edge + (25 if local == 3810 else 3)))
            images = sample(OUT / title, marks, False)
            old, new = images[marks[0]], images[marks[-1]]
            previous = dates[max(x for x in dates if x < local)]
            for n, image in images.items():
                scores = [
                    region_score(image, ref, box) for box in (header, footer) for ref in (old, new)
                ]
                rows.append(
                    [label, local, edge, n, stamp(n), previous if n < edge else dates[local], *scores]
                )
            for n in [edge - 15, edge - 7, edge - 1, edge, edge + 2]:
                marked[n] = images[n]
            if local == 3810:
                selected = [edge + k for k in (-15, -7, -2, -1, 0, 1, 7, 15, 23)]
                sheet(OUT / f'{label}-july-august.jpg', selected, images, 3)
                for n, image in images.items():
                    # Include the day badges as well as the date on the masthead.
                    crop = image.crop((0, 0, 480, 105))
                    reference = (old if n < edge else new).crop((0, 0, 480, 105))
                    assert error(crop, reference) < 5, (label, n)
        headers = {n: image.crop((0, 0, 480, 60)) for n, image in marked.items()}
        for i in range(0, len(marked), 30):
            sequence = list(marked)[i : i + 30]
            sheet(OUT / f'{label}-turns-{i // 30 + 1}.jpg', sequence, headers, 5)
        part = [row for row in rows if row[0] == label]
        for index, field in [(6, 'date'), (8, 'credit')]:
            margin = min(
                ((row[index] - row[index + 1]) * (1 if row[3] < row[2] else -1), row[3]) for row in part
            )
            print(label, len(part), field, 'minimum correlation margin', margin, flush=True)
            assert margin[0] > 0, margin
    with (OUT / 'news-turns.csv').open('w', encoding='utf-8-sig', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(
            [
                'version',
                'local_cut',
                'cut',
                'frame',
                'time',
                'event_dates',
                'date_old',
                'date_new',
                'credit_old',
                'credit_new',
            ]
        )
        writer.writerows(rows)


def audit(first):
    folder = FIRST if first else OUT
    report = {}
    delivery = json.loads((folder / 'delivery.json').read_text())
    for label, title in TITLES.items():
        path = folder / title
        assert sha(path.with_suffix('.srt')) == SRT_HASH
        report[label] = decode(path, 1920 if label == 'master' else 1280)
        assert report[label]['sha256'] == delivery[label]['sha']
        if not first:
            report[label].update(compare(label, path, ORIGINAL[label], delivery[label]['parts']))
    cues = list(srt((folder / TITLES['master']).with_suffix('.srt')))
    assert len(cues) == 70 and all(x[1] <= y[0] for x, y in itertools.pairwise(cues))
    for a, b in [(0, 465), (7561, 8237), (18449, 18809), (28619, END)]:
        assert all(y <= a or x >= b for x, y, _ in cues)
    report.update(
        glyphs=glyphs(cues),
        cues=len(cues),
        max_cps=max(30 * length(line) / (b - a) for a, b, line in cues),
    )
    if not first:
        report['orca_vs_serif'] = typecheck([OUT / title for title in TITLES.values()])
        report['stills'] = stills(cues)
        turns()
    (folder / 'audit.json').write_text(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    audit('first' in sys.argv)
