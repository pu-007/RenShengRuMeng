"""Check one additional lossy generation of both released AAC tracks."""

import csv
import json
import sys

from tracks import OUT, WORK, ff, render_lock, sha

# isort: split
from film import END, RATE, decoded, measure
from publish import FIRST, TITLES, packet_hash

CODECS = {'128.m4a': ('aac', '128k'), '128.mp3': ('libmp3lame', '128k'), '96.opus': ('libopus', '96k')}


def check_joins(folder, label, path, short):
    from audio_qc import texture

    with (folder / f'{label}-cuts.csv').open() as stream:
        samples = {r['transition']: int(r['sample']) for r in csv.DictReader(stream)}
    audio = decoded(path, WORK / 'conversion.f32')
    checks = {}
    for name, n in samples.items():
        left = round(n / 4800) - 1
        if left < 29 or left + 30 >= len(short):
            continue
        window = audio[n - RATE : n + RATE]
        checks[name] = {'short': [short[left], short[left + 30]], **texture(window)}
    return checks


def convert(folder):
    for label, name in TITLES.items():
        movie = folder / name
        fingerprint = packet_hash(movie)
        for ext, (codec, rate) in CODECS.items():
            dest = WORK / (label + '-' + fingerprint[-16:] + '-' + ext)
            result = dest.with_suffix(dest.suffix + '.json')
            row = json.loads(result.read_text()) if result.is_file() else {}
            if not dest.exists() or row.get('sha') != sha(dest):
                with render_lock():
                    ff(
                        '-i',
                        movie,
                        '-map',
                        '0:a',
                        '-vn',
                        '-ar',
                        '48000',
                        '-ac',
                        '2',
                        '-c:a',
                        codec,
                        '-b:a',
                        rate,
                        dest,
                    )
            with render_lock():
                stats, _, short = measure(dest, 0, END)
                row = dict(input=fingerprint, codec=codec, rate=rate, sha=sha(dest), **stats)
                if (folder / f'{label}-cuts.csv').exists():
                    row['joins'] = check_joins(folder, label, dest, short)
                result.write_text(json.dumps(row, indent=2))
            assert row['input'] == fingerprint
            print(label, codec, stats, flush=True)
        rows = [
            json.loads((WORK / (label + '-' + fingerprint[-16:] + '-' + ext + '.json')).read_text())
            for ext in CODECS
        ]
        (folder / (label + '-lossy.json')).write_text(json.dumps(rows, indent=2))


if __name__ == '__main__':
    convert(FIRST if 'first' in sys.argv else OUT)
