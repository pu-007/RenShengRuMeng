"""Assemble high-quality reels, encode the review by chapter, then mux continuous AAC."""

import csv
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from film import (
    prior,
    START,
    LENGTHS,
    END,
    OUT,
    WORK,
    HERE,
    TREES,
    base,
    FALL,
    TOOLS,
    NEWS,
    WORDS,
    HUMAN,
    ESSAY,
    CREDITS,
    RIVER,
    WATER,
    SUBS,
    DYLAN,
    BACKING,
    ZITHER,
    MASTER,
    REVIEW,
    AVC,
    Shot,
    ff,
    sha,
    probe,
    sequence,
    render_lock,
    timeline,
    srt,
    length,
)
import letterpress
from music import DRY, KEYS, GUZHENG, SUMMARY, HARD, score, combine
from picture import cached, shots as previous

PICTURES = {
    'opening': FALL / 'opening.mp4',
    'titles': WORK / 'titles.mp4',
    'montage': base.FALL / 'opening.mp4',
    'tools': TOOLS / 'picture-aligned.mp4',
    'news': NEWS / 'news.mp4',
    'words': WORDS / 'words.mp4',
    'climax': prior.FALL / 'climax.mp4',
    'phone': HUMAN / 'phone.mp4',
    'questions': WORDS / 'questions.mp4',
    'human': HUMAN / 'human.mp4',
    'credits': CREDITS / 'master.mp4',
}
RATES = dict(
    opening=1200,
    titles=650,
    tools=610,
    news=324,
    words=755,
    climax=1450,
    phone=230,
    questions=395,
    human=181,
    credits=202,
)


def shots(name):
    src = PICTURES[name]
    if name == 'montage':
        return previous()[2:6]
    if name == 'tools':
        return [Shot(src, 0, 618), Shot(src, 618, 674, 'crop=1260:708:330:240,'), Shot(src, 674, 1140)]
    if name == 'human':
        edges = [0, 3600, 5940, 7380, 10800, 12150, LENGTHS[name]]
        return [
            Shot(ESSAY / 'q3.mp4', 0, b - a) if a == 5940 else Shot(src, a, b)
            for a, b in zip(edges, edges[1:])
        ]
    return [Shot(src, 0, LENGTHS[name])]


def verify_file(name):
    path = PICTURES[name]
    v = probe(path)['streams'][0]
    assert (v['width'], v['height'], v['avg_frame_rate'], float(v['start_time'])) == (
        1920,
        1080,
        '30/1',
        0,
    ), path
    if name != 'montage':
        assert int(v['nb_frames']) == LENGTHS[name], (name, v['nb_frames'])
    assert sum(s.frames for s in shots(name)) == LENGTHS[name]


def source_manifest():
    paths = [
        *PICTURES.values(),
        *DRY.values(),
        KEYS,
        GUZHENG,
        DYLAN,
        BACKING,
        ZITHER,
        WATER,
        RIVER / 'jiangyue.mp4',
        HUMAN / 'water-tail.wav',
        ESSAY / 'q3.mp4',
        ESSAY / 'human.mp4',
        ESSAY / 'events.csv',
        ESSAY / 'sources.csv',
        ESSAY / 'windows.csv',
        SUBS / 'film.srt',
        SUBS / 'reading.csv',
        FALL.parent / 'cue.csv',
        prior.FALL.parent / 'cue.csv',
        TOOLS / 'frames.csv',
        NEWS / 'keys.csv',
        NEWS / 'events.csv',
        CREDITS / 'cuts.csv',
        CREDITS / 'small.mp4',
        SUMMARY,
        HARD,
        OUT / 'measurements-V8-R3.json',
        SUBS / 'sources.csv',
        WORDS / 'manifest.json',
        CREDITS / 'evidence.json',
        CREDITS / 'type.json',
    ]
    for song in [SUMMARY, HARD]:
        paths.append(song.with_name(song.name.replace('R3', 'R2')))
    for recording in json.loads((OUT / 'measurements-V8-R3.json').read_text()).values():
        original = Path(recording['source']['path'])
        assert sha(original) == recording['source']['sha256']
        paths.append(original)
    paths.extend(sorted(SUBS.glob('*.tsv')))
    for folder in (NEWS, WORDS, CREDITS, ESSAY):
        paths.extend(sorted(folder.glob('*.csv')))
    references = [(WORDS, 'words'), (WORDS, 'questions'), (CREDITS, 'verified'), (NEWS, 'manifest')]
    for folder, name in references:
        report = folder / (name + '.json')
        for filename, digest in json.loads(report.read_text())['sha256'].items():
            if folder / filename in paths:
                assert sha(folder / filename) == digest, filename
    for row in (HUMAN / 'SHA256SUMS').read_text().splitlines():
        digest, filename = row.split(maxsplit=1)
        if HUMAN / filename in paths:
            assert sha(HUMAN / filename) == digest, filename
    assert (
        sha(CREDITS / 'master.mp4') == '55795f974c76c3280b4ffadb25c99a8ae1299eea5d48011a8f288d64d289b72a'
    )
    assert sha(HUMAN / 'human.mp4') == '6defb3546ddb77593a3b999edfed7cb22ffec1cbf9b507386b5688521311dad0'
    assert sha(DRY['human']) == '0b30737af15db61e2c00850c7d28fa831804b7159abedbfdca8f8e90ac672b48'
    assert sha(PICTURES['opening']) == '7b4c96e2d204d7d41bba60c0d8938b367945bccd53caf6dcd6d9dda7f3367a23'
    assert sha(ESSAY / 'q3.mp4') == '2e5a8a13a9a07107ace994f1eb1c586e713377d8cd03a6a786514ca43215b774'
    assert sha(ESSAY / 'human.mp4') == '1255937d80e3a2f7f30112bce2a459552c35dd82b16b5a25e4392b611ae88ef1'
    q3 = probe(ESSAY / 'q3.mp4')['streams'][0]
    assert (q3['width'], q3['height'], q3['avg_frame_rate'], int(q3['nb_frames'])) == (
        1920,
        1080,
        '30/1',
        1440,
    )
    hashes = {
        str(p.relative_to(TREES) if p.is_relative_to(TREES) else p): sha(p)
        for p in sorted(set(paths))
        if p.parent != WORK
    }
    assert (
        sha(RIVER / 'jiangyue.mp4') == '8b91f4c584de22312a5cfb3201c3bc6c571d98cce730bf0540488c5cf705dc3e'
    )
    commits = {}
    for tree in sorted({p.relative_to(TREES).parts[0] for p in paths if p.is_relative_to(TREES)}):
        ref = '4260425' if tree == HERE.parent.name else 'HEAD'
        commits[tree] = subprocess.check_output(
            ['git', '-C', TREES / tree, 'rev-parse', ref], text=True
        ).strip()
    return dict(commits=commits, sha256=hashes)


def reel(shot):
    if shot.src.parent == WORK:
        return shot.src
    if shot.src == PICTURES['montage']:
        path = cached(shot)
        if path:
            return path
    video = probe(shot.src)['streams'][0]
    matrix = video.get('color_space')
    direct = (
        shot.first == 0
        and shot.stop == int(video['nb_frames'])
        and not shot.effect
        and not shot.length
        and matrix == 'bt709'
        and video['codec_name'] == 'h264'
        and video['pix_fmt'] == 'yuv420p'
    )
    if direct and video['time_base'] == '1/30000' and len(probe(shot.src)['streams']) == 1:
        return shot.src
    ident = hashlib.sha256(str((shot, sha(shot.src), AVC, direct)).encode()).hexdigest()[:20]
    dst = WORK / (ident + '.mp4')
    if shot.src == PICTURES['tools'] and (prior.WORK / dst.name).exists():
        old = prior.WORK / dst.name
        if int(probe(old)['streams'][0]['nb_frames']) == shot.frames:
            return old
    if dst.exists() and int(probe(dst)['streams'][0]['nb_frames']) == shot.frames:
        return dst
    tmp = dst.with_suffix('.part.mp4')
    command = ['-threads', '2', '-ss', f'{shot.first / 30:.9f}', '-i', shot.src, '-map', '0:v:0', '-an']
    if direct:
        command += ['-c:v', 'copy']
    else:
        color = '' if matrix == 'bt709' else ':in_color_matrix=bt601:out_color_matrix=bt709'
        timing = ''
        if shot.length:
            timing = f'settb=1/90000,setpts=PTS*{shot.frames}/{shot.stop - shot.first},fps=30,tpad=stop=2:stop_mode=clone,'
        vf = f'trim=end_frame={shot.stop - shot.first},setpts=PTS-STARTPTS,{shot.effect}{timing}scale=1920:1080:flags=lanczos{color},setsar=1,settb=1/30,setpts=N'
        command += ['-vf', vf, *AVC, '-threads:v', '6', '-preset', 'veryfast', '-crf', '12']
    with render_lock():
        ff(*command, '-frames:v', str(shot.frames), '-video_track_timescale', '30000', tmp)
    stream = probe(tmp)['streams'][0]
    assert int(stream['nb_frames']) == shot.frames and stream['time_base'] == '1/30000'
    tmp.replace(dst)
    return dst


def review_block(name, parts, offset, frames):
    rate = RATES[name]
    options = [*AVC, '-preset', 'fast', '-b:v', f'{rate}k', '-video_track_timescale', '30000']
    if name not in ('tools', 'climax'):
        options.extend(['-threads:v', '6'])
    key = hashlib.sha256(
        str(([(sha(p), n) for p, n in parts], offset, frames, options)).encode()
    ).hexdigest()[:20]
    dst = WORK / f'review-{name}-{offset}-{key}.mp4'
    if name in ('tools', 'climax') and (prior.WORK / dst.name).is_file():
        old = prior.WORK / dst.name
        if int(probe(old)['streams'][0]['nb_frames']) == frames:
            return old
    if dst.is_file() and int(probe(dst)['streams'][0]['nb_frames']) == frames:
        return dst
    with tempfile.TemporaryDirectory(dir=WORK) as folder:
        tmp = Path(folder)
        sequence(tmp / 'list.txt', parts)
        for stage in (1, 2):
            target = ['-f', 'null', '-'] if stage == 1 else [tmp / 'block.mp4']
            print(name, offset, frames, rate, stage, flush=True)
            with render_lock():
                ff(
                    '-threads',
                    '2',
                    '-f',
                    'concat',
                    '-safe',
                    '0',
                    '-ss',
                    f'{offset / 30:.9f}',
                    '-i',
                    tmp / 'list.txt',
                    '-an',
                    '-vf',
                    'scale=1280:720:flags=lanczos',
                    *options,
                    '-frames:v',
                    str(frames),
                    '-pass',
                    str(stage),
                    '-passlogfile',
                    tmp / 'log',
                    *target,
                )
        assert int(probe(tmp / 'block.mp4')['streams'][0]['nb_frames']) == frames
        (tmp / 'block.mp4').replace(dst)
    return dst


def prepare(name):
    group = ['titles', 'montage'] if name == 'titles' else [name]
    primary = []
    for key in group:
        verify_file(key)
        primary.extend((reel(s), s.frames) for s in shots(key))
    if name == 'human':
        # Each question has its own source, closed GOP and cache key.
        return primary, [(review_block(name, [(p, n)], 0, n), n) for p, n in primary]
    count = sum(n for _, n in primary)
    boundaries = {
        'news': [2700, 5400],
        'credits': [870, 2310],
    }
    cuts = [0, *boundaries.get(name, []), count]
    review = [(review_block(name, primary, a, b - a), b - a) for a, b in zip(cuts, cuts[1:])]
    return primary, review


def captions():
    path = SUBS / 'film.srt'
    rows = list(srt(path))
    assert all(a[1] + 3 <= b[0] for a, b in zip(rows, rows[1:]))
    subprocess.run(
        [sys.executable, SUBS / 'build.py', '--check', '--timeline', OUT / 'timeline.csv'], check=True
    )
    shifted = []
    for key, start in START.items():
        local = SUBS / (key + '.tsv')
        if not local.exists():
            continue
        with local.open(encoding='utf-8-sig') as file:
            for row in csv.DictReader(file, delimiter='\t'):
                if not row['start']:
                    continue
                a, b = int(row['start']), int(row['stop'])
                assert 0 <= a < b <= LENGTHS[key] and int(row['in']) <= a < b <= int(
                    row['out_exclusive']
                ), row
                shifted.append((a + start, b + start, row['text']))
    assert all(b <= 270 or a >= 465 for a, b, _ in rows)
    assert all(b <= 7561 or a >= 8237 for a, b, _ in rows)
    assert all(b <= 18449 or a >= 18809 for a, b, _ in rows)
    assert all('AI 助教' not in line for _, _, line in rows)
    assert rows == shifted, [(a, b) for a, b in zip(rows, shifted) if a != b][:3]
    for a, b, line in rows:
        assert (
            b - a >= 54
            and length(line) * 30 / (b - a) <= 6
            and max(map(length, line.splitlines())) <= 18
        ), (a, b, line)
    for movie in (MASTER, REVIEW):
        dest = (OUT / movie).with_suffix('.srt')
        dest.write_bytes(path.read_bytes())
        assert list(srt(dest)) == rows
    return rows


def audio_stream(rate):
    # One uninterrupted encode per version. Reuse it only for identical PCM.
    key = sha(WORK / 'mix.f32')[:24]
    path = WORK / f'{key}-{rate}.m4a'
    if not path.exists():
        temp = path.with_suffix('.partial.m4a')
        with render_lock():
            ff(
                '-f',
                'f32le',
                '-ar',
                '48000',
                '-ac',
                '2',
                '-i',
                WORK / 'mix.f32',
                '-c:a',
                'aac',
                '-b:a',
                rate,
                temp,
            )
        temp.replace(path)
    assert int(probe(path)['streams'][0]['duration_ts']) == END * 1600
    return path


def mux(parts, dest, rate):
    sequence(WORK / 'reels.txt', parts)
    audio = audio_stream(rate)
    with render_lock():
        ff(
            '-f',
            'concat',
            '-safe',
            '0',
            '-i',
            WORK / 'reels.txt',
            '-i',
            audio,
            '-map',
            '0:v',
            '-map',
            '1:a',
            '-c:v',
            'copy',
            '-bsf:v',
            'h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1',
            '-color_primaries',
            'bt709',
            '-color_trc',
            'bt709',
            '-colorspace',
            'bt709',
            '-c:a',
            'copy',
            '-movflags',
            '+faststart',
            dest,
        )
    assert int(probe(dest)['streams'][0]['nb_frames']) == END


def encode():
    timeline()
    captions()
    before = source_manifest()
    reference = HERE / 'inputs.json'
    if reference.exists():
        assert before['sha256'] == json.loads(reference.read_text())['sha256']
    letterpress.render()
    master = []
    review = []
    for name in RATES:
        main, small = prepare(name)
        master.extend(main)
        review.extend(small)
    with (OUT / 'cuts.csv').open('w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['chapter', 'start', 'stop', 'file', 'src_in', 'src_out', 'effect'])
        for name, start in START.items():
            for shot in shots(name):
                writer.writerow(
                    [
                        name,
                        start,
                        start + shot.frames,
                        shot.src.relative_to(TREES),
                        shot.first,
                        shot.stop,
                        shot.effect,
                    ]
                )
                start += shot.frames
    score()
    combine()
    with tempfile.TemporaryDirectory(dir=WORK) as folder:
        tmp = Path(folder)
        mux(review, tmp / REVIEW, '96k')
        assert (tmp / REVIEW).stat().st_size < 50000000, (tmp / REVIEW).stat().st_size
        mux(master, tmp / MASTER, '224k')
        assert before['sha256'] == source_manifest()['sha256']
        captions()
        for name in (MASTER, REVIEW):
            (tmp / name).replace(OUT / name)
    (OUT / 'inputs.json').write_text(json.dumps(before, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    if len(sys.argv) == 1:
        encode()
    else:
        for name in sys.argv[1:]:
            prepare(name)
