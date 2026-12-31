"""Render our replacement illustrations with the paper team's existing type and stock."""

import fcntl
import os
from pathlib import Path
import subprocess as sp

HERE = Path(__file__).resolve().parent
WORK = HERE / 'work'
PAPER = HERE.parents[1] / 'v3-paper/v3/paper'
LOCK = '/tmp/rsrm-121-render.lock'
LENGTHS = dict(queue=150, jobs=150, transit=126)


def render():
    WORK.mkdir(exist_ok=True)
    for name, length in LENGTHS.items():
        print(name, length, flush=True)
        dest = WORK / (name + '.part.mp4')
        cmd = ['node', HERE / 'inserts.mjs', name, str(length)]
        env = dict(os.environ, DISABLE_SYSTEM_FONTS_LOAD='1')
        with sp.Popen(cmd, env=env, cwd=PAPER, stdout=sp.PIPE) as process:
            sp.run(
                [
                    'ffmpeg',
                    '-nostdin',
                    '-y',
                    '-v',
                    'error',
                    '-xerror',
                    '-filter_threads',
                    '1',
                    '-f',
                    'rawvideo',
                    '-pix_fmt',
                    'rgba',
                    '-s',
                    '1920x1080',
                    '-framerate',
                    '30',
                    '-i',
                    '-',
                    '-vf',
                    'scale=out_color_matrix=bt709',
                    '-c:v',
                    'libx264',
                    '-threads:v',
                    '2',
                    '-preset',
                    'veryfast',
                    '-crf',
                    '12',
                    '-pix_fmt',
                    'yuv420p',
                    '-colorspace',
                    'bt709',
                    dest,
                ],
                stdin=process.stdout,
                check=True,
            )
            if process.wait():
                raise RuntimeError(name)
        dest.replace(WORK / (name + '.mp4'))


if __name__ == '__main__':
    with open(LOCK, 'a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        render()
