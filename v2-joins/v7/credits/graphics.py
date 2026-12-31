"""New V7 overlays on the approved 1080p river loop."""

import math
import re
import subprocess as sp
from functools import cache

from timeline import OUT, ROOT, V6

# isort: split
import art
from art import (
    BLACK,
    BLUE,
    FAINT,
    GOLD,
    PEARL,
    VEIL,
    font,
    line,
    path,
    shade,
    smooth,
    text,
)
from PIL import Image, ImageDraw, ImageFilter

from assets import signature


@cache
def tuft(size):
    # STMC 5 redraw from the supplied reference. Two cubic arcs converge at the clips.
    canvas = Image.new("RGBA", (300, 336))
    draw = ImageDraw.Draw(canvas)

    def cubic(p, q, r, s):
        for i in range(41):
            t = i / 40
            u = 1 - t
            yield tuple(
                u**3 * a + 3 * u * u * t * b + 3 * u * t * t * c + t**3 * d
                for a, b, c, d in zip(p, q, r, s)
            )

    edge = "#100e11"
    tip, base = (14, 24), (170, 239)
    hair = list(cubic(tip, (83, -20), (253, 153), base)) + list(
        cubic(base, (144, 148), (67, 56), tip)
    )
    draw.polygon(hair, fill="#ecaabb")
    draw.line(hair, fill=edge, width=12, joint="curve")
    for x, y, angle, color in [(119, 275, -7, "#efd67d"), (232, 252, 31, "#83c6dd")]:
        clip = Image.new("RGBA", (142, 142))
        ImageDraw.Draw(clip).rounded_rectangle(
            (23, 23, 118, 118), 18, fill=color, outline=edge, width=12
        )
        canvas.alpha_composite(
            clip.rotate(angle, resample=Image.Resampling.BICUBIC), (x - 71, y - 71)
        )
    return canvas.resize((size, round(size * 1.12)), Image.Resampling.LANCZOS)


def pointer(im, xy, size=55, pulse=-1):
    x, y = xy
    if 0 <= pulse < 22:
        r = 5 + 2 * pulse
        ImageDraw.Draw(im, "RGBA").ellipse(
            (x - r, y - r, x + r, y + r),
            outline=(131, 198, 221, round(222 * (1 - pulse / 22))),
            width=3,
        )
        size -= round(size * 0.17 * math.sin(math.pi * pulse / 22))
    shape = tuft(size)
    im.paste(shape, (x - size // 20, y - size // 14), shape)


# These V6 functions call pointer by module name. Bind only this process's drawing hook.
art.pointer = pointer


def typed(im, t, xy, words, size, color=PEARL, face="sans", duration=32, hold=12):
    if t < 0:
        return
    n = min(len(words), int((t + 1) / duration * len(words)))
    x = text(im, xy, words[:n], size, color, face) + 8
    if t < duration or (t < duration + hold and (t - duration) % 26 < 13):
        y = xy[1] + 3
        for stroke, w in [("#100e11", 9), ("#fff1e9", 4)]:
            line(im, (x, y - size, x, y), stroke, w)
            for h in (y - size, y):
                line(im, (x - 9, h, x + 9, h), stroke, w)


@cache
def desktop():
    screen = Image.open(V6 / "orca-safe.png").convert("RGB")
    window = screen.resize((1136, 786), Image.Resampling.LANCZOS)
    # Feather outside the UI, preserving the original diagnostics at the left edge.
    extended = Image.new("RGB", (1176, 826), "#282828")
    extended.paste(window, (20, 20))
    mask = Image.new("L", (1176, 826))
    ImageDraw.Draw(mask).rounded_rectangle((15, 15, 1160, 810), 20, fill=255)
    return extended, mask.filter(ImageFilter.GaussianBlur(9))


def workspace(im, t):
    window, mask = desktop()
    opacity = smooth(t / 38)
    im.paste(window, (372, 201), mask if opacity == 1 else mask.point(lambda x: x * opacity))
    text(im, (960, 97), "新闻和人文两组各用一份 Git worktree 同时开工", 48, "white", "sans", "mm")
    text(im, (960, 164), "我定选题　看片　决定哪一版留下", 50, "white", "sans", "mm")
    stops = [
        (0, 501, 254),
        (65, 572, 414),
        (111, 572, 414),
        (151, 590, 595),
        (184, 590, 595),
        (232, 979, 839),
        (280, 979, 839),
        (345, 1509, 385),
        (392, 1509, 385),
        (433, 1480, 550),
        (488, 1480, 550),
        (509, 1618, 668),
    ]
    pulse = min((t - a for a in (65, 151, 232, 345, 433) if a <= t), default=-1)
    pointer(im, path(t, stops), 48, pulse)


REPORTS = [
    ("DeepSeek", "找热词", "平台上的梗和黑话", "Markdown"),
    ("Gemini", "排年表", "按季度看模型发布", "HTML"),
    ("元宝", "查引文", "逐条标出事实和待核线索", "Markdown   CSV"),
    ("Grok", "看职业变化", "把一年的手艺变迁分成三季", "Vite   React"),
]


def wheel(im, t):
    index, age = divmod(t, 60)
    turn = index + (smooth((age - 44) / 16) if index < 3 else 0)
    cx, cy = 508, 531
    d = ImageDraw.Draw(im, "RGBA")
    for r in (205, 312, 354):
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(167, 208, 218, 112), width=2)
    for i in range(120):
        angle = math.pi * (i / 60 - turn / 2)
        x, y = math.cos(angle), math.sin(angle)
        r = 351 if i % 10 == 0 else 328
        d.line(
            (cx + 314 * x, cy + 314 * y, cx + r * x, cy + r * y),
            fill=(248, 222, 173, 198),
            width=3 if r == 351 else 1,
        )
    text(im, (cx, cy), "四份调查", 64, PEARL, "ink", "mm")
    for i, (app, subject, detail, form) in enumerate(REPORTS):
        angle = (i - turn) * math.pi / 2
        x, y = round(cx + 259 * math.cos(angle)), round(cy + 259 * math.sin(angle))
        shade(im, (x - 113, y - 30, x + 113, y + 30), 221)
        text(im, (x, y), app, 35, GOLD if i == index else FAINT, "sans", "mm")
        row = 274 + 157 * i
        if i == index:
            shade(im, (963, row - 74, 1790, row + 61), 170)
            line(im, (964, row - 74, 964, row + 61), GOLD, 5)
        text(im, (1005, row - 14), app, 42, GOLD if i == index else FAINT, "serif")
        text(im, (1354, row - 14), subject, 44, PEARL if i == index else FAINT)
        text(im, (1005, row + 39), form, 23, FAINT, "mono")
        text(im, (1354, row + 39), detail, 30, BLUE if i == index else FAINT, "sans")
    pointer(im, (886, 540), 56, age)


CHECKS = {
    "lookup": (
        "找那期讲养虾的视频",
        "飞天闪客",
        "BV1sSF6z3Eku",
        [
            ("B 站投稿索引", "题名里写的是 Clawdbot"),
            ("作者的 YouTube 频道", "同题视频也在二月六日发布"),
            ("站外笔记", "链接指回同一个 BV 号"),
        ],
        "把记成一月的那期挪到二月六日",
    ),
    "check": (
        "这支短片花了多久",
        "数字生命卡兹克",
        "BV1wmCQz5Etm",
        [
            ("早期试作", "两篇帖子的原文没核到"),
            ("B 站成片简介", "作者写了 24 小时和 15 亿 token"),
            ("核验表    c-036", "60 秒成片　工期按作者自述"),
        ],
        "早期试作花了多久　先留空",
    ),
}


def lookup(im, t, key):
    title, author, bv, rows, decision = CHECKS[key]
    text(im, (137, 179), title, 65)
    text(im, (1780, 137), author, 36, PEARL, "sans", "rs")
    text(im, (1780, 187), bv, 29, FAINT, "mono", "rs")
    for i, (source, detail) in enumerate(rows):
        y = 363 + i * 155
        age = t - i * 45
        line(im, (144, y - 94, 1780, y - 94))
        if age >= 0:
            text(im, (155, y), source, 39, BLUE, "sans")
            typed(im, age, (716, y), detail, 46, duration=31)
    typed(im, t - 137, (150, 864), decision, 55, GOLD, "serif", 39, 100)


def team(im, t):
    text(im, (150, 191), "Orca 把任务分给各组", 64)
    for i, (name, duty) in enumerate(
        [
            ("DeepSeek v4.1 Flash", "检索资料　整理表格"),
            ("GPT-6.2 Sol", "回查来源　写稿"),
            ("GPT-6.3 Astra", "分镜　画面　声音　联剪"),
            ("Claude Opus 5.6", "工程架构　序章初稿"),
        ]
    ):
        age = t - 45 * i
        y = 359 + 154 * i
        if age >= 0:
            line(im, (154, y - 78, 1755, y - 78))
            text(im, (166, y), name, 49)
            art.reveal(im, age, (1012, y), duty, 45, BLUE, "sans", 28)


@cache
def git_lines(spec):
    return sp.check_output(["git", "show", spec], cwd=ROOT, text=True).splitlines()


@cache
def diff_lines():
    raw = sp.check_output(
        ["git", "diff", "--no-color", "-U2", "e72881e", "037bb2e", "--", "blender/finale/build.py"],
        cwd=ROOT,
    )
    assert raw == (V6 / "build.diff").read_bytes()
    lines = raw.decode().splitlines()
    i = next(i for i, s in enumerate(lines) if s.startswith("-") and "st.key(move.inputs" in s)
    return [lines[i - 1], lines[i], lines[i + 2], lines[i + 3]]


art.delta = diff_lines


@cache
def registered():
    before = Image.open(OUT / "initial.png").convert("RGB")
    after = Image.open(OUT / "current.png").convert("RGB")
    # Front elevations. Match axle and rim by normalizing the newer 320 px wheel to 435 px.
    return (
        before.crop((204, 108, 1740, 972)),
        after.crop((395, 222, 1525, 858)).resize((1536, 864), Image.Resampling.LANCZOS),
    )


def match(im, t):
    before, after = registered()
    alpha = smooth((t - 72) / 59)
    photo = Image.blend(before, after, alpha).resize((1280, 720), Image.Resampling.LANCZOS)
    im.paste(photo, (320, 156))
    text(im, (960, 92), "把飞轮的轴心对齐", 51, PEARL, "serif", "mm")
    if alpha < 0.5:
        caption = "Claude Opus 5.6 参与的序章初稿　819e789　f690"
    else:
        caption = "片中的蒸汽机　工具史　f510"
    text(im, (960, 930), caption, 37, GOLD, "sans", "mm")


def code_line(im, x, y, code, size):
    for token in re.split(
        r"(\b(?:const|for|in|st|key|Math|sqrt|frame|cos|sin|check|render|build|ffmpeg|bash|mv)\b|\d+(?:\.\d+)?)",
        code,
    ):
        tone = GOLD if token[:1].isdigit() else BLUE if token.isalpha() else PEARL
        text(im, (round(x), y), token, size, tone, "mono")
        x += font(size, "mono").getlength(token)


def code(im, t, key):
    if key == "crank":
        title = "飞轮转一圈　活塞走个来回"
        ref = "c6d6f44:v3/swarm/power.mjs"
        lines = [309, 310, 311, 313, 314]
        note = ["先算曲柄销的位置", "连杆长度固定", "活塞沿水平方向滑动"]
    else:
        title = "上一镜的水纹接到这片江面"
        ref = "dd16c52:blender/finale/v6/scene.py"
        lines = [69, 70, 79, 80, 81]
        note = ["从人文末帧接着往外扩", "三道波纹依次跟上", "该 3D 效果也由 AI 制作"]
    with (OUT / (key + "-motion.rgb")).open("rb") as stream:
        stream.seek((t // 3) * 768 * 432 * 3)
        image = Image.frombytes("RGB", (768, 432), stream.read(768 * 432 * 3))
    source = git_lines(ref)
    active = min(2, t // 61)
    text(im, (120, 162), title, 60)
    text(im, (125, 232), ref, 28, BLUE, "mono")
    text(
        im,
        (1803, 231),
        "Blender    Cycles" if key == "ripple" else "JavaScript    Canvas",
        29,
        FAINT,
        "mono",
        "rs",
    )
    im.paste(image, (1038, 279))
    for i, number in enumerate(lines):
        y = 342 + i * 82
        if (0, 0, 1, 2, 2)[i] == active:
            shade(im, (101, y - 45, 1018, y + 22), 189)
            line(im, (101, y - 45, 101, y + 22), GOLD, 4)
        text(im, (120, y), str(number), 21, FAINT, "mono")
        content = source[number - 1].strip()
        size = 22 if font(22, "mono").getlength(content) < 828 else 20
        assert font(size, "mono").getlength(content) < 828, content
        code_line(im, 183, y, content, size)
    text(im, (1042, 791), note[active], 40, GOLD)
    pointer(
        im,
        path(
            t,
            [
                (0, 146, 362),
                (44, 146, 441),
                (66, 146, 526),
                (103, 146, 526),
                (130, 146, 609),
                (175, 146, 692),
            ],
        ),
        44,
    )


def recipe(im, t):
    source = git_lines("6c41916:justfile")
    n = source.index("build: check render")
    excerpts = [
        "build: check render",
        "bash scripts/mix_audio.sh dist/video/audio-mix.wav",
        "ffmpeg -hide_banner -loglevel error",
        "-map 0:v:0 -map 1:a:0 -c:v copy -c:a aac",
        "mv -f dist/video/2026-ai-year-in-review.partial.mp4",
        "dist/video/2026-ai-year-in-review.mp4",
    ]
    typed(im, t, (146, 172), "just build", 78, GOLD, "mono", 28, 42)
    text(im, (1770, 149), "仓库初版配方摘录", 37, PEARL, "sans", "rs")
    text(im, (1770, 202), "6c41916   justfile", 28, FAINT, "mono", "rs")
    text(im, (152, 265), "just 先跑检查　Remotion 画出每一帧　FFmpeg 合成画面与声音", 39)
    for i, (excerpt, offset) in enumerate(zip(excerpts, [0, 1, 2, 2, 3, 3])):
        assert excerpt in source[n + offset]
        y = 380 + i * 91
        if t < 30 + offset * 40:
            break
        if offset == min(3, (t - 30) // 40):
            shade(im, (131, y - 51, 1770, y + 23), 210)
            line(im, (132, y - 49, 132, y + 21), GOLD, 4)
        text(im, (173, y), str(n + offset + 1), 28, FAINT, "mono")
        code_line(im, 266 + (59 if i else 0), y, excerpt, 39)


def thanks(im, t):
    text(im, (150, 164), "文字与画面参考", 61)
    for i, (name, detail) in enumerate(
        [
            ("苏轼", "念奴娇　赤壁怀古"),
            ("刘慈欣", "三体Ⅱ　黑暗森林"),
            ("飞天闪客　数字生命卡兹克", "题名与创作案例"),
            ("ZipZipPipe", "AI Girls 角色设定"),
            ("Dhvanil Patel    Cheng Lou", "swarm-cursors    Pretext"),
            ("SAM TOKI STUDIO    STMC 5", "依作者供图重绘　CC BY-NC-SA 3.0"),
        ]
    ):
        y = 279 + 107 * i
        if t >= i * 17:
            text(im, (155, y), name, 40)
            text(im, (942, y), detail, 37, BLUE, "sans")
    if t >= 85:
        text(im, (155, 884), "https://github.com/SamToki/Sam-Toki-Mouse-Cursors", 27, FAINT, "mono")


def author(im, t):
    word = signature()
    opacity = smooth(t / 57) * smooth((258 - t) / 46)
    if opacity > 0:
        mask = word.getchannel("A").point(lambda x: x * opacity)
        im.paste(word, (120, 228), mask)


SCENES = {
    "pointer": art.cursor_intro,
    "orca": workspace,
    "wheel": wheel,
    "lookup": lambda im, t: lookup(im, t, "lookup"),
    "check": lambda im, t: lookup(im, t, "check"),
    "sources": art.sources,
    "agents": team,
    "work": lambda im, t: art.work(im, t * 5 // 4),
    "seat": art.seat,
    "redo": art.redo,
    "match": match,
    "crank": lambda im, t: code(im, t, "crank"),
    "diff": lambda im, t: art.diff(im, t * 5 // 4),
    "ripple": lambda im, t: code(im, t, "ripple"),
    "build": recipe,
    "music": art.music,
    "thanks": thanks,
    "author": author,
}


def compose(raw, key, t, count):
    strength = 0.62
    if key == "pointer":
        strength = 0.08 + 0.25 * smooth((t - 60) / 30)
    if key == "orca":
        strength = 0.33 + 0.29 * smooth((t - 472) / 38)
    if key == "author":
        strength = 0.62 - 0.23 * smooth(t / 48)
    base = Image.blend(raw, VEIL, strength)
    im = base.copy()
    SCENES[key](im, t)
    if key == "author":
        return Image.blend(BLACK, im, smooth((299 - t) / 30)) if t >= 269 else im
    if key == "pointer":
        return Image.blend(BLACK, im, smooth(t / 14)) if t < 14 else im
    alpha = min(smooth((t + 1) / 10), smooth((count - t) / 11))
    return Image.blend(base, im, alpha) if alpha < 1 else im
