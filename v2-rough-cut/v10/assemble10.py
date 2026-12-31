"""Rewrap original coded slices. Encode only affected 720p GOPs from HD."""

import hashlib
import itertools
import json
import sys
import tempfile
from pathlib import Path

import av
import numpy as np
from bus10 import PATCHES
from remix import (
    BASE,
    HEAD,
    HUMAN,
    NEWS,
    OUT,
    STEP,
    WORDS,
    WORK,
    render_lock,
    save,
    sha,
)

# isort: split
from film import AVC, END, ff, probe, srt
from publish import SRT_HASH, TITLES, validate
from refine import nals
from vision_qc import pictures

FILES = {k: v.replace("V9", "V10") for k, v in TITLES.items()}
REELS = {
    "tools": (1029, 1269, HEAD),
    "news": (2169, 10067, NEWS / "news.mp4"),
    "words": (10067, 11327, WORDS / "words.mp4"),
    "questions": (11609, 12149, WORDS / "questions.mp4"),
    "human": (12149, 25919, HUMAN / "human.mp4"),
}
REF = json.loads((BASE / "delivery.json").read_text())
EXPECTED = {
    "tools": "442b549bf547b7b1ad2a4c8a54e81a7c9dba5b0b3d23670d9ea036d45ec5e228",
    "news": "fe273c6bb58eea719e8064823ca90b97bb08bc7ce68a8935d4ba23b0e2cfce88",
    "words": "bfe8c6632d791a7a4f0b18f16234f7aa99892d0fb3014d73f814ee2825102e88",
    "questions": "17c646de6ed3dcb23d774cc15b1a7c479b23a653910b55c4b5ce671360ca3593",
    "human": "6dc5686fc3d6f84b00c3accc7880584f4a4b84b49dc6156ae553c15b73a322dd",
}
AAC = [
    (a * STEP // 1024 * 1024 - 1024, (b * STEP + 1023) // 1024 * 1024)
    for a, b in PATCHES
]


def ranges(mask):
    return np.flatnonzero(np.diff(np.r_[False, mask, False])).reshape(-1, 2).tolist()


def normalize(path, count):
    video = probe(path)["streams"][0]
    assert video["color_space"] == "bt709"
    if video.get("color_primaries") == video.get("color_transfer") == "bt709":
        result = path
    else:
        result = WORK / (sha(path)[:18] + "-709.mp4")
        with render_lock():
            ff(
                "-i",
                path,
                "-map",
                "0:v",
                "-c",
                "copy",
                "-bsf:v",
                "h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1",
                "-color_primaries",
                "bt709",
                "-color_trc",
                "bt709",
                "-colorspace",
                "bt709",
                "-video_track_timescale",
                "30000",
                result,
            )
        assert pictures(path) == pictures(result)
    validate(result, count, 1920)
    return result


def parameter_sets(stream):
    data = stream.codec_context.extradata
    assert data[0] == 1 and data[4] & 3 == 3
    pos = 5
    headers = bytearray()
    for mask in (31, 255):
        count = data[pos] & mask
        pos += 1
        for _ in range(count):
            size = int.from_bytes(data[pos : pos + 2], "big")
            pos += 2
            headers += size.to_bytes(4, "big") + data[pos : pos + size]
            pos += size
    return bytes(headers)


def units(path, a, b, offset):
    with av.open(str(path)) as src:
        stream = src.streams.video[0]
        assert stream.time_base.denominator == 30000
        headers = parameter_sets(stream)
        for pkt in src.demux(stream):
            if not pkt.size:
                continue
            n = pkt.dts // 1000 + 2 + offset
            if n >= b:
                break
            if n < a:
                continue
            pkt.pts += offset * 1000
            pkt.dts += offset * 1000
            assert a * 1000 <= pkt.pts < b * 1000
            if n == a:
                assert pkt.is_keyframe and 5 in nals(pkt)
            if pkt.is_keyframe and not {7, 8} <= set(nals(pkt)):
                fresh = av.Packet(headers + bytes(pkt))
                fresh.time_base = pkt.time_base
                fresh.pts, fresh.dts, fresh.duration = pkt.pts, pkt.dts, pkt.duration
                fresh.is_keyframe = True
                pkt = fresh
            yield n, pkt


def encode(path, offset, a, b, rate):
    args = [
        "-threads",
        "3",
        "-ss",
        f"{(a - offset) / 30:.9f}",
        "-i",
        path,
        "-an",
        "-vf",
        "scale=1280:720:flags=lanczos,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709",
        *AVC,
        "-preset",
        "slow",
        "-threads:v",
        "6",
        "-x264-params",
        "repeat-headers=1:open-gop=0:qcomp=0.70",
        "-b:v",
        f"{rate}k",
        "-video_track_timescale",
        "30000",
        "-frames:v",
        str(b - a),
    ]
    key = hashlib.sha256(str((sha(path), args)).encode()).hexdigest()[:14]
    target = WORK / f"review-{a}-{b}-{rate}-{key}.mp4"
    if not target.exists():
        with tempfile.TemporaryDirectory(dir=WORK) as tmp:
            tmp = Path(tmp)
            for stage in (1, 2):
                with render_lock():
                    dst = ["-f", "null", "-"] if stage == 1 else [tmp / "clip.mp4"]
                    ff(*args, "-pass", str(stage), "-passlogfile", tmp / "stats", *dst)
            validate(tmp / "clip.mp4", b - a, 1280)
            (tmp / "clip.mp4").replace(target)
    return target


def index(path):
    with av.open(str(path)) as src:
        packets = [(p.size, p.is_keyframe) for p in src.demux(video=0) if p.size]
    sizes, keys = zip(*packets)
    return np.array(sizes), np.flatnonzero(keys).tolist() + [len(sizes)]


def prepare(key, base, sizes, keys):
    a, b, source = REELS[key]
    digest = sha(source)
    assert digest == EXPECTED[key]
    hd = normalize(source, b - a)
    changed = np.array([x != y for x, y in zip(base[a:b], pictures(hd), strict=True)])
    assert changed.any()
    # Mark entire review GOPs that contain any changed HD picture.
    assert a in keys and b in keys
    selected = np.zeros(b - a, bool)
    for x, y in itertools.pairwise(keys):
        if a <= x < b and changed[x - a : y - a].any():
            selected[x - a : y - a] = True
    if key == "news":
        assert not changed[7418:7658].any(), "BSD revision drift"
    if key == "human":
        assert not changed[6300:6480].any() and not changed[12660:].any()
        assert changed[11520:11790].any() and changed[4500:4680].any()
    blocks = []
    for start, stop in ranges(selected):
        left, right = a + start, a + stop
        edges = (
            [left]
            + [
                x
                for x in keys
                if left < x < right and x in (11271, 12032, 4449, 6659, 8235)
            ]
            + [right]
        )
        for x, y in itertools.pairwise(edges):
            budget = int(sizes[x:y].sum())
            rate = round(0.24 * budget / (y - x) * 0.95)
            if key == "words" and x == 11271:
                rate = 1280
            if key == "questions" and x == 12032:
                rate = 425
            if key == "human" and x == 23669:
                rate = max(rate, 255)
            if key == "tools":
                rate = 435
            clip = encode(hd, a, x, y, rate)
            used = int(index(clip)[0].sum())
            blocks.append(
                {
                    "a": x,
                    "b": y,
                    "path": str(clip),
                    "budget": budget,
                    "rate": rate,
                    "used": used,
                    "sha": sha(clip),
                }
            )
            print(key, x, y, budget, rate, used, used - budget, flush=True)
    assert sha(source) == digest
    report = {
        "source": str(source),
        "sha": digest,
        "hd": str(hd),
        "hd_sha": sha(hd),
        "frames": [a, b],
        "changes": [[a + x, a + y] for x, y in ranges(changed)],
        "review": blocks,
    }
    save(WORK / f"{key}.json", report)
    return report


def revisions(label):
    for key, (a, b, src) in REELS.items():
        info = json.loads((WORK / f"{key}.json").read_text())
        assert (
            sha(src) == info["sha"] == EXPECTED[key]
            and sha(Path(info["hd"])) == info["hd_sha"]
        )
        if label == "master":
            yield a, b, Path(info["hd"]), a
        else:
            for block in info["review"]:
                path = Path(block["path"])
                assert sha(path) == block["sha"]
                yield block["a"], block["b"], path, block["a"]


def audio_updates(label):
    with av.open(str(WORK / f"{label}.m4a")) as src:
        config = src.streams.audio[0].codec_context.extradata
        updates = {
            p.pts: p
            for p in src.demux(audio=0)
            if p.size and any(a <= p.pts < b for a, b in AAC)
        }
    assert len(updates) == sum((b - a) // 1024 for a, b in AAC)
    return config, updates


def build(label):
    source = BASE / TITLES[label]
    target = WORK / FILES[label]
    assert sha(source) == REF[label]["sha256"]
    edits = list(revisions(label))
    boundaries = {x for a, b, _, _ in edits for x in (a, b)}
    with render_lock():
        config, audio = audio_updates(label)
        updates = {}
        for edit in edits:
            updates.update(units(edit[2], edit[0], edit[1], edit[3]))
        assert len(updates) == sum(b - a for a, b, _, _ in edits)
        with (
            av.open(str(source)) as src,
            av.open(str(target), "w", options={"movflags": "+faststart"}) as dst,
        ):
            assert src.streams.audio[0].codec_context.extradata == config
            tracks = [dst.add_stream_from_template(s) for s in src.streams]
            for packet in src.demux():
                if not packet.size:
                    continue
                slot = packet.stream.index
                if slot == 0:
                    n = packet.dts // 1000 + 2
                    if n in boundaries:
                        assert packet.is_keyframe and {5, 7, 8} <= set(nals(packet))
                    packet = updates.pop(n, packet)
                else:
                    packet = audio.pop(packet.pts, packet)
                packet.stream = tracks[slot]
                dst.mux(packet)
        assert not updates and not audio
        validate(target, END, 1920 if label == "master" else 1280)
        assert int(probe(target)["streams"][1]["duration_ts"]) == END * STEP
        print(label, target.stat().st_size, sha(target), flush=True)
        assert label == "master" or target.stat().st_size < 50_000_000
        target.replace(OUT / target.name)


def captions(path):
    base = BASE.parents[2] / "brant/v8/subtitles/film.srt"
    assert sha(base) == SRT_HASH
    old = list(srt(base))
    new = list(srt(path))
    assert all(a[1] <= b[0] for a, b in itertools.pairwise(new))
    assert [c for c in new if c in old] == old
    extra = [(a, b) for a, b, _ in new if (a, b, _) not in old]
    assert extra == [(24586, 24662), (24673, 24742), (24770, 24871), (25080, 25161)]
    assert (
        sha(path) == "c88e58cea9efbe6fa1d95bc58fd3b9cd0020acdf38dd052a5cb95b4b444091c0"
    )
    for filename in FILES.values():
        dest = (OUT / filename).with_suffix(".srt")
        dest.write_bytes(path.read_bytes())
        assert sha(dest) == sha(path)
    save(
        OUT / "captions.json",
        {
            "source": str(path.resolve()),
            "sha": sha(path),
            "cues": len(new),
            "added": extra,
        },
    )
    print(len(new), extra, sha(path))


if __name__ == "__main__":
    args = sys.argv[1:]
    if args[0] == "captions":
        captions(Path(args[1]))
    elif args[0] == "build":
        for label in args[1:] or TITLES:
            build(label)
    else:
        sizes, keys = index(BASE / TITLES["review"])
        base = pictures(BASE / TITLES["master"])
        for key in args:
            prepare(key, base, sizes, keys)
