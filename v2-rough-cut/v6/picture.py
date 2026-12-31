"""Cache V6 reels, then mux one uninterrupted sample timeline into both encodes."""

import csv
import hashlib
import json
from pathlib import Path
import tempfile
from config import (
    base,
    WORK,
    OUT,
    HERE,
    TREES,
    THREE,
    V5,
    NEWS,
    WORDS,
    HUMAN,
    PHONE,
    PATCH,
    TOKEN,
    CREDITS,
    RIVER,
    SCREEN,
    MASTER,
    REVIEW,
    JAN,
    TIDE,
    ACTOR,
    PRESS,
    MOON,
    END,
    Shot,
    ff,
    probe,
    sha,
    AVC,
    render_lock,
)
from sound import mix
from titles import export

assert Path(export.__code__.co_filename).resolve() == HERE / 'titles.py'


def shots():
    opening, climax = THREE / 'opening.mp4', THREE / 'climax.mp4'
    # The tools and the post-title montage retain their V5 crop and timing.
    opening_montage = base.FALL / 'opening.mp4'
    tools = base.SWARM / 'master.mp4'
    return [
        Shot(opening, 0, 53),
        Shot(WORK / 'titles.mp4', 0, 142),
        Shot(opening_montage, 195, 395),
        Shot(opening_montage, 395, 455, length=86),
        Shot(opening_montage, 455, 482, length=38),
        Shot(opening_montage, 519, 759),
        Shot(tools, 0, 618),
        Shot(tools, 618, 674, 'crop=1260:708:330:240,'),
        Shot(tools, 674, 1140),
        Shot(NEWS / 'news.mp4', 0, TIDE - JAN),
        Shot(WORDS / 'words.mp4', 0, ACTOR - TIDE),
        Shot(climax, 0, 168),
        Shot(PHONE, 0, 72),
        Shot(HUMAN / 'master.mp4', 0, 2520),
        Shot(HUMAN / 'master.mp4', 2520, 2700),
        Shot(PATCH / 'meme.mp4', 0, 180),
        Shot(HUMAN / 'master.mp4', 2880, 4320),
        Shot(HUMAN / 'master.mp4', 4320, 5760),
        Shot(HUMAN / 'master.mp4', 5760, 8460),
        Shot(HUMAN / 'master.mp4', 8460, 10080),
        Shot(HUMAN / 'master.mp4', 10080, 11520),
        Shot(CREDITS / 'master.mp4', 0, END - MOON),
    ]


def segments():
    at = 0
    for shot in shots():
        yield at, shot
        at += shot.frames
    assert at == END


def verify_inputs():
    data = json.loads((HERE / 'inputs.json').read_text())
    for name, digest in data['sha256'].items():
        assert sha(TREES / name) == digest, name
    manifest = json.loads((NEWS / 'manifest.json').read_text())
    assert sha(NEWS / 'manifest.json') == 'ef79baaccfa45262c1a5927306c1b1d9a559864877a54b3a348d6e2e144b3f5a'
    assert manifest['full_in'] == JAN and manifest['full_out'] == TIDE
    for name, digest in manifest['sha256'].items():
        assert sha(NEWS / name) == digest, name
    words = json.loads((WORDS / 'manifest.json').read_text())
    assert words['first_music_sample'] == manifest['next_sample'] == 6667200
    assert [words[k] + TIDE for k in ('blast', 'stop', 'seat')] == [11569, 11584, 11585]
    for name, digest in words['sha256'].items():
        assert sha(WORDS / name) == digest, name
    for folder, names in [
        (HUMAN, ['master.mp4', 'chapter-foley.wav', 'human.srt', 'water-tail.wav']),
        (PATCH, ['meme.mp4', 'events.csv', 'beats.csv', 'windows.csv', 'sources.csv', 'human.srt']),
        (PHONE.parent, ['phone.mp4']),
    ]:
        checks = dict(
            line.split(maxsplit=1)[::-1] for line in (folder / 'SHA256SUMS').read_text().splitlines()
        )
        for name in names:
            assert sha(folder / name) == checks[name], folder / name
    credits = json.loads((CREDITS / 'inputs.json').read_text())
    for source in [
        RIVER / 'jiangyue.mp4',
        RIVER / 'loop.mp4',
        CREDITS / 'shore.json',
        CREDITS / 'orca-safe.png',
        SCREEN,
    ]:
        assert credits[source.name] == sha(source), source
    frames = json.loads((CREDITS / 'shore.json').read_text())
    assert sorted(map(int, frames)) == list(range(480, 720)) and len(set(frames.values())) == 240
    assert sha(SCREEN) == '495e5302eb19cc9fe2ea547f23b91a9e4c86ef7aa60d590c1fdbb99e3ae06cf7'
    for path, count in [
        (THREE / 'opening.mp4', 53),
        (NEWS / 'news.mp4', TIDE - JAN),
        (WORDS / 'words.mp4', 1320),
        (THREE / 'climax.mp4', 240),
        (PHONE, 72),
        (HUMAN / 'master.mp4', MOON - PRESS),
        (PATCH / 'meme.mp4', 180),
        (RIVER / 'jiangyue.mp4', 720),
        (CREDITS / 'master.mp4', END - MOON),
    ]:
        v = probe(path)['streams'][0]
        if path.parent in (THREE, RIVER, CREDITS):
            assert all(
                v.get(k) == 'bt709' for k in ('color_space', 'color_transfer', 'color_primaries')
            ), path
        assert (
            v['width'],
            v['height'],
            v['avg_frame_rate'],
            int(v['nb_frames']),
            float(v['start_time']),
        ) == (1920, 1080, '30/1', count, 0), path
        assert str(path.relative_to(TREES)) in data['sha256']
    assert [(at, s.frames) for at, s in segments() if at >= JAN] == [
        (JAN, 8262),
        (TIDE, 1320),
        (ACTOR, 168),
        (ACTOR + 168, 72),
        (PRESS, 2520),
        (PRESS + 2520, 180),
        (TOKEN, 180),
        (TOKEN + 180, 1440),
        (PRESS + 4320, 1440),
        (PRESS + 5760, 2700),
        (PRESS + 8460, 1620),
        (PRESS + 10080, 1440),
        (MOON, 5400),
    ]


def cached(s):
    if s.src.parent == WORK:
        return s.src
    key = hashlib.sha256((str(s) + sha(s.src) + str(AVC)).encode()).hexdigest()[:20] + '.mp4'
    # Only the retained montage and tool inserts share the earlier encode recipe.
    locations = [WORK]
    if s.src.parent in (base.FALL, base.SWARM):
        locations.extend([V5.parent / 'work', base.WORK])
    for cache in locations:
        candidate = cache / key
        if candidate.is_file() and int(probe(candidate)['streams'][0]['nb_frames']) == s.frames:
            return candidate
    return None


def reel(s):
    path = cached(s)
    if path:
        return path
    key = hashlib.sha256((str(s) + sha(s.src) + str(AVC)).encode()).hexdigest()[:20] + '.mp4'
    path = WORK / key
    src = probe(s.src)['streams'][0]
    assert int(src['nb_frames']) >= s.stop
    temp = path.with_suffix('.part.mp4')
    if (
        not s.first
        and (s.stop == int(src['nb_frames']) or s.src == THREE / 'climax.mp4')
        and src.get('color_space') == 'bt709'
        and src['codec_name'] == 'h264'
        and src['pix_fmt'] == 'yuv420p'
        and not s.effect
        and not s.length
    ):
        with render_lock():
            ff(
                '-i',
                s.src,
                '-map',
                '0:v:0',
                '-c:v',
                'copy',
                '-frames:v',
                str(s.frames),
                '-video_track_timescale',
                '30000',
                temp,
            )
    else:
        matrix = (
            '' if src.get('color_space') == 'bt709' else ':in_color_matrix=bt601:out_color_matrix=bt709'
        )
        timing = ''
        if s.length:
            timing = f'settb=1/90000,setpts=(PTS-STARTPTS)*{s.frames}/{s.stop-s.first},fps=30,tpad=stop=2:stop_mode=clone,'
        vf = f'trim=end_frame={s.stop-s.first},setpts=PTS-STARTPTS,{s.effect}{timing}scale=1920:1080:flags=lanczos{matrix},setsar=1,settb=1/30,setpts=N'
        with render_lock():
            ff(
                '-threads',
                '2',
                '-ss',
                f'{s.first/30:.9f}',
                '-i',
                s.src,
                '-an',
                '-vf',
                vf,
                '-frames:v',
                str(s.frames),
                *AVC,
                '-preset',
                'veryfast',
                '-crf',
                '15',
                '-video_track_timescale',
                '30000',
                temp,
            )
    v = probe(temp)['streams'][0]
    assert int(v['nb_frames']) == s.frames and v['time_base'] == '1/30000'
    temp.replace(path)
    return path


# Allocate more bits to quick camera motion. Independent closed sections allow
# the 3D teams to take back the shared GPU/CPU lock between encoding passes.
REVIEW_RATES = {
    0: 1450,
    53: 695,
    JAN: 326,
    TIDE: 872,
    ACTOR: 1570,
    ACTOR + 168: 206,
    PRESS + 2520: 209,
    PRESS + 4320: 166,
    PRESS + 5760: 175,
    PRESS + 8460: 168,
    PRESS + 10080: 322,
    MOON: 182,
}


def blocks():
    group = []
    for at, shot in segments():
        if at in REVIEW_RATES:
            if group:
                yield start, group
            start = at
            group = []
        group.append(shot)
    yield start, group


def sequence(path, parts):
    path.write_text(''.join(f"file '{item}'\nduration {count/30:.9f}\n" for item, count in parts))


def review_block(start, group):
    rate = REVIEW_RATES[start]
    parts = [(reel(s), s.frames) for s in group]
    frames = sum(s.frames for s in group)
    options = [*AVC, '-preset', 'fast', '-b:v', f'{rate}k', '-video_track_timescale', '30000']
    key = hashlib.sha256(str((parts, options, [sha(p) for p, _ in parts])).encode()).hexdigest()[:20]
    dest = WORK / f'review-{start}-{key}.mp4'
    if dest.is_file() and int(probe(dest)['streams'][0]['nb_frames']) == frames:
        return dest
    with tempfile.TemporaryDirectory(dir=WORK) as d:
        tmp = Path(d)
        seq = tmp / 'list.txt'
        sequence(seq, parts)
        for stage in (1, 2):
            print('review', start, rate, 'pass', stage, flush=True)
            target = ['-f', 'null', '-'] if stage == 1 else [tmp / 'block.mp4']
            with render_lock():
                ff(
                    '-threads',
                    '2',
                    '-f',
                    'concat',
                    '-safe',
                    '0',
                    '-i',
                    seq,
                    '-an',
                    '-vf',
                    'scale=1280:720:flags=lanczos',
                    *options,
                    '-pass',
                    str(stage),
                    '-passlogfile',
                    tmp / 'x264',
                    *target,
                )
        assert int(probe(tmp / 'block.mp4')['streams'][0]['nb_frames']) == frames
        (tmp / 'block.mp4').replace(dest)
    return dest


def encode():
    verify_inputs()
    (OUT / 'entry.json').write_text(
        json.dumps(
            dict(
                picture=str(Path(__file__).resolve()),
                titles=export.__code__.co_filename,
                news=sha(NEWS / 'manifest.json'),
            ),
            indent=2,
        )
    )
    export()
    order = []
    with (OUT / 'cuts.csv').open('w', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(['in', 'out_exclusive', 'source', 'source_in', 'source_out', 'filter'])
        for at, s in segments():
            print(at, s.src, flush=True)
            order.append((reel(s), s.frames))
            writer.writerow([at, at + s.frames, s.src.relative_to(TREES), s.first, s.stop, s.effect])
    with render_lock():
        mix()
    audio = ['-f', 'f32le', '-ar', '48000', '-ac', '2', '-i', WORK / 'mix.f32']
    review = [(review_block(start, g), sum(s.frames for s in g)) for start, g in blocks()]
    with tempfile.TemporaryDirectory(dir=WORK) as folder:
        tmp = Path(folder)
        for movie, parts, rate in [(MASTER, order, '224k'), (REVIEW, review, '96k')]:
            seq = tmp / 'shots.txt'
            sequence(seq, parts)
            with render_lock():
                ff(
                    '-f',
                    'concat',
                    '-safe',
                    '0',
                    '-i',
                    seq,
                    *audio,
                    '-map',
                    '0:v',
                    '-map',
                    '1:a',
                    '-c:v',
                    'copy',
                    # Normalize SPS colour tags on each closed GOP, including
                    # inserts whose PNG inputs carried the sRGB transfer tag.
                    '-bsf:v',
                    'h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1',
                    '-color_primaries',
                    'bt709',
                    '-color_trc',
                    'bt709',
                    '-colorspace',
                    'bt709',
                    '-c:a',
                    'aac',
                    '-b:a',
                    rate,
                    '-movflags',
                    '+faststart',
                    tmp / movie,
                )
            assert int(probe(tmp / movie)['streams'][0]['nb_frames']) == END
        assert (tmp / REVIEW).stat().st_size < 50000000
        for name in (MASTER, REVIEW):
            (tmp / name).replace(OUT / name)


if __name__ == '__main__':
    encode()
