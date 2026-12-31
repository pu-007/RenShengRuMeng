"""Music and dry stems on the 48 kHz film clock. Each cut uses the local source."""

import json
import numpy as np
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from scipy.signal import resample_poly
from film import (
    RATE,
    STEP,
    START,
    LENGTHS,
    END,
    WORK,
    OUT,
    base,
    FALL,
    NEWS,
    TOOLS,
    WORDS,
    HUMAN,
    CREDITS,
    BACKING,
    DYLAN,
    sha,
    read,
    ride,
    decoded,
    render_lock,
    prior,
    title_effects,
    overlap,
    measure,
)

SUMMARY = OUT / '方大同-总结-V8-R3.flac'
HARD = OUT / '张震岳-很难-V8-R3.flac'
SONGS = {
    'summary': (270, 7575),
    'dylan': (7575, 11430),
    'backing': (12209, 22934),
    'hard': (22949, 25306),
    'zither': (26789, 28799),
}
BODY = {
    'summary': (540, 7440),
    'dylan': (7890, 11280),
    'backing': (12479, 22800),
    'hard': (23009, 24809),
    'zither': (26909, 28679),
}

DRY = {
    'opening': FALL / 'opening.wav',
    'montage': base.FALL / 'foley.wav',
    'tools': TOOLS / 'foley.wav',
    'news': NEWS / 'foley.wav',
    'words': WORDS / 'words-foley.wav',
    'climax': prior.FALL / 'climax.wav',
    'phone': HUMAN / 'phone-foley.wav',
    'questions': WORDS / 'questions-foley.wav',
    'human': HUMAN / 'chapter-foley.wav',
    'credits': CREDITS / 'foley.wav',
}
KEYS = NEWS / 'typewriter.wav'
GUZHENG = CREDITS / 'music.wav'


def interval(name):
    start = START[name] * STEP
    return slice(start, start + LENGTHS[name] * STEP)


def backing():
    assert sha(BACKING) == '2e7f7791c7be7cbb47f44a71e8f322e2ab077ddafb4cd8b3c89aec0b01921b20'
    song = decoded(BACKING, WORK / 'backing.f32')
    assert len(song) == 10320795
    stop = 10785 * STEP
    bed = np.zeros((stop, 2), np.float32)
    offset = 60 * STEP
    cursor = 0
    edits = []
    # Retain the two V6 joins. Repeat 33 bars on the 0.3s pulse, refined
    # against both channels. No edits near the earlier interruption at +285s.
    for incoming, period in [(4166400, 2865821), (4785600, 4886154), (3465600, 3800517)]:
        outgoing = incoming + period
        at = offset + outgoing
        bed[offset + cursor : at] = song[cursor:outgoing]
        cross = 11520
        bed[at : at + cross], row = overlap(
            song[outgoing : outgoing + cross], song[incoming : incoming + cross]
        )
        assert at + cross < 10785 * STEP
        assert row['correlation'] > 0.65 and row['bass'] > 0.8
        edits.append(
            dict(
                at=at,
                source_in=incoming,
                source_out=outgoing,
                overlap=cross,
                repeated_samples=period,
                film_sample=START['human'] * STEP + at,
                **row,
            )
        )
        cursor = incoming + cross
        offset += period
    bed[offset + cursor : stop] = song[cursor : stop - offset]
    ride(
        bed,
        [
            (0, 1.8),
            (6, 1.8),
            (8, -0.2),
            (19, 0),
            (23, 3.7),
            (43, 3.8),
            (61, 2.9),
            (67, -0.8),
            (75, -0.6),
            (92, -1.2),
            (99, -1.7),
            (109, 0.1),
            (122, 0.45),
            (130, -2.05),
            (143, -2.2),
            (148, -0.95),
            (154, -0.55),
            (161, 0.15),
            (180, 0.55),
            (190, -2.2),
            (225, -2.7),
            (245, -2.8),
            (255, -3.3),
            (261, -2.5),
            (264, -1.2),
            (273, -0.2),
            (285, 0),
            (291, -1.5),
            (296, -2.5),
            (312, -2.6),
            (315, -2.0),
            (319, -0.7),
            (337, -1.7),
            (345, 0.1),
            (357, -0.1),
            (359.5, -0.5),
        ],
    )
    bed[stop - 2 * RATE : stop] *= np.cos(np.linspace(0, np.pi / 2, 2 * RATE))[:, None]
    assert not bed[: 60 * STEP].any()
    (OUT / 'splices.json').write_text(json.dumps(edits, indent=2))
    return bed


def dry(name):
    if name == 'montage':
        return read(DRY[name])[195 * STEP : 759 * STEP]
    return read(DRY[name])


def file_bus(name, mode='r'):
    return np.memmap(WORK / (name + '.f32'), mode=mode, dtype='<f4', shape=(END * STEP, 2))


def local_r3(path):
    reports = json.loads((OUT / 'measurements-V8-R3.json').read_text())
    info = reports[path.stem.removesuffix('-V8-R3')]
    assert sha(path) == info['lossless']['sha256']
    return decoded(path, WORK / (path.stem + '.f32'))


def source(name):
    if name == 'summary':
        data = local_r3(SUMMARY).copy()
        # Match the full-voice choruses and quieter verse in long phrases.
        ride(
            data,
            [
                (0, 1),
                (38, 1),
                (58, 0),
                (92, 0),
                (106, 1),
                (125, 1),
                (140, 0),
                (157, 0),
                (171, -1.2),
                (227, -1.2),
                (242, -0.5),
            ],
        )
        return 270, data
    if name == 'dylan':
        assert sha(DYLAN) == '87c4471af443c8d024fac734bc721ba713e25106528e97e612cad7a0464acfe6'
        data = decoded(DYLAN, WORK / 'dylan.f32')[: (11430 - 7565) * STEP].copy()
        ride(
            data,
            [
                (0, -1.8),
                (2, -1.4),
                (8, 0),
                (30, 0),
                (50, -0.8),
                (100, -0.8),
                (125, 0),
                (128, 0),
                (128.33, -13),
            ],
        )
        data[-480:] *= np.linspace(1, 0, 480)[:, None]
        return 7565, data
    if name == 'backing':
        return START['human'], backing()[: 10785 * STEP]
    if name == 'hard':
        start = 4905600
        data = local_r3(HARD)[start : start + 3771200].copy()
        data[:480] *= np.sin(np.linspace(0, np.pi / 2, 480))[:, None] ** 2
        ride(data, [(0, 0), (62, 0), (69, -3), (74, -7)])
        tail = data[74 * RATE :]
        tail *= np.cos(np.linspace(0, np.pi / 2, len(tail)))[:, None] ** 2
        return 22949, data
    assert name == 'zither'
    data = read(GUZHENG).copy()
    assert not data[: 870 * STEP].any() and not data[2880 * STEP :].any()
    ride(data[870 * STEP :], [(0, -2.2), (6, -0.4), (27, 0), (44, -0.7), (65, -0.7)])
    return START['credits'], data


def score():
    music = file_bus('music', 'w+')
    music[:] = 0
    report = {}
    for name, (a, b) in BODY.items():
        with render_lock():
            start, data = source(name)
            temp = WORK / (name + '-shaped.f32')
            data.tofile(temp)
            stats, _, short = measure(temp, a - start, b - start)
            gain = -13.82 - stats['S50']
            data *= 10 ** (gain / 20)
            music[start * STEP : start * STEP + len(data)] += data
            report[name] = dict(
                start=start,
                samples=len(data),
                body=[a, b],
                raw=stats,
                gain_dB=round(gain, 3),
                ten_second_medians=[
                    round(float(np.median(short[i : i + 100]) + gain), 2)
                    for i in range(29, len(short), 100)
                ],
            )
            print(name, report[name], flush=True)
            temp.unlink()
    music.flush()
    (OUT / 'gains.json').write_text(json.dumps(report, indent=2))


def protect(bus):
    # Fourfold linked stereo detector. Short peak hold on the kick, then
    # a second, slower recovery at lower depth to protect the note decay.
    ceiling_db = -2.65
    maximum = 10 ** (ceiling_db / 20)
    source = file_bus('music')
    effects = file_bus('effects')
    least = 1.0
    counts = np.zeros(3, dtype=int)
    chunk = 6 * RATE
    for i in range(0, len(bus), chunk):
        start = max(i - 6000, 0)
        stop = min(i + chunk, len(bus))
        span = slice(start, stop + 6000)
        block = source[span] + effects[span]
        peaks = abs(resample_poly(block, 4, 1, axis=0)).reshape(-1, 8).max(axis=1)
        excess = np.maximum(0, 1 - maximum / np.maximum(peaks, 1e-7))
        fast = uniform_filter1d(maximum_filter1d(excess, 769, origin=240), 241)
        slow = uniform_filter1d(maximum_filter1d(excess, 2113, origin=672), 769)
        gain = 1 - np.maximum(fast, slow * 0.42)
        samples = gain[i - start : stop - start]
        bus[i:stop] *= samples[:, None]
        least = min(least, samples.min())
        counts += [
            (samples < threshold).sum() for threshold in (0.999, 10 ** (-1 / 20), 10 ** (-3 / 20))
        ]
    return dict(
        ceiling=ceiling_db,
        minimum_dB=float(20 * np.log10(least)),
        active_seconds=float(counts[0] / RATE),
        deeper_than_1dB_seconds=float(counts[1] / RATE),
        deeper_than_3dB_seconds=float(counts[2] / RATE),
    )


def combine():
    with render_lock():
        fx = file_bus('effects', 'w+')
        fx[:] = 0
        fx[interval('titles')] = title_effects()
        for name in DRY:
            data = dry(name)
            assert data.shape == fx[interval(name)].shape, name
            fx[interval(name)] = data
        fx[interval('news')] += read(KEYS)
        fx.flush()
        bus = file_bus('mix', 'w+')
        np.add(file_bus('music'), fx, out=bus)
        assert np.isfinite(bus).all()
    with render_lock():
        settings = protect(bus)
        bus.flush()
        (OUT / 'limiter.json').write_text(json.dumps(settings, indent=2))
        print(settings, flush=True)


if __name__ == '__main__':
    score()
