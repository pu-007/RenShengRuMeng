import numpy as np
import av
from scipy import signal
from common import EDIT, OUT, MOVIES, ROOT, N, lock, sha, read_srt, save, table
import re
import subprocess as sp
from tempfile import TemporaryDirectory

RATE = 48000
END = N * 1600
ASSETS = ROOT / "local/assets/audio"
SONGS = {
    "dylan": (
        "times-they-are-a-changin-bob-dylan.mp3",
        "v9/work/dylan.wav",
        7565,
        11430,
        0,
        [(5295720, 6691415, 9120), (7356480, 8802123, 9120)],
    ),
    "sun": (
        "我要的幸福-孙燕姿-人声版.m4a",
        "v9/work/sun.wav",
        12209,
        22934,
        47308,
        [(9475200, 2217860, 13440)],
    ),
    "hard": ("张震岳-很难.mp3", "v8/work/张震岳-很难.wav", 22949, 25306, 4905600, []),
}
BODY = {
    "summary": (540, 7440),
    "dylan": (7890, 11280),
    "sun": (12479, 22800),
    "hard": (23009, 24809),
    "zither": (26909, 28679),
}
WATER = ROOT / "v2-finale/blender/finale/v6/delivery/water.wav"
AB = EDIT / "v9/delivery/鲸落-A静场-B轻水声.mp4"


def db(x):
    return round(float(20 * np.log10(max(1e-10, x))), 5)


def rms(x):
    return np.sqrt(np.mean(np.square(x), dtype="d"))


def corr(x, y):
    return round(float(np.mean(x * y, dtype="d") / (rms(x) * rms(y) + 1e-20)), 8)


def band(x):
    return signal.sosfilt(
        signal.butter(4, [280, 6000], fs=RATE, btype="bandpass", output="sos"),
        x,
        axis=0,
    )


def raw(path):
    data = sp.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-xerror",
            "-i",
            path,
            "-map",
            "0:a:0",
            "-ar",
            "48000",
            "-ac",
            "2",
            "-f",
            "f32le",
            "-",
        ]
    )
    return np.frombuffer(data, "<f4").reshape(-1, 2)


def decode(path, dest):
    samples = 0
    packets = []
    vpts = []
    with av.open(str(path)) as src, dest.open("wb") as file:
        assert (
            src.streams.audio[0].duration == END
            and src.streams.audio[0].time_base * RATE == 1
        )
        for p in src.demux():
            if p.stream.type == "video":
                if p.size:
                    assert p.dts == (len(vpts) - 2) * 1000 and p.duration == 1000
                    vpts.append(p.pts)
                continue
            if p.size:
                assert p.pts == p.dts == (len(packets) - 1) * 1024
                packets.append((p.pts, p.duration))
            for f in p.decode():
                assert (
                    f.pts == samples
                    and f.sample_rate == RATE
                    and f.layout.name == "stereo"
                )
                buf = f.to_ndarray().T.copy()
                assert np.isfinite(buf).all()
                file.write(buf)
                samples += f.samples
    assert sorted(vpts) == list(range(0, N * 1000, 1000))
    assert (
        END <= packets[-1][0] + packets[-1][1] < END + 1024
        and END <= samples < END + 1024
    )
    pcm = np.memmap(dest, dtype="<f4", mode="r").reshape(-1, 2)[:END]
    return pcm, dict(
        decoded=samples,
        valid=END,
        aac_packets=len(packets),
        last=packets[-1],
        video_packets=len(vpts),
        pcm_sha256=sha(dest),
    )


def meter(path, mono=False):
    filt = f"atrim=end_sample={END},"
    if mono:
        filt += "pan=mono|c0=0.5*c0+0.5*c1,"
    filt += "ebur128=metadata=1:peak=true,ametadata=print:file=-"
    log = sp.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-xerror",
            "-i",
            path,
            "-vn",
            "-af",
            filt,
            "-f",
            "null",
            "-",
        ],
        text=True,
    )

    def values(key):
        return np.array(re.findall(r"lavfi\.r128\." + key + r"=([^\s]+)", log), float)

    short = values("S")
    levels = {
        k: round(float(np.median(short[(a + 2) // 3 + 29 : b // 3])), 3)
        for k, (a, b) in BODY.items()
    }
    return dict(
        I=float(values("I")[-1]),
        LRA=float(values("LRA")[-1]),
        TP=db(values("true_peak").max()),
        S50=levels,
    )


def changes(x, y):
    ranges = []
    for start in range(0, END, RATE * 60):
        seg = slice(start, start + RATE * 60)
        diff = (x[seg] != y[seg]).any(axis=1)
        for a, b in (
            np.flatnonzero(np.diff(np.r_[False, diff, False])).reshape(-1, 2) + start
        ):
            if ranges and ranges[-1][1] + 1024 >= a:
                ranges[-1][1] = int(b)
            else:
                ranges.append([int(a), int(b)])
    return ranges


def water(x, old):
    a, b = 40510464, 40700928
    start = 614400 + a - 40499200
    wav = raw(WATER)[start : start + b - a]
    clip = raw(AB)[10 * RATE : 20 * RATE]
    bed = x[a:b]
    y = x[a : 25919 * 1600 + RATE].mean(1).astype("d")
    energy = np.r_[0, np.cumsum(y * y)]
    env = 10 * np.log10((energy[4800::480] - energy[:-4800:480]) / 4800 + 1e-20)
    return dict(
        v9_equal_to_end=np.array_equal(x[a:], old[a:]),
        wave_corr=corr(wav, bed),
        gain=float(np.mean(wav * bed) / rms(wav) ** 2),
        B_corr=corr(clip, x[842 * RATE : 852 * RATE]),
        gap_rms=db(rms(bed)),
        zeros=int((bed == 0).all(1).sum()),
        min100ms=float(env.min()),
        worst10ms=float(np.diff(env).min()),
    )


def edges(x):
    marks = [
        270,
        3337,
        7565,
        7575,
        7935,
        7977,
        8010,
        11430,
        12209,
        22934,
        22949,
        25306,
        25318,
        25439,
        25919,
        26789,
        28799,
    ]
    joins = [17399720, 18064785, 28962292, 40510464, 40738400]
    rows = []
    for s in sorted([n * 1600 for n in marks] + joins):
        item = dict(
            sample=s, time=round(s / RATE, 6), jump=db(abs(x[s] - x[s - 1]).max())
        )
        for label, chunk in [("pre", x[s - 4800 : s]), ("post", x[s : s + 4800])]:
            item[label] = db(rms(chunk))
            item[label + "_mono"] = db(rms(chunk.mean(1)))
            item[label + "_L_R"] = corr(*chunk.T)
        rows.append(item)
    return rows


def blocks(song):
    _, _, a, b, offset, edits = SONGS[song]
    pos = a * 1600
    for outgoing, incoming, width in edits:
        yield pos, offset, outgoing - offset
        pos += outgoing - offset + width
        offset = incoming + width
    yield pos, offset, b * 1600 - pos


def fit(song, tracks):
    filename, stem, *_ = SONGS[song]
    vox = raw(EDIT / stem).mean(1)
    backing = raw(ASSETS / filename).mean(1) - vox
    rows = []
    # Fit independent vocal and backing coefficients to each decoded mono signal.
    for pos, offset, count in blocks(song):
        for j in range(RATE, count - RATE - 23999, 24000):
            s = offset + j
            seg = slice(s, s + 24000)
            if rms(vox[seg]) < 0.035:
                continue
            obs = [v[pos + j : pos + j + 24000].mean(1) for v in tracks.values()]
            data = band(np.column_stack([vox[seg], backing[seg], *obs]))[480:]
            X, Y = data[:, :2], data[:, 2:]
            coeff = np.linalg.lstsq(X, Y, rcond=None)[0]
            quality = 1 - np.sum((X @ coeff - Y) ** 2, 0) / np.sum(Y**2, 0)
            item = dict(
                song=song,
                film_sample=pos + j,
                source_sample=s,
                min_R2=round(float(min(quality)), 6),
            )
            for k, name in enumerate(tracks):
                item[name] = db(coeff[0, k] / coeff[1, k])
            for tag in ["hd", "small"]:
                item[tag + "_delta"] = round(item[tag] - item["old" + tag], 4)
            rows.append(item)
    stats = {}
    for tag in ["hd", "small"]:
        d = [r[tag + "_delta"] for r in rows if r["min_R2"] >= 0.90]
        stats[tag] = dict(
            active=len(rows),
            used=len(d),
            percentiles=np.percentile(d, [10, 50, 90]).round(4).tolist(),
        )
    return rows, stats


def lyrics(tracks):
    stem = raw(EDIT / SONGS["hard"][1]).mean(1)
    rows = []
    for i, (a, b, line) in enumerate(read_srt(MOVIES["hd"])[69:73], 70):
        s = 4905600 + (a - 22949) * 1600
        v = band(stem[s : s + (b - a) * 1600])
        row = dict(
            id=i,
            text=line,
            start=a,
            end=b,
            source_s=round(s / RATE, 4),
            voice=db(rms(v)),
        )
        # Compare a full line on the local source clock, excluding filter warm-up.
        for tag in ["hd", "small"]:
            obs = band(tracks[tag][a * 1600 : b * 1600].mean(1))
            cc = signal.correlate(obs, v, mode="same", method="fft") / (
                len(v) * rms(obs) * rms(v)
            )
            row[tag + "_lag"] = int(cc.argmax() - len(v) // 2)
            row[tag + "_corr"] = round(float(cc.max()), 5)
        rows.append(row)
    table("lyrics.csv", rows)
    start = 24520
    v = stem[4905600 + (start - 22949) * 1600 : 4905600 + (25200 - 22949) * 1600]
    table(
        "voice-frames.csv",
        [dict(n=start + i, rms=db(rms(t))) for i, t in enumerate(v.reshape(-1, 1600))],
    )


def timing(x, old):
    rows = []
    for n in range(7920, 8026):
        s = slice(n * 1600, (n + 1) * 1600)
        rows.append(
            dict(
                n=n,
                v10=db(rms(x[s])),
                v9=db(rms(old[s])),
                mono=db(rms(x[s].mean(1))),
                change=db(rms(x[s]) / rms(old[s])),
            )
        )
    return rows


def main(temp):
    tracks = {}
    report = {}
    for tag, path in MOVIES.items():
        with lock():
            tracks[tag], report[tag] = decode(path, temp / tag)
        print(tag, report[tag], flush=True)
        save("audio.json", report)
    for tag in ["hd", "small"]:
        x, old = tracks[tag], tracks["old" + tag]
        with lock():
            report[tag]["changed"] = changes(x, old)
            report[tag]["water"] = water(x, old)
            table(tag + "-edges.csv", edges(x))
            table(tag + "-stars.csv", timing(x, old))
        print(tag, report[tag]["water"], flush=True)
        save("audio.json", report)
    results = []
    for name in SONGS:
        with lock():
            rows, stats = fit(name, tracks)
            results.extend(rows)
            report[name] = stats
        print(name, stats, flush=True)
        save("audio.json", report)
    table("vocal-fit.csv", results)
    with lock():
        lyrics(tracks)
        report["sources"] = {
            str(p.relative_to(ROOT)): sha(p)
            for p in [
                WATER,
                AB,
                *[EDIT / s[1] for s in SONGS.values()],
                *[ASSETS / s[0] for s in SONGS.values()],
            ]
        }
    for tag in ["hd", "small"]:
        for mono in [False, True]:
            with lock():
                key = "mono" if mono else "stereo"
                report[tag][key] = meter(MOVIES[tag], mono)
                print(tag, key, report[tag][key], flush=True)
                save("audio.json", report)


if __name__ == "__main__":
    from pathlib import Path

    with TemporaryDirectory(dir=OUT) as tmp:
        main(Path(tmp))
