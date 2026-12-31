"""Extract only the original local film's wind/water interval, excluding music."""

import hashlib
from pathlib import Path
import subprocess as sp
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from preview import OUTER, acquire

SOURCE = Path('../local/dist/video/audio-mix.wav')
DIGEST = 'ffce5e1dc28a0ba0eee91701e22ebe0428f5bf0a59eecea4dfe756ebee790bfd'


def main(source):
    target = Path(__file__).parent / 'delivery/water.wav'
    target.parent.mkdir(exist_ok=True)
    with OUTER.open('a') as lock:
        acquire(lock, 180)
        if hashlib.sha256(source.read_bytes()).hexdigest() != DIGEST:
            raise ValueError('Expected the verified local V1 mix')
        # [8880,9750) at 30 fps. One second of fade at the end of the slate.
        temp = target.with_suffix('.part.wav')
        sp.run(
            [
                'ffmpeg',
                '-nostdin',
                '-v',
                'error',
                '-xerror',
                '-y',
                '-i',
                source,
                '-af',
                f'atrim=start_sample={8880*1470}:end_sample={9750*1470},'
                'asetpts=PTS-STARTPTS,aresample=48000,afade=t=out:ss=1344000:ns=48000',
                '-ac',
                '2',
                '-c:a',
                'pcm_f32le',
                temp,
            ],
            check=True,
            timeout=60,
        )
        temp.replace(target)


if __name__ == '__main__':
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else SOURCE)
