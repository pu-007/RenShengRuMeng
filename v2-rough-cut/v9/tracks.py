"""Separate the supplied recordings with the cached V8 model, on their own sample clocks."""

import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import signal

HERE = Path(__file__).resolve().parent
V8 = HERE.parent / 'v8'
sys.path.insert(0, str(V8))
from film import RATE, ff, render_lock
from separate import BLOCK, MODEL, SOURCE, STEP, decode, predict, resample, sha

OUT = HERE / 'out'
WORK = HERE / 'work'
for folder in (OUT, WORK):
    folder.mkdir(exist_ok=True)
FILES = {
    'sun': (
        '我要的幸福-孙燕姿-人声版.m4a',
        48000,
        'b13aedf4f66f2921ded7c81f2ff3332869fcea06d713471189cacba206537d98',
    ),
    'dylan': (
        'times-they-are-a-changin-bob-dylan.mp3',
        44100,
        '87c4471af443c8d024fac734bc721ba713e25106528e97e612cad7a0464acfe6',
    ),
    'backing': (
        '我要的幸福-孙燕姿-伴奏.mp3',
        44100,
        '2e7f7791c7be7cbb47f44a71e8f322e2ab077ddafb4cd8b3c89aec0b01921b20',
    ),
}


def original(name):
    filename, _rate, checksum = FILES[name]
    path = SOURCE / filename
    assert sha(path) == checksum
    return np.frombuffer(
        ff('-i', path, '-map', '0:a:0', '-ar', '48000', '-f', 'f32le', '-'), '<f4'
    ).reshape(-1, 2)


def extract(name):
    import onnxruntime as rt

    filename, sr, checksum = FILES[name]
    path = SOURCE / filename
    assert sha(path) == checksum
    assert sha(MODEL) == '534b2070fcc7df514b13ef660dc8cbb328679c2374d04354a5c42bb14ecce111'
    options = rt.SessionOptions()
    options.intra_op_num_threads = 9
    model = rt.InferenceSession(str(MODEL), options, providers=['CPUExecutionProvider'])
    data = decode(path)
    samples = len(original(name))
    music = resample(data, sr, 44100) if sr != 44100 else data
    x = np.pad(music, ((STEP, BLOCK), (0, 0)))
    y = np.zeros_like(x)
    window = signal.windows.hann(BLOCK, sym=False).astype('f')[:, None]
    positions = range(0, len(music) + STEP, STEP)
    for i in range(0, len(positions), 8):
        with render_lock():
            for start in positions[i : i + 8]:
                section = slice(start, start + BLOCK)
                y[section] += predict(model, x[section]) * window
        print(name, i, len(positions), np.round(np.std(y[start : start + STEP]), 4), flush=True)
    voice = resample(y[STEP : STEP + len(music)], 44100, RATE)
    assert abs(len(voice) - samples) <= 1
    voice = np.pad(voice[:samples], ((0, max(0, samples - len(voice))), (0, 0)))
    assert np.isfinite(voice).all()
    sf.write(WORK / (name + '.wav'), voice, RATE, subtype='FLOAT')


if __name__ == '__main__':
    for item in sys.argv[1:]:
        extract(item)
