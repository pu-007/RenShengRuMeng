"""Replace the whale ambience in the approved V9 cuts, on the existing AAC clock."""

import hashlib
import json
import tempfile
from pathlib import Path

import av
import numpy as np
import whale_ab as ab

# isort: split
from film import END, RATE, STEP, ff, probe, render_lock, sha, srt
from publish import SRT_HASH, TITLES, validate

BASE = ab.DEST
OUTPUT = BASE.with_name('delivery-B')
WORK = ab.WORK / 'water-B'
REFERENCE = 'a23bbd1b48e23df2452da190157ed1c105902154f34787dda5c2ca5538ae8d76'
ORIGINAL = {
    'master': 'dbec6b92cc2595c2a2784f174a3ee4cec5c73cdb8b8d57ce9f666b364e75615c',
    'review': '5f65aa986b357d4d097755872ada1917569fe79d7e670c6a4c9d9bf6ee06da97',
}
FRAME = 1024
# AAC-LC uses overlapping windows. Keep the preceding transform for the attack.
BEGIN = (ab.START // FRAME - 1) * FRAME
LIMIT = ((ab.STOP + FRAME - 1) // FRAME) * FRAME
N = END * STEP


def selected():
    assert sha(ab.CLIP) == REFERENCE
    # Use the audition's original float mix, excluding both excerpt edge fades.
    a, b = np.split(ab.audio(), 2)
    master = np.memmap(ab.WORK / 'mix.f32', mode='r', dtype='<f4').reshape(-1, 2)
    assert len(master) == N
    span = slice(ab.START - ab.FIRST, ab.STOP - ab.FIRST)
    assert np.array_equal(a[span], master[ab.START : ab.STOP])
    material = master[ab.FIRST : ab.FIRST + ab.N].copy()
    material[span] = b[span]
    assert np.array_equal(material[288:-288], b[288:-288])
    return material


def encode(label, material, folder):
    # Feed the encoder real context on the full-film 1024-sample grid.
    offset = ab.FIRST // FRAME * FRAME + FRAME
    source = folder / 'context.f32'
    material[offset - ab.FIRST :].tofile(source)
    clip = folder / 'water.m4a'
    rate = '320k' if label == 'master' else '96k'
    ff('-f', 'f32le', '-ar', str(RATE), '-ac', '2', '-i', source, '-c:a', 'aac', '-b:a', rate, clip)
    with av.open(str(clip)) as src:
        config = src.streams.audio[0].codec_context.extradata
        patch = {
            pkt.pts + offset: bytes(pkt)
            for pkt in src.demux(audio=0)
            if pkt.size and BEGIN <= pkt.pts + offset < LIMIT
        }
    assert list(patch) == list(range(BEGIN, LIMIT, FRAME))
    return patch, config


def remux(source, target, patch, config):
    with (
        av.open(str(source)) as src,
        av.open(str(target), 'w', options={'movflags': '+faststart'}) as dst,
    ):
        assert src.streams.audio[0].codec_context.extradata == config
        streams = [dst.add_stream_from_template(stream) for stream in src.streams]
        for packet in src.demux():
            if not packet.size:
                continue
            index = packet.stream.index
            if packet.stream.type == 'audio' and packet.pts in patch:
                new = av.Packet(patch.pop(packet.pts))
                new.pts, new.dts = packet.pts, packet.dts
                new.duration = packet.duration
                new.time_base = packet.time_base
                new.is_keyframe = packet.is_keyframe
                packet = new
            packet.stream = streams[index]
            dst.mux(packet)
    assert not patch


def payloads(container, kind):
    return (p for p in container.demux(**{kind: 0}) if p.size)


def packets(source, target):
    video = hashlib.sha256()
    audio = hashlib.sha256()
    changed = []
    count = 0
    cursor = -FRAME
    for kind in ('video', 'audio'):
        with av.open(str(source)) as src, av.open(str(target)) as dst:
            for old, new in zip(src.streams, dst.streams, strict=True):
                assert old.time_base == new.time_base and old.duration == new.duration
                assert old.codec_context.extradata == new.codec_context.extradata
            for a, b in zip(payloads(src, kind), payloads(dst, kind), strict=True):
                assert (a.pts, a.dts, a.duration, a.is_keyframe) == (
                    b.pts,
                    b.dts,
                    b.duration,
                    b.is_keyframe,
                )
                if kind == 'video':
                    assert bytes(a) == bytes(b) and b.dts == (count - 2) * 1000
                    video.update(b)
                    count += 1
                else:
                    assert b.pts == b.dts == cursor and b.duration == FRAME
                    cursor += FRAME
                    audio.update(b)
                    if bytes(a) != bytes(b):
                        changed.append(b.pts)
    assert count == END and cursor == N + 64, (count, cursor)
    assert changed == list(range(BEGIN, LIMIT, FRAME))
    return {
        'video_packets': count,
        'video_sha256': video.hexdigest(),
        'audio_sha256': audio.hexdigest(),
        'audio_packets': cursor // FRAME + 1,
        'changed_packets': len(changed),
        'aac_interval': [BEGIN, LIMIT],
    }


def validate_file(label, folder):
    source = BASE / TITLES[label]
    path = folder / source.name
    assert sha(source) == ORIGINAL[label]
    validate(path, END, 1920 if label == 'master' else 1280)
    assert label == 'master' or path.stat().st_size < 50_000_000
    assert sha(path.with_suffix('.srt')) == sha(source.with_suffix('.srt')) == SRT_HASH
    assert len(list(srt(path.with_suffix('.srt')))) == 70
    assert int(probe(path)['streams'][1]['duration_ts']) == N
    report = packets(source, path)
    report.update(bytes=path.stat().st_size, sha256=sha(path), source=ORIGINAL[label], srt=SRT_HASH)
    return report


def build():
    material = selected()
    with tempfile.TemporaryDirectory(dir=ab.WORK) as tmp:
        stage = Path(tmp) / 'delivery-B'
        stage.mkdir()
        reports = {}
        for label, name in TITLES.items():
            src, dst = BASE / name, stage / name
            with render_lock():
                patch, config = encode(label, material, Path(tmp))
                print(label, len(patch), sum(map(len, patch.values())), flush=True)
                remux(src, dst, patch, config)
                dst.with_suffix('.srt').write_bytes(src.with_suffix('.srt').read_bytes())
                reports[label] = validate_file(label, stage)
                print(label, reports[label], flush=True)
        (stage / 'delivery.json').write_text(json.dumps(reports, indent=2) + '\n')
        if OUTPUT.exists():
            # A fresh checkout contains the tracked report but no local media.
            for path in stage.iterdir():
                if (OUTPUT / path.name).exists():
                    assert sha(path) == sha(OUTPUT / path.name), path.name
            for path in stage.iterdir():
                if not (OUTPUT / path.name).exists():
                    path.rename(OUTPUT / path.name)
        else:
            stage.rename(OUTPUT)


if __name__ == '__main__':
    build()
