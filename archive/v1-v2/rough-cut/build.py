"""Local V2 rough cut from review files. Run with python -B rough-cut/build.py."""
import fcntl
import hashlib
import json
from pathlib import Path
import subprocess as sp
import tempfile

OUT = Path(__file__).resolve().parent / 'out'
CACHE = Path('work')
JOINS = CACHE / 'rsrm-joins'
INTRO = CACHE / 'rsrm-prologue/v2'
HUMAN = CACHE / 'rsrm-human'
RISE = OUT.parents[1] / 'work/v2-finale/blender/finale/distance/rise.mp4'
RATE, STEP = 44100, 1470
CLOSING = 8004 + 8640  # closing-preview includes 39 s from the human chapter
MOON = CLOSING + 8098
END = MOON + 420
MASTER = OUT / 'v2-rough-master.mp4'
DOWNLOAD = OUT / 'v2-rough-download.mp4'
CHAPTERS = [(0, '手与工具'), (2424, '全年新闻'), (6024, '眩晕与椅响'),
            (8004, '第二乐章'), (17814, '幕后报幕'), (CLOSING+5300, '手机 Orca'),
            (CLOSING+7158, '杯影与尾笛'), (MOON, '江月样片')]
VIDEO = [
    # Use the common picture without the audition label and A's master WAV.
    (INTRO / 'out/prologue-v2-full.mp4', 0, 2424),
    (CACHE / 'rsrm-news/year.mp4', 0, 3600),
    (CACHE / 'rsrm-vertigo/out/vertigo-v2.mp4', 0, 1980),
    (HUMAN / 'human-chapter.mp4', 0, 9810),
    (JOINS / 'closing-preview.mp4', 1170, 8218),
    (RISE, 0, 180),
]
# Timeline start of source f0, crossfade start and end on the global clock.
AUDIO = [
    (INTRO / 'audio/master-A.wav', 0, 0, 0),
    (JOINS / 'year.mp4', 0, 420, 444),
    (JOINS / 'bridge.mp4', 5724, 5880, 5910),
    (JOINS / 'chair-chapter.mp4', 7374, 7450, 7480),
    (HUMAN / 'chapter-mix.wav', 8004, 8214, 8244),
    (JOINS / 'closing-preview.mp4', CLOSING, 17580, 17610),
]


def ff(*args):
    return sp.check_output(['ffmpeg', '-nostdin', '-y', '-v', 'error', '-xerror',
                            '-filter_threads', '1', '-filter_complex_threads', '1', *args])


def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def soundtrack(path):
    inputs, filters = [], []
    # Dissolve only over material present on both tracks. Trim AAC padding at
    # each handoff and skip the end fades added for the standalone reviews.
    for i, (src, origin, start, end) in enumerate(AUDIO):
        stop = AUDIO[i+1][3] if i+1 < len(AUDIO) else END
        inputs.extend(['-threads', '1', '-i', src])
        filters.append(f'[{i}:a]aresample={RATE},aformat=sample_fmts=fltp:channel_layouts=stereo,'
                       f'atrim=start_sample={(start-origin)*STEP}:end_sample={(stop-origin)*STEP},'
                       f'asetpts=N/SR/TB[a{i}]')
        if i:
            filters.append(f'[{prev}][a{i}]acrossfade=ns={(end-start)*STEP}[m{i}]')
        prev = f'm{i}' if i else 'a0'
    ff(*inputs, '-filter_complex', ';'.join(filters), '-map', f'[{prev}]', '-f', 'f32le', path)
    assert path.stat().st_size == END * STEP * 8


def build(tmp):
    sources = {str(p): sha(p) for p, *_ in VIDEO + AUDIO}
    assert sources[str(RISE)] == '4cd912e338bd906b515596038149b7385fa51f88d0025ce58aad71018a7ee981'
    for p, *_ in AUDIO:
        if p.parent == JOINS:
            assert sources[str(p)] == json.loads(p.with_suffix('.json').read_text())['sha256']
    (OUT / 'inputs.json').write_text(json.dumps(sources, indent=2))
    mix = tmp / 'audio.f32'
    soundtrack(mix)
    meta = tmp / 'chapters.txt'
    with meta.open('w') as f:
        print(';FFMETADATA1', file=f)
        for (start, name), (stop, _) in zip(CHAPTERS, CHAPTERS[1:] + [(END, '')]):
            print(f'[CHAPTER]\nTIMEBASE=1/30\nSTART={start}\nEND={stop}\ntitle={name}', file=f)
    inputs, filters = [], []
    for i, (src, first, last) in enumerate(VIDEO):
        inputs.extend(['-threads', '1', '-i', src])
        chain = f'[{i}:v]trim=start_frame={first}:end_frame={last},'
        if src == RISE:
            chain += ('scale=1920:1080:flags=lanczos,tpad=stop_mode=clone:stop=120,'
                      'drawtext=fontfile=/usr/share/fonts/noto-cjk/NotoSansCJK-Regular.ttc:'
                      'text=人生如梦，一尊还酹江月。:fontsize=50:fontcolor=0xfff5e1:'
                      'x=(w-text_w)/2:y=965:box=1:boxcolor=0x08111c@0.86:boxborderw=12:'
                      "enable='gte(n,180)',")
        filters.append(chain + f'format=yuv420p,setsar=1,settb=1/30,setpts=N[v{i}]')
    count = len(VIDEO)
    filters.append(''.join(f'[v{i}]' for i in range(count)) + f'concat=n={count}:v=1:a=0,settb=1/30,setpts=N[v]')
    assert sum(b-a for _, a, b in VIDEO) + 120 == END
    shared = ['-c:v', 'libx264', '-threads:v', '2', '-preset', 'veryfast', '-pix_fmt',
              'yuv420p', '-r', '30', '-g', '120', '-c:a', 'aac', '-movflags', '+faststart']
    print('Encoding master', flush=True)
    ff(*inputs, '-f', 'f32le', '-ar', str(RATE), '-ac', '2', '-i', mix, '-i', meta,
       '-filter_complex', ';'.join(filters), '-map', '[v]', '-map', f'{count}:a',
       '-map_chapters', str(count+1), *shared, '-crf', '17', '-b:a', '192k', tmp / MASTER.name)
    (tmp / MASTER.name).replace(MASTER)
    print('Encoding download', flush=True)
    ff('-threads', '1', '-i', MASTER, '-f', 'f32le', '-ar', str(RATE), '-ac', '2',
       '-i', mix, '-map', '0:v', '-map', '1:a', '-map_chapters', '0',
       '-vf', 'scale=1280:720:flags=lanczos', *shared, '-crf', '25', '-maxrate', '900k',
       '-bufsize', '1600k', '-b:a', '96k', tmp / DOWNLOAD.name)
    (tmp / DOWNLOAD.name).replace(DOWNLOAD)


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    with open('/tmp/rsrm-121-render.lock', 'a') as lock, tempfile.TemporaryDirectory(dir=OUT) as tmp:
        fcntl.flock(lock, fcntl.LOCK_EX)
        build(Path(tmp))
