"""Make a six-GOP plate. The last two GOPs also form a repeatable background."""

import argparse
import json
import shutil
import subprocess as sp

from render import HERE, locked, preview

FF = ['ffmpeg', '-nostdin', '-v', 'error', '-xerror', '-y']


def check(file, frames, width):
    probe = json.loads(preview.read('ffprobe', '-v', 'error', '-show_streams', '-of', 'json', file))
    (stream,) = probe['streams']
    if (
        stream['codec_name'],
        stream['width'],
        stream['height'],
        stream['r_frame_rate'],
        int(stream['nb_frames']),
        float(stream['duration']),
    ) != ('h264', width, width * 9 // 16, '30/1', frames, frames / 30):
        raise ValueError(file)
    if any(stream.get(key) != 'bt709' for key in ('color_space', 'color_transfer', 'color_primaries')):
        raise ValueError((file, 'Expected BT.709 tags'))
    packets = json.loads(
        preview.read(
            'ffprobe', '-v', 'error', '-show_entries', 'packet=pts_time,flags', '-of', 'json', file
        )
    )['packets']
    keyframes = [round(float(p['pts_time']) * 30) for p in packets if 'K' in p['flags']]
    if keyframes != list(range(0, frames, 120)):
        raise ValueError((file, keyframes))
    sp.run(FF + ['-threads', '3', '-i', file, '-f', 'null', '-'], check=True, timeout=60)


def encode(stage, name, folder):
    start = 480 if name == 'loop' else 0
    width = 960 if folder.name == 'proxy' else 1920
    crf = {'proxy': '16', 'delivery': '14', 'master': '10'}[folder.name]
    folder.mkdir(exist_ok=True)
    target = folder / (name + '.mp4')
    parts = []
    for first in range(start, 720, 120):
        part = stage / f'{width}-crf{crf}-{first}.mp4'
        parts.append(part)
        if part.is_file():
            continue
        with locked():
            temp = part.with_suffix('.part.mp4')
            sp.run(
                FF
                + [
                    '-threads',
                    '3',
                    '-framerate',
                    '30',
                    '-start_number',
                    str(first),
                    '-start_number_range',
                    '1',
                    '-i',
                    stage / 'f%04d.png',
                    '-frames:v',
                    '120',
                    '-an',
                    '-vf',
                    f'scale={width}:-2:out_color_matrix=bt709:flags=lanczos,'
                    'format=yuv420p,setparams=colorspace=bt709:color_trc=bt709:color_primaries=bt709',
                    '-colorspace',
                    'bt709',
                    '-color_primaries',
                    'bt709',
                    '-color_trc',
                    'bt709',
                    '-c:v',
                    'libx264',
                    '-preset',
                    'veryfast',
                    '-threads',
                    '4',
                    '-crf',
                    crf,
                    '-pix_fmt',
                    'yuv420p',
                    '-g',
                    '120',
                    '-sc_threshold',
                    '0',
                    '-x264-params',
                    'open-gop=0',
                    temp,
                ],
                check=True,
                timeout=60,
            )
            check(temp, 120, width)
            temp.replace(part)
    with locked():
        manifest = stage / f'{name}-{width}.txt'
        manifest.write_text(''.join(f"file '{file.name}'\n" for file in parts))
        temp = target.with_suffix('.part.mp4')
        sp.run(
            FF + ['-f', 'concat', '-i', manifest, '-c', 'copy', '-movflags', '+faststart', temp],
            check=True,
            timeout=60,
        )
        check(temp, 720 - start, width)
        temp.replace(target)
        print(target, target.stat().st_size, flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('take')
    parser.add_argument('name', choices=['loop', 'jiangyue'])
    args = parser.parse_args()
    if not args.take.isalnum():
        parser.error('Use an alphanumeric take')
    stage = preview.STAGE / args.take
    first = 480 if args.name == 'loop' else 0
    ids = [
        f['frame']
        for file in sorted(stage.glob('frames-*.json'))
        for f in json.loads(file.read_text())['frames']
        if first <= f['frame'] < 720
    ]
    if ids != list(range(first, 720)):
        raise SystemExit('Missing or duplicate verified frames')
    assembly = args.take.startswith('v6d')
    folder = HERE / ('delivery' if assembly else 'master')
    folder.mkdir(exist_ok=True)
    for frame in ([480, 719] if first else [0, 42, 160, 250, 360]):
        shutil.copyfile(stage / f'f{frame:04}.png', folder / f'f{frame:04}.png')
    encode(stage, args.name, folder)
    if assembly:
        encode(stage, args.name, HERE / 'proxy')


if __name__ == '__main__':
    main()
