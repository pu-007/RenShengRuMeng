"""Set the new quotation on the black title beat."""

from PIL import Image, ImageDraw, ImageFont
import subprocess as sp
from config import WORK, AVC, render_lock

IVORY = '#f7e8cd'
CINNABAR = '#ed5e3c'
DARK = '#070b0e'


def font(size, weight='Bold'):
    return ImageFont.truetype(f'/usr/share/fonts/noto-cjk/NotoSerifCJK-{weight}.ttc', size, index=2)


def ease(n, a, b):
    k = max(0, min(1, (n - a) / (b - a)))
    return k * k * (3 - 2 * k)


def titles():
    # Keep the Dylan opening at sample zero. The wash at f90 carries the
    # second line, f147–153 is the short rest already on the mix.
    for n in range(53, 195):
        im = Image.new('RGB', (1920, 1080), DARK)
        draw = ImageDraw.Draw(im)
        if n < 143:
            k = ease(n, 53, 61)
            for j, line in enumerate(('这是最好的时代', '也是最坏的时代')):
                y = 389 + j * 176
                x = 960 + round((1 - 2 * j) * (48 - 27 * k))
                draw.text((x, y), line, anchor='mm', font=font(124), fill=IVORY)
                cx = x
                u = ease(n, 55 + 24 * j, 77 + 24 * j)
                draw.rectangle((cx - 62, y + 82, cx - 62 + 124 * u, y + 87), fill=CINNABAR)
            draw.text((960, 784), '狄更斯《双城记》', font=font(60, 'Medium'), anchor='mm', fill='#d9baa0')
        else:
            for j, phrase in enumerate(('眩晕瘫坐', '人生如梦')):
                if j and n < 153:
                    continue
                k = 1 - ease(n, 143 + 10 * j, 152 + 10 * j)
                for i, ch in enumerate(phrase):
                    x = 960 + (i - 1.5) * 210 + (-98 if j == 0 else 24) + k * (i - 1.5) * 24
                    y = 330 + j * 256 + k * (-1) ** i * 24
                    if not j:
                        draw.text(
                            (x + 6 + 16 * k, y + 6),
                            ch,
                            anchor='mm',
                            font=font(202, 'Black'),
                            fill='#802720',
                        )
                    draw.text((x, y), ch, anchor='mm', font=font(202, 'Black'), fill=IVORY)
                draw.text(
                    (x + 217, y + 8),
                    '，' if j == 0 else '？',
                    anchor='mm',
                    font=font(169, 'Black'),
                    fill=CINNABAR,
                )
            if n >= 153:
                draw.text((960, 845), '2026   AI 年度回顾', font=font(66), anchor='mm', fill=IVORY)
                span = round(ease(n, 154, 182) * 190)
                for side in (-1, 1):
                    x = 960 + side * 350
                    draw.line((x, 849, x + side * span, 849), fill=CINNABAR, width=4)
        yield im


def write(name, frames):
    path = WORK / f'{name}.mp4'
    tmp = path.with_suffix('.part.mp4')
    with render_lock(), sp.Popen(
        [
            'ffmpeg',
            '-v',
            'error',
            '-xerror',
            '-y',
            '-filter_threads',
            '1',
            '-f',
            'rawvideo',
            '-pix_fmt',
            'rgb24',
            '-s',
            '1920x1080',
            '-r',
            '30',
            '-i',
            '-',
            '-vf',
            'scale=out_color_matrix=bt709,format=yuv420p',
            *AVC,
            '-preset',
            'veryfast',
            '-crf',
            '15',
            '-video_track_timescale',
            '30000',
            tmp,
        ],
        stdin=sp.PIPE,
    ) as proc:
        for image in frames:
            proc.stdin.write(image.tobytes())
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError(name)
    tmp.replace(path)


if __name__ == '__main__':
    write('titles', titles())
