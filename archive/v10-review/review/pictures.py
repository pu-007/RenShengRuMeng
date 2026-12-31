import ctypes as ct
import csv
import sys
import av
import numpy as np
from common import OUT, ROOT, INPUTS, MOVIES, N, lock, save

xxh = ct.CDLL("libxxhash.so").XXH3_64bits
xxh.argtypes = [ct.c_void_p, ct.c_size_t]
xxh.restype = ct.c_uint64
FRAMES = OUT / "frames"
FRAMES.mkdir(exist_ok=True)
with (ROOT / "v10/sources/months.csv").open() as f:
    months = [int(r["film_boundary"]) for r in csv.DictReader(f)]
sets = {
    "opening": [
        0,
        80,
        190,
        269,
        305,
        461,
        539,
        713,
        935,
        983,
        1029,
        1125,
        1134,
        1148,
        1166,
        1189,
        1200,
        1218,
        1227,
        1677,
    ],
    "months": [n + d for n in months for d in (-13, -1, 3, 15)],
    "seal": [2922, 3040, 3101, 3160, 3270, 3308, 3320, 3337, 3346, 3361, 3372, 3398],
    "sora": [
        4115,
        4130,
        4145,
        4160,
        4210,
        4249,
        4320,
        4412,
        7432,
        7445,
        7458,
        7471,
        7489,
        7500,
        7520,
        7564,
    ],
    "stars": [
        7575,
        7757,
        7867,
        7920,
        7935,
        7945,
        7955,
        7965,
        7973,
        7977,
        7980,
        7986,
        7994,
        8004,
        8010,
        8060,
    ],
    "math": [9490, 9571, 9621, 9624, 9670, 9716, 9717, 9720, 9770, 9812, 9826, 9827],
    "ash": [
        9890,
        9980,
        10037,
        10052,
        10064,
        10066,
        10067,
        10068,
        10076,
        10097,
        10117,
        10212,
    ],
    "ascii": [
        10505,
        10516,
        10533,
        10560,
        10586,
        10619,
        10646,
        10782,
        10840,
        10905,
        10976,
        11043,
        11110,
        11173,
        11216,
        11250,
        11326,
        11327,
        11537,
        11609,
    ],
    "questions": [11667, 11757, 11838, 11904, 11984, 12066, 12112, 12149],
    "human": [
        15962,
        16002,
        16038,
        16662,
        16685,
        16700,
        16718,
        16732,
        16763,
        16768,
        18525,
        18628,
    ],
    "triangle": [
        23669,
        23691,
        23753,
        23790,
        23812,
        23814,
        23849,
        23850,
        23875,
        23910,
        23938,
        23939,
    ],
    "birds": [
        24299,
        24479,
        24543,
        24585,
        24586,
        24624,
        24661,
        24666,
        24673,
        24707,
        24741,
        24755,
        24770,
        24820,
        24870,
        24941,
        25079,
        25080,
        25120,
        25160,
        25161,
        25260,
        25305,
        25306,
    ],
    "water": [
        25318,
        25319,
        25399,
        25439,
        25462,
        25667,
        25918,
        25919,
        26000,
        26700,
        28250,
        28918,
    ],
}
marks = set(sum(sets.values(), []))
compare = [
    539,
    983,
    1166,
    1218,
    3337,
    3361,
    4145,
    7458,
    7977,
    9624,
    10066,
    10533,
    10840,
    10905,
    11667,
    16002,
    16700,
    16763,
    23850,
    24820,
]
raw = {
    1166,
    1218,
    3337,
    4145,
    7458,
    7977,
    9624,
    9720,
    10066,
    10067,
    10533,
    10905,
    11667,
    16002,
    16700,
    16763,
    23850,
    24624,
    24707,
    24820,
    25120,
    25919,
}


def decode(tag, path, count):
    width = 1280 if "small" in tag else 1920
    is_new = tag in ("hd", "small")
    wanted = marks if is_new else set(compare) if tag == "oldhd" else set()
    fingerprints = np.zeros((count, 3), dtype="uint64")
    values = []
    with av.open(str(path)) as c:
        st = c.streams.video[0]
        st.thread_count = 4
        st.thread_type = "FRAME"
        assert st.average_rate == 30 and st.time_base * 30000 == 1
        stream = c.decode(st)
        for first in range(0, count, 1600):
            with lock():
                for i in range(first, min(count, first + 1600)):
                    f = next(stream)
                    assert (
                        f.pts,
                        f.duration,
                        f.width,
                        f.height,
                        f.format.name,
                        f.is_corrupt,
                    ) == (1000 * i, 1000, width, width * 9 // 16, "yuv420p", False), (
                        tag,
                        i,
                    )
                    if is_new:
                        assert (
                            f.color_range,
                            f.colorspace,
                            f.color_trc,
                            f.color_primaries,
                        ) == (1, 1, 1, 1), (tag, i)
                    for j, p in enumerate(f.planes):
                        if p.line_size == p.width:
                            fingerprints[i, j] = xxh(p.buffer_ptr, p.width * p.height)
                        else:
                            buf = (
                                np.frombuffer(p, "u1")
                                .reshape(p.height, -1)[:, : p.width]
                                .copy()
                            )
                            fingerprints[i, j] = xxh(buf.ctypes.data, buf.size)
                    if is_new:
                        mini = f.reformat(320, 180, interpolation="AREA")
                        y = (
                            np.frombuffer(mini.planes[0], dtype="u1")
                            .reshape(180, -1)[:, :320]
                            .astype("f")
                        )
                        values.append(
                            [
                                y.mean(),
                                y.std(),
                                y.max(),
                                np.abs(y - prev).mean() if i else 0,
                            ]
                        )
                        prev = y
                    if i in wanted:
                        img = f.to_image()
                        if is_new and i in raw:
                            img.save(FRAMES / f"{tag}-{i}.png", compress_level=2)
                        img.resize((640, 360)).save(
                            FRAMES / f"{tag}-{i}.jpg", quality=95, subsampling=0
                        )
            print(tag, first, flush=True)
        assert next(stream, None) is None
    np.save(OUT / f"{tag}.npy", fingerprints)
    if values:
        np.savetxt(
            OUT / f"{tag}-luma.csv",
            values,
            fmt="%.5f",
            delimiter=",",
            header="mean,std,max,previous_MAD",
            comments="",
        )


def ranges(mask):
    return np.flatnonzero(np.diff(np.r_[False, mask, False])).reshape(-1, 2).tolist()


def compare_frames():
    report = {}
    for tag in ["hd", "small"]:
        new = np.load(OUT / f"{tag}.npy")
        old = np.load(OUT / f"old{tag}.npy")
        changed = (new != old).any(1)
        left = changed.copy()
        for key, (a, b, path, _) in INPUTS.items():
            left[a:b] = False
            if tag == "hd":
                same = (new[a:b] == np.load(OUT / f"{key}.npy")).all(1)
                report[key] = dict(
                    expected=b - a,
                    identical=int(same.sum()),
                    changed_vs_B=int(changed[a:b].sum()),
                )
        luma = np.loadtxt(OUT / f"{tag}-luma.csv", delimiter=",", skiprows=1)
        report[tag] = dict(
            decoded=len(new),
            changed=int(changed.sum()),
            diff_ranges=ranges(changed),
            outside=ranges(left),
            black_max_lt22=ranges(luma[:, 2] < 22),
            static_1s=[
                [a, b + 1]
                for a, b in ranges((new[1:] == new[:-1]).all(1))
                if b - a >= 29
            ],
        )
    save("pictures.json", report)


if __name__ == "__main__":
    save("pages.json", dict(sets, compare=compare))
    for tag in sys.argv[1:] or [*MOVIES, *INPUTS, "report"]:
        if tag == "report":
            compare_frames()
        elif tag in MOVIES:
            decode(tag, MOVIES[tag], N)
        else:
            a, b, path, _ = INPUTS[tag]
            decode(tag, ROOT / path, b - a)
