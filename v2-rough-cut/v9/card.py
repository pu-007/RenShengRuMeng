"""Render the existing six-and-a-half second music card with updated edition credits."""

import sys
from pathlib import Path

sys.dont_write_bytecode = True
here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[1] / 'v2-joins/v8/credits'))
import project

import scenes


def soundtrack(frame, t):
    scenes.text(frame, (135, 152), '配乐', 68)
    rows = [
        ('The Times They Are A-Changin’', 'Bob Dylan', '片中混音'),
        ('总结', '方大同', '片中混音'),
        ('我要的幸福', '孙燕姿', '片中混音'),
        ('很难', '张震岳', '片中混音'),
        ('在水一方', '玉面小嫣然', '纯筝版'),
    ]
    for i, (title, artist, edition) in enumerate(rows):
        y = 290 + 145 * i
        scenes.line(frame, (140, y - 78, 1780, y - 78))
        shift = round(68 * (1 - scenes.smooth((t - i * 5) / 15)))
        scenes.text(frame, (147 + shift, y), title, 48)
        scenes.text(frame, (1050 + shift, y), artist, 47, scenes.BLUE, 'sans')
        scenes.text(frame, (1513 + shift, y), edition, 43, scenes.GOLD, 'sans')
    scenes.text(
        frame,
        (147, 994),
        '《我要的幸福》录音来源　华纳音乐中国　BV11SsKz6EGj',
        33,
        scenes.FAINT,
        'sans',
    )


if __name__ == '__main__':
    renderer = project.render
    renderer.PARTS = here / 'work'
    renderer.PARTS.mkdir(exist_ok=True)
    scenes.SCENES['music'] = soundtrack
    renderer.compose = scenes.compose
    with project.render_lock():
        renderer.encode('music', 2310, 2505)
