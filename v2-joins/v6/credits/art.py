"""Live end credits. Coordinates are 1920 by 1080. The river is always beneath."""

from functools import cache
import json
import math
import re
from PIL import Image, ImageDraw
from assets import OUT, ROOT, SEAT, PAIR, SIZE, EVIDENCE, desktop, signature, font, delta, evidence
from ink import poem

PEARL = "#fff4dd"
FAINT = "#a6c2ce"
GOLD = "#ffcf85"
BLUE = "#86e5ea"
RED = "#ff967f"
NIGHT = "#061322"
BLACK = Image.new("RGB", SIZE, "black")
VEIL = Image.new("RGB", SIZE, NIGHT)


def smooth(x):
    u = min(1, max(0, x))
    return u * u * (3 - 2 * u)


def path(t, keys):
    for (a, x, y), (b, u, v) in zip(keys, keys[1:]):
        if t <= b:
            p = smooth((t - a) / (b - a))
            return round(x + (u - x) * p), round(y + (v - y) * p)
    return keys[-1][1:]


@cache
def arrow(size):
    # Same tip, outline and fill as opening.mjs at the end of the word wall.
    pts = [(0, 0), (7, 58), (23, 42), (36, 65), (47, 59), (34, 37), (58, 35)]
    im = Image.new("RGBA", (300, 340))
    d = ImageDraw.Draw(im)
    xy = [(4 * x + 22, 4 * y + 22) for x, y in pts]
    d.polygon([(x + 12, y + 15) for x, y in xy], fill="#010720af")
    d.polygon(xy, fill="#b4341d")
    d.line(xy + [xy[0]], fill="#f8eccf", width=11, joint="curve")
    return im.resize((size, round(size * 340 / 300)), Image.Resampling.LANCZOS)


def pointer(im, xy, size=55, pulse=-1):
    x, y = xy
    if 0 <= pulse < 22:
        r = round(6 + 1.67 * pulse)
        ImageDraw.Draw(im, "RGBA").ellipse(
            (x - r, y - r, x + r, y + r),
            outline=(255, 211, 131, round(225 * (1 - pulse / 22))),
            width=3,
        )
    tip = arrow(size)
    im.paste(tip, (x - size // 14, y - size // 14), tip)


def text(im, xy, s, size=40, color=PEARL, face="serif", anchor="ls"):
    d = ImageDraw.Draw(im)
    f = font(size, face)
    box = d.textbbox(xy, s, font=f, anchor=anchor)
    assert box[0] >= 0 and box[2] <= 1920 and box[1] >= 0 and box[3] <= 1080, (s, box)
    d.text(xy, s, font=f, fill=color, anchor=anchor)
    return box[2]


def line(im, xy, color="#7897a2", w=2):
    ImageDraw.Draw(im).line(xy, fill=color, width=w)


def reveal(im, t, xy, s, size=45, color=PEARL, face="serif", duration=32):
    if t < 0:
        return
    end = math.ceil(len(s) * smooth(t / duration))
    right = text(im, xy, s[:end], size, color, face)
    if t < duration:
        pointer(im, (right + 5, xy[1] - size // 2), 40)


def shade(im, box, alpha=135):
    ImageDraw.Draw(im, "RGBA").rectangle(box, fill=(5, 15, 23, alpha))


def inset(im, image, x, y):
    w, h = image.size
    shade(im, (x - 8, y - 8, x + w + 7, y + h + 7), 180)
    im.paste(image, (x, y))


def cursor_intro(im, t):
    x, y = path(t, [(0, 1391, 760), (23, 1391, 760), (53, 1164, 494), (89, 501, 254)])
    if t > 10:
        for j in range(3):
            r = 24 + 3.1 * t - 31 * j
            if r <= 0:
                continue
            ImageDraw.Draw(im, "RGBA").ellipse(
                (1391 - r, 760 - r * 0.3, 1391 + r, 760 + r * 0.3),
                outline=(252, 214, 151, round(162 * smooth((80 - t) / 52))),
                width=2,
            )
    pointer(im, (x, y), 77, t - 14)


def workspace(im, t):
    x, y = 306, 40
    im.paste(desktop(), (x, y))
    stops = [
        (0, 195, 214),
        (74, 195, 214),
        (109, 219, 446),
        (158, 219, 446),
        (202, 667, 695),
        (302, 667, 695),
        (345, 1289, 172),
        (405, 1289, 172),
        (437, 1282, 376),
        (509, 1282, 376),
    ]
    u, v = path(t, stops)
    for start, end, box in [
        (11, 77, (10, 164, 257, 215)),
        (106, 161, (16, 247, 257, 468)),
        (202, 303, (545, 685, 690, 722)),
        (345, 406, (970, 117, 1298, 211)),
        (437, 510, (978, 248, 1292, 574)),
    ]:
        if start <= t < end:
            l, a, r, b = box
            ImageDraw.Draw(im).rounded_rectangle(
                (x + l, y + a, x + r, y + b), 8, outline=GOLD, width=2
            )
            break
    pulse = min([t - s for s in (11, 109, 202, 345, 437) if t >= s], default=-1)
    pointer(im, (x + u, y + v), 39, pulse)


def wheel(im, t):
    cx, cy = 540, 526
    d = ImageDraw.Draw(im, "RGBA")
    for radius in (215, 302, 343):
        d.ellipse(
            (cx - radius, cy - radius, cx + radius, cy + radius),
            outline=(203, 222, 229, 116),
            width=2,
        )
    turn = t // 90 + smooth((t % 90 - 66) / 24)
    for i in range(120):
        theta = i * math.pi / 60 - turn * math.pi / 2
        x, y = math.cos(theta), math.sin(theta)
        length = 30 if i % 10 == 0 else 11
        d.line(
            (cx + 307 * x, cy + 307 * y, cx + (307 + length) * x, cy + (307 + length) * y),
            fill=(244, 226, 180, 196),
            width=3 if length == 30 else 1,
        )
    text(im, (cx, 503), "养虾", 93, GOLD, "ink", "mm")
    text(im, (cx, 591), "四份调查", 30, FAINT, "sans", "mm")
    apps = [
        ("DeepSeek App", "热点清单", "Markdown"),
        ("Gemini", "大事年表", "HTML"),
        ("元宝", "文末引文", "Markdown   CSV"),
        ("Grok", "滚动长页", "Vite   React"),
    ]
    for i, (app, _, _) in enumerate(apps):
        a = (i - turn) * math.pi / 2
        x, y = round(cx + 260 * math.cos(a)), round(cy + 260 * math.sin(a))
        shade(im, (x - 137, y - 30, x + 137, y + 30), 201)
        text(im, (x, y), app, 34, GOLD if i == int(turn) % 4 else FAINT, "sans", "mm")
    pointer(im, (902, 531), 48, t % 90 - 4)
    app, subject, form = apps[int(turn) % 4]
    text(im, (1040, 346), "基础检索", 33, BLUE, "sans")
    reveal(im, t % 90 + 6, (1038, 477), app, 72, PEARL, "serif", 19)
    line(im, (1041, 523, 1694, 523))
    text(im, (1041, 641), subject, 59, GOLD)
    text(im, (1042, 723), form, 31, FAINT, "mono")


def factcheck(im, t):
    text(im, (146, 213), "都在说养虾　原文是谁写的", 68)
    for j, (name, number, source, tag) in enumerate(
        [
            (
                "OpenClaw",
                "3 月 10 日　微信指数 1.656 亿",
                "经济参考报　中国经济网转载",
                "c-028   r-015",
            ),
            (
                "腾讯 QClaw",
                "停运稿的来源标错了　退回",
                "澎湃号入驻媒体发稿　澎湃新闻提供平台",
                "c-031   r-018",
            ),
        ]
    ):
        y = 440 + j * 252
        age = t - j * 141
        if age < 0:
            continue
        line(im, (147, y - 132, 1764, y - 132))
        reveal(im, age, (147, y), name, 68, GOLD if j else BLUE)
        reveal(im, age - 28, (742, y), number, 50)
        reveal(im, age - 58, (742, y + 72), source, 32, FAINT, "sans")
        text(im, (152, y + 72), tag, 25, FAINT, "mono")


@cache
def references():
    rows = json.loads((ROOT / "content/references.json").read_text())["references"]
    ids = [
        1,
        4,
        5,
        6,
        8,
        10,
        13,
        15,
        16,
        19,
        20,
        22,
        24,
        25,
        31,
        34,
        36,
        37,
        39,
        42,
        51,
        52,
        57,
        60,
        61,
        62,
        64,
        67,
        71,
        73,
        81,
        87,
        90,
        94,
        99,
        105,
        107,
        109,
        110,
        113,
        118,
        120,
        122,
        124,
        129,
        130,
        133,
        134,
    ]
    selected = [
        (r["id"], r["publisher"].split(" / ")[0].split("，")[0])
        for r in rows
        if int(r["id"][2:]) in ids
    ]
    assert len(selected) == 48
    return selected


def sources(im, t):
    text(im, (117, 163), "查过的出处", 64)
    text(im, (1784, 157), "70478fd    content/references.json", 26, FAINT, "mono", "rs")
    line(im, (120, 196, 1790, 196))
    for n, (key, name) in enumerate(references()):
        age = t - 2 * n
        if age < 0:
            break
        x = 121 + 420 * (n // 12)
        y = 265 + 56 * (n % 12)
        c = GOLD if age < 9 else PEARL
        text(im, (x, y), key, 22, BLUE, "mono")
        size = 30
        while font(size, "sans").getlength(name) > 318:
            size -= 1
        text(im, (x + 87, y), name, size, c, "sans")
    pos = min(t // 2, 47)
    if t < 110:
        pointer(im, (123 + 420 * (pos // 12), 271 + 56 * (pos % 12)), 36)
    else:
        pointer(
            im,
            path(t, [(110, 1383, 891), (169, 1421, 530), (237, 1450, 530), (299, 1620, 902)]),
            41,
        )


def agents(im, t):
    text(im, (142, 203), "Orca", 77, PEARL, "serif")
    text(im, (387, 203), "一组 Agent 一份工作树", 52, GOLD)
    names = [
        ("DeepSeek v4.1 Flash", "检索资料　整理表格"),
        ("GPT-6.2 Sol", "回查来源　写稿"),
        ("GPT-6.3 Astra", "分镜　画面　声音　集成"),
        ("Claude Opus 5.6", "工程架构　江月三维分工"),
    ]
    for j, (name, duty) in enumerate(names):
        y = 368 + 151 * j
        age = t - 58 * j
        if age < 0:
            break
        line(im, (153, 286, 153, y), BLUE, 2)
        ImageDraw.Draw(im).ellipse((145, y - 10, 161, y + 6), fill=GOLD)
        line(im, (154, y, 218, y), BLUE, 2)
        reveal(im, age, (251, y + 12), name, 48, PEARL, "serif", 29)
        reveal(im, age - 26, (1055, y + 12), duty, 42, BLUE, "sans", 29)


def work(im, t):
    text(im, (128, 147), "四份交件在这里合流", 59)
    text(im, (1785, 143), "Git worktree     V5", 29, FAINT, "mono", "rs")
    labels = ["工具史", "全年新闻", "词潮", "落座"]
    commits = ["c6d6f44", "8b53271", "9f29b40", "d68c9c6"]
    for j, src in enumerate(EVIDENCE):
        y = 310 + j * 151
        k = t - 63 * j
        if k < 0:
            break
        inset(im, evidence(src, 204), 126, y - 79)
        text(im, (379, y), labels[j], 34, GOLD if j == min(t // 63, 3) else PEARL)
        text(im, (379, y + 43), commits[j], 24, FAINT, "mono")
    idx = min(t // 63, 3)
    inset(im, evidence(EVIDENCE[idx], 1096), 685, 224)
    pointer(
        im,
        path(
            t,
            [
                (0, 549, 290),
                (45, 549, 290),
                (63, 549, 441),
                (110, 549, 441),
                (126, 549, 592),
                (174, 549, 592),
                (189, 549, 743),
                (250, 549, 743),
                (305, 1178, 667),
            ],
        ),
        46,
    )


def seat(im, t):
    j = min(12, t // 14)
    text(im, (110, 166), "跌进椅子的那一刻", 58)
    text(im, (1806, 159), "Blender    EEVEE    d68c9c6", 28, FAINT, "mono", "rs")
    inset(im, evidence(SEAT / f"f{j+95:03}.png", 1056), 112, 226)
    text(im, (1250, 295), "V5  动作检查", 31, FAINT, "sans")
    text(im, (1245, 434), f"f{95+j:03}", 106, GOLD, "mono")
    action = (
        "身体下落" if j < 9 else "碰到坐垫" if j == 9 else "坐垫下沉" if j < 12 else "坐垫压到最低"
    )
    text(im, (1250, 525), action, 46)
    for i, (a, b) in enumerate([("落座", "104"), ("压底", "107")]):
        text(im, (1250, 655 + 84 * i), a, 33, FAINT, "sans")
        text(im, (1664, 655 + 84 * i), b, 38, BLUE, "mono")
    line(im, (120, 904, 1152, 904))
    for i in range(13):
        line(im, (120 + 86 * i, 895, 120 + 86 * i, 913), GOLD if i <= j else FAINT, 3)
    pointer(im, (120 + 86 * j, 910), 43)


def redo(im, t):
    text(im, (126, 210), "第一版　看得出这是什么吗", 65)
    for i, (file, label, subtitle) in enumerate(
        [
            ("first", "只看见一个圆盘", "cb8dc7b    f943"),
            ("retake", "先看整台纺机", "2c7ed88    f808"),
        ]
    ):
        x = 122 + 858 * i
        age = t - i * 139
        if age < 0:
            break
        inset(im, evidence(OUT / (file + ".png"), 805), x, 290)
        reveal(im, age - 18, (x, 831), label, 48, GOLD)
        text(im, (x, 902), subtitle, 26, FAINT, "mono")
    pointer(
        im,
        path(
            t,
            [
                (0, 156, 359),
                (45, 552, 524),
                (122, 552, 524),
                (161, 1316, 525),
                (240, 1316, 525),
                (299, 1613, 544),
            ],
        ),
        56,
    )


def diff(im, t):
    text(im, (131, 179), "让水一直流到镜头外", 65)
    text(im, (1792, 170), "e72881e     037bb2e", 29, FAINT, "mono", "rs")
    text(im, (137, 261), "blender/finale/build.py", 31, BLUE, "mono")
    shade(im, (119, 313, 1805, 703), 160)
    for i, row in enumerate(delta()):
        y = 394 + 86 * i
        x = 150
        color = FAINT
        if i in (1, 2):
            color = RED if i == 1 else "#95f1c4"
            if i == 2 and t < 123:
                continue
            shade_left = 153 + round(1616 * smooth((t - (18 if i == 1 else 123)) / 24))
            ImageDraw.Draw(im, "RGBA").rectangle(
                (150, y - 47, shade_left, y + 19),
                fill=(151, 41, 30, 134) if i == 1 else (19, 114, 83, 150),
            )
        for token in re.split(r"([0-9]+|key|default_value|tuple|speed)", row):
            tone = GOLD if token.isdigit() else BLUE if token in ("key", "tuple") else color
            text(im, (x, y), token, 33, tone, "mono")
            x += round(font(33, "mono").getlength(token))
    reveal(im, t - 30, (150, 848), "原关键帧   180", 53, RED)
    reveal(im, t - 156, (884, 848), "改到第   360   帧", 53, BLUE)
    pointer(
        im,
        path(
            t,
            [
                (0, 295, 263),
                (44, 932, 499),
                (116, 932, 499),
                (150, 932, 586),
                (205, 932, 586),
                (250, 1274, 857),
            ],
        ),
        48,
    )


def comparison(im, t):
    text(im, (117, 167), "把山推远　给小船让条路", 63)
    text(im, (1796, 162), "Blender    Cycles    同机位第 150 帧", 31, FAINT, "sans", "rs")
    pair = evidence(PAIR, 832)
    for i, label in enumerate(("初稿    e72881e", "重做    037bb2e")):
        x = 112 + 865 * i
        if i and t < 90:
            continue
        inset(im, pair.crop((0, i * 468, 832, i * 468 + 468)), x, 252)
        text(im, (x, 782), label, 32, FAINT, "sans")
    pointer(
        im,
        path(
            t, [(0, 464, 442), (79, 464, 442), (126, 1333, 433), (224, 1333, 433), (278, 1350, 737)]
        ),
        52,
    )
    reveal(im, t - 133, (113, 914), "该 3D 效果也由 AI 制作", 52, GOLD)


def tools(im, t):
    text(im, (151, 185), "从分镜到成片", 66)
    rows = [
        ("TypeScript    Remotion", "把新闻排进时间线"),
        ("Python    Blender", "搭场景　试灯光"),
        ("Git    Orca", "分头改稿　一起看片"),
        ("FFmpeg", "合画面　对齐配乐和水声"),
    ]
    for j, (name, job) in enumerate(rows):
        age = t - j * 54
        y = 340 + j * 151
        if age < 0:
            break
        line(im, (157, y + 66, 1725, y + 66))
        reveal(im, age, (157, y), name, 45, BLUE, "mono", 28)
        reveal(im, age - 24, (975, y), job, 42, PEARL, "serif", 26)


def music(im, t):
    text(im, (151, 200), "配乐", 72)
    rows = [
        ("The Times They Are A-Changin’", "Bob Dylan", "原唱版"),
        ("我要的幸福", "孙燕姿", "伴奏版"),
        ("在水一方", "玉面小嫣然", "纯筝版"),
    ]
    for j, (title, artist, version) in enumerate(rows):
        k = t - j * 58
        if k < 0:
            break
        y = 394 + j * 187
        line(im, (157, y - 101, 1760, y - 101))
        reveal(im, k, (156, y), title, 48, PEARL, "serif", 30)
        reveal(im, k - 26, (1110, y), artist, 42, BLUE, "sans", 16)
        reveal(im, k - 40, (1532, y), version, 40, GOLD, "sans", 14)


def thanks(im, t):
    text(im, (150, 200), "文字与画面参考", 62)
    for i, (name, detail) in enumerate(
        [
            ("苏轼", "念奴娇　赤壁怀古"),
            ("刘慈欣", "三体Ⅱ　黑暗森林"),
            ("飞天闪客　数字生命卡兹克", "题名与创作案例"),
            ("ZipZipPipe", "AI Girls 角色设定"),
            ("Dhvanil Patel    Cheng Lou", "swarm-cursors    Pretext"),
        ]
    ):
        y = 333 + i * 129
        if t >= i * 32:
            reveal(im, t - i * 32, (153, y), name, 42, PEARL, "serif", 23)
            reveal(im, t - i * 32 - 16, (1035, y), detail, 38, BLUE, "sans", 20)


def author(im, t):
    art = signature()
    cut = round(art.width * smooth((t + 13) / 125))
    portion = art.crop((0, 0, cut, art.height))
    im.paste(portion, (120, 228), portion)
    x, y = path(
        t,
        [
            (0, 234, 612),
            (36, 497, 518),
            (70, 1082, 433),
            (110, 1570, 554),
            (150, 1555, 617),
            (180, 1533, 638),
        ],
    )
    pointer(im, (x, y), 59)


SCENES = {
    "pointer": cursor_intro,
    "orca": workspace,
    "wheel": wheel,
    "check": factcheck,
    "sources": sources,
    "agents": agents,
    "work": work,
    "seat": seat,
    "redo": redo,
    "diff": diff,
    "range": comparison,
    "tools": tools,
    "music": music,
    "thanks": thanks,
    "author": author,
}


def compose(raw, key, t, count):
    if key == "river":
        return raw
    if key == "poem":
        im = raw.copy()
        poem(im, t + 480)
        return im if t < 221 else Image.blend(BLACK, im, smooth((239 - t) / 18))
    if key == "slate":
        if t < 30:
            return BLACK
        im = BLACK.copy()
        text(im, (960, 540), "本片全部由我和我的 AI 团队制作", 81, PEARL, "serif", "mm")
        return Image.blend(BLACK, im, min(smooth((t - 30) / 13), smooth((149 - t) / 13)))
    strength = {"pointer": 0.08, "orca": 0.15, "author": 0.44, "sources": 0.77}.get(key, 0.60)
    base = Image.blend(raw, VEIL, strength)
    im = base.copy()
    SCENES[key](im, t)
    if key == "author":
        if t >= 269:
            im = Image.blend(BLACK, im, smooth((299 - t) / 30))
    elif key == "pointer":
        if t < 14:
            im = Image.blend(BLACK, im, smooth(t / 14))
    elif key != "orca":
        alpha = min(smooth((t + 1) / 9), smooth((count - t) / 10))
        if alpha < 1:
            im = Image.blend(base, im, alpha)
    return im
