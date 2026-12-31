"""Create synchronized, equal-loudness audition pairs and a fixed-gain album of film cuts."""

import csv
import json
import sys

from tracks import OUT, RATE, V8, WORK, decode, ff, original, render_lock, sha

# isort: split
import numpy as np
import release
import soundfile as sf
from film import END, MASTER, STEP, alignment, decoded, measure, probe, stamp
from voices import level, target

release.WORK = WORK

EXCERPTS = [
    ('长叹、引文及《总结》', 180, 600),
    ('七月与滚动打字机', 5445, 5805),
    ('氩首拨、周期表与星辰', 7260, 8100),
    ('Dylan 唱段与新闻字幕', 8270, 8620),
    ('第三段收句、两次口琴接续、爆鸣、六问、预约与孙燕姿首句', 10470, 12630),
    ('《我要的幸福》唱段与字幕', 13950, 14370),
    ('器乐回接、马车毕业照与复旦', 17970, 18870),
    ('第四问收句至《很难》', 22620, 23400),
    ('公园、鲸与水声', 24659, 25469),
    ('江月与筝', 26579, 27149),
    ('署名与末尾四秒', 28559, END),
]


def album(pcm):
    pieces = []
    elapsed = 0
    cuts = {
        row['film_sample']: row['name'] + ' 器乐接点'
        for row in json.loads((OUT / 'splices.json').read_text())
    }
    cuts.update(
        {
            frame * STEP: name
            for frame, name in [
                (270, '总结'),
                (7575, '氩、Dylan 首拨'),
                (11415, '爆鸣'),
                (11430, '收乐'),
                (11431, '落座'),
                (11609, '六问'),
                (12209, '我要的幸福'),
                (18449, '马车题'),
                (18479, '快门'),
                (22949, '很难'),
                (25306, '鲸落'),
                (26789, '在水一方'),
                (28799, '江声'),
            ]
        }
    )
    with (OUT / '试听片段.csv').open('w', newline='', encoding='utf-8-sig') as stream:
        w = csv.writer(stream)
        w.writerow(
            ['试听入点', '全片入点', '全片出点', '起帧', '出帧不含', '内容', '接点（连听 → 全片）']
        )
        for label, a, b in EXCERPTS:
            data = pcm[a * STEP : b * STEP].copy()
            fade = np.sin(np.linspace(0, np.pi / 2, 960))[:, None] ** 2
            data[:960] *= fade
            data[-960:] *= fade[::-1]
            marks = [
                f'{title} {stamp(elapsed + n / STEP - a)} → {stamp(n / STEP)}'
                for n, title in sorted(cuts.items())
                if a * STEP <= n < b * STEP
            ]
            pieces.append(data)
            w.writerow([stamp(elapsed), stamp(a), stamp(b), a, b, label, ' / '.join(marks)])
            elapsed += b - a
    path = OUT / '人生如梦-V9-五曲连听.flac'
    raw = np.concatenate(pieces)
    temp = WORK / path.name
    sf.write(temp, raw, RATE, subtype='PCM_24')
    y = decode(temp)
    assert np.max(abs(y - raw)) < 1.3e-7 and temp.stat().st_size < 50_000_000
    temp.replace(path)
    print(path, path.stat().st_size, stamp(elapsed), sha(path), flush=True)


def ab(name, first):
    # Both passes use the same 24 s of the V8 master with its 70-cue SRT.
    origin = 7565 if name == 'dylan' else 12209
    offset = (first - origin) * STEP + (47308 if name == 'sun' else 0)
    portion = slice(offset, offset + 24 * RATE)
    pair = np.stack([original(name)[portion], decode(target(name))[portion]])
    fade = np.sin(np.linspace(0, np.pi / 2, 3840))[:, None] ** 2
    pair[:, :3840] *= fade
    pair[:, -3840:] *= fade[::-1]
    for piece in pair:
        piece *= 10 ** ((-20 - level(piece)['LUFS']) / 20)
        assert level(piece)['dBTP'] < -1.4
    wav = WORK / (name + '-pair.wav')
    sf.write(wav, pair.reshape(-1, 2), RATE, subtype='FLOAT')
    out = target(name).with_name(target(name).stem + '-AB.mp4')
    picture = V8 / 'out' / MASTER
    graph = (
        f'[0:v]trim=end_frame=720,settb=1/30,setpts=N+{first},'
        f"subtitles={picture.with_suffix('.srt')}:force_style='FontName=Noto Sans CJK SC,FontSize=18',"
        'scale=1280:720:flags=lanczos,setpts=PTS-STARTPTS,split=2[a][b];'
    )
    for key, label in [('a', 'A　原混'), ('b', 'B　V9')]:
        graph += f"[{key}]drawtext=font='Noto Sans CJK SC':text='{label}':fontsize=21:fontcolor=white:x=14:y=8:box=1:boxcolor=black@0.8:boxborderw=4[{key}1];"
    graph += '[a1][b1]concat=n=2:v=1:a=0[v]'
    ff(
        '-threads',
        '3',
        '-ss',
        str(first / 30),
        '-t',
        '24',
        '-i',
        picture,
        '-i',
        wav,
        '-filter_complex',
        graph,
        '-map',
        '[v]',
        '-map',
        '1:a',
        '-c:v',
        'libx264',
        '-threads',
        '6',
        '-crf',
        '17',
        '-preset',
        'veryfast',
        '-r',
        '30',
        '-g',
        '120',
        '-pix_fmt',
        'yuv420p',
        '-c:a',
        'aac',
        '-b:a',
        '320k',
        '-movflags',
        '+faststart',
        out,
    )
    video, audio = probe(out)['streams']
    assert int(video['nb_frames']) == 1440 and int(audio['duration_ts']) == 48 * RATE
    assert out.stat().st_size < 50000000
    y = decode(out).reshape(2, 24 * RATE, 2)
    stats = [level(part) for part in y]
    assert abs(stats[0]['LUFS'] - stats[1]['LUFS']) < 0.1 and max(t['dBTP'] for t in stats) < -1
    checks = [
        alignment(y[i, n * RATE : (n + 1) * RATE], pair[i, n * RATE : (n + 1) * RATE])
        for i in (0, 1)
        for n in (2, 12, 22)
    ]
    assert all(t['lag'] == 0 for t in checks)
    ff(
        '-threads',
        '3',
        '-i',
        out,
        '-vf',
        "select='eq(n,270)+eq(n,990)',scale=640:360,tile=1x2",
        '-frames:v',
        '1',
        OUT / (name + '-AB.jpg'),
    )
    info = {
        'sha256': sha(out),
        'frame': first,
        'source_sample': offset,
        'levels': stats,
        'sync': checks,
        'bytes': out.stat().st_size,
    }
    (OUT / (name + '-AB.json')).write_text(json.dumps(info, ensure_ascii=False, indent=2))
    print(name, info, flush=True)


def encoded(rate):
    path = release.audio_stream(rate)
    with render_lock():
        raw = WORK / (rate + '.f32')
        pcm = decoded(path, raw)[: END * STEP]
        stats, _, _short = measure(raw, 0, END)
        print(rate, stats, flush=True)
        assert stats['TP'] <= -1 and abs(stats['I'] + 14) < 0.45
        if rate == '320k':
            album(pcm)


if __name__ == '__main__':
    for job in sys.argv[1:] or ['dylan', 'sun', '320k', '96k']:
        if job.endswith('k'):
            encoded(job)
        else:
            with render_lock():
                ab(job, {'dylan': 8270, 'sun': 13769}[job])
