"""Cut an unvoiced V7 picture twice, matching original and trial loudness."""

import json
import subprocess

import numpy as np
import soundfile as sf

from separate import BASE, WORK, OUT, RATE, SOURCE, decode, sha
from rebalance import level, lag, probe, db, rms, arguments

V7 = BASE.parent / 'v7/out/人生如梦-V7-1080p.mp4'
WINDOWS = {'方大同-总结': (5323, 177.8), '张震岳-很难': (23223, 102.2)}
LENGTH = 24
N = RATE * LENGTH
FRAMES = LENGTH * 30


def pair(name, start, suffix):
    original = decode(SOURCE / (name + '.mp3'))
    vocal, sr = sf.read(WORK / (name + '.wav'), dtype='float32')
    assert sr == RATE
    part = slice(round(start * RATE), round(start * RATE) + N)
    bed = original[part] - vocal[part]

    def version(suffix):
        report = json.loads((WORK / (name + suffix + '.json')).read_text())
        path = OUT / (name + (suffix or '-V8') + '.flac')
        assert sha(path) == report['lossless']['sha256']
        data = decode(path)[part].copy()
        gain = 10 ** (report['gain_dB'] / 20)
        return data, db(rms(data / gain - bed) / rms(bed))

    if suffix:
        a, b = version('-V8-R2' if suffix == '-V8-R3' else ''), version(suffix)
    else:
        a, b = (original[part], db(rms(vocal[part]) / rms(bed))), version('')
    voice_ratios = [a[1], b[1]]
    edge = np.sin(np.linspace(0, np.pi / 2, round(RATE * 0.08))) ** 2
    mix = np.stack([a[0], b[0]])
    mix[:, : len(edge)] *= edge[None, :, None]
    mix[:, -len(edge) :] *= edge[None, ::-1, None]
    levels = [level(x) for x in mix]
    target = min(-20 if suffix == '-V8-R3' else -16, *(m['LUFS'] - m['dBTP'] - 1.8 for m in levels))
    for x, m in zip(mix, levels):
        x *= 10 ** ((target - m['LUFS']) / 20)
    return mix.reshape(-1, 2), voice_ratios


def audition(name, suffix):
    first, start = WINDOWS[name]
    pcm, ratios = pair(name, start, suffix)
    stem = name + suffix + '-AB'
    wav = WORK / (stem + '.wav')
    sf.write(wav, pcm, RATE, subtype='FLOAT')
    dst = OUT / (stem + '.mp4')
    # Set source PTS for the matching libass captions, then restart each pass at zero.
    graph = (
        f'[0:v]trim=end_frame={FRAMES},setpts=(N+{first})/(30*TB),'
        f"subtitles={V7.with_suffix('.srt')}:force_style='FontName=Noto Sans CJK SC,FontSize=18',"
        'setpts=PTS-STARTPTS,split=2[left][right];'
    )
    labels = {
        '': ('A  原混', 'B  人声稍退'),
        '-V8-R2': ('A  V8 首版', 'B  V8-R2'),
        '-V8-R3': ('A  V8-R2', 'B  V8-R3'),
    }[suffix]
    for src, tag, text in [('left', 'a', labels[0]), ('right', 'b', labels[1])]:
        graph += (
            f"[{src}]drawtext=font='Noto Sans CJK SC':text='{text}':fontsize=31:"
            f'fontcolor=white:x=20:y=12:box=1:boxcolor=black@0.8:boxborderw=8[{tag}];'
        )
    graph += '[a][b]concat=n=2:v=1:a=0[v]'
    subprocess.run(
        [
            'ffmpeg',
            '-v',
            'error',
            '-xerror',
            '-y',
            '-ss',
            str(first / 30),
            '-t',
            str(LENGTH),
            '-i',
            V7,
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
            'fast',
            '-g',
            '120',
            '-r',
            '30',
            '-pix_fmt',
            'yuv420p',
            '-colorspace',
            'bt709',
            '-color_trc',
            'bt709',
            '-color_primaries',
            'bt709',
            '-c:a',
            'aac',
            '-b:a',
            '320k',
            '-movflags',
            '+faststart',
            dst,
        ],
        check=True,
    )
    info = probe(dst)
    video, audio = info['streams']
    assert info['bytes'] < 50_000_000
    assert int(video['nb_frames']) == 2 * FRAMES and video['avg_frame_rate'] == '30/1'
    assert float(video['duration']) == float(audio['duration']) == LENGTH * 2
    assert float(video['start_time']) == float(audio['start_time']) == 0
    actual = decode(dst)
    assert len(actual) == 2 * N
    measurements = [level(x) for x in np.split(actual, 2)]
    assert abs(measurements[0]['LUFS'] - measurements[1]['LUFS']) < 0.10
    assert max(m['dBTP'] for m in measurements) <= -1
    offsets = [
        lag(actual[i : i + RATE, 0], pcm[i : i + RATE, 0])
        for i in (RATE, N - RATE * 2, N + RATE, 2 * N - 2 * RATE)
    ]
    assert not any(offsets)
    subprocess.run(
        [
            'ffmpeg',
            '-y',
            '-v',
            'error',
            '-xerror',
            '-i',
            dst,
            '-an',
            '-vf',
            r'select=eq(mod(n+630\,180)\,0),scale=640:360,tile=4x2',
            '-frames:v',
            '1',
            WORK / (stem + '.jpg'),
        ],
        check=True,
    )
    info.update(
        v7_in_frame=first,
        v7_out_frame=first + FRAMES,
        v7_srt=sha(V7.with_suffix('.srt')),
        song_in=start,
        song_out=start + LENGTH,
        levels=measurements,
        offsets=offsets,
        estimated_voice_to_bed_dB=ratios,
    )
    print(json.dumps(info, ensure_ascii=False))
    (WORK / (stem + '.json')).write_text(json.dumps(info, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    args = arguments()
    audition(args.name, args.suffix)
