"""Build a separate V9 delivery from closed GOPs and the original AAC packets."""

import hashlib
import json
import sys
import tempfile
from fractions import Fraction
from pathlib import Path

import av
from tracks import HERE, OUT, WORK, ff, render_lock, sha

# isort: split
from film import AVC, END, STEP, probe, srt
from publish import NEWS, SRT_HASH, TITLES, packet_hash, validate

DEST = HERE / 'delivery'
CACHE = WORK / 'refine'
SOURCE = NEWS / 'bsd/news.mp4'
ORIGINAL = json.loads((OUT / 'delivery.json').read_text())
MASTER = OUT / TITLES['master']
NEWS_START = 2169
# The unchanged sections use the original IDR boundaries of each respective cut.
MATH = (9587, 9827)
REVIEW = {
    'math': (9587, 9878, 443),
    'night': (11271, 11327, 1280),
    'question': (12032, 12149, 425),
    'river': (25919, 26158, 786),
}


def encode(name, source, offset):
    first, stop, rate = REVIEW[name]
    frames = stop - first
    flags = 'repeat-headers=1:open-gop=0:qcomp=0.70'
    options = [
        '-threads',
        '3',
        '-ss',
        f'{(first - offset) / 30:.9f}',
        '-i',
        source,
        '-an',
        '-vf',
        'scale=1280:720:flags=lanczos',
        *AVC,
        '-preset',
        'slow',
        '-threads:v',
        '5',
        '-x264-params',
        flags,
        '-b:v',
        f'{rate}k',
        '-video_track_timescale',
        '30000',
        '-frames:v',
        str(frames),
    ]
    key = hashlib.sha256(str((sha(source), options)).encode()).hexdigest()[:16]
    CACHE.mkdir(parents=True, exist_ok=True)
    clip = CACHE / f'{name}-{key}.mp4'
    if not clip.exists():
        with tempfile.TemporaryDirectory(dir=CACHE) as folder:
            temp = Path(folder)
            for stage in (1, 2):
                target = ['-f', 'null', '-'] if stage == 1 else [temp / 'clip.mp4']
                with render_lock():
                    ff(*options, '-pass', str(stage), '-passlogfile', temp / 'pass', *target)
            validate(temp / 'clip.mp4', frames, 1280)
            (temp / 'clip.mp4').replace(clip)
    print(name, clip.name, clip.stat().st_size, flush=True)
    return clip


def nals(packet):
    data = memoryview(packet)
    while data:
        size = int.from_bytes(data[:4], 'big')
        assert 0 < size <= len(data) - 4
        yield data[4] & 31
        data = data[4 + size :]


def replacements(label, source):
    if label == 'master':
        yield *MATH, source, NEWS_START
    else:
        for name, (a, b, _) in REVIEW.items():
            clip = encode(name, source, NEWS_START) if name == 'math' else encode(name, MASTER, 0)
            yield a, b, clip, a


def packets(path, a, b, offset):
    with av.open(str(path)) as stream:
        video = stream.streams.video[0]
        assert video.time_base == Fraction(1, 30000)
        for packet in stream.demux(video):
            if not packet.size:
                continue
            index = packet.dts // 1000 + 2 + offset
            if index >= b:
                break
            if index >= a:
                packet.pts += offset * 1000
                packet.dts += offset * 1000
                assert a * 1000 <= packet.pts < b * 1000
                if index == a:
                    assert {7, 8, 5} <= set(nals(packet)), (path, list(nals(packet)))
                yield index, packet


def assemble(label, edits, dest):
    original = OUT / TITLES[label]
    updates = {}
    for a, b, path, offset in edits:
        updates.update(packets(path, a, b, offset))
    assert len(updates) == sum(b - a for a, b, _, _ in edits)
    limits = {point for a, b, _, _ in edits for point in (a, b)}
    with (
        av.open(str(original)) as src,
        av.open(str(dest), 'w', options={'movflags': '+faststart'}) as dst,
    ):
        tracks = [dst.add_stream_from_template(s) for s in src.streams]
        for packet in src.demux():
            if not packet.size:
                continue
            slot = packet.stream.index
            if slot == 0:
                index = packet.dts // 1000 + 2
                if index in limits:
                    assert packet.is_keyframe and {5, 7, 8} <= set(nals(packet))
                packet = updates.pop(index, packet)
            packet.stream = tracks[slot]
            dst.mux(packet)
    assert not updates
    print(label, dest.stat().st_size, flush=True)
    validate(dest, END, 1920 if label == 'master' else 1280)
    assert int(probe(dest)['streams'][1]['duration_ts']) == END * STEP
    assert label == 'master' or dest.stat().st_size < 50_000_000
    assert packet_hash(original) == packet_hash(dest)
    captions = original.with_suffix('.srt')
    assert sha(captions) == SRT_HASH and len(list(srt(captions))) == 70
    dest.with_suffix('.srt').write_bytes(captions.read_bytes())


def build(source, expected, trial=False):
    assert sha(source) == expected
    if not trial:
        manifest = json.loads(source.with_name('manifest.json').read_text())
        assert manifest['sha256']['news.mp4'] == expected
        assert manifest['origin']['news.mp4'] == ORIGINAL['master']['parts'][1][2]
        assert manifest['origin']['film.srt'] == SRT_HASH
        assert tuple(x + NEWS_START for x in manifest['insert']) == MATH
        assert manifest['film_stable'] == [[9624, 9717], [9720, 9813]]
        validate(source, 7898, 1920)
    directory = CACHE / 'trial' if trial else DEST
    CACHE.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=CACHE) as stage:
        reports = {}
        for label, filename in TITLES.items():
            assert sha(OUT / filename) == ORIGINAL[label]['sha']
            edits = list(replacements(label, source))
            path = Path(stage) / filename
            with render_lock():
                assemble(label, edits, path)
            reports[label] = {
                'base': ORIGINAL[label]['sha'],
                'file': filename,
                'sha': sha(path),
                'bytes': path.stat().st_size,
                'srt': SRT_HASH,
                'aac': packet_hash(path),
                'edits': [(a, b, str(src), off, sha(src)) for a, b, src, off in edits],
            }
        assert sha(source) == expected
        (Path(stage) / 'delivery.json').write_text(
            json.dumps(reports, ensure_ascii=False, indent=2)
        )
        directory.mkdir(exist_ok=True)
        for item in Path(stage).iterdir():
            item.replace(directory / item.name)


if __name__ == '__main__':
    if sys.argv[1] == 'trial':
        build(NEWS / 'news.mp4', ORIGINAL['master']['parts'][1][2], trial=True)
    else:
        build(SOURCE, sys.argv[1])
