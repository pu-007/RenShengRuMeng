"""Guarded V6 render queue. Each invocation of preview.run owns one Job."""

import argparse
import contextlib
import json
from pathlib import Path
import shutil
import sys
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import preview


@contextlib.contextmanager
def locked():
    with preview.OUTER.open('a') as lock:
        preview.acquire(lock, 360)
        yield


def command(args, stage):
    win = preview.read('wslpath', '-m', stage)
    cli = [
        'scripts/render_blender.sh',
        '-b',
        '--factory-startup',
        '--python-exit-code',
        '1',
        '--debug-cycles',
    ]
    if args.mode == 'still':
        for file in [
            HERE / 'scene.py',
            HERE / 'shore.py',
            HERE.parent / 'build.py',
            HERE.parents[1] / 'stage.py',
            Path('../local/inspect_blender_scene.py'),
        ]:
            shutil.copyfile(file, stage / file.name)
    else:
        cli.append(win + '/v006.blend')
    shutil.copyfile(HERE / 'shoot.py', stage / 'shoot.py')
    quality = 'assembly' if args.take.startswith('v6d') else 'master'
    return cli + [
        '--python',
        win + '/shoot.py',
        '--',
        '--cycles-device',
        'CUDA',
        quality,
        args.mode,
        str(args.first),
        str(args.last),
    ]


def batch(take, mode, first, last):
    # Same wrapper, lock order, telemetry and per-frame Cycles log checks as 037bb2e.
    args = SimpleNamespace(take=take, mode=mode, first=first, last=last)
    preview.command = command
    with locked():
        preview.run(args)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('take')
    parser.add_argument('mode', choices=['still', 'proxy', 'frames'])
    parser.add_argument('first', type=int)
    parser.add_argument('last', type=int, nargs='?')
    args = parser.parse_args()
    last = args.first if args.last is None else args.last
    if not args.take.isalnum() or not 0 <= args.first <= last <= 720:
        parser.error('Expected alphanumeric take and frames 0–720')
    stage = preview.STAGE / args.take
    if args.mode == 'still':
        if last != args.first or stage.exists():
            parser.error('Build a fresh take with a single frame')
    elif not (stage / 'v006.blend').is_file():
        parser.error('Build the take in still mode first')
    size = 15 if args.mode == 'proxy' else (12 if args.take.startswith('v6d') else 6)
    for first in range(args.first, last + 1, size):
        end = min(last, first + size - 1)
        record = stage / f'{args.mode}-{first:04}-{end:04}.json'
        if record.exists():
            saved = json.loads(record.read_text())
            if [f['frame'] for f in saved['frames']] != list(range(first, end + 1)):
                raise ValueError(record)
            if all((stage / f'{args.mode[0]}{f:04}.png').exists() for f in range(first, end + 1)):
                continue
        batch(args.take, args.mode, first, end)


if __name__ == '__main__':
    main()
