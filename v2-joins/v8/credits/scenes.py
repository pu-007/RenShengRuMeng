"""One paper cut, from its source through the two exported frames."""

import json
from functools import cache

from PIL import Image, ImageDraw
from project import OUT

# isort: split
import graphics as previous
from art import BLACK, BLUE, FAINT, GOLD, PEARL, VEIL, line, path, smooth, text

LOG = json.loads((OUT / "evidence.json").read_text())
MINT = "#96edc7"
CORAL = "#ffab92"


def centered(im, y, words, size=58, color=PEARL, face="serif"):
    text(im, (960, y), words, size, color, face, "mm")


def heading(im, words):
    centered(im, 107, words, 53)


ORCA_STEPS = [
    (0, "Orca　我想让工具史直接翻到一月新闻"),
    (66, "工具组和新闻组各用一份 Git worktree"),
    (144, "试片里的报头跳了一下　退回去改"),
    (210, "两版放在一起　我来选"),
]


def orca(im, t):
    window, mask = previous.desktop()
    im.paste(window, (372, 176), mask.point(lambda x: round(x * smooth(t / 24))))
    start, words = next(row for row in reversed(ORCA_STEPS) if row[0] <= t)
    heading(im, words)
    stops = [
        (0, 503, 409),
        (42, 575, 412),
        (66, 575, 525),
        (103, 920, 815),
        (130, 973, 815),
        (152, 1142, 506),
        (190, 1142, 506),
        (221, 1490, 517),
        (269, 1516, 543),
    ]
    previous.pointer(im, path(t, stops), 60, t - start - 12)


def wheel(im, t):
    previous.wheel(im, t * 4 // 3)
    heading(im, "四份报告都提到了养虾")
    if t >= 113:
        previous.typed(im, t - 113, (990, 945), "回头查一月的微信指数", 45, GOLD, "serif", 28)


@cache
def paper(name, width):
    with Image.open(OUT / (name + ".png")) as source:
        return source.convert("RGB").resize((width, width * 9 // 16), Image.Resampling.LANCZOS)


def fact(im, t):
    centered(im, 121, "一月报纸上的数字从哪来", 61)
    text(im, (139, 318), "OpenClaw", 65, GOLD)
    text(im, (141, 402), "1 月 30 日　微信指数", 49)
    previous.typed(im, t, (138, 564), "253 万", 100, PEARL, "bold", 27)
    text(im, (142, 724), "经济参考报", 42, BLUE, "sans")
    text(im, (142, 789), "2026 年 3 月 17 日报道", 36, FAINT, "sans")
    text(im, (145, 876), "r-015    c-028", 29, FAINT, "mono")
    im.paste(paper("news", 1040), (752, 238))
    progress = smooth((t - 26) / 39)
    end = round(519 + 981 * progress)
    line(im, (519, 673, end, 673), GOLD, 4)
    if t >= 25:
        previous.pointer(im, (end, 673), 59, t - 65)
    if t >= 64:
        ImageDraw.Draw(im).rounded_rectangle((1504, 570, 1714, 650), 9, outline="#963518", width=5)
        text(im, (756, 907), "按原报道标明日期和指标", 40, PEARL, "sans")


def match(im, t):
    before, after = previous.registered()
    alpha = smooth((t - 57) / 60)
    photo = Image.blend(before, after, alpha).resize((1248, 702), Image.Resampling.LANCZOS)
    im.paste(photo, (336, 175))
    centered(im, 98, "从工具史的飞轮开始　一路翻到一月", 53)
    caption = (
        "Claude Opus 5.6 参与的序章初稿　819e789　f690"
        if alpha < 0.5
        else "工具史　蒸汽机　4ab9fd6　f510"
    )
    centered(im, 940, caption, 40, GOLD, "sans")


def jump(im, t):
    centered(im, 113, "从工具史切到新闻　报头跳了一下")
    frame = "old" if t < 57 or 93 <= t < 124 else "news"
    im.paste(paper(frame, 1200), (360, 210))
    # The vertical rule through the left masthead is the viewer's reference.
    x = 360 + round(147 * 1200 / 1920)
    line(im, (x, 176, x, 459), "#da6853", 5)
    line(im, (x - 22, 176, x + 22, 176), GOLD, 5)
    centered(
        im,
        936,
        "工具史试片　末帧 f1139" if frame == "old" else "一月新闻　首帧 f0",
        42,
        GOLD,
        "sans",
    )
    previous.pointer(im, (x - 58, 343), 53, t % 60)


def change(im, t):
    centered(im, 118, "把报纸两边各收进 80 像素", 62)
    text(im, (140, 238), "film.mjs    c6d6f44", 32, CORAL, "mono")
    text(im, (1775, 238), "end.mjs    4ab9fd6", 32, MINT, "mono", "rs")
    ease, draw, old, new = LOG["selected"]
    for i, (row, start) in enumerate([(old, 0), (ease, 22), (draw, 40), (new, 62)]):
        if t < start:
            break
        y = 367 + i * 101
        x = 140 + round(1630 * smooth((t - start) / 13))
        color = (114, 43, 38, 174) if i == 0 else (18, 97, 80, 161)
        ImageDraw.Draw(im, "RGBA").rectangle((140, y - 50, x, y + 23), fill=color)
        text(im, (157, y), row[0], 42, CORAL if i == 0 else MINT, "mono")
        # Only the selected code spans are shown. Preserve their exact syntax.
        excerpt = row[1:].strip().split(" await ")[0]
        previous.code_line(im, 223, y, excerpt, 37)
    if t >= 56:
        text(im, (146, 850), "f1003 开始缩小　f1036 对齐版心", 48, GOLD)
    previous.pointer(
        im,
        path(t, [(0, 141, 375), (28, 141, 480), (50, 141, 578), (88, 141, 678), (140, 141, 678)]),
        48,
    )


def result(im, t):
    centered(im, 110, "只重画最后 150 帧　再接一次", 59)
    frame = min(149, t)
    with (OUT / "turn.rgb").open("rb") as stream:
        stream.seek(frame * 960 * 540 * 3)
        shot = Image.frombytes("RGB", (960, 540), stream.read(960 * 540 * 3))
    if t >= 150:
        shot = paper("news", 960)
    im.paste(shot, (118, 255))
    text(
        im,
        (122, 888),
        "工具史   f" + str(990 + frame) if t < 150 else "新闻   f0",
        39,
        GOLD,
        "sans",
    )
    text(im, (1158, 285), "bash build.sh align", 43, BLUE, "mono")
    text(im, (1158, 364), f'工具史　共 {LOG["frames"]} 帧', 40, PEARL, "sans")
    text(im, (1158, 467), "切点两帧的平均灰度差", 39, PEARL, "sans")
    old, new = LOG["old_january_mae"], LOG["new_january_mae"]
    for i, (label, value, color, at) in enumerate(
        [("试片", old, CORAL, 13), ("改后", new, MINT, 68)]
    ):
        if t < at:
            continue
        y = 568 + i * 128
        text(im, (1160, y), label, 44, color, "sans")
        text(im, (1756, y), f"{value:.2f}", 53, color, "mono", "rs")
        line(
            im,
            (1162, y + 34, 1162 + round(590 * value / old * smooth((t - at) / 24)), y + 34),
            color,
            15,
        )
    text(im, (1159, 833), "validation.json    320 x 180", 30, FAINT, "mono")
    text(im, (1159, 889), "cut_mae[1]   " + str(round(new, 6)), 30, MINT, "mono")


def build(im, t):
    previous.typed(im, t, (133, 179), "just build", 79, GOLD, "mono", 19, 36)
    text(im, (1782, 165), "仓库初版配方", 43, FAINT, "sans", "rs")
    rows = [
        ("检查和渲染", "build: check render"),
        ("混音", "bash scripts/mix_audio.sh"),
        ("合成", "-c:v copy -c:a aac"),
    ]
    for i, (label, command) in enumerate(rows):
        age = t - i * 23 - 13
        if age < 0:
            break
        y = 348 + 151 * i
        line(im, (140, y - 82, 1778, y - 82))
        text(im, (144, y), label, 47, PEARL)
        previous.typed(im, age, (689, y), command, 53, BLUE, "mono", 21)
    if t >= 66:
        text(im, (142, 856), "这一版分章出片　最后用 FFmpeg 合起来", 50, GOLD)


def music(im, t):
    text(im, (135, 152), "配乐", 68)
    rows = [
        ("The Times They Are A-Changin’", "Bob Dylan", "原唱版"),
        ("总结", "方大同", "片中混音"),
        ("我要的幸福", "孙燕姿", "伴奏版"),
        ("很难", "张震岳", "片中混音"),
        ("在水一方", "玉面小嫣然", "纯筝版"),
    ]
    for i, (name, artist, version) in enumerate(rows):
        y = 290 + i * 145
        line(im, (140, y - 78, 1780, y - 78))
        offset = round(68 * (1 - smooth((t - 5 * i) / 15)))
        text(im, (147 + offset, y), name, 48)
        text(im, (1050 + offset, y), artist, 47, BLUE, "sans")
        text(im, (1513 + offset, y), version, 43, GOLD, "sans")


def credits(im, t):
    text(im, (129, 139), "制作分工", 55, GOLD)
    text(im, (1004, 139), "文字与画面", 55, GOLD)
    roles = [
        ("Claude Opus 5.6", "架构与序章初稿"),
        ("GPT-6.3 Astra", "画面和声音"),
        ("GPT-6.2 Sol", "研究与写稿"),
        ("DeepSeek v4.1 Flash", "检索与制表"),
        ("Orca", "调度与协作"),
    ]
    refs = [
        ("苏轼", "念奴娇　赤壁怀古"),
        ("刘慈欣", "三体Ⅱ　黑暗森林"),
        ("飞天闪客　数字生命卡兹克", "题名与案例"),
        ("ZipZipPipe", "AI Girls 角色设定"),
        ("Dhvanil Patel　Cheng Lou", "swarm-cursors　Pretext"),
    ]
    for i, ((model, task), (who, work)) in enumerate(zip(roles, refs)):
        y = 241 + i * 100
        text(im, (135, y), model, 35)
        text(im, (603, y), task, 36, BLUE, "sans")
        text(im, (1007, y), who, 31 if i >= 2 else 37)
        text(im, (1451, y), work, 31, BLUE, "sans")
    line(im, (137, 702, 1782, 702))
    text(im, (138, 778), "Sam Toki    STMC 3–7    © 2022 SAM TOKI STUDIO", 39)
    text(im, (1782, 778), "CC BY-NC-SA 3.0", 40, GOLD, "sans", "rs")
    text(im, (140, 846), "提取原指针　另制点按动画　幕后按供图重绘", 35, BLUE, "sans")
    text(im, (141, 921), "https://github.com/SamToki/Sam-Toki-Mouse-Cursors", 29, FAINT, "mono")


SCENES = {
    "orca": orca,
    "wheel": wheel,
    "fact": fact,
    "match": match,
    "jump": jump,
    "change": change,
    "result": result,
    "build": build,
    "music": music,
    "credits": credits,
}


def compose(raw, key, t, count):
    strength = 0.62
    if key == "orca":
        strength = 0.39 + 0.23 * smooth((t - 240) / 30)
    base = Image.blend(raw, VEIL, strength)
    frame = base.copy()
    SCENES[key](frame, t)
    if key == "orca" and t < 13:
        return Image.blend(BLACK, frame, smooth(t / 13))
    fade = min(smooth((t + 1) / 7), smooth((count - t) / 7))
    return Image.blend(base, frame, fade) if fade < 1 else frame
