"""Cut the supplied recording on the same sample grid as the performance."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

sr = 48000
step = sr // 30
join = 1320
performance = Path(sys.argv[1])
stems = '--v6' in sys.argv
destination = Path('out/v6' if stems else 'out')
destination.mkdir(exist_ok=True, parents=True)
cues = performance.with_name('cue-v2.txt').read_text().splitlines()


def cue(label):
    return int(next(line.split()[0] for line in cues if label in line))


blast = join + cue('爆鸣、冲击波')
stop = join + cue('上一镜声音最晚')
seat = join + cue('落座主重音')
end = join + cue('出点，可接议论')
assert (blast, stop, seat, end) == (1408, 1423, 1424, 1560)
record = json.loads(Path('../../script/music-map.json').read_text())
song = Path('../..') / record['file']
assert hashlib.sha256(song.read_bytes()).hexdigest() == record['recording']['sha256']


def pcm(path, start, length):
    data = subprocess.check_output([
        'ffmpeg', '-v', 'error', '-xerror', '-threads', '1', '-i', path,
        '-map', '0:a:0', '-ss', str(start), '-t', str(length / sr),
        '-ar', str(sr), '-ac', '2', '-f', 'f32le', '-'])
    return np.frombuffer(data, '<f4').reshape(-1, 2)[:length]


mix = np.zeros((end * step, 2), dtype=np.float32)
t = np.arange(stop * step) / step
# The harmonica link, verse and final instrumental phrase stay continuous.
gain = np.interp(t, [0, 3, 427, 805, 1250, blast-10, blast-1, stop-.18, stop],
                 [0, .57, .63, .74, .89, .9, .17, .13, 0])
mix[:len(t)] = pcm(song, 138.9, len(t)) * gain[:, None]
if stems:
    music = mix[:stop * step].copy()
    foley = np.zeros((join * step, 2), dtype=np.float32)
rng = np.random.default_rng(24)


def paper(frame, length, low, high, level, pan=0, hit=False):
    # Filtered paper friction and short, dry press strikes.
    seconds = np.arange(int(length*sr)) / sr
    filt = butter(2, [low, high], fs=sr, output='sos', btype='bandpass')
    signal = sosfilt(filt, rng.standard_normal(len(seconds)))
    envelope = np.exp(-seconds*6/length) if hit else np.sin(np.pi*seconds/length)**2
    sound = level * envelope * signal / signal.std()
    if hit:
        sound += level * 3 * envelope * np.sin(2*np.pi*low*seconds)
    window = slice(frame*step, frame*step+len(sound))
    stereo = sound[:, None] * np.sqrt([1-pan, 1+pan])
    mix[window] += stereo
    if stems:
        foley[window] += stereo


for f in [38, 43, 48, 108, 112, 116, 217, 250, 282, 308, 329, 357, 383, 396, 427]:
    paper(f, .094, rng.integers(138, 320), 4140, .057, .44 if f%2 else -.45, True)
for f in [79, 166, 242, 337, 419, 801, 927, 1053]:
    paper(f, .44, 380, 2900, .048, -.24)
paper(175, 1.23, 730, 8050, .038, .31)
for f in range(276, 334, 4):
    paper(f, .073, 148, 2400, .028, (f-304)/45, True)
for f in [461, 495, 594, 695, 774, 847, 1165, 1204, 1258]:
    paper(f, .68, 156, 2850, .042, rng.uniform(-.55, .55))
for f in [*range(471, 535, 3), *range(921, 955, 4), *range(1173, 1310, 3)]:
    paper(f, .053, rng.integers(280, 640), 5900, .027, rng.uniform(-.8,.8), True)
assert not mix[stop*step:].any()
# Only the hand-off supplies the pressure wave, chair and breathing.
perf = pcm(performance, 0, (end-join)*step)
room = perf * .89
mix[join*step:] += room
mix = .835 * np.tanh(1.42 * mix)
if stems:
    for name, signal in [('music', music), ('foley', foley), ('room', room)]:
        wavfile.write(destination / (name + '.wav'), sr, signal)
wavfile.write(destination / 'mix.wav', sr, mix.astype('float32'))
print('join, blast, stop, seat, end:',join,blast,stop,seat,end)
