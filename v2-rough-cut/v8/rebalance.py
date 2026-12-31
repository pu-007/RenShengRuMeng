"""Trim the estimated centred and wide voices in the original stereo master."""

import argparse
import json
import re
import subprocess

import numpy as np
import soundfile as sf
from scipy import signal

from separate import HASHES, OUT, RATE, SOURCE, WORK, decode, sha

# Mid and side attenuation of the vocal estimate, in dB.
TRIM = {'方大同-总结': (4.25, 2.40), '张震岳-很难': (3.70, 2.10)}
R2_TRIM = {'方大同-总结': (8.25, 3.90), '张震岳-很难': (7.70, 4.10)}
R3_TRIM = {'方大同-总结': (14.75, 9.30), '张震岳-很难': (11.25, 6.65)}
VERSIONS = {'': TRIM, '-V8-R2': R2_TRIM, '-V8-R3': R3_TRIM}


def arguments(song=True):
    parser = argparse.ArgumentParser()
    if song:
        parser.add_argument('name', choices=HASHES)
    group = parser.add_mutually_exclusive_group()
    for flag in ('r2', 'r3'):
        group.add_argument(
            '--' + flag, action='store_const', const='-V8-' + flag.upper(), dest='suffix', default=''
        )
    return parser.parse_args()


def db(x):
    return round(float(20 * np.log10(max(x, 1e-12))), 4)


def rms(x):
    return np.sqrt(np.mean(np.square(x), dtype='float64'))


def level(x):
    cmd = [
        'ffmpeg',
        '-v',
        'error',
        '-xerror',
        '-f',
        'f32le',
        '-ar',
        str(RATE),
        '-ac',
        '2',
        '-i',
        '-',
        '-af',
        'ebur128=metadata=1:peak=true,ametadata=print:file=-',
        '-f',
        'null',
        '-',
    ]
    logs = subprocess.check_output(cmd, input=x.astype('<f4', copy=False).tobytes()).decode()

    def values(key):
        return np.array(re.findall('lavfi[.]r128[.]' + key + r'=(.+)', logs), float)

    return dict(
        LUFS=float(values('I')[-1]),
        dBTP=db(values('true_peak').max()),
        LRA=float(values('LRA')[-1]),
        max_short_LUFS=float(values('S')[29:].max()),
        side_to_mid_dB=db(rms(x[:, 0] - x[:, 1]) / rms(x[:, 0] + x[:, 1])),
    )


def lag(a, b):
    correlation = signal.correlate(a, b[1024:-1024], mode='valid', method='fft')
    return int(correlation.argmax()) - 1024


def probe(path):
    result = subprocess.check_output(
        [
            'ffprobe',
            '-v',
            'error',
            '-show_entries',
            'stream=codec_name,channels,sample_rate,duration,start_time,bit_rate,bits_per_raw_sample,nb_frames,width,height,avg_frame_rate',
            '-of',
            'json',
            path,
        ]
    )
    info = json.loads(result)['streams']
    assert int(info[-1]['sample_rate']) == RATE and info[-1]['channels'] == 2
    return dict(path=str(path), bytes=path.stat().st_size, sha256=sha(path), streams=info)


def check_signal(original, vocal, result, gain):
    # Compare the delivered signal with the model estimate and the untouched residual.
    bed = original - vocal
    voice_out = result / gain - bed
    lag_values = []
    for i in range(0, len(vocal) - RATE, RATE):
        part = slice(i, i + RATE)
        if rms(vocal[part]) >= 0.035:
            lag_values.append(lag(original[part].mean(1), vocal[part].mean(1)))
    assert lag_values and np.median(lag_values) == 0
    print('centred voice lags', np.unique(lag_values, return_counts=True), flush=True)
    stats = dict(
        active_seconds=len(lag_values),
        lag_median_samples=float(np.median(lag_values)),
        lag_zero_seconds=lag_values.count(0),
        voice_to_bed_dB=[db(rms(voice) / rms(bed)) for voice in (vocal, voice_out)],
        voice_change_dB=db(rms(voice_out) / rms(vocal)),
    )
    for tag, bounds in [('low', [40, 110]), ('presence', [1000, 4000]), ('sibilance', [5500, 10000])]:
        sos = signal.butter(3, bounds, btype='bandpass', fs=RATE, output='sos')

        def power(data):
            return rms(signal.sosfilt(sos, data.mean(axis=1)))

        stats[tag] = dict(
            mix_change_pre_gain_dB=db(power(result) / gain / power(original)),
            estimated_voice_change_dB=db(power(voice_out) / power(vocal)),
        )
    return stats


def mix(name, suffix):
    path = SOURCE / (name + '.mp3')
    assert sha(path) == HASHES[name]
    original = decode(path)
    voice, sr = sf.read(WORK / (name + '.wav'), dtype='float32')
    assert sr == RATE and voice.shape == original.shape
    mid, side = VERSIONS[suffix][name]
    version = suffix.lstrip('-') or 'V8'
    mid_gain, side_gain = [10 ** (-amount / 20) for amount in (mid, side)]
    # Only subtract from the estimated vocal. Preserve the original at native rate.
    delta = voice * (side_gain - 1) + voice.mean(axis=1, keepdims=True) * (mid_gain - side_gain)
    if suffix == '-V8-R3':
        # Keep the original kick and bass below the vocal range, without delaying the stereo pair.
        hp = signal.butter(3, 62, btype='highpass', fs=RATE, output='sos')
        delta = signal.sosfiltfilt(hp, delta, axis=0).astype('f')
    raw = original + delta
    raw_level = level(raw)
    ceiling = -1.45 if suffix else -1.7
    target = -20 if suffix == '-V8-R3' else -14
    gain_db = min(target - raw_level['LUFS'], ceiling - raw_level['dBTP'])
    gain = 10 ** (gain_db / 20)
    data = raw * gain
    print(name, raw_level, 'gain', gain_db, flush=True)
    assert np.isfinite(data).all() and np.max(abs(data)) < 1
    flac = OUT / f'{name}-{version}.flac'
    portable = flac.with_suffix('.mp3')
    sf.write(flac, data, RATE, subtype='PCM_24')
    subprocess.run(
        [
            'ffmpeg',
            '-y',
            '-v',
            'error',
            '-xerror',
            '-i',
            flac,
            '-c:a',
            'libmp3lame',
            '-b:a',
            '320k',
            '-compression_level',
            '0',
            '-metadata',
            'title=' + name.split('-')[1] + f' ({version} Rebalance)',
            '-metadata',
            'artist=' + name.split('-')[0],
            portable,
        ],
        check=True,
    )
    info = dict(
        source=dict(**probe(path), **level(original)),
        samples=len(data),
        seconds=len(data) / RATE,
        mid_side_trim_dB=[mid, side],
        gain_dB=round(gain_db, 4),
    )
    for label, file in [('lossless', flac), ('portable', portable)]:
        pcm = decode(file)
        assert pcm.shape == data.shape and np.isfinite(pcm).all()
        values = dict(**probe(file), **level(pcm))
        values['lag_samples'] = [
            lag(pcm[start : start + RATE, 0], data[start : start + RATE, 0])
            for start in (RATE * 6, len(data) // 2, len(data) - RATE * 12)
        ]
        assert values['dBTP'] <= -1 and not any(values['lag_samples']), values
        assert values['bytes'] < 50_000_000
        if label == 'lossless':
            values['peak_quantization_error'] = float(np.max(abs(pcm - data)))
            assert values['peak_quantization_error'] < 1.3e-7
            info['checks'] = check_signal(original, voice, pcm, gain)
        info[label] = values
    assert sha(path) == HASHES[name]
    print(json.dumps(info, ensure_ascii=False), flush=True)
    record = name + suffix
    (WORK / (record + '.json')).write_text(json.dumps(info, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    args = arguments()
    mix(args.name, args.suffix)
