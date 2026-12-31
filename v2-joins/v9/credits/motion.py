"""V9 overlays. All times local to a shot, 30 fps. Text uses the V8 heading."""

import json
import math
from functools import cache

from inputs import OUT
from PIL import Image, ImageDraw

# isort: split
from art import BLUE, FAINT, GOLD, PEARL, VEIL, line, shade, smooth, text
from graphics import REPORTS, code_line, pointer, typed

from scenes import CORAL, MINT, centered, heading

SOURCES = json.loads((OUT / "sources.json").read_text())
PAPER = SOURCES["paper"]
TRACKS = [
    ("The Times They Are A-Changin’", "Bob Dylan", "片中混音"),
    ("总结", "方大同", "片中混音"),
    ("我要的幸福", "孙燕姿", "片中混音"),
    ("很难", "张震岳", "片中混音"),
    ("在水一方", "玉面小嫣然", "纯筝版"),
]


def wheel(im, t):
    heading(im, "四份报告都提到了养虾")
    # Allow the last report to settle before asking about the January figure.
    times = (0, 45, 87, 130)
    active = max(i for i, start in enumerate(times) if t >= start)
    turn = sum(smooth((t - stop + 15) / 15) for stop in times[1:])
    cx, cy = 493, 536
    draw = ImageDraw.Draw(im, "RGBA")
    for r in (193, 308, 355):
        draw.ellipse(
            (cx - r, cy - r, cx + r, cy + r), outline=(167, 208, 218, 115), width=2
        )
    for i in range(120):
        a = math.pi * (i / 60 - turn / 2)
        u, v = math.cos(a), math.sin(a)
        r = 351 if i % 10 == 0 else 329
        draw.line(
            (cx + 310 * u, cy + 310 * v, cx + r * u, cy + r * v),
            fill=(248, 222, 173, 184),
            width=3 if i % 10 == 0 else 1,
        )
    text(im, (cx, cy), "四份调查", 61, PEARL, "ink", "mm")
    row = 266 + round(157 * turn)
    shade(im, (946, row - 75, 1810, row + 60), 195)
    line(im, (946, row - 75, 946, row + 60), GOLD, 5)
    for i, (name, subject, detail, form) in enumerate(REPORTS):
        a = (i - turn) * math.pi / 2
        x, y = round(cx + 252 * math.cos(a)), round(cy + 252 * math.sin(a))
        shade(im, (x - 115, y - 32, x + 115, y + 32), 222)
        text(im, (x, y), name, 36, GOLD if i == active else FAINT, "sans", "mm")
        y = 266 + 157 * i
        text(im, (981, y - 12), name, 46, GOLD if i == active else PEARL)
        text(im, (1300, y - 12), subject, 49, PEARL if i == active else FAINT)
        text(im, (981, y + 38), form, 24, FAINT, "mono")
        text(im, (1300, y + 38), detail, 32, BLUE if i == active else FAINT, "sans")
    pointer(im, (868, cy), 52, t - times[active])
    if t >= 130:
        typed(im, t - 130, (975, 937), "回头查一月的微信指数", 48, GOLD, "serif", 21)


@cache
def paper(name):
    with Image.open(OUT / (name + ".png")) as src:
        return src.convert("RGB")


def place(im, image, x, y, width):
    im.paste(
        image.resize((width, round(width * 9 / 16)), Image.Resampling.LANCZOS), (x, y)
    )


def fact(im, t):
    heading(im, "一月报纸上的数字从哪来")
    text(im, (134, 305), "OpenClaw", 68, GOLD)
    text(im, (137, 399), "1 月 30 日　微信指数", 49)
    typed(im, t - 7, (133, 566), "253 万", 102, PEARL, "bold", 19, 9)
    text(im, (138, 731), "经济参考报", 47, BLUE, "sans")
    text(im, (138, 797), "2026 年 3 月 17 日报道", 37, FAINT, "sans")
    text(im, (141, 877), "r-015    c-028", 29, FAINT, "mono")
    x, y, w = 709, 220, 1088
    place(im, paper("news"), x, y, w)
    # Guide runs below the digits on the paper and above its printed source line.
    end = round(476 + 1024 * smooth((t - 29) / 50))
    if t >= 29:
        line(im, (476, 665, end, 665), GOLD, 4)
    if 29 <= t < 103:
        pointer(im, (end, 665), 43, t - 79)
    if t >= 79:
        draw = ImageDraw.Draw(im)
        draw.rounded_rectangle((1493, 568, 1718, 652), 8, outline="#9b3f24", width=5)
        text(im, (715, 923), "按原报道标明日期和指标", 44, PEARL, "sans")


def jump(im, t):
    heading(im, "看左上角的报头　切到一月时跳了一下")
    # Both images use a common camera. Enlarge the printed corner rather than covering it.
    at_news = 56 <= t < 102 or 131 <= t < 159
    src = paper("news" if at_news else "old")
    pullback = smooth((t - 151) / 28)
    scale = 1 + 1.56 * smooth((t - 13) / 29) * (1 - pullback)
    cropped = src.crop((0, 0, round(1920 / scale), round(1080 / scale)))
    place(
        im,
        cropped,
        320 - round(205 * pullback),
        180 + round(67 * pullback),
        1280 - round(288 * pullback),
    )
    if t < 152:
        x = 320 + round(147 * scale * 1280 / 1920)
        line(im, (x - 19, 158, x + 19, 158), GOLD, 5)
        line(im, (x, 158, x, 178), GOLD, 4)
        line(im, (x, 904, x, 924), GOLD, 4)
        line(im, (x - 19, 924, x + 19, 924), GOLD, 5)
        # The measuring rule stays above the type and ends on the masthead rule.
        for y in range(188, 180 + round(89 * scale * 1280 / 1920), 12):
            line(im, (x, y, x, y + 6), "#a1432e", 3)
        pointer(im, (x - 85, 225), 54, t - 42)
    centered(
        im,
        972,
        "一月新闻　首帧 f0" if at_news else "工具史试片　末帧 f1139",
        45,
        GOLD,
        "sans",
    )


def change(im, t):
    heading(im, "把报纸两边各收进 80 像素")
    # Fold the large view into the same window used for the following real-time replay.
    x, y = 115, 247
    w = 992
    p = smooth((t - 50) / 33)
    pad = round(80 * p * w / 1920)
    plate = paper("news").resize((w, 558), Image.Resampling.LANCZOS)
    inner = paper("old").resize(
        (w - 2 * pad, 558 - round(90 * p * 558 / 1080)), Image.Resampling.LANCZOS
    )
    plate.paste(inner, (pad, 0))
    im.paste(plate, (x, y))
    # The source diff is split only at spaces. Full lines are in the local evidence file.
    ease, draw, old, new = PAPER["selected"]
    rows = [
        (8, old.split("write(")[1].split("))")[0] + ")"),
        (22, ease[1:].strip()),
        (36, draw[1:].strip().split(", 1920")[0] + ","),
        (50, "1920" + draw.split(", 1920")[1]),
        (93, new.split("write(")[1].split("))")[0] + ")"),
    ]
    text(im, (1162, 234), "film.mjs   c6d6f44", 33, CORAL, "mono")
    for i, (start, snippet) in enumerate(rows):
        if t < start:
            continue
        top = 311 + 94 * i
        tone = CORAL if i == 0 else MINT
        band = (114, 43, 38, 174) if i == 0 else (18, 97, 80, 151)
        right = 1156 + round(655 * smooth((t - start) / 11))
        ImageDraw.Draw(im, "RGBA").rectangle(
            (1156, top - 44, right, top + 20), fill=band
        )
        text(im, (1167, top), "-" if i == 0 else "+", 34, tone, "mono")
        code_line(im, 1210, top, snippet, 30)
    text(im, (1162, 797), "end.mjs    4ab9fd6", 33, MINT, "mono")
    if t >= 36:
        for xx, sign in [(x, 1), (x + w, -1)]:
            dest = xx + sign * pad
            line(im, (xx, 216, dest, 216), GOLD, 4)
            line(im, (dest, 200, dest, 232), GOLD, 4)
        text(im, (119, 895), "f1003 开始缩小　f1036 对齐版心", 44, GOLD)
    else:
        text(im, (119, 895), "先看试片的版心", 44, GOLD)
    text(im, (1162, 895), "按代码示意", 35, FAINT, "sans")


def result(im, t):
    heading(im, "只重画最后 150 帧　再接一次")
    if t < 150:
        start = 990 + t // 30 * 30
        with (OUT / f"turn-{start}.rgb").open("rb") as stream:
            size = 1920 * 1080 * 3
            stream.seek(t % 30 * size)
            shot = Image.frombytes("RGB", (1920, 1080), stream.read(size))
    else:
        shot = paper("news")
    place(im, shot, 115, 247, 992)
    text(
        im,
        (118, 894),
        f"工具史　f{990 + t}" if t < 150 else "一月新闻　f0",
        45,
        GOLD,
        "sans",
    )
    line(im, (115, 822, 1107, 822), FAINT, 2)
    line(im, (115, 822, 115 + round(992 * min(t / 149, 1)), 822), GOLD, 5)
    typed(im, t, (1167, 260), "bash build.sh align", 44, BLUE, "mono", 16)
    text(im, (1166, 360), "切点两帧的平均灰度差", 45)
    for i, (label, number, color, start) in enumerate(
        [
            ("试片", PAPER["old_january_mae"], CORAL, 27),
            ("改后", PAPER["new_january_mae"], MINT, 99),
        ]
    ):
        if t < start:
            continue
        y = 485 + 164 * i
        text(im, (1167, y), label, 48, color, "sans")
        text(im, (1778, y), f"{number:.2f}", 66, color, "mono", "rs")
        length = 604 * number / PAPER["old_january_mae"]
        line(
            im,
            (1168, y + 38, 1168 + round(length * smooth((t - start) / 20)), y + 38),
            color,
            16,
        )
    text(im, (1167, 795), "validation.json   320 × 180", 33, FAINT, "mono")
    text(
        im,
        (1167, 884),
        "同一张报纸　这次接上了" if t >= 151 else "对照新闻首帧",
        43,
        GOLD,
    )


def build(im, t):
    typed(im, t, (136, 164), "just build", 75, GOLD, "mono", 16, 17)
    text(im, (1776, 149), "初版构建实测", 45, FAINT, "sans", "rs")
    raw, final = SOURCES["build"].items()
    rows = [
        ("渲染", "--muted", raw[0]),
        ("混音", "bash scripts/mix_audio.sh", "audio-mix.wav"),
        ("合成", "-c:v copy -c:a aac", final[0]),
    ]
    for n, (label, cmd, name) in enumerate(rows):
        age = t - (10, 44, 79)[n]
        if age < 0:
            continue
        y = 300 + 156 * n
        line(im, (140, y - 74, 1780, y - 74))
        text(im, (140, y), label, 46)
        typed(im, age, (349, y), cmd, 42, BLUE, "mono", 16, 4)
        if age >= 14:
            text(im, (1065, y), name, 40, PEARL, "mono")
    if t >= 94:
        v = final[1]
        info = f"{v['width']} × {v['height']}     {v['frames']} 帧     H.264 + AAC"
        text(im, (139, 801), info, 47, GOLD, "sans")
        text(im, (1776, 801), "ffprobe", 36, FAINT, "mono", "rs")


def music(im, t):
    text(im, (134, 136), "配乐", 63)
    for i, (name, artist, edition) in enumerate(TRACKS):
        y = 261 + 132 * i
        line(im, (140, y - 76, 1780, y - 76))
        shift = round(44 * (1 - smooth((t - i * 3) / 14)))
        text(im, (147 + shift, y), name, 48)
        text(im, (1040 + shift, y), artist, 48, BLUE, "sans")
        text(im, (1500 + shift, y), edition, 47, GOLD, "sans")
    line(im, (140, 851, 1780, 851))
    text(
        im,
        (140, 953),
        "《我要的幸福》录音来源　华纳音乐中国　BV11SsKz6EGj",
        45,
        PEARL,
        "sans",
    )


SCENES = {
    "wheel": wheel,
    "fact": fact,
    "jump": jump,
    "change": change,
    "result": result,
    "build": build,
    "music": music,
}


def compose(raw, key, t, count):
    base = Image.blend(raw, VEIL, 0.62)
    frame = base.copy()
    SCENES[key](frame, t)
    # Keep the replay window locked between the code demonstration and the actual output.
    fade_in = 1 if key in ("change", "result") else smooth((t + 1) / 7)
    fade_out = 1 if key in ("jump", "change") else smooth((count - t) / 7)
    opacity = min(fade_in, fade_out)
    return Image.blend(base, frame, opacity) if opacity < 1 else frame
