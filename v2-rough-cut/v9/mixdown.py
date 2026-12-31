"""V9 music edits on the 48 kHz locked V8 picture. Times below are source seconds."""

import json
import sys

from tracks import OUT, RATE, V8, WORK, decode, render_lock, sha

# isort: split
import music as previous
import numpy as np
from film import STEP, measure, overlap, read, ride
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from scipy.signal import resample_poly
from voices import db, rms, target, voice

# Use V8's source readers for the confirmed R3 mixes and the original guzheng stem.
previous.WORK = WORK
WINDOWS = {'dylan': (7565, 11430), 'sun': (12209, 22934)}
# Source start and (outgoing sample, incoming sample, equal-time crossfade).
# Both sides of every edit land in an instrumental gap. No tempo processing.
EDITS = {
    'sun': (47308, [(9475200, 2217860, 13440)]),
    'dylan': (0, [(5295720, 6691415, 9120), (7356480, 8802123, 9120)]),
}
RIDES = {
    'dylan': [
        (0, 8.3),
        (3, 10),
        (6, 11.9),
        (20, 12.3),
        (26, 11.2),
        (29, 10.7),
        (31, 9),
        (32.5, 4),
        (33.7, 2),
        (35.7, 2),
        (37.7, 9.5),
        (40, 11),
        (48, 11),
        (55, 9.7),
        (59, 11.4),
        (63, 12.2),
        (65, 11.4),
        (66.3, 7.5),
        (66.89, 1),
        (67.6, 0.1),
        (70, 0.6),
        (73, -0.7),
        (75, -0.4),
        (77.8, -2.0),
        (78.2, 2),
        (79.05, 10.6),
        (81, 12.4),
        (90, 12.6),
        (99, 13.1),
        (103.9, 12.3),
        (105.35, 6.4),
        (106.4, -0.75),
        (108, -1.3),
        (110, 0),
        (111, 2.1),
        (139, 6.0),
        (140.5, 2.2),
        (141, 0),
        (149, 0),
        (151, 0.6),
        (153, 2.2),
        (154, 2.5),
        (183, 2.4),
        (185, 1.6),
        (187, 1.1),
        (188, -10),
    ],
    'sun': [
        (0, 10),
        (4, 13.0),
        (6.5, 11.7),
        (9, 9.2),
        (11.6, 5.0),
        (13, 4.3),
        (17, 4.8),
        (19.3, 10.8),
        (21, 15.1),
        (35, 15.6),
        (41, 14.1),
        (46, 12.9),
        (51, 12.4),
        (55, 11.5),
        (63, 10.6),
        (67, 10.1),
        (69.55, 7.1),
        (70.3, 5.5),
        (82, 5.9),
        (93, 5.7),
        (99, 5.4),
        (105, 7.0),
        (112, 7.1),
        (122, 6.3),
        (127, 5.0),
        (135, 4.6),
        (151, 4.4),
        (158, 4.3),
        (167, 3.5),
        (179, 4.1),
        (191, 4.1),
        (199, 4.3),
        (202.9, 8.8),
        (204, 9.1),
        (206, 9.2),
    ],
}


def return_balance(source, outgoing, incoming, width):
    # Both excerpts sustain the same bass note. Ease the opposing stereo
    # positions together only on the return, leaving the first pass intact.
    for channel, (out_gain, in_gain) in enumerate([(2.0, -0.6), (-0.7, 1.9)]):
        side = source[:, channel : channel + 1]
        ride(side[outgoing - 3 * RATE : outgoing + width], [(0, 0), (2.1, out_gain)])
        ride(side[incoming : incoming + 4 * RATE], [(0, in_gain), (1, in_gain), (3.6, 0)])


def render(name, first=False):
    start, stop = WINDOWS[name]
    count = (stop - start) * STEP
    source = decode(target(name)).copy()
    estimate = voice(name)
    ride(source, RIDES[name])
    offset, edits = EDITS[name]
    if first and name == 'sun':
        edits = [(9743640, 2486136, 20160)]
    data = np.zeros((count, 2), 'f')
    head = 0
    rows = []
    for outgoing, incoming, width in edits:
        cut = head + outgoing - offset
        data[head:cut] = source[offset:outgoing]
        if name == 'sun' and not first:
            # Use independent copies at the out and in points: later in the
            # film the outgoing section is played again at its native balance.
            revised = source.copy()
            return_balance(revised, outgoing, incoming, width)
            data[cut - 3 * RATE : cut] = revised[outgoing - 3 * RATE : outgoing]
            source[incoming : incoming + 4 * RATE] = revised[incoming : incoming + 4 * RATE]
            source_out = revised
        else:
            source_out = source
        left = slice(outgoing, outgoing + width)
        right = slice(incoming, incoming + width)
        data[cut : cut + width], detail = overlap(source_out[left], source[right])
        voices = [db(rms(estimate[s])) for s in (left, right)]
        assert max(voices) < -48
        rows.append(
            dict(
                name=name,
                film_sample=start * STEP + cut,
                source_out=outgoing,
                source_in=incoming,
                overlap=width,
                voice_dBFS=voices,
                **detail,
            )
        )
        head = cut + width
        offset = incoming + width
    end = offset + count - head
    data[head:] = source[offset:end]
    fade = round((1.6 if name == 'sun' else 0.52) * RATE)
    data[-fade:] *= np.cos(np.linspace(0, np.pi / 2, fade))[:, None] ** 2
    if name == 'sun':
        data[:960] *= np.sin(np.linspace(0, np.pi / 2, 960))[:, None] ** 2
    print(name, rows, 'end', end / RATE, 'tail voice', db(rms(estimate[end - RATE : end])), flush=True)
    return data, rows


def limit(data):
    # Linked, feed-forward peak protection with 4x intersample detection.
    # Preserve the original onset and cover all maxima with the smoothed curve.
    threshold = 10 ** (-3.1 / 20)
    reduction = []
    chunk = RATE * 10
    tail = np.empty((0, 2), dtype=data.dtype)
    for i in range(0, len(data), chunk):
        end = min(i + chunk, len(data))
        current = data[i : end + 7200].copy()
        if i:
            current = np.concatenate([tail, current])
        offset = 0 if i == 0 else 7200
        tail = current[offset + end - i - 7200 : offset + end - i].copy()
        peak = abs(resample_poly(current, 4, 1, axis=0)).reshape(-1, 8).max(1)
        over = np.maximum(0, 1 - threshold / np.maximum(peak, 1.0e-8))
        fast = uniform_filter1d(maximum_filter1d(over, 1021, origin=260), 381)
        slow = uniform_filter1d(maximum_filter1d(over, 2511, origin=760), 901)
        gain = 1 - np.maximum(fast, 0.42 * slow)
        part = gain[offset : offset + end - i]
        data[i:end] *= part[:, None]
        reduction.append([float(part.min()), *[int(np.sum(part < 10 ** (-db / 20))) for db in (1, 3)]])
    stats = np.array(reduction)
    return {
        'ceiling': -3.1,
        'max_reduction': -db(stats[:, 0].min()),
        'seconds_over_1_3': (stats[:, 1:].sum(0) / RATE).tolist(),
    }


def score(first=False):
    bus = previous.file_bus('music', 'w+')
    bus[:] = 0
    gains = {}
    cuts = []
    for key, (a, b) in previous.BODY.items():
        name = 'sun' if key == 'backing' else key
        with render_lock():
            if name in EDITS:
                origin = WINDOWS[name][0]
                data, rows = render(name, first)
                cuts.extend(rows)
            else:
                origin, data = previous.source(name)
            temp = WORK / (name + '-shaped.f32')
            data.tofile(temp)
            stats, _, short = measure(temp, a - origin, b - origin)
            gain = {'summary': -13.43, 'hard': -13.78}.get(name, -13.92) - stats['S50']
            if name == 'sun':
                gain = 0.54  # fixed against the first pass, including outside the edit
            data *= 10 ** (gain / 20)
            bus[origin * STEP : origin * STEP + len(data)] += data
            gains[name] = {
                'start': origin,
                'frames': [a, b],
                'gain': gain,
                'raw': stats,
                'medians': [
                    round(float(np.median(short[i : i + 100])) + gain, 2)
                    for i in range(29, len(short), 100)
                ],
            }
            print(name, gains[name], flush=True)
    bus.flush()
    (OUT / 'gains.json').write_text(json.dumps(gains, indent=2))
    (OUT / 'splices.json').write_text(json.dumps(cuts, indent=2))
    with render_lock():
        fx = previous.file_bus('effects', 'w+')
        fx[:] = 0
        fx[previous.interval('titles')] = previous.title_effects()
        for key in previous.DRY:
            fx[previous.interval(key)] = previous.dry(key)
        fx[previous.interval('news')] += read(previous.KEYS)
        fx.flush()
        if (V8 / 'work/effects.f32').exists():
            assert sha(WORK / 'effects.f32') == sha(V8 / 'work/effects.f32')
        dest = WORK / 'working.f32'
        raw = np.memmap(dest, dtype='f', shape=bus.shape, mode='w+')
        np.add(bus, fx, out=raw)
    with render_lock():
        stats = limit(raw)
        stats['master_gain_dB'] = 0.20
        raw *= 10 ** (0.20 / 20)
        raw.flush()
        print(stats, flush=True)
        (OUT / 'limiter.json').write_text(json.dumps(stats, indent=2))
        dest.replace(WORK / 'mix.f32')


if __name__ == '__main__':
    score('first' in sys.argv)
