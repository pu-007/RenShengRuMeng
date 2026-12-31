"""Sample edits of the user's local masters. All time positions are per channel."""

import json
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
from edit import RATE, STEP, DYLAN, WORK, OUT, decoded, render_lock, sha


def rms(data):
    return round(float(10 * np.log10(max(np.mean(np.square(data, dtype=float)), 1e-14))), 3)


def overlap(outgoing, incoming):
    assert outgoing.shape == incoming.shape
    corr = np.corrcoef(outgoing.ravel(), incoming.ravel())[0, 1]
    bass = sosfilt(butter(4, 150, fs=RATE, output='sos'), np.stack((outgoing, incoming)), axis=1)
    weight = (0.5 - 0.5 * np.cos(np.linspace(0, np.pi, len(outgoing))))[:, None]
    blend = ((1 - weight) * outgoing + weight * incoming) / np.sqrt(
        1 - 2 * (1 - corr) * weight * (1 - weight)
    )
    return blend, dict(
        correlation=round(float(corr), 4),
        bass=round(float(np.corrcoef(bass.reshape(2, -1))[0, 1]), 4),
        rms=list(map(rms, [outgoing, incoming, blend])),
    )


def dylan(stop):
    assert sha(DYLAN) == '87c4471af443c8d024fac734bc721ba713e25106528e97e612cad7a0464acfe6'
    track = decoded(DYLAN, WORK / 'dylan.f32')
    # Align the outro to the instrumental link, and the last strums of that
    # link to the pickup of verse one. Only the supplied files are used.
    shift = 2258674
    repeat = round(199.8 * RATE)
    score = np.empty((stop, 2), np.float32)
    edits = []
    cursor = offset = 0
    for new, at in [(shift, round(186.55 * RATE)), (repeat, round(154.8 * RATE) + shift)]:
        score[cursor:at] = track[cursor - offset : at - offset]
        out_start = at - offset
        in_start = at - new
        length = round(0.24 * RATE)
        score[at : at + length], report = overlap(
            track[out_start : out_start + length], track[in_start : in_start + length]
        )
        edits.append(dict(at=at, source_out=out_start, source_in=in_start, overlap=length, **report))
        offset, cursor = new, at + length
    score[cursor:] = track[cursor - offset : stop - offset]
    assert np.array_equal(score[: round(186.55 * RATE)], track[: round(186.55 * RATE)])
    (OUT / 'july.json').write_text(json.dumps(edits, indent=2))
    return score


if __name__ == '__main__':
    with render_lock():
        music = dylan(10161 * STEP)
        wavfile.write(WORK / 'news-score.wav', RATE, music[1899 * STEP :])
