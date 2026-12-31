"""Opening quote and title. The music keeps its own clock across the cut."""

import subprocess
from functools import cache
from PIL import Image, ImageDraw, ImageFont
from edit import WORK, AVC, render_lock, probe, frame, sheet, OUT

IVORY = '#f7e8cd'
RED = '#ed5e3c'
DARK = '#070b0e'


@cache
def font(size, weight='Bold'):
    return ImageFont.truetype(f'/usr/share/fonts/noto-cjk/NotoSerifCJK-{weight}.ttc', size, index=2)


def ease(n, a, b):
    t = min(1, max(0, (n - a) / (b - a)))
    return t * t * (3 - 2 * t)


def card(n):
    image = Image.new('RGB', (1920, 1080), DARK)
    pen = ImageDraw.Draw(image)
    if n < 110:
        for j, line in enumerate(('这是最好的时代', '也是最坏的时代')):
            y = 384 + 178 * j
            pen.text((960, y), line, anchor='mm', font=font(124), fill=IVORY)
            # The central characters 好 / 坏 receive the two red strokes in turn.
            u = ease(n, 10 + 30 * j, 28 + 30 * j)
            if u:
                pen.rectangle((903, y + 81, 903 + 114 * u, y + 87), fill=RED)
        pen.text((960, 788), '狄更斯《双城记》', anchor='mm', font=font(60, 'Medium'), fill='#d9baa0')
        return image
    for j, phrase in enumerate(('眩晕瘫坐', '人生如梦')):
        start = 110 + 22 * j
        if n < start:
            continue
        motion = 1 - ease(n, start, start + 11)
        y = 338 + j * 250
        for i, ch in enumerate(phrase):
            x = 960 + (i - 1.5) * (214 + 22 * motion) + (-96 if not j else 20)
            baseline = y + (-1) ** i * motion * 19
            if not j:
                pen.text(
                    (x + 6 + motion * 12, baseline + 6),
                    ch,
                    font=font(202, 'Black'),
                    anchor='mm',
                    fill='#802720',
                )
            pen.text((x, baseline), ch, font=font(202, 'Black'), anchor='mm', fill=IVORY)
        pen.text((x + 212, y + 6), '？' if j else '，', anchor='mm', font=font(169, 'Black'), fill=RED)
    if n >= 132:
        pen.text((960, 846), '2026   AI 年度回顾', font=font(66), anchor='mm', fill=IVORY)
        width = round(185 * ease(n, 132, 164))
        for sign in (-1, 1):
            x = 960 + sign * 350
            pen.line((x, 849, x + sign * width, 849), fill=RED, width=4)
    return image


def render():
    path = WORK / 'titles.mp4'
    tmp = WORK / 'titles.part.mp4'
    with render_lock(), subprocess.Popen(
        [
            'ffmpeg',
            '-y',
            '-v',
            'error',
            '-xerror',
            '-filter_threads',
            '1',
            '-f',
            'rawvideo',
            '-s',
            '1920x1080',
            '-pix_fmt',
            'rgb24',
            '-r',
            '30',
            '-i',
            '-',
            '-vf',
            'scale=out_color_matrix=bt709,format=yuv420p',
            *AVC,
            '-crf',
            '10',
            '-preset',
            'fast',
            '-video_track_timescale',
            '30000',
            tmp,
        ],
        stdin=subprocess.PIPE,
    ) as encoder:
        for n in range(195):
            encoder.stdin.write(card(n).tobytes())
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError('Title encode failed')
    assert int(probe(tmp)['streams'][0]['nb_frames']) == 195
    tmp.replace(path)
    marks = [0, 90, 110, 132, 150, 194]
    with render_lock():
        sheet(OUT / 'title-check.jpg', marks, {n: frame(path, n, 640) for n in marks}, 2)


if __name__ == '__main__':
    render()
