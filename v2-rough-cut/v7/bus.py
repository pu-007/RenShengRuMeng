"""Continuous music beds, dry effects and linked stereo peak protection."""

import json
import numpy as np
from edit import (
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
    sha,
    read,
    ride,
    FIRST,
    ceiling,
    decoded,
    render_lock,
)
from score import dylan, overlap

DRY = {
    'opening': FALL / 'opening.wav',
    'montage': base.FALL / 'foley.wav',
    'tools': TOOLS / 'foley.wav',
    'news': NEWS / 'foley.wav',
    'words': WORDS / 'words-foley.wav',
    'climax': FALL / 'climax.wav',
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


def first():
    # All coordinates here count from the first frame of Dickens, not the actor.
    start = START['titles']
    stop = START['climax'] + 103
    score = dylan((stop - start) * STEP)
    # The title has one fixed gain. Let the original's first pick come through.
    anchors = [(0, 0), (7, 0)] + [(t, v) for t, v in FIRST if 7 < t < 338]
    # Match the level of the old word stem while retaining source continuity.
    anchors += [
        (338.7, -2.7),
        (342, -3.6),
        (353, -2.4),
        (365, -1.9),
        (378, -1.4),
        ((stop - start - 25) / 30, -1.3),
        ((stop - start - 15) / 30, -15.5),
    ]
    ride(score, anchors)
    score[-480:] *= np.linspace(1, 0, 480)[:, None]
    assert not score[-1].any()
    return score


def backing():
    assert sha(BACKING) == '2e7f7791c7be7cbb47f44a71e8f322e2ab077ddafb4cd8b3c89aec0b01921b20'
    song = decoded(BACKING, WORK / 'backing.f32')
    assert len(song) == 10320795
    bed = np.zeros((LENGTHS['human'] * STEP, 2), np.float32)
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
        assert row['correlation'] > 0.65 and row['bass'] > 0.8
        edits.append(
            dict(
                at=at,
                source_in=incoming,
                source_out=outgoing,
                overlap=cross,
                repeated_samples=period,
                film_sample=START['human'] * STEP + at,
                **row
            )
        )
        cursor = incoming + cross
        offset += period
    stop = 13410 * STEP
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
            (370, -2.2),
            (393, -2.8),
            (405, -3.1),
            (419, -3.4),
            (428, -4.5),
            (440, -6),
            (447, -10),
        ],
    )
    bed[stop - 2 * RATE : stop] *= np.cos(np.linspace(0, np.pi / 2, 2 * RATE))[:, None]
    assert not bed[: 60 * STEP].any() and not bed[stop:].any()
    (OUT / 'splices.json').write_text(json.dumps(edits, indent=2))
    return bed


def dry(name):
    if name == 'montage':
        return read(DRY[name])[195 * STEP : 759 * STEP]
    return read(DRY[name])


def title_effects():
    # Two isolated taps from the old opening stem. Its original music mix
    # carried the double dip. Do not reuse that mix or its old chair effect.
    source = read(DRY['montage'])
    fx = np.zeros((LENGTHS['titles'] * STEP, 2), np.float32)
    for hit, target in [(110, 110), (153, 132)]:
        tap = source[hit * STEP : (hit + 6) * STEP].copy()
        tap[:240] *= np.linspace(0, 1, 240)[:, None]
        tap[-480:] *= np.linspace(1, 0, 480)[:, None]
        fx[target * STEP : (target + 6) * STEP] = tap * 0.55
    return fx


def combine():
    bus = np.memmap(WORK / 'mix.f32', mode='w+', dtype='<f4', shape=(END * STEP, 2))
    bus[:] = 0
    with render_lock():
        score = first()
        a = START['titles'] * STEP
        bus[a : a + len(score)] = score
        del score
        bus[interval('titles')] += title_effects()
        bus[interval('news')] += read(KEYS)
    with render_lock():
        bus[interval('human')] = backing()
        end = bus[interval('credits')]
        end[:] = read(GUZHENG)
        assert not end[: 870 * STEP].any() and not end[5280 * STEP :].any()
        ride(
            end[870 * STEP :],
            [
                (0, 6.1),
                (6, 7.9),
                (30, 8.3),
                (44, 7.5),
                (83, 7.5),
                (101, 7.2),
                (110, 8),
                (121, 8),
                (131, 6.5),
                (151, 6.5),
            ],
        )
        for name in DRY:
            signal = dry(name)
            assert signal.shape == bus[interval(name)].shape, name
            bus[interval(name)] += signal
        assert np.isfinite(bus).all()
    # The limiter sees the entire timeline, with lookahead carried across cuts.
    with render_lock():
        settings = ceiling(bus)
        bus.flush()
    (OUT / 'limiter.json').write_text(json.dumps(settings, indent=2))
    print(settings, flush=True)


if __name__ == '__main__':
    combine()
