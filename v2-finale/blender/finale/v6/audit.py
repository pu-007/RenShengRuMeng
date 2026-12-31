"""Check native RGB frames, guarded Job records, loop continuity and the delivery EDL."""

import argparse
import hashlib
import io
import json
from pathlib import Path

import numpy as np
from PIL import Image

from render import HERE, locked, preview

MASTER = HERE / 'master'


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def batch_info(path):
    rec = json.loads(path.read_text())
    frames = rec['frames']
    log = path.with_suffix('.log')
    data = log.read_text(errors='replace')
    first, last = frames[0]['frame'], frames[-1]['frame']
    if path.stem != f'frames-{first:04}-{last:04}' or [f['frame'] for f in frames] != list(
        range(first, last + 1)
    ):
        raise ValueError(path)
    if not (
        1 <= len(frames) <= 6
        and rec['seconds'] < 60
        and rec['peak_c'] < 78
        and rec['min_free_mib'] >= 4096
    ):
        raise ValueError(rec)
    if 'Blender quit' not in data or "'CPU', False" not in data or "'CUDA', True" not in data:
        raise ValueError(log)
    device = frames[0]['device']
    cuda = f'{preview.GPU} (CUDA) [{device}]'
    checks = [
        'Path tracing on: ' + cuda,
        'Denoising on: ' + cuda,
        'Resolution: 1920x1080',
        'Min Samples: 32',
        'Threshold: 0.045000',
        'Type: OpenImageDenoise',
        'Passes: Color, Albedo, Normal',
        '| Rendered 128 samples in',
    ]
    for entry in checks:
        if data.count(entry) != len(frames):
            raise ValueError((log, entry))
    return dict(
        first=first,
        last=last,
        device=device,
        driver=rec['before']['driver'],
        start=rec['start'],
        seconds=rec['seconds'],
        peak_c=rec['peak_c'],
        min_free_mib=rec['min_free_mib'],
        log_sha256=digest(log),
    )


def luma(path):
    with Image.open(path) as image:
        return np.asarray(image.convert('L'), dtype=np.int16)


def peaks(row):
    result = []
    for x in (492, 524, 556, 1364, 1396, 1428):
        peak = x - 7 + int(row[x - 7 : x + 8].argmax())
        result.append([peak, int(row[peak])])
    return result


def seam(stage):
    first = luma(stage / 'f0480.png')
    tail = luma(stage / 'f0719.png')
    delta = np.abs(first - luma(stage / 'f0720.png'))
    if delta.max() > 2:
        raise ValueError('Loop phase differs')
    return dict(
        phase_max=int(delta.max()),
        phase_mean=round(float(delta.mean()), 4),
        cut_mean=round(float(np.abs(first - tail).mean()), 4),
    )


def inspect(stage, name):
    start = 480 if name == 'loop' else 0
    records = []
    for path in sorted(stage.glob('frames-*.json')):
        first = int(path.stem.split('-')[1])
        if start <= first < 720:
            records.append(batch_info(path))
    ids = [f for rec in records for f in range(rec['first'], rec['last'] + 1)]
    if ids != list(range(start, 720)):
        raise ValueError('Missing or duplicate frames')
    manifest = []
    previous = None
    motion = []
    moon = []
    for first in range(start, 720, 120):
        with locked():
            for f in range(first, first + 120):
                path = stage / f'f{f:04}.png'
                data = path.read_bytes()
                with Image.open(io.BytesIO(data)) as im:
                    if im.size != (1920, 1080) or im.mode != 'RGB':
                        raise ValueError(path)
                    gray = np.asarray(im.convert('L'), dtype=np.int16)
                manifest.append(f'{hashlib.sha256(data).hexdigest()}  {path.name}\n')
                if previous is not None:
                    diff = float(np.abs(gray - previous).mean())
                    if diff == 0:
                        raise ValueError(f'Duplicate frame {f}')
                    if f > 480:
                        motion.append(diff)
                if f >= 480:
                    moon.append(float(gray[700:, 1200:1400].mean()))
                previous = gray
    MASTER.mkdir(exist_ok=True)
    dest = MASTER / f'{name}.sha256'
    dest.write_text(''.join(manifest))
    devices = {r.pop('device') for r in records}
    drivers = {r.pop('driver') for r in records}
    if len(devices) != 1 or len(drivers) != 1:
        raise ValueError((devices, drivers))
    report = dict(
        take=stage.name,
        frames=len(ids),
        jobs=len(records),
        device=devices.pop(),
        driver=drivers.pop(),
        blend_sha256=digest(stage / 'v006.blend'),
        manifest_sha256=digest(dest),
        peak_c=max(r['peak_c'] for r in records),
        min_free_mib=min(r['min_free_mib'] for r in records),
        max_job_s=max(r['seconds'] for r in records),
        net_job_s=round(sum(r['seconds'] for r in records), 2),
        loop_adjacent_mae=[round(min(motion), 4), round(max(motion), 4)],
        loop_moon_max_luma_step=round(float(np.abs(np.diff(moon)).max()), 4),
    )
    with locked():
        report['loop'] = seam(stage)
        if start == 0:
            report['river_peaks_x_L'] = peaks(luma(stage / 'f0000.png')[670])
            match = Path('../v2-human/v6/human/out/frame-11519.png')
            if match.exists():
                report['human_peaks_x_L'] = peaks(luma(match)[670])
    print(json.dumps(report, indent=2))
    report['batches'] = records
    (MASTER / f'{name}.json').write_text(json.dumps(report, indent=2) + '\n')
    (MASTER / 'scene-report.json').write_text((stage / 'scene-report.json').read_text())


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('take')
    parser.add_argument('name', choices=['jiangyue', 'loop'])
    args = parser.parse_args()
    if not args.take.isalnum():
        parser.error('Use an alphanumeric take')
    inspect(preview.STAGE / args.take, args.name)
