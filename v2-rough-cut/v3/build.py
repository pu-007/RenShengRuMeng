"""Build the V3 review from local chapter masters and PCM deliveries."""

import fcntl
import hashlib
import json
import subprocess as sp
import tempfile
from pathlib import Path

import numpy as np
from scipy.io import wavfile

HERE = Path(__file__).resolve().parent
TREES = HERE.parents[1]
OUT = HERE / 'out'
LOCK = '/tmp/rsrm-121-render.lock'
MASTER = 'v3-master.mp4'
REVIEW = 'v3-review.mp4'
STEP = 1600
RATE = 48000
FALL = TREES / 'v3-fall/v3/fall/out/chronology'
SWARM = TREES / 'v3-swarm/v3/swarm/out/phrased'
PAPER = TREES / 'v3-paper/v3/paper/out/year'
WORDS = TREES / 'v3-words/v3/words/out'
# The human team has resumed editing in the same output directory.
HUMAN_DIR = Path('v2-human/v3/human/coffee/out')
HUMAN = OUT / 'sources' / HUMAN_DIR
if not HUMAN.exists():
    HUMAN = TREES / HUMAN_DIR
CREDITS = TREES / 'v2-joins/v3/credits/out'
MUSIC = TREES / 'local/assets/audio'
DYLAN = MUSIC / 'times-they-are-a-changin-bob-dylan.mp3'
BACKING = MUSIC / '我要的幸福-孙燕姿-伴奏.mp3'
ZITHER = MUSIC / '纯筝版-在水一方-玉面小嫣然.mp3'
PERFORMANCE = Path('/var/tmp/rsrm-v3-fall/performance-v2.mp4')
# Video, source in/out (exclusive), score/mix, optional separate Foley.
CUTS = [
    (FALL / 'opening.mp4', 0, 759, FALL / 'mix.wav', None),
    (SWARM / 'master.mp4', 0, 1140, SWARM / 'mix44.wav', None),
    (PAPER / 'paper-1080p.mp4', 0, 8262, PAPER / 'year.wav', None),
    (WORDS / 'words-1080p.mp4', 0, 1560, WORDS / 'mix.wav', None),
    (HUMAN / 'master.mp4', 0, 12750, HUMAN / 'chapter-music.wav', HUMAN / 'chapter-foley.wav'),
    (CREDITS / 'full.mp4', 1350, 8518, CREDITS / 'full-music.wav', CREDITS / 'full-foley.wav'),
]
STARTS = [0]
for _, first, stop, _, _ in CUTS:
    STARTS.append(STARTS[-1] + stop - first)
_, TOOLS, JAN, TIDE, COFFEE, MOON, END = STARTS
FULL = MOON - 1350
CHAPTERS = [
    (0, '凌晨一点三十七分'),
    (TOOLS, '手上功夫'),
    (JAN, '人间消息'),
    (TIDE, '词潮'),
    (COFFEE, '咖啡与六问'),
    (COFFEE + 11400, '我要怎样的幸福'),
    (MOON, '江月'),
    (FULL + 2100, '幕后 · 调查'),
    (FULL + 3270, '幕后 · 协作'),
    (FULL + 5409, '幕后 · 返工'),
    (FULL + 6936, '幕后 · 制作与致谢'),
]


def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def ff(*args):
    return sp.check_output(
        [
            'ffmpeg',
            '-nostdin',
            '-y',
            '-v',
            'error',
            '-xerror',
            '-filter_threads',
            '1',
            '-filter_complex_threads',
            '1',
            *args,
        ]
    )


def probe(path):
    return json.loads(
        sp.check_output(['ffprobe', '-v', 'error', '-show_streams', '-show_chapters', '-of', 'json', path])
    )


def read(path):
    rate, data = wavfile.read(path, mmap=True)
    assert rate == RATE and data.shape[1] == 2 and data.dtype == np.float32, path
    return data


def verify_inputs():
    data = json.loads((HERE / 'inputs.json').read_text())
    for name, expected in data['sha256'].items():
        path = Path(name)
        source = HUMAN / path.name if path.parent == HUMAN_DIR else TREES / path
        if sha(source) != expected:
            raise ValueError(f'Input changed: {name}')
    for (src, _, stop, *_), expected in zip(CUTS, [780, 1140, 8262, 1560, 12750, 8518], strict=True):
        video = probe(src)['streams'][0]
        assert video['avg_frame_rate'] == '30/1' and video['start_time'] == '0.000000'
        assert int(video['nb_frames']) == expected >= stop, src
        assert (video['width'], video['height']) == ((1280, 720) if src.parent == CREDITS else (1920, 1080))
    assert np.array_equal(read(SWARM / 'mix44.wav')[1140 * STEP :], read(PAPER / 'year.wav')[: 180 * STEP])


def soundtrack(path):
    with path.open('wb') as bus:
        for video, first, stop, audio, fx in CUTS:
            score = read(audio)
            effects = read(fx) if fx else None
            for frame in range(first, stop, 300):
                block = slice(frame * STEP, min(frame + 300, stop) * STEP)
                pcm = score[block]
                if effects is not None:
                    pcm = pcm + effects[block]
                if video.parent == WORDS:
                    pcm = pcm * np.float32(10 ** (-0.4 / 20))  # words/finish.sh
                if video.parent == HUMAN and block.stop == stop * STEP:
                    # Mirror the outgoing half of the 50 ms water fade in credits/cut.py.
                    pcm[-2400:] *= np.linspace(1, 0, 2400)[:, None]
                assert np.max(np.abs(pcm)) < 1
                pcm.tofile(bus)
    assert path.stat().st_size == END * STEP * 8


def encode(tmp):
    bus = tmp / 'mix.f32'
    soundtrack(bus)
    meta = tmp / 'chapters.txt'
    with meta.open('w') as dest:
        print(';FFMETADATA1', file=dest)
        for (start, name), (stop, _) in zip(CHAPTERS, CHAPTERS[1:] + [(END, '')]):
            print(
                '[CHAPTER]',
                'TIMEBASE=1/30',
                f'START={start}',
                f'END={stop}',
                f'title={name}',
                sep=chr(10),
                file=dest,
            )
    inputs, filters = [], []
    for i, (src, first, stop, *_) in enumerate(CUTS):
        inputs.extend(['-threads', '1', '-an', '-i', src])
        chain = f'[{i}:v]trim=start_frame={first}:end_frame={stop},'
        # These three RGB exports used FFmpeg's default 601 conversion.
        if src.parent in (PAPER, HUMAN, CREDITS):
            chain += 'scale=1920:1080:flags=lanczos:in_color_matrix=bt601:out_color_matrix=bt709,'
        filters.append(chain + f'format=yuv420p,setsar=1,settb=1/30,setpts=N[v{i}]')
    count = len(CUTS)
    filters.append(
        ''.join(f'[v{i}]' for i in range(count)) + f'concat=n={count}:v=1:a=0,settb=1/30,setpts=N[v]'
    )
    video = [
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
    audio = ['-f', 'f32le', '-ar', str(RATE), '-ac', '2', '-i', bus]
    print('1080p master', flush=True)
    ff(
        *inputs,
        *audio,
        '-i',
        meta,
        '-filter_complex',
        ';'.join(filters),
        '-map',
        '[v]',
        '-map',
        f'{count}:a',
        '-map_chapters',
        str(count + 1),
        *video,
        '-preset',
        'veryfast',
        '-crf',
        '15',
        '-c:a',
        'aac',
        '-b:a',
        '224k',
        '-movflags',
        '+faststart',
        tmp / MASTER,
    )
    # 270 + 88 kb/s yields ~47.2 MB before MP4 indexing, including both tracks.
    for stage in (1, 2):
        print('Review pass', stage, flush=True)
        dest = (
            ['-an', '-f', 'null', '-']
            if stage == 1
            else [
                '-map',
                '1:a',
                '-map_chapters',
                '0',
                '-c:a',
                'aac',
                '-b:a',
                '88k',
                '-movflags',
                '+faststart',
                tmp / REVIEW,
            ]
        )
        ff(
            '-threads',
            '2',
            '-an',
            '-i',
            tmp / MASTER,
            *(audio if stage == 2 else []),
            '-map',
            '0:v:0',
            '-vf',
            'scale=1280:720:flags=lanczos',
            *video,
            '-preset',
            'fast',
            '-b:v',
            '270k',
            '-pass',
            str(stage),
            '-passlogfile',
            tmp / 'x264',
            *dest,
        )
    assert (tmp / REVIEW).stat().st_size < 50_000_000
    for name in (MASTER, REVIEW):
        (tmp / name).replace(OUT / name)


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    with open(LOCK, 'a') as lock, tempfile.TemporaryDirectory(dir=OUT) as work:
        fcntl.flock(lock, fcntl.LOCK_EX)
        verify_inputs()
        encode(Path(work))
