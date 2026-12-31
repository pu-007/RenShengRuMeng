"""Keep the original H.264 pictures in each full-resolution 3D viewing copy."""

import hashlib
import json
from pathlib import Path
import tempfile
import av
import numpy as np
from config import (
    THREE,
    RIVER,
    OUT,
    WORK,
    ACTOR,
    MOON,
    STEP,
    RATE,
    ff,
    probe,
    frame,
    render_lock,
    sha,
    decoded,
    alignment,
)

WATCH = OUT / '3d'
LIMIT = 50_000_000
TAKES = {
    'opening': (THREE / 'opening.mp4', 0, 53, [0, 13, 18, 34, 52]),
    'climax': (THREE / 'climax.mp4', ACTOR, 240, [0, 51, 69, 88, 103, 104, 117, 167, 216, 239]),
    'jiangyue': (RIVER / 'jiangyue.mp4', MOON, 720, [0, 60, 180, 300, 420, 480, 600, 719]),
}


def packets(path):
    with av.open(str(path)) as video:
        for p in video.demux(video=0):
            if p.pts is not None:
                yield round(p.pts * p.time_base * 30), p.is_keyframe, p.size, hashlib.sha256(p).hexdigest()


def mux(src, a, b, offset, dest):
    # Both source in-points and split boundaries are closed-GOP keyframes.
    count = b - a
    audio_start = STEP * (offset + a)
    with render_lock():
        video = src
        if a or b != int(probe(src)['streams'][0]['nb_frames']):
            # A duration-only copy can include the next GOP's first B-frame
            # references. Limit by packet count before muxing continuous audio.
            video = dest.with_suffix('.video.mp4')
            ff('-ss', f'{a/30:.9f}', '-i', src, '-an', '-c:v', 'copy', '-frames:v', str(count), video)
        ff(
            '-i',
            video,
            '-f',
            'f32le',
            '-ar',
            '48000',
            '-ac',
            '2',
            '-i',
            WORK / 'mix.f32',
            '-map',
            '0:v:0',
            '-map',
            '1:a:0',
            '-c:v',
            'copy',
            '-af',
            f'atrim=start_sample={audio_start}:end_sample={audio_start+count*STEP},asetpts=PTS-STARTPTS',
            '-c:a',
            'aac',
            '-b:a',
            '320k',
            '-movflags',
            '+faststart',
            '-video_track_timescale',
            '30000',
            '-t',
            f'{count/30:.9f}',
            dest,
        )


def check(file, original, first, stop, offset):
    v, a = probe(file)['streams']
    assert (v['width'], v['height'], v['avg_frame_rate'], int(v['nb_frames'])) == (
        1920,
        1080,
        '30/1',
        stop - first,
    )
    assert int(a['duration_ts']) == (stop - first) * STEP and int(a['sample_rate']) == RATE
    assert float(v['start_time']) == float(a['start_time']) == 0
    assert {n + first: h for n, _, _, h in packets(file)} == {
        n: h for n, _, _, h in original if first <= n < stop
    }
    with render_lock(), tempfile.TemporaryDirectory(dir=WORK) as folder:
        ff('-threads', '2', '-i', file, '-map', '0:v', '-map', '0:a', '-f', 'null', '-')
        audio = decoded(file, Path(folder) / 'take.f32')
        start = (offset + first) * STEP
        bus = np.memmap(WORK / 'mix.f32', mode='r', dtype='<f4').reshape(-1, 2)
        w = alignment(audio[:24000], bus[start : start + 24000])
        assert w['lag'] == 0 and w['r'] > 0.95, w
    return dict(
        file=file.name,
        sha256=sha(file),
        bytes=file.stat().st_size,
        first=first,
        stop=stop,
        video_bps=int(v['bit_rate']),
        audio_bps=int(a['bit_rate']),
        alignment=w,
    )


def inspect_motion(path, count):
    # Mean absolute frame-to-frame change and high-frequency brightness
    # residual over neighboring frames reveal repeated pictures and flashes.
    with av.open(str(path)) as src:
        src.streams.video[0].thread_count = 2
        changes = []
        blink = []
        means = []
        previous = None
        for f in src.decode(video=0):
            gray = f.to_ndarray(format='gray')
            means.append(float(gray.mean()))
            if previous is not None:
                changes.append(float(np.abs(gray.astype(np.int16) - previous).mean()))
            if len(means) > 2:
                blink.append(abs(means[-2] - 0.5 * (means[-3] + means[-1])))
            previous = gray
    assert len(means) == count
    return {
        'identical_adjacent': [i + 1 for i, d in enumerate(changes) if d == 0],
        'mean_abs_change_p50': round(float(np.median(changes)), 4),
        'largest_luma_residual': [(int(i) + 1, round(blink[i], 4)) for i in np.argsort(blink)[-5:][::-1]],
    }


def make(name):
    path, offset, count, marks = TAKES[name]
    original = list(packets(path))
    assert len(original) == count
    WATCH.mkdir(exist_ok=True)
    result = {'source_sha256': sha(path), 'film_start': offset, 'source_frames': count}
    with tempfile.TemporaryDirectory(dir=WORK) as tmp:
        dest = Path(tmp) / f'rsrm-v6-{name}.mp4'
        mux(path, 0, count, offset, dest)
        result['complete'] = check(dest, original, 0, count, offset)
        dest.replace(WATCH / dest.name)
        if result['complete']['bytes'] >= LIMIT:
            keys = [n for n, key, _, _ in original if key] + [count]
            chunks = []
            start = 0
            while start < count:
                # Keep 1 MB for the audio stream and MP4 sample tables.
                stop = max(
                    n
                    for n in keys
                    if n > start
                    and sum(size for j, _, size, _ in original if start <= j < n) < LIMIT - 1_000_000
                )
                dest = Path(tmp) / f'rsrm-v6-{name}-part{len(chunks)+1}.mp4'
                mux(path, start, stop, offset, dest)
                chunks.append(check(dest, original, start, stop, offset))
                assert dest.stat().st_size < LIMIT
                dest.replace(WATCH / dest.name)
                start = stop
            result['parts'] = chunks
    with render_lock():
        for n in marks:
            frame(WATCH / result['complete']['file'], n, 1920).save(WATCH / f'{name}-{n:04d}.png')
        result['motion'] = inspect_motion(path, count)
    (WATCH / f'{name}.json').write_text(json.dumps(result, indent=2))
    print(name, result, flush=True)


if __name__ == '__main__':
    for name in TAKES:
        make(name)
