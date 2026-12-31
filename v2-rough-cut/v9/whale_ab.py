"""Listen to A then B at film gain. Only the optional river layer differs."""

import csv
import json
import sys
import tempfile
from pathlib import Path

import av
import numpy as np
import soundfile as sf
from refine import CACHE, DEST, TITLES, WORK, ff, render_lock, sha
from scipy.signal import resample_poly

# isort: split
from film import RATE, TREES, decoded, probe

RIVER = TREES / 'v2-finale/blender/finale/v6/delivery/water.wav'
MOVIE = DEST / TITLES['master']
CLIP = DEST / '鲸落-A静场-B轻水声.mp4'
FIRST = 842 * RATE
N = 10 * RATE
LAND = 40508800  # f25318: the 12-frame splash tail ends here.
RISE = 40702400  # f25439: the existing water track begins its fade-in.
START = LAND - 9600
STOP = RISE + 36000


def ramp(n):
    return (0.5 - 0.5 * np.cos(np.linspace(0, np.pi, n)))[:, None]


def audio():
    mix = WORK / 'mix.f32'
    assert sha(mix) == '6f8accfbac51b82bcd96d0fef970781b2a7fe96dec29dec3c312c4cb5d4d3837'
    original = np.memmap(mix, dtype='<f4', mode='r').reshape(-1, 2)[FIRST : FIRST + N]
    assert sha(RIVER) == '35ced1b16dd4c77218d364c00553179cb6ce32c8516b165a1a85a53161c4016d'
    water, rate = sf.read(RIVER, start=round(12.8 * RATE), frames=STOP - START, dtype='float32')
    assert rate == RATE and water.shape == (STOP - START, 2)
    # Let the wave decay on its own, then ease it out beneath the existing rise.
    water *= 0.12
    water[: LAND - START] *= ramp(LAND - START)
    water[RISE - START :] *= 1 - ramp(STOP - RISE)
    a = original.copy()
    # Identical 6 ms edge handles on each excerpt keep the A/B restart click-free.
    a[:288] *= ramp(288)
    a[-288:] *= 1 - ramp(288)
    b = a.copy()
    b[START - FIRST : STOP - FIRST] += water
    assert np.array_equal(a[: START - FIRST], b[: START - FIRST])
    assert np.array_equal(a[STOP - FIRST :], b[STOP - FIRST :])
    return np.concatenate((a, b))


def encode(data):
    with tempfile.TemporaryDirectory(dir=CACHE) as stage:
        path = Path(stage)
        sf.write(path / 'track.wav', data, RATE, subtype='FLOAT')
        label = (
            'drawtext=fontfile=/usr/share/fonts/noto-cjk/NotoSansCJK-Regular.ttc:'
            'x=48:y=42:fontsize=38:fontcolor=white:box=1:boxcolor=black@0.72:boxborderw=13:'
        )
        # Decode the same section twice without retaining 300 full HD frames in RAM.
        src = ['-threads', '3', '-ss', '842', '-t', '10', '-i', MOVIE]
        filters = (
            f"[0:v]setpts=PTS-STARTPTS,{label}text='A  静场'[a];"
            f"[1:v]setpts=PTS-STARTPTS,{label}text='B  轻水声'[b];"
            '[a][b]concat=n=2:v=1:a=0,scale=1280:720:flags=lanczos[v]'
        )
        with render_lock():
            ff(
                *src,
                *src,
                '-i',
                path / 'track.wav',
                '-filter_complex',
                filters,
                '-map',
                '[v]',
                '-map',
                '2:a',
                '-c:v',
                'libx264',
                '-preset',
                'medium',
                '-crf',
                '16',
                '-threads:v',
                '5',
                '-pix_fmt',
                'yuv420p',
                '-g',
                '120',
                '-r',
                '30',
                '-force_key_frames',
                '10',
                '-video_track_timescale',
                '30000',
                '-c:a',
                'aac',
                '-b:a',
                '320k',
                '-movflags',
                '+faststart',
                path / CLIP.name,
            )
        temp = path / CLIP.name
        assert temp.stat().st_size < 50_000_000
        v, a = probe(temp)['streams']
        assert int(v['nb_frames']) == 600 and int(a['duration_ts']) == 2 * N
        assert a['channels'] == 2 and a['sample_rate'] == '48000'
        temp.replace(CLIP)


def db(x):
    return round(float(20 * np.log10(x)), 3) if x else '-inf'


def rms(x):
    return np.sqrt(np.mean(x.astype(float) ** 2))


def measure(source, label, track):
    peaks = resample_poly(track, 4, 1, axis=0)
    rows = []
    for name, n in [
        ('splash_end', LAND),
        ('A_null_start', 40510464),
        ('water_rise', RISE),
        ('blend_out', STOP),
    ]:
        local = n - FIRST
        for side, start in [('before', local - 4800), ('after', local)]:
            x = track[start : start + 4800]
            tp = peaks[start * 4 : (start + 4800) * 4]
            rows.append(
                [
                    source,
                    label,
                    name,
                    n,
                    round(n / RATE, 6),
                    side,
                    db(rms(x)),
                    db(rms(x[:, 0])),
                    db(rms(x[:, 1])),
                    db(abs(tp).max()),
                    db(rms(x.mean(1))),
                    db(abs(tp.mean(1)).max()),
                    int(np.count_nonzero(~x.any(1))),
                    db(abs(track[local] - track[local - 1]).max()),
                ]
            )
    return rows


def verify(data):
    with render_lock():
        playback = decoded(CLIP, CACHE / 'whale.f32')[: 2 * N]
        with av.open(str(CLIP)) as file:
            count = 0
            for f in file.decode(video=0):
                assert f.pts * f.time_base * 30 == count and not f.is_corrupt
                count += 1
            assert count == 600
    rows = []
    for kind, both in [('mix', data), ('decoded', playback)]:
        rows.extend(measure(kind, 'A', both[:N]))
        rows.extend(measure(kind, 'B', both[N:]))
    with (DEST / 'whale.csv').open('w', newline='') as stream:
        writer = csv.writer(stream, lineterminator='\n')
        writer.writerow(
            [
                'stage',
                'choice',
                'edge',
                'sample',
                'seconds',
                'window_100ms',
                'rms',
                'L',
                'R',
                'true_peak',
                'mono_rms',
                'mono_true_peak',
                'zero_pairs',
                'edge_step_dBFS',
            ]
        )
        writer.writerows(rows)
    bed = playback[N + LAND - FIRST : N + STOP - FIRST]
    assert bed.any(1).all()
    levels = np.array([db(rms(bed[i : i + 4800])) for i in range(0, len(bed) - 4799, 480)])
    assert levels.min() > -65
    checks = {
        'bytes': CLIP.stat().st_size,
        'sha256': sha(CLIP),
        'video_source': sha(MOVIE),
        'water_source': str(RIVER),
        'water_hash': sha(RIVER),
        'on_off': [START, STOP],
        'water_offset': 12.8,
        'gain': 0.12,
        'switch_seconds': 10,
        'decoded_min_100ms': levels.min(),
        'min_change_100ms_window_10ms_hop': round(float(np.diff(levels).min()), 3),
        'zero_pairs_B': int(np.sum(~bed.any(1))),
        'frames': count,
        'sample_clock_r': [
            float(np.corrcoef(x.flatten(), y.flatten())[0, 1])
            for x, y in zip(np.split(data, 2), np.split(playback, 2), strict=True)
        ],
    }
    print(checks)
    (DEST / 'whale.json').write_text(json.dumps(checks, indent=2, ensure_ascii=False))


if __name__ == '__main__':
    source = audio()
    if '--check' not in sys.argv:
        encode(source)
    verify(source)
