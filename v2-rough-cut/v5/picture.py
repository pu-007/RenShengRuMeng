"""Replace the agreed V4 windows and produce two clean picture + music exports."""

import csv
import hashlib
import json
import tempfile
from dataclasses import replace
from project import (
    base,
    HERE,
    WORK,
    OUT,
    TREES,
    MASTER,
    REVIEW,
    NEWS,
    HUMAN,
    THREE,
    WORDS,
    ORBIT,
    JAN,
    TIDE,
    PRESS,
    MOON,
    END,
    render_lock,
)
from assemble import Shot, AVC, ff, sha, probe
from mix import mix


def news_cues():
    manifest = json.loads((NEWS / 'manifest.json').read_text())
    assert manifest['base_sha256'] == sha(base.PAPER / 'paper-1080p.mp4')
    for key, digest in manifest['cast_sha256'].items():
        assert sha(WORDS.parent / 'cast' / key) == digest, key
    cues = manifest['cues']
    assert len(cues) == 17 and all(x['out'] <= y['in'] for x, y in zip(cues, cues[1:]))
    for key, digest in manifest['names_sha256'].items():
        assert sha(NEWS / key) == digest, key
    changed = {
        1387: 'gemini',
        2112: 'claude',
        2916: 'claude',
        4842: 'chatgpt',
        5256: 'rice',
        5705: 'grok',
        6282: 'box',
        6678: 'chatgpt',
    }
    assert {q['in']: q['actor'] for q in cues if q.get('actor')} == changed
    for cue in cues:
        assert sha(NEWS / cue['file']) == cue['sha256'], cue['file']
    return cues


def shots():
    # Addresses are relative to the unpadded source papers. The 480-frame orbit
    # replaces the end of one V4 reel. The new human reel already includes Ada.
    cues = {JAN + c['in']: c for c in news_cues()}
    result = []
    pos = 0
    for old in base.shots():
        stop = pos + old.frames
        if pos == 0:
            result.append(Shot(THREE / 'opening.mp4', 0, 53))
        elif pos in cues:
            cue = cues.pop(pos)
            assert stop == JAN + cue['out'] and old.src.parent == base.PORTRAITS
            result.append(replace(old, src=NEWS / cue['file']))
        elif pos < ORBIT < stop:
            names = cues.pop(ORBIT)
            assert names['out'] + JAN == stop == ORBIT + 480
            result.append(replace(old, stop=old.first + ORBIT - pos))
            result.append(Shot(NEWS / names['file'], 0, 480, old.effect))
        elif pos == TIDE:
            result.append(Shot(WORDS, 0, 1320))
        elif pos == TIDE + 1320:
            result.append(Shot(THREE / 'climax.mp4', 0, 240))
        elif pos == PRESS:
            result.append(Shot(HUMAN / 'master.mp4', 0, MOON - PRESS))
        elif not PRESS < pos < MOON:
            result.append(old)
        pos = stop
    assert not cues and sum(s.frames for s in result) == END
    return result


def check_sources():
    base.verify()
    data = json.loads((HERE / 'inputs.json').read_text())
    for name, digest in data['sha256'].items():
        assert sha(TREES / name) == digest, name
    for s in shots():
        if s.src.parent in (THREE, NEWS, HUMAN) or s.src == WORDS:
            streams = probe(s.src)['streams']
            video = streams[0]
            assert (video['width'], video['height'], video['avg_frame_rate']) == (1920, 1080, '30/1')
            assert int(video['nb_frames']) == s.stop and float(video['start_time']) == 0, s
            if s.src.parent != HUMAN:
                assert len(streams) == 1, s
            if s.src.parent != NEWS:
                assert str(s.src.relative_to(TREES)) in data['sha256']


def reel(s):
    key = hashlib.sha256((str(s) + sha(s.src) + str(AVC)).encode()).hexdigest()[:20] + '.mp4'
    for folder in (WORK, base.WORK):
        candidate = folder / key
        if candidate.exists():
            video = probe(candidate)['streams'][0]
            if int(video['nb_frames']) == s.frames and video['pix_fmt'] == 'yuv420p':
                return candidate
    # Build into the V5 cache only. V4's existing Shot objects define the crop
    # and card retimings for unchanged shots as well.
    effect = s.effect
    if s.length:
        effect += f'settb=1/90000,setpts=(PTS-STARTPTS)*{s.frames}/{s.stop-s.first},fps=30,tpad=stop=2:stop_mode=clone,'
    matrix = (
        ''
        if probe(s.src)['streams'][0].get('color_space') == 'bt709'
        else ':in_color_matrix=bt601:out_color_matrix=bt709'
    )
    filters = (
        f'trim=end_frame={s.stop-s.first},setpts=PTS-STARTPTS,'
        + effect
        + f'scale=1920:1080:flags=lanczos{matrix},setsar=1,settb=1/30,setpts=N'
    )
    path = WORK / key
    tmp = path.with_suffix('.part.mp4')
    ff(
        '-threads',
        '1',
        '-ss',
        f'{s.first/30:.9f}',
        '-i',
        s.src,
        '-an',
        '-vf',
        filters,
        '-frames:v',
        str(s.frames),
        *AVC,
        '-preset',
        'veryfast',
        '-crf',
        '15',
        '-video_track_timescale',
        '30000',
        tmp,
    )
    video = probe(tmp)['streams'][0]
    assert int(video['nb_frames']) == s.frames and video['pix_fmt'] == 'yuv420p', s
    tmp.replace(path)
    return path


def encode():
    check_sources()
    edits = shots()
    with (OUT / 'cuts.csv').open('w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['in', 'out_exclusive', 'source', 'source_in', 'source_out', 'filter'])
        at = 0
        paths = []
        for s in edits:
            print('Frame', at, s.src.name, flush=True)
            writer.writerow([at, at + s.frames, str(s.src.relative_to(TREES)), s.first, s.stop, s.effect])
            with render_lock():
                paths.append(reel(s))
            at += s.frames
    bus = WORK / 'final.f32'
    mix(bus)
    with tempfile.TemporaryDirectory(dir=WORK) as td:
        from pathlib import Path

        temp = Path(td)
        order = temp / 'order.txt'
        order.write_text(''.join(f"file '{p}'\nduration {s.frames/30:.9f}\n" for p, s in zip(paths, edits)))
        audio = ['-f', 'f32le', '-ar', '48000', '-ac', '2', '-i', bus]
        with render_lock():
            ff(
                '-f',
                'concat',
                '-safe',
                '0',
                '-i',
                order,
                *audio,
                '-map',
                '0:v',
                '-map',
                '1:a',
                '-c:v',
                'copy',
                '-c:a',
                'aac',
                '-b:a',
                '224k',
                '-movflags',
                '+faststart',
                temp / MASTER,
            )
        assert int(probe(temp / MASTER)['streams'][0]['nb_frames']) == END
        for stage in (1, 2):
            print('Review pass', stage, flush=True)
            target = (
                ['-an', '-f', 'null', '-']
                if stage == 1
                else ['-map', '1:a', '-c:a', 'aac', '-b:a', '88k', '-movflags', '+faststart', temp / REVIEW]
            )
            with render_lock():
                ff(
                    '-threads',
                    '2',
                    '-an',
                    '-i',
                    temp / MASTER,
                    *(audio if stage == 2 else []),
                    '-map',
                    '0:v',
                    '-vf',
                    'scale=1280:720:flags=lanczos',
                    *AVC,
                    '-preset',
                    'fast',
                    '-b:v',
                    '306k',
                    '-pass',
                    str(stage),
                    '-passlogfile',
                    temp / 'x264',
                    *target,
                )
        assert (temp / REVIEW).stat().st_size < 50000000
        for name in (MASTER, REVIEW):
            (temp / name).replace(OUT / name)


if __name__ == '__main__':
    encode()
