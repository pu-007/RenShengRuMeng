"""Build V4 from per-shot, closed-GOP picture reels and a continuous PCM edit."""

import hashlib
import fcntl
import json
from pathlib import Path
import sys
import tempfile
from dataclasses import dataclass, replace

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'v3'))
from build import TREES, FALL, SWARM, PAPER, WORDS, CREDITS, LOCK, RATE, STEP, read, sha, probe, ff

WORK = HERE / 'work'
OUT = HERE / 'out'
THREE = TREES / 'v3-fall/v3/fall/three/out'
HUMAN = TREES / 'v2-human/v3/human/press/out'
ADA = TREES / 'v2-human/v3/human/ada/out'
MATH = PAPER.parent / 'math/v2'
PORTRAITS = PAPER.parent / 'portraits'
STOCK = PAPER.parent / 'stock.png'
MASTER = 'rsrm-v4-master.mp4'
REVIEW = 'rsrm-v4-review.mp4'
JAN = 759 + 1140
BULLETIN = JAN + 7092
TIDE = JAN + 8262
PRESS = TIDE + 1560
MOON = PRESS + 9900
FULL = MOON - 1350
# Only remove unvoiced static holds. The plucked-string stem runs continuously.
GAPS = [(3990, 4035), (5055, 5193)]


def credit(f):
    assert 1350 <= f <= 8518 and not any(a < f < b for a, b in GAPS)
    return FULL + f - sum(b - a for a, b in GAPS if b <= f)


END = credit(8518)


@dataclass(frozen=True)
class Shot:
    src: Path
    first: int
    stop: int
    effect: str = ''
    length: int = 0

    @property
    def frames(self):
        return self.length or self.stop - self.first


def news_shots(year, first, stop):
    clips = []
    for cue in json.loads((PORTRAITS / 'manifest.json').read_text())['cues']:
        a, b = cue['in'], cue['out']
        if a >= stop or b <= first:
            continue
        assert first <= a < b <= stop
        if a > first:
            clips.append(Shot(year, first, a))
        clips.append(Shot(PORTRAITS / cue['file'], 0, b - a))
        first = b
    if first < stop:
        clips.append(Shot(year, first, stop))
    return clips


def paper_margin(width, height):
    # Keep source footnotes clear of a player's bottom-aligned subtitles.
    return (
        f'scale={width}:{height}:flags=lanczos[page];movie={STOCK}:dec_threads=1,'
        'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,'
        'loop=loop=-1:size=1:start=0,settb=1/30,setpts=N,fps=30[paper];'
        f'[paper][page]overlay={(1920 - width) // 2}:0:shortest=1,'
    )


def shots():
    opening = FALL / 'opening.mp4'
    swarm = SWARM / 'master.mp4'
    year = PAPER / 'paper-1080p.mp4'
    full = CREDITS / 'full.mp4'
    # Hold the play count and IPO date for reading, leaving the proof claim to the bulletin.
    # The loom insert follows the first pass of the shuttle with a detail of the weave.
    loom = 'crop=1260:708:330:240,'
    phone = (
        "drawbox=x=77:y=293:w=287:h=4:color=0xE9BD73:t=fill:enable='between(n,111,221)',"
        "drawbox=x=539:y=133:w=656:h=437:color=0xB7301D:t=4:enable='between(n,222,332)',"
    )
    news = [
        *news_shots(year, 0, 1932),
        Shot(WORK / 'queue.mp4', 0, 150),
        *news_shots(year, 2082, 6792),
        Shot(WORK / 'jobs.mp4', 0, 150),
        Shot(WORK / 'transit.mp4', 0, 126, length=150),
        Shot(MATH / 'insert.mp4', 0, 570),
    ]
    press = HUMAN / 'master.mp4'
    return [
        Shot(THREE / 'opening.mp4', 0, 53),
        Shot(opening, 53, 395),
        Shot(opening, 395, 455, length=86),
        Shot(opening, 455, 482, length=38),
        Shot(opening, 519, 759),
        Shot(swarm, 0, 618),
        Shot(swarm, 618, 674, loom),
        Shot(swarm, 674, 1140),
        *(replace(s, effect=paper_margin(1760, 990)) for s in news),
        Shot(MATH / 'insert.mp4', 570, 930, paper_margin(1632, 918)),
        Shot(year, 8022, 8262),
        Shot(WORDS / 'words-12.mp4', 0, 1320),
        Shot(THREE / 'climax.mp4', 0, 240),
        Shot(press, 0, 2430),
        Shot(ADA / 'ada.mp4', 0, 900),
        Shot(press, 3330, 9900),
        Shot(full, 1350, 3990),
        Shot(full, 4035, 4473),
        Shot(full, 4473, 5055, phone),
        Shot(full, 5193, 8518),
    ]


def verify():
    data = json.loads((HERE / 'inputs.json').read_text())
    for path, value in data['sha256'].items():
        assert sha(TREES / path) == value, path
    edits = shots()
    manifest = json.loads((PORTRAITS / 'manifest.json').read_text())
    assert manifest['base_sha256'] == sha(PAPER / 'paper-1080p.mp4')
    for cue in manifest['cues']:
        clip = PORTRAITS / cue['file']
        assert sha(clip) == cue['sha256'] and sum(s.src == clip for s in edits) == 1, clip
    for src in {s.src for s in edits}:
        v = probe(src)['streams'][0]
        assert v['avg_frame_rate'] == '30/1' and float(v['start_time']) == 0, src
        assert int(v['nb_frames']) == (
            780 if src.parent == FALL else max(s.stop for s in edits if s.src == src)
        ), src
        assert (v['width'], v['height']) == ((1280, 720) if src.parent == CREDITS else (1920, 1080))
        if src.parent in (THREE, ADA) or src.name == 'words-12.mp4':
            assert str(src.relative_to(TREES)) in data['sha256']
    assert sum(s.frames for s in edits) == END
    year = read(PAPER / 'year.wav')
    assert np.array_equal(read(SWARM / 'mix44.wav')[1140 * STEP :], year[: 180 * STEP])
    mix = read(MATH / 'mix.wav')
    assert len(mix) == len(read(MATH / 'foley.wav')) == 930 * STEP
    assert np.array_equal(mix[:STEP], year[7092 * STEP : 7093 * STEP])
    assert np.array_equal(mix[-STEP:], year[8021 * STEP : 8022 * STEP])


def soundtrack(path):
    year = read(PAPER / 'year.wav')

    def write(d):
        assert d.dtype == np.float32 and np.max(np.abs(d)) < 1
        d.tofile(dest)

    with path.open('wb') as dest:
        write(read(FALL / 'mix.wav')[: 759 * STEP])
        write(read(SWARM / 'mix44.wav')[: 1140 * STEP])
        write(year[: 7092 * STEP])
        write(read(MATH / 'mix.wav'))  # Already includes the news team's new Foley.
        write(year[8022 * STEP : 8262 * STEP])
        write(read(WORDS / 'mix.wav') * np.float32(10 ** (-0.4 / 20)))
        human = read(HUMAN / 'chapter-music.wav') + read(HUMAN / 'chapter-foley.wav')
        assert len(human) == 9900 * STEP
        human[-2400:] *= np.linspace(1, 0, 2400)[:, None]
        write(human)
        region = slice(1350 * STEP, (1350 + END - MOON) * STEP)
        fx = read(CREDITS / 'full-foley.wav')
        assert not fx[2100 * STEP :].any()
        score = read(CREDITS / 'full-music.wav')[region] + fx[region]
        score[-90 * STEP :] *= np.linspace(1, 0, 90 * STEP)[:, None]
        write(score)
    assert path.stat().st_size == END * STEP * 8


AVC = [
    '-c:v',
    'libx264',
    '-threads:v',
    '2',
    '-pix_fmt',
    'yuv420p',
    '-colorspace',
    'bt709',
    '-color_primaries',
    'bt709',
    '-color_trc',
    'bt709',
    '-r',
    '30',
    '-g',
    '120',
]


def reel(s):
    key = hashlib.sha256((str(s) + sha(s.src) + str(AVC)).encode()).hexdigest()[:20]
    path = WORK / (key + '.mp4')
    if path.exists():
        cached = probe(path)['streams'][0]
        if int(cached['nb_frames']) == s.frames and cached['pix_fmt'] == 'yuv420p':
            return path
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


def encode(dest):
    edits = shots()
    paths = []
    for s in edits:
        with open(LOCK, 'a') as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            print(s.src.name, s.first, s.stop, flush=True)
            paths.append(reel(s))
    with open(LOCK, 'a') as lock, tempfile.TemporaryDirectory(dir=WORK) as td:
        fcntl.flock(lock, fcntl.LOCK_EX)
        tmp = Path(td)
        bus = tmp / 'mix.f32'
        soundtrack(bus)
        order = tmp / 'reels.txt'
        order.write_text(
            ''.join(
                f"file '{p}'" + chr(10) + f'duration {s.frames/30:.9f}' + chr(10)
                for p, s in zip(paths, edits)
            )
        )
        audio = ['-f', 'f32le', '-ar', str(RATE), '-ac', '2', '-i', bus]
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
            tmp / MASTER,
        )
        assert int(probe(tmp / MASTER)['streams'][0]['nb_frames']) == END
        for stage in (1, 2):
            print('Review', stage, flush=True)
            target = (
                ['-an', '-f', 'null', '-']
                if stage == 1
                else ['-map', '1:a', '-c:a', 'aac', '-b:a', '88k', '-movflags', '+faststart', tmp / REVIEW]
            )
            ff(
                '-threads',
                '2',
                '-an',
                '-i',
                tmp / MASTER,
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
                tmp / 'x264',
                *target,
            )
        assert (tmp / REVIEW).stat().st_size < 50_000_000
        dest.mkdir(exist_ok=True)
        for name in (MASTER, REVIEW):
            (tmp / name).replace(dest / name)


if __name__ == '__main__':
    verify()
    encode(OUT)
