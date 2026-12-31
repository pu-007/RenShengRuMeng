from common import MOVIES, EDIT, lock, save, table
from sound import RATE, rms, db
import subprocess as sp
from pages import page
from scipy import signal
import av
import numpy as np


def music(tag):
    reference = [
        ("summary", 270, [300, 7460, 7575]),
        ("dylan", 7565, [7575, 7920, 10905, 11390]),
        ("sun", 12209, [12230, 15000, 22900]),
        ("hard", 22949, [22949, 24640, 25080]),
        ("zither", 25919, [26789, 27800, 28750]),
    ]
    path = MOVIES[tag]
    x = np.frombuffer(
        sp.check_output(
            ["ffmpeg", "-v", "error", "-xerror", "-i", path, "-vn", "-f", "f32le", "-"]
        ),
        "<f4",
    ).reshape(-1, 2)
    rows = []
    for name, start, points in reference:
        ref = np.memmap(
            EDIT / f"v9/work/{name}-shaped.f32", dtype="<f4", mode="r"
        ).reshape(-1, 2)
        for n in points:
            s = (n - start) * 1600
            v = ref[s : s + RATE // 2].mean(1)
            w = x[n * 1600 : n * 1600 + len(v)].mean(1)
            fit = signal.correlate(w, v, mode="same", method="fft") / (
                len(v) * rms(w) * rms(v)
            )
            rows.append(
                dict(
                    track=name,
                    n=n,
                    lag=int(fit.argmax() - len(v) // 2),
                    correlation=round(float(fit.max()), 6),
                    mono_db=db(rms(w)),
                )
            )
    table(tag + "-music.csv", rows)
    samples = x[40510464 : 25920 * 1600]
    mono = samples.mean(1).astype("d")
    energies = np.r_[0, np.cumsum(mono**2)]
    values = 10 * np.log10((energies[4800::480] - energies[:-4800:480]) / 4800 + 1e-20)
    table(
        tag + "-water.csv",
        [
            dict(second=round(843.968 + i * 0.01, 3), mono_100ms_dB=round(v, 4))
            for i, v in enumerate(values)
        ],
    )
    z = x[: 963 * RATE].reshape(-1, RATE, 2)
    pair = np.sqrt((z * z).mean(axis=(1, 2)))
    mid = np.sqrt((z.mean(axis=2) ** 2).mean(axis=1))
    eligible = pair > 0.01
    drop = 20 * np.log10(mid[eligible] / pair[eligible])
    return dict(
        active_s=int(eligible.sum()),
        lowest_mono_dB=round(float(drop.min()), 3),
        time=int(np.flatnonzero(eligible)[drop.argmin()]),
        median_mono_dB=round(float(np.median(drop)), 3),
    )


def birds(tag):
    tiles = []
    with av.open(str(MOVIES[tag])) as c:
        v = c.streams.video[0]
        v.thread_count = 3
        c.seek(25080 * 1000, stream=v)
        for frame in c.decode(v):
            n = frame.pts // 1000
            if n < 25080:
                continue
            if n >= 25161:
                break
            im = frame.to_image()
            x = round((n - 24299 - 510) * 160 / 30 - 100)
            left = min(x - 425, 1920 - 540)
            roi = [left, 145, left + 540, 505]
            small = im.crop(tuple(round(t * im.width / 1920) for t in roi)).resize(
                (180, 120)
            )
            tiles.append((f"f{n}", small))
    assert len(tiles) == 81
    page(tag + "-birds81.jpg", tiles, 9)


def motion(tag):
    rows = []
    with av.open(str(MOVIES[tag])) as c:
        st = c.streams.video[0]
        st.thread_count = 3
        for start, end, x1, x2, y1, y2 in [
            (4114, 4164, 770, 1530, 492, 692),
            (7430, 7450, 650, 1230, 483, 661),
        ]:
            c.seek(start * 1000, stream=st)
            for f in c.decode(st):
                n = f.pts // 1000
                if n < start:
                    continue
                if n >= end:
                    break
                # Centres of the red suns in film cells, matched between successive frames.
                rgb = np.asarray(f.to_image().resize((1920, 1080)))[
                    y1:y2, x1:x2
                ].astype("i2")
                r, g, b = rgb.transpose(2, 0, 1)
                mask = (r > 110) & (r - g > 65) & (r - b > 65)
                active = np.where(mask.sum(axis=0) > 5)[0]
                centers = []
                for region in np.split(active, np.flatnonzero(np.diff(active) > 8) + 1):
                    if len(region) < 28 or region[0] < 3 or region[-1] > x2 - x1 - 4:
                        continue
                    ys, xs = np.where(mask[:, region])
                    centers.append(
                        (
                            round(x1 + float(region[xs].mean()), 1),
                            round(y1 + float(ys.mean()), 1),
                        )
                    )
                rows.append(dict(frame=n, centers=centers))
    table(tag + "-sora.csv", rows)


if __name__ == "__main__":
    mono = {}
    for tag in ["hd", "small"]:
        with lock():
            mono[tag] = music(tag)
        with lock():
            birds(tag)
            motion(tag)
    save("mono.json", mono)
