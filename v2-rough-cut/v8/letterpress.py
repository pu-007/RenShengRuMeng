"""V8 letterpress entry. The title follows V7 at its original local frame."""

import subprocess
from PIL import Image, ImageDraw
from film import WORK, AVC, render_lock, probe, frame, sheet, OUT, card, font, ease, DARK, IVORY, RED


def opening(n):
    if n >= 110:
        return card(n)
    image = Image.new('RGB', (1920, 1080), DARK)
    pen = ImageDraw.Draw(image)
    for line, phrase in enumerate(('这是最好的时代', '也是最坏的时代')):
        left, y = (334, 334) if line == 0 else (746, 557)
        for index, letter in enumerate(phrase):
            age = n - 27 * line - 3 * index
            if age < 0:
                break
            x = left + index * 139
            pen.text(
                (x, y + round(7 * (1 - ease(age, 0, 3)))),
                letter,
                anchor='mm',
                font=font(126, 'Black'),
                fill=IVORY,
            )
            if index == 3 and age > 1:
                pen.rectangle((x - 54, y + 80, x - 54 + 108 * ease(age, 1, 11), y + 86), fill=RED)
    if n >= 49:
        pen.text((1642, 770), '狄更斯《双城记》', anchor='rm', font=font(60, 'Medium'), fill='#d9baa0')
    return image


def render():
    path = WORK / 'titles.mp4'
    tmp = WORK / 'titles.part.mp4'
    with (
        render_lock(),
        subprocess.Popen(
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
        ) as encoder,
    ):
        for n in range(195):
            encoder.stdin.write(opening(n).tobytes())
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError('Title encode failed')
    assert int(probe(tmp)['streams'][0]['nb_frames']) == 195
    tmp.replace(path)
    marks = [0, 21, 40, 90, 110, 132, 150, 194]
    with render_lock():
        sheet(OUT / 'title-check.jpg', marks, {n: frame(path, n, 640) for n in marks}, 2)


if __name__ == '__main__':
    render()
