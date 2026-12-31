"""Local MDX vocal estimate for the two supplied 48 kHz recordings."""

import hashlib
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import fft, signal

BASE = Path(__file__).resolve().parent
WORK = BASE / 'work'
OUT = BASE / 'out'
SOURCE = BASE.parents[1] / 'local/assets/audio'
MODEL = WORK / 'UVR-MDX-NET-Voc_FT.onnx'
HASHES = {
    '方大同-总结': 'e5d2b78a921cb6d748681dfbb9a1d428df927b0fdc951c36ca18859a58a669a3',
    '张震岳-很难': 'b6fce8bea740c5e9456c0dec0f78cbba0c4a9f34d0f436912e4e04c68e5df7f2',
}
RATE = 48000
FFT = 7680
HOP = 1024
BLOCK = 255 * HOP
STEP = BLOCK // 2
WINDOW = signal.windows.hann(FFT, sym=False).astype('f')


def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def decode(path):
    command = ['ffmpeg', '-v', 'error', '-xerror', '-i', str(path), '-map', '0:a:0', '-f', 'f32le', '-']
    return np.frombuffer(subprocess.check_output(command), '<f4').reshape(-1, 2)


def resample(x, rate, target):
    command = [
        'ffmpeg',
        '-v',
        'error',
        '-xerror',
        '-f',
        'f32le',
        '-ar',
        str(rate),
        '-ac',
        '2',
        '-i',
        '-',
        '-af',
        f'aresample={target}:resampler=soxr:precision=33',
        '-f',
        'f32le',
        '-',
    ]
    data = subprocess.check_output(command, input=x.astype('<f4', copy=False).tobytes())
    return np.frombuffer(data, '<f4').reshape(-1, 2)


def predict(model, block):
    padded = np.pad(block.T, ((0, 0), (FFT // 2, FFT // 2)), mode='reflect')
    frames = np.lib.stride_tricks.sliding_window_view(padded, FFT, axis=-1)[:, ::HOP]
    spectrum = fft.rfft(frames * WINDOW)
    packed = spectrum[:, :, :3072].view('f').reshape(2, 256, 3072, 2)
    features = packed.transpose(0, 3, 2, 1).reshape(4, 3072, 256)
    features[:, :3] = 0
    # Average opposite polarities to suppress asymmetric prediction noise.
    positive, negative = model.run(None, {'input': np.stack([features, -features])})[0]
    vocal = (positive - negative) * (1.021 / 2)
    spectrum.fill(0)
    spectrum[:, :, :3072] = (vocal[::2] + 1j * vocal[1::2]).transpose(0, 2, 1)
    frames = fft.irfft(spectrum) * WINDOW
    audio = np.zeros_like(padded)
    norm = np.zeros(padded.shape[1], 'f')
    for i in range(256):
        section = slice(i * HOP, i * HOP + FFT)
        audio[:, section] += frames[:, i]
        norm[section] += WINDOW**2
    return (audio[:, FFT // 2 : -FFT // 2] / norm[FFT // 2 : -FFT // 2]).T


def separate(name):
    import onnxruntime as rt

    path = SOURCE / (name + '.mp3')
    assert sha(path) == HASHES[name]
    assert sha(MODEL) == '534b2070fcc7df514b13ef660dc8cbb328679c2374d04354a5c42bb14ecce111'
    options = rt.SessionOptions()
    options.intra_op_num_threads = 9
    model = rt.InferenceSession(str(MODEL), options, providers=['CPUExecutionProvider'])
    original = decode(path)
    print(name, len(original), len(original) / RATE, np.abs(original).max(), flush=True)
    music = resample(original, RATE, 44100)
    x = np.pad(music, ((STEP, BLOCK), (0, 0)))
    result = np.zeros_like(x)
    window = signal.windows.hann(BLOCK, sym=False).astype('f')[:, None]
    for start in range(0, len(music) + STEP, STEP):
        section = slice(start, start + BLOCK)
        result[section] += predict(model, x[section]) * window
        if start % (STEP * 10) == 0:
            print('block', start // STEP, '/', 1 + len(music) // STEP, flush=True)
    vocal = resample(result[STEP : STEP + len(music)], 44100, RATE)
    assert abs(len(vocal) - len(original)) <= 1
    vocal = np.pad(vocal[: len(original)], ((0, max(0, len(original) - len(vocal))), (0, 0)))
    assert np.isfinite(vocal).all()
    sf.write(WORK / (name + '.wav'), vocal, RATE, subtype='FLOAT')


if __name__ == '__main__':
    separate(sys.argv[1])
