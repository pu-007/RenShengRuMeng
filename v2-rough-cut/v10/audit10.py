"""Audit the delivered clocks, slices, audio packet joins, titles and native footage."""

import csv
import hashlib
import json
import sys
from pathlib import Path

import av
import numpy as np
from assemble10 import AAC, FILES, REELS, TITLES, ranges, revisions
from bus10 import PATCHES, water_b

# isort: split
import soundcheck
from audio_qc import BODY, SPLICES, alignment, cut_detail, texture
from film import END, LENGTHS, START, decoded, measure, read, sheet, srt, stamp
from frames import glyphs, sample
from remix import (
    BASE,
    HUMAN,
    NEWS,
    OUT,
    STEP,
    V9,
    WORDS,
    WORK,
    db,
    interval,
    pcm,
    render_lock,
    rms,
    save,
    sha,
)
from vision_qc import decode, pictures
from water_b_qc import SILENCE, compare, windows

JOINS = [1029, 1269, 2169, 10067, 11327, 11537, 11609, 12149, 25919]
TURN = [
    2169 + x for x in (480, 1200, 1740, 2280, 2760, 3240, 3810, 4500, 6068, 6248, 6578)
]
CUES = [
    3303,
    3337,
    3405,
    7935,
    7977,
    8010,
    8077,
    15977,
    16683,
    23669,
    23691,
    23753,
    23814,
    23894,
    23939,
    23989,
    24586,
    24673,
    24770,
    25080,
    25161,
    25318,
    25439,
]


def check_audio(label, movie):
    path = WORK / f"{label}.f32"
    prior = BASE / TITLES[label]
    with render_lock():
        with (
            av.open(str(movie)) as new,
            av.open(str(prior)) as old,
            av.open(str(WORK / f"{label}.m4a")) as fresh,
        ):
            sources = [
                (p for p in c.demux(audio=0) if p.size) for c in (new, old, fresh)
            ]
            digest = hashlib.sha256()
            for i, (p, q, r) in enumerate(zip(*sources, strict=True)):
                assert p.pts == q.pts == r.pts == p.dts == (i - 1) * 1024
                expected = r if any(a <= p.pts < b for a, b in AAC) else q
                assert bytes(p) == bytes(expected)
                digest.update(p)
        data = decoded(movie, path)
        assert 0 <= len(data) - END * STEP < 1024
        ref = pcm(V9 / f"work/water-B/{label}.f32")
        cursor = 0
        outside = []
        for a, b in [*AAC, (len(data), len(data))]:
            delta = data[cursor:a] - ref[cursor:a]
            # AAC noise substitution can retain decoder state after the
            # packet switch. Compare that error with the same uncompressed bus.
            bus = pcm(WORK / "mix.f32")[cursor:a]
            changed = int(np.count_nonzero(delta.any(1)))
            if changed:
                assert label == "review" and db(rms(delta)) < -55
                assert (
                    abs(db(rms(data[cursor:a] - bus)) - db(rms(ref[cursor:a] - bus)))
                    < 0.05
                )
            outside.append(
                {"first": cursor, "stop": a, "changed": changed, "rms": db(rms(delta))}
            )
            cursor = b + 1024
        assert np.array_equal(data[interval(25315, 25919)], ref[interval(25315, 25919)])
        assert data[SILENCE].any(axis=1).all()
        bus = pcm(WORK / "mix.f32")
        water = compare(data[SILENCE], bus[SILENCE])
        assert water["correlation"] > 0.999
        result = {
            "aac": digest.hexdigest(),
            "pcm": sha(path),
            "outside_packets_identical": True,
            "outside_pcm": outside,
            "water": water,
        }
        with (OUT / f"{label}-water.csv").open("w", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(
                [
                    "version",
                    "edge",
                    "sample",
                    "seconds",
                    "side",
                    "rms",
                    "peak",
                    "mono",
                    "mono_peak",
                    "L",
                    "R",
                    "step",
                    "zeros",
                ]
            )
            w.writerows(windows(label, data))
    with render_lock():
        stats, m, short = measure(path, 0, END)
        assert abs(stats["I"] + 14) < 0.4 and stats["TP"] <= -1
        result["overall"] = stats
        print(label, stats, flush=True)
        with (OUT / f"{label}-breath.csv").open("w", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["start_s", "V9_RMS", "V10_RMS", "V10_M", "V10_S", "count_zero"])
            for tick in range(2450, 2800):
                sl = slice(4800 * tick, 4800 * (tick + 1))
                w.writerow(
                    [
                        tick / 10,
                        db(rms(ref[sl])),
                        db(rms(data[sl])),
                        m[tick],
                        short[tick],
                        int((~data[sl].any(1)).sum()),
                    ]
                )
        soundcheck.OUT = OUT
        soundcheck.file_bus = lambda name: pcm(WORK / f"{name}.f32")
        soundcheck.alignment = alignment
        soundcheck.POINTS = sorted(set(soundcheck.POINTS + JOINS + TURN + CUES))
        (OUT / "splices.json").write_bytes((V9 / "out/splices.json").read_bytes())
        soundcheck.joins(label, data, short)
        cuts = OUT / f"{label}-cuts.csv"
        cuts.write_text(cuts.read_text())
        result["edits"] = {}
        for item in SPLICES:
            n = item["film_sample"]
            sl = slice(n, n + item["overlap"])
            assert np.array_equal(bus[sl], pcm(V9 / "work/mix.f32")[sl])
            result["edits"][n] = cut_detail(data, short, n, item["overlap"])
        result["body"] = {}
    for name, (a, b) in BODY.items():
        with render_lock():
            vals = short[(a + 2) // 3 + 29 : b // 3]
            result["body"][name] = dict(
                short=np.percentile(vals, [10, 50, 90]).round(3).tolist(),
                **texture(data[interval(a, b)]),
                **soundcheck.band_check(data, a, b),
            )
    result["spread"] = round(
        float(np.ptp([v["short"][1] for v in result["body"].values()])), 3
    )
    assert result["spread"] <= 1
    save(OUT / f"{label}-audio.json", result)
    print(label, result["spread"], water, flush=True)


def verify(label, movie):
    report = decode(movie, 1920 if label == "master" else 1280)
    actual = pictures(movie)
    base = pictures(BASE / TITLES[label])
    expected = base.copy()
    for a, b, path, offset in revisions(label):
        expected[a:b] = pictures(path)[a - offset : b - offset]
    assert actual == expected
    diff = np.array([x != y for x, y in zip(actual, base, strict=True)])
    for a, b in [
        (1269, 2169),
        (9587, 10067),
        (11327, 11609),
        (18449, 18809),
        (24029, END),
    ]:
        assert not diff[a:b].any()
    report.update(
        changed=int(diff.sum()),
        unchanged=int((~diff).sum()),
        ranges=ranges(diff),
        vcl_sha=hashlib.sha256(b"".join(actual)).hexdigest(),
    )
    caption = movie.with_suffix(".srt")
    info = json.loads((OUT / "captions.json").read_text())
    assert sha(caption) == sha(Path(info["source"])) == info["sha"]
    assert len(list(srt(caption))) == info["cues"]
    report["font"] = glyphs(list(srt(caption)))
    report["srt"] = sha(caption)
    save(OUT / f"{label}-video.json", report)
    print(label, report["changed"], report["unchanged"], flush=True)


def boards(label, movie):
    rows = list(srt(movie.with_suffix(".srt")))
    groups = {
        "tools": [
            1028,
            1029,
            1125,
            1134,
            1144,
            1166,
            1194,
            1226,
            1227,
            1268,
            1269,
            1677,
        ],
        "news": [
            2538,
            2900,
            3101,
            3337,
            3361,
            3378,
            3609,
            4199,
            4249,
            4330,
            4488,
            7489,
        ],
        "names": [
            7575,
            7757,
            7867,
            7935,
            7956,
            7969,
            7977,
            7986,
            7998,
            8010,
            8077,
            8457,
        ],
        "swarm": [
            10533,
            10586,
            10619,
            10840,
            10905,
            11216,
            11250,
            11314,
            11747,
            12056,
            16002,
            16683,
        ],
        "triangle": [23624, 23691, 23753, 23814, 23894, 23938, 23939, 23989],
        "birds": [
            24369,
            24580,
            24620,
            24690,
            24783,
            24850,
            24945,
            25115,
            25199,
            25306,
            25439,
            25558,
        ],
        "bird-timing": [
            24479,
            24543,
            24586,
            24640,
            24707,
            24814,
            24815,
            24870,
            24871,
            25080,
            25160,
            25161,
        ],
        "tail": [25679, 25918, 25919, 26789, 28280, 28619, 28799, 28918],
    }
    for i in range(0, len(TURN), 4):
        groups[f"turn-{i // 4}"] = [
            n + d for n in TURN[i : i + 4] for d in (-8, -1, 0, 14)
        ]
    groups["joins"] = [
        n + d for n in (10067, 11327, 11609, 12149) for d in (-8, -1, 0, 8)
    ]
    mids = [(a + b) // 2 for a, b, _ in rows]
    for i in range(0, len(mids), 16):
        groups[f"srt-{i // 16}"] = mids[i : i + 16]
    images = {}
    marks = sorted(
        set(
            [n for frames in groups.values() for n in frames]
            + [n + d for n in JOINS for d in (-1, 0)]
        )
    )
    for start in range(0, END, 1500):
        nums = [n for n in marks if start <= n < start + 1500]
        if nums:
            images.update(sample(movie, nums, True))
    for name, ids in groups.items():
        sheet(OUT / f"{label}-{name}.jpg", ids, images)
    with (OUT / f"{label}-joins.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["frame", "time", "luma_before", "luma_after", "mean_abs_diff"])
        for n in JOINS:
            a, b = [np.asarray(images[i].convert("L"), float) for i in (n - 1, n)]
            w.writerow([n, stamp(n), a.mean(), b.mean(), np.abs(a - b).mean()])
    print(label, len(marks), "sampled", flush=True)


def manifest():
    info = {key: json.loads((WORK / f"{key}.json").read_text()) for key in REELS}
    stems = {
        NEWS / "foley.wav": (2169, 10067),
        WORDS / "words-foley.wav": (10067, 11327),
        WORDS / "questions-foley.wav": (11609, 12149),
        HUMAN / "chapter-foley.wav": (12149, 25919),
    }
    for path, (a, b) in stems.items():
        x = read(path)
        if a == 2169:
            x = x + read(NEWS / "typewriter.wav")
        assert np.array_equal(x, pcm(WORK / "effects.f32")[interval(a, b)])
    info["stems"] = {str(p): sha(p) for p in [*stems, NEWS / "typewriter.wav"]}
    info["aac_replaced"] = AAC
    prior = pcm(V9 / "work/mix.f32").copy()
    start = water_b.ab.FIRST
    prior[start : start + water_b.ab.N] = water_b.selected()
    mix = pcm(WORK / "mix.f32")
    cursor = 0
    for a, b in [*PATCHES, (END, END)]:
        assert np.array_equal(mix[interval(cursor, a)], prior[interval(cursor, a)])
        cursor = b
    info["base"] = {label: sha(BASE / file) for label, file in TITLES.items()}
    info["water"] = {str(p): sha(p) for p in (water_b.ab.CLIP, water_b.ab.RIVER)}
    info["pcm_replaced_frames"] = PATCHES
    save(OUT / "inputs.json", info)
    with (OUT / "timeline.csv").open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["chapter", "in", "out_exclusive"])
        for section, start in START.items():
            writer.writerow([section, start, start + LENGTHS[section]])


if __name__ == "__main__":
    for job in sys.argv[1:] or ["verify", "check_audio", "boards"]:
        for label, filename in FILES.items():
            {"verify": verify, "check_audio": check_audio, "boards": boards}[job](
                label, OUT / filename
            )
    with render_lock():
        manifest()
