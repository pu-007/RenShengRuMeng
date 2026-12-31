"""Sample-aligned edits of the supplied recordings and dry chapter stems."""

import json
import numpy as np
from scipy.signal import butter, sosfilt
from config import (
    base,
    WORK,
    OUT,
    NEWS,
    WORDS,
    HUMAN,
    CREDITS,
    RATE,
    STEP,
    TIDE,
    JAN,
    PRESS,
    MOON,
    BTS,
    END,
    STOP,
    BACKING,
    sha,
    decoded,
    read,
)
from mix import ride, ceiling, FIRST

# Each splice repeats whole phrases. The sample refinements align the low end
# on the beat. Both channels share one correlation-compensated, cosine window.
SPLICES = [(86.8, 59.7, 221), (99.7, 101.8, -246)]
CROSS = round(0.24 * RATE)


def corr(a, b):
    return float(np.corrcoef(a.ravel(), b.ravel())[0, 1])


def rms(a):
    return round(float(10 * np.log10(max(1e-14, np.mean(a.astype(float) ** 2)))), 3)


def backing():
    assert sha(BACKING) == '2e7f7791c7be7cbb47f44a71e8f322e2ab077ddafb4cd8b3c89aec0b01921b20'
    song = decoded(BACKING, WORK / 'backing.f32')
    assert len(song) == 10320795
    bed = np.zeros(((MOON - PRESS) * STEP, 2), dtype=np.float32)
    offset = 60 * STEP
    cursor = 0
    edits = []
    low = butter(4, 120, fs=RATE, output='sos')
    for restart, period, trim in SPLICES:
        new = round(restart * RATE)
        length = round(period * RATE) + trim
        old = new + length
        start = offset + old
        bed[offset + cursor : start] = song[cursor:old]
        a, b = song[old : old + CROSS], song[new : new + CROSS]
        similarity = corr(a, b)

        def bass(j):
            return sosfilt(low, song[j - 24000 : j + CROSS], axis=0)[24000:]

        phase = corr(bass(old), bass(new))
        assert similarity > 0.55 and phase > 0.80, (similarity, phase)
        w = (0.5 - 0.5 * np.cos(np.linspace(0, np.pi, CROSS)))[:, None]
        overlap = ((1 - w) * a + w * b) / np.sqrt(1 - 2 * (1 - similarity) * w * (1 - w))
        bed[start : start + CROSS] = overlap
        edits.append(
            dict(
                at=start,
                seconds=PRESS / 30 + start / RATE,
                from_sample=old,
                to_sample=new,
                repeated_samples=length,
                trim_samples=trim,
                overlap=CROSS,
                correlation=similarity,
                bass=phase,
                before_rms=rms(a),
                after_rms=rms(b),
                blend_rms=rms(overlap),
            )
        )
        offset += length
        cursor = new + CROSS
    stop = 11160 * STEP
    bed[offset + cursor : stop] = song[cursor : stop - offset]
    # Keep the natural decay of the recording under the park. Leave the
    # ripple, title and the moon to the location sound alone.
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
            (330, -2.7),
            (337, -3.4),
            (351, -4),
            (357, -4),
            (364, -5.5),
            (368, -7),
            (372, -10),
        ],
    )
    bed[stop - 2 * RATE : stop] *= np.cos(np.linspace(0, np.pi / 2, 2 * RATE))[:, None]
    assert not bed[: 60 * STEP].any() and not bed[stop:].any()
    for row in edits:
        j = row['at']
        row['join_delta'] = [float(abs(bed[k] - bed[k - 1]).max()) for k in (j, j + CROSS)]
    (OUT / 'splices.json').write_text(json.dumps(edits, indent=2))
    print(edits, flush=True)
    return bed


def mix():
    bus = np.memmap(WORK / 'mix.f32', mode='w+', dtype='<f4', shape=(END * STEP, 2))
    bus[: 759 * STEP] = read(base.FALL / 'mix.wav')[: 759 * STEP]
    bus[759 * STEP : JAN * STEP] = read(base.SWARM / 'mix44.wav')[: 1140 * STEP]
    bus[JAN * STEP : TIDE * STEP] = read(NEWS / 'mix.wav')
    bus[TIDE * STEP : PRESS * STEP] = read(WORDS / 'mix.wav') * np.float32(10 ** (-0.4 / 20))
    ride(bus[: STOP * STEP], FIRST)
    ride(bus[: STOP * STEP], [(0, 0.28), (380, 0.28), (385, 0)])
    bed = backing()
    bed += read(HUMAN / 'chapter-foley.wav')
    bus[PRESS * STEP : MOON * STEP] = bed
    end = bus[MOON * STEP :]
    end[:] = read(CREDITS / 'music.wav')
    assert not end[: (BTS - MOON) * STEP].any() and not end[5280 * STEP :].any()
    ride(
        end[(BTS - MOON) * STEP :],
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
    end += read(CREDITS / 'foley.wav')
    report = ceiling(bus)
    assert np.isfinite(bus).all()
    bus.flush()
    (OUT / 'limiter.json').write_text(json.dumps(report, indent=2))
    return bus


if __name__ == '__main__':
    mix()
