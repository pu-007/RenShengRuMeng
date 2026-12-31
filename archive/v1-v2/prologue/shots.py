"""Prologue shots.  Each shot builds flat silhouettes in logical 1920x1080 space,
lights them from their own alpha, and finishes like film.

Time `t` is seconds from the shot start; `dur` is the shot length.
All motion is a pure function of t, so any frame can be rendered alone.
"""

from __future__ import annotations

import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import lib as L
from lib import (H, PH, PW, PY, W, Layer, Rng, add_light, add_sprite, bezier,
                 catenary, clamp, ease_io, ellipse_pts, font, finish, hash01,
                 lerp, over, pulse, shade, smooth, upscale)

INK = (18, 14, 12, 255)
SKIN = (128, 92, 66, 255)
SKIN_DARK = (74, 50, 36, 255)
WOOD = (104, 64, 38, 255)
WOOD_DARK = (52, 32, 20, 255)
COAL = (255, 244, 214, 255)
AMBER = (255, 179, 71, 255)


def new_bg(color=(0.006, 0.005, 0.006)):
    buf = np.zeros((H // 4, W // 4, 3), np.float32)
    buf += np.asarray(color, np.float32)
    return buf


def put(rgb, rgba_img, opacity=1.0):
    arr = np.asarray(rgba_img, dtype=np.float32) / 255.0
    if opacity != 1.0:
        arr = arr.copy()
        arr[..., 3] *= opacity
    return over(rgb, arr)


def lit(layer: Layer, **kw):
    return shade(layer.reduce(), **kw)


def zoom_rgb(rgb, z=1.0, cx=W / 2, cy=H / 2, dx=0.0, dy=0.0):
    if z == 1.0 and not dx and not dy:
        return rgb
    im = Image.fromarray((np.clip(rgb, 0, 1) * 255).astype(np.uint8))
    a = 1.0 / z
    c = cx * (1 - a) + dx
    f = cy * (1 - a) + dy
    im = im.transform(im.size, Image.AFFINE, (a, 0, c, 0, a, f), resample=Image.BICUBIC)
    return np.asarray(im, dtype=np.float32) / 255


def zoom_layer(layer: Layer, z=1.0, cx=W / 2, cy=H / 2, dx=0.0, dy=0.0):
    a = 1.0 / z
    c = (cx * (1 - a) + dx) * layer.s
    f = (cy * (1 - a) + dy) * layer.s
    layer.img = layer.img.transform(layer.img.size, Image.AFFINE,
                                    (a, 0, c, 0, a, f), resample=Image.BICUBIC)
    layer.d = ImageDraw.Draw(layer.img)
    return layer


def smoke_layer(t, x, y, w, h, seed=1, color=(150, 138, 128), strength=26, n=7):
    rng = Rng(seed)
    lay = Layer()
    for i in range(n):
        ph = rng.uniform(0, 6.28)
        sx = x + rng.uniform(-0.7, 0.7) * w + math.sin(t * 0.6 + ph) * w * 0.16
        sy = y + h * (i / n) + math.sin(t * 0.4 + ph) * 12
        r = w * rng.uniform(0.35, 0.75)
        a = int(strength * (1 - i / n) * rng.uniform(0.6, 1.0))
        lay.ellipse(sx, sy, r, r * 0.55, (*color, a))
    lay.blur(18)
    return lay


def sparks(buf, t, x, y, n=12, seed=3, speed=(30, 120), life=1.4, size=(1.5, 3.0),
           color=(1.0, 0.62, 0.24), power=1.7, gravity=-12, drift=22):
    rng = Rng(seed)
    for i in range(n):
        ph = rng.uniform(0, life)
        tt = (t + ph) % life
        u = tt / life
        sx = x + rng.uniform(-14, 14) + drift * u + math.sin(u * 7 + i) * 9
        sy = y + rng.uniform(-6, 6) - speed[0] * tt - 0.5 * gravity * tt * tt
        s = lerp(size[1], size[0], u)
        k = (1 - u) ** 1.3
        add_sprite(buf, sx, sy, s, color, power * k)


# --------------------------------------------------------------------- cards

def card(t, dur, frame, text, sub=None, tracking=9, size=68):
    buf = new_bg((0.003, 0.003, 0.004))
    add_light(buf, W / 2, H / 2 + 20, 620, (0.16, 0.10, 0.06), 0.20)
    rgb = upscale(buf)
    fade = pulse(t, 0.0, 0.55, max(0.0, dur - 1.35), 0.8)
    lay = Layer()
    col = (236, 223, 200, int(255 * fade))
    f = font(L.SERIF, size)
    lay.text(W / 2, H / 2 - 6, text, f, col, anchor="mm", spacing=tracking)
    if sub:
        fs = font(L.SERIF_LIGHT, 22)
        lay.text(W / 2, H / 2 + 70, sub, fs, (198, 176, 146, int(190 * fade)), anchor="mm", spacing=4)
    # a hairline of amber that draws itself under the line
    w = f.getlength(text) + tracking * (len(text) - 1)
    run = smooth((t - 0.7) / 1.1)
    if run > 0:
        x0 = W / 2 - w / 2
        lay.line([(x0, H / 2 + 56), (x0 + w * run, H / 2 + 56)],
                 (255, 179, 71, int(70 * fade)), width=1.2)
    rgb = put(rgb, lay.reduce())
    return finish(rgb, frame, grain_amt=0.030, vignette=0.9, exposure=1.0, ca=0.0, weave=0.0)



# --------------------------------------------------------------- textures

def vgrad(top, bottom, y0=0, y1=H):
    g = np.linspace(0, 1, H // 4, dtype=np.float32)[:, None, None]
    buf = np.asarray(top, np.float32) * (1 - g) + np.asarray(bottom, np.float32) * g
    return np.repeat(buf, W // 4, axis=1)


def wood_lines(lay, x0, y0, x1, y1, rng, n=60, col=(86, 50, 28), alpha=(40, 110),
               width=(0.6, 2.2), wobble=3):
    for i in range(n):
        y = rng.uniform(y0, y1)
        xa = rng.uniform(x0, x0 + (x1 - x0) * 0.5)
        xb = min(x1, xa + rng.uniform((x1 - x0) * 0.3, (x1 - x0) * 0.9))
        pts = [(xa + (xb - xa) * j / 6, y + math.sin(j * 1.7 + i) * wobble) for j in range(7)]
        lay.line(pts, (*col, rng.uniform(*alpha)), width=rng.uniform(*width))


def speckle(lay, x0, y0, x1, y1, rng, n=200, col=(255, 220, 170), alpha=(10, 60), r=(0.4, 1.6)):
    for i in range(n):
        x = rng.uniform(x0, x1)
        y = rng.uniform(y0, y1)
        rr = rng.uniform(*r)
        lay.ellipse(x, y, rr, rr, (*col, rng.uniform(*alpha)))


# ------------------------------------------------------------------ hands

def _finger3(lay, base, dirs, lengths, radii, fill):
    p = base
    for ang, ln, (r0, r1) in zip(dirs, lengths, radii):
        q = (p[0] + math.cos(ang) * ln, p[1] + math.sin(ang) * ln)
        lay.capsule(p, q, r0, r1, fill)
        lay.circle(q[0], q[1], r1, fill)
        p = q
    return p


def hand_grip(lay, side, dy, fill, crease=None):
    """A hand wrapped round the drill at x=960.  side=-1 left/front, +1 right/back."""
    if side < 0:
        wrist = (672, 176)
        knuckle = (892, 452)
    else:
        wrist = (1248, 176)
        knuckle = (1028, 452)
    knuckle = (knuckle[0], knuckle[1] + dy)
    wrist = (wrist[0], wrist[1] + dy * 0.4)
    ax, ay = knuckle[0] - wrist[0], knuckle[1] - wrist[1]
    al = math.hypot(ax, ay)
    ax, ay = ax / al, ay / al
    px, py = -ay, ax
    # forearm + palm mass
    lay.capsule(wrist, (knuckle[0] - ax * 30, knuckle[1] - ay * 30), 26, 52, fill)
    lay.capsule((knuckle[0] - ax * 74, knuckle[1] - ay * 74),
                (knuckle[0] - ax * 8, knuckle[1] - ay * 8), 58, 68, fill)
    lay.ellipse(knuckle[0] - ax * 52 + px * side * 26, knuckle[1] - ay * 52 + py * side * 26,
                56, 50, fill, rot=math.atan2(ay, ax))
    # four fingers along the knuckle ridge
    for i in range(4):
        k = (i - 1.5) * 36
        base = (knuckle[0] + px * k, knuckle[1] + py * k)
        lay.circle(base[0], base[1], 21, fill)
        d0 = math.atan2(0.62, -side * 0.78)
        d1 = math.atan2(0.94, -side * 0.34)
        d2 = math.atan2(0.97, side * 0.24)
        _finger3(lay, base, [d0, d1, d2],
                 [62 + (i % 2) * 4, 44, 33],
                 [(20, 16.5), (16.5, 13.5), (13.5, 10)], fill)
    # thumb crosses the top of the drill
    tb = (knuckle[0] - ax * 76 + px * side * 62, knuckle[1] - ay * 76 + py * side * 62)
    q1 = (tb[0] - side * 58, tb[1] - 26)
    q2 = (q1[0] - side * 44, q1[1] + 28)
    lay.capsule(tb, q1, 25, 21, fill)
    lay.capsule(q1, q2, 21, 16, fill)
    lay.circle(q2[0], q2[1], 16, fill)
    if crease:
        for i in range(4):
            k = (i - 1.5) * 33
            b = (knuckle[0] + px * k, knuckle[1] + py * k)
            lay.line([(b[0] - ax * 34, b[1] - ay * 34), (b[0] - ax * 8, b[1] - ay * 8)],
                     crease, width=1.6)


# ------------------------------------------------------------- fire: macro

def _noise(seed, cells=(46, 26), size=(W // 4, H // 4)):
    rng = np.random.default_rng(seed)
    g = rng.random((cells[1], cells[0])).astype(np.float32)
    return np.asarray(Image.fromarray(g).resize(size, Image.BICUBIC), dtype=np.float32)


def smoke_tex(buf, t, amount=0.55, seed=1, speed=14):
    n1 = _noise(seed)
    n2 = _noise(seed + 1, cells=(90, 50))
    sh = int(t * speed) % (W // 4)
    n1 = np.roll(n1, sh, axis=1)
    n2 = np.roll(n2, -sh // 2, axis=1)
    f = 0.55 + 0.5 * n1 + 0.25 * (n2 - 0.5)
    return buf * (1 - amount + amount * np.clip(f, 0, 1.6))[..., None]


def glow_screen(t, cx, cy, r, hot=(1.0, 0.58, 0.22), deep=(0.30, 0.09, 0.03), power=1.0,
                seed=1, noise=0.6):
    buf = new_bg((0.003, 0.003, 0.003))
    add_light(buf, cx, cy, r * 1.9, deep, 0.55 * power)
    add_light(buf, cx, cy, r, hot, 0.60 * power)
    add_light(buf, cx, cy, r * 0.36, (1.0, 0.78, 0.45), 0.55 * power)
    buf = smoke_tex(buf, t, amount=noise, seed=seed)
    return buf


def shot_s02_fire_macro(t, dur, frame):
    z = lerp(1.0, 1.08, ease_io(t / dur))
    rng = Rng(11)
    # glowing smoke behind the hands; the ember sits in the notch below
    bg = glow_screen(t, 960, 690, 300, power=1.0, seed=3, noise=0.65)
    rgb = upscale(bg)

    # hearth board in the foreground: dark, only its rim and the ember catch light
    board = Layer()
    board.poly([(-60, 706), (1980, 706), (2100, 1140), (-220, 1140)], (26, 17, 12, 255))
    wood_lines(board, 0, 708, 1920, 1080, Rng(12), n=110, col=(52, 32, 19),
               alpha=(60, 160), width=(0.7, 2.6), wobble=4)
    speckle(board, 0, 708, 1920, 1080, Rng(14), n=500, col=(8, 6, 4), alpha=(30, 90))
    board.poly([(896, 706), (1024, 706), (1016, 772), (904, 772)], (14, 9, 7, 255))
    board.ellipse(960, 742, 70, 28, (10, 7, 5, 255))
    board.ellipse(960, 738, 34, 13, (70, 30, 12, 255))
    rgb = over(rgb, shade(board.reduce(), light=(0, -0.7, 0.7), point=(960, 742, 210),
                          ambient=0.02, diffuse=1.5, sigma=14, spec=0.25, gradient=1.4,
                          rim=1.1, rim_color=(1.0, 0.56, 0.24)))

    # shavings on the board, only lit near the ember
    sh = Layer()
    for i in range(80):
        x = rng.uniform(300, 1620)
        y = rng.uniform(710, 900)
        r = rng.uniform(5, 22)
        a = rng.uniform(0, 6.28)
        pts = [(x + r * math.cos(a + j * 0.22), y + r * 0.35 * math.sin(a + j * 0.22)) for j in range(9)]
        sh.line(pts, (150, 96, 54, rng.uniform(110, 230)), width=rng.uniform(1.0, 2.6))
    rgb = over(rgb, shade(sh.reduce(), light=(0, -0.8, 0.6), point=(960, 742, 230),
                          ambient=0.0, diffuse=1.3, sigma=4, spec=0.3, rim=0.4,
                          rim_color=(1.0, 0.6, 0.3)))

    # smoke in front of the glow
    sm = smoke_layer(t, 960, 640, 70, 120, seed=5, strength=26, n=6)
    sm.offset(t * 9, -t * 22)
    sm.blur(12)
    rgb = put(rgb, np.asarray(sm.reduce(), np.float32) / 255 * 0.55)

    # back hand, spindle, front hand: near-black silhouettes with fire rim
    dy_r = -math.sin(t * 2 * math.pi * 1.0) * 7
    dy_l = math.sin(t * 2 * math.pi * 1.0) * 7
    back = Layer()
    hand_grip(back, +1, dy_r, (20, 14, 10, 255))
    rgb = over(rgb, shade(back.reduce(), light=(-0.3, 0.62, 0.55), point=(960, 742, 300),
                          ambient=0.04, diffuse=1.5, sigma=16, spec=0.5, spec_power=14,
                          rim=1.7, rim_color=(1.0, 0.6, 0.28)))

    drill = Layer()
    spin = t * 13.0
    drill.capsule((960, 412), (960, 742), 15, 19, (46, 30, 18, 255))
    for i in range(9):
        yy = 420 + i * 33
        off = math.sin(spin + i * 1.3) * 6
        drill.line([(960 - 12 + off, yy), (960 - 12 + off, yy + 22)], (100, 62, 34, 190), width=1.8)
        drill.line([(960 + 11 + off, yy + 6), (960 + 11 + off, yy + 26)], (70, 42, 24, 170), width=1.4)
    drill.capsule((960, 690), (960, 742), 18, 21, (12, 8, 6, 255))
    rgb = over(rgb, shade(drill.reduce(), light=(-0.2, 0.55, 0.75), point=(960, 742, 190),
                          ambient=0.04, diffuse=1.4, sigma=3, spec=0.5, rim=1.0,
                          rim_color=(1.0, 0.7, 0.4)))
    blur = Layer()
    for i in range(18):
        yy = 420 + i * 17
        a = int(18 + 24 * abs(math.sin(spin * 0.6 + i * 1.1)))
        blur.line([(939, yy), (981, yy + 2)], (222, 164, 104, a), width=1.0)
    blur.blur(1.2)
    rgb = put(rgb, np.asarray(blur.reduce(), np.float32) / 255)

    front = Layer()
    hand_grip(front, -1, dy_l, (24, 16, 12, 255), crease=(10, 7, 5, 170))
    rgb = over(rgb, shade(front.reduce(), light=(-0.35, 0.58, 0.62), point=(960, 742, 320),
                          ambient=0.04, diffuse=1.6, sigma=16, spec=0.55, spec_power=14,
                          rim=1.8, rim_color=(1.0, 0.62, 0.30)))

    # cool moon rim from above
    top = Layer()
    hand_grip(top, +1, dy_r, (255, 255, 255, 255))
    hand_grip(top, -1, dy_l, (255, 255, 255, 255))
    cool = shade(top.reduce(), light=(0.35, -0.8, 0.45), ambient=0.0, diffuse=0.0, sigma=16,
                 spec=0.0, rim=1.0, rim_color=(0.42, 0.6, 0.95))
    rgb = rgb + cool[..., :3] * cool[..., 3:4] * 0.22

    fx = np.zeros_like(bg)
    add_sprite(fx, 960, 742, 6.0, (1.0, 0.9, 0.72), 2.0, streak=0.7)
    add_light(fx, 960, 742, 46, (1.0, 0.55, 0.18), 0.5)
    sparks(fx, t, 960, 736, n=18, seed=7, speed=(40, 150), life=1.8, size=(1.2, 3.0))
    rgb = rgb + upscale(fx) * 0.9
    rgb = zoom_rgb(rgb, z, 960, 600)
    return finish(rgb, frame, grain_amt=0.055, vignette=0.85, weave=1.1, ca=0.9,
                  exposure=1.0, lift=(0.010, 0.007, 0.005))


# -------------------------------------------------------------- fire: wide

def _figure(lay, fill):
    lay.ellipse(870, 398, 37, 43, fill, rot=0.22)
    lay.capsule((888, 432), (900, 466), 20, 26, fill)
    lay.poly([(892, 448), (846, 486), (812, 548), (800, 596), (810, 626),
              (874, 626), (902, 578), (918, 520), (902, 466)], fill)
    lay.capsule((846, 606), (958, 650), 56, 48, fill)
    lay.capsule((958, 650), (992, 754), 44, 30, fill)
    lay.ellipse(1000, 760, 34, 13, fill)
    lay.capsule((806, 610), (750, 690), 52, 42, fill)
    lay.capsule((750, 690), (668, 728), 40, 26, fill)
    lay.ellipse(654, 730, 30, 12, fill)
    lay.capsule((900, 478), (974, 576), 27, 22, fill)
    lay.capsule((974, 576), (1042, 664), 21, 16, fill)
    lay.ellipse(1052, 672, 25, 19, fill, rot=0.3)
    lay.capsule((874, 486), (930, 590), 23, 18, fill)
    lay.capsule((930, 590), (1032, 664), 17, 14, fill)
    lay.ellipse(1040, 670, 21, 16, fill, rot=0.3)


def shot_s03_fire_wide(t, dur, frame):
    z = lerp(1.0, 1.07, ease_io(t / dur))
    rng = Rng(21)
    buf = vgrad((0.014, 0.022, 0.036), (0.003, 0.004, 0.006))
    add_light(buf, 1492, 188, 600, (0.16, 0.24, 0.38), 0.34)
    add_light(buf, 1070, 690, 520, (0.42, 0.16, 0.05), 0.55)
    add_light(buf, 1070, 750, 640, (0.32, 0.12, 0.04), 0.42, aspect=0.24)
    add_light(buf, 1070, 740, 240, (0.95, 0.42, 0.12), 0.42, aspect=0.5)
    for i in range(110):
        add_sprite(buf, rng.uniform(0, 1920), rng.uniform(40, 540), rng.uniform(0.45, 1.0),
                   (0.55, 0.65, 0.85), rng.uniform(0.04, 0.28))
    buf = smoke_tex(buf, t, amount=0.35, seed=31, speed=4)
    rgb = upscale(buf)

    # moon behind thin cloud
    moon = Layer()
    moon.circle(1492, 188, 44, (206, 214, 224, 255))
    moon.blur(2.0)
    rgb = put(rgb, lit(moon, light=(0.2, 0.3, 0.9), ambient=0.9, diffuse=0.15, sigma=20, spec=0.0))
    cl = Layer()
    cl.ellipse(1452, 214, 110, 12, (14, 20, 30, 150))
    cl.ellipse(1548, 164, 80, 8, (14, 20, 30, 110))
    cl.blur(6)
    rgb = put(rgb, np.asarray(cl.reduce(), np.float32) / 255)

    # tree line
    back = Layer()
    for i in range(34):
        x = i * 62 - 40 + rng.uniform(-16, 16)
        h = rng.uniform(120, 270)
        w = rng.uniform(7, 18)
        back.poly([(x - w, 668), (x - w * 0.55, 668 - h * 0.6), (x - 3, 668 - h),
                   (x + 2, 668 - h * 0.55), (x + w, 668)], (5, 7, 10, 255))
        for j in range(4):
            yy = 668 - h * rng.uniform(0.45, 0.95)
            back.line([(x, yy), (x + rng.uniform(-52, 52), yy - rng.uniform(10, 46))],
                      (5, 7, 10, 255), width=rng.uniform(1.6, 4.5))
    back.poly([(-20, 660), (1940, 660), (1940, 1090), (-20, 1090)], (6, 7, 8, 255))
    # ground texture lines
    for i in range(40):
        y = rng.uniform(700, 1060)
        back.line([(rng.uniform(-50, 700), y), (rng.uniform(1200, 1970), y + rng.uniform(-6, 6))],
                  (18, 15, 13, 120), width=rng.uniform(1, 4))
    rgb = over(rgb, shade(back.reduce(), light=(0.3, -0.8, 0.3), ambient=0.1, diffuse=0.45,
                          sigma=24, rim=0.5, rim_color=(0.3, 0.42, 0.62)))
    mist = Layer()
    for i in range(10):
        mist.ellipse(rng.uniform(100, 1820), rng.uniform(610, 668), rng.uniform(180, 400), 24,
                     (110, 128, 140, rng.uniform(6, 16)))
    mist.blur(24)
    rgb = put(rgb, np.asarray(mist.reduce(), np.float32) / 255)

    # hearth
    hearth = Layer()
    hearth.poly([(952, 716), (1188, 716), (1168, 744), (972, 744)], (20, 13, 9, 255))
    hearth.capsule((1052, 640), (1076, 720), 10, 12, (34, 22, 14, 255))
    hearth.ellipse(1096, 726, 40, 15, (90, 44, 16, 255))
    hearth.ellipse(1096, 724, 18, 8, (255, 206, 130, 255))
    rgb = over(rgb, shade(hearth.reduce(), light=(-0.15, -0.75, 0.6), point=(1096, 724, 180),
                          ambient=0.04, diffuse=1.2, sigma=6, spec=0.3, rim=1.0,
                          rim_color=(1.0, 0.6, 0.3)))

    # figure: dark silhouette, fire rim in front, moon rim behind
    fig = Layer()
    _figure(fig, (20, 16, 14, 255))
    fi = fig.reduce()
    warm = shade(fi, light=(0.32, 0.78, 0.5), point=(1096, 724, 250), ambient=0.015,
                 diffuse=1.25, sigma=14, spec=0.35, spec_power=10, rim=2.2,
                 rim_color=(1.0, 0.56, 0.22))
    cool = shade(fi, light=(0.55, -0.72, 0.4), ambient=0.0, diffuse=0.45, sigma=14,
                 tint=(0.32, 0.5, 0.85))
    warm[..., :3] += cool[..., :3] * 0.5
    rgb = over(rgb, warm)

    sm = smoke_layer(t, 1096, 590, 80, 150, seed=9, strength=22, n=7)
    sm.offset(t * 10, -t * 26)
    sm.blur(14)
    rgb = put(rgb, np.asarray(sm.reduce(), np.float32) / 255 * 0.7)

    fg = Layer()
    for i in range(46):
        x = rng.uniform(-60, 1980)
        h = rng.uniform(50, 190)
        fg.line([(x, 1090), (x + rng.uniform(-50, 50), 1090 - h)], (4, 4, 4, 240),
                width=rng.uniform(3, 10))
    fg.blur(8)
    rgb = put(rgb, np.asarray(fg.reduce(), np.float32) / 255)

    fx = np.zeros_like(buf)
    add_sprite(fx, 1096, 724, 4.0, (1.0, 0.82, 0.55), 1.5, streak=0.5)
    add_light(fx, 1096, 724, 70, (1.0, 0.5, 0.16), 0.4)
    sparks(fx, t, 1096, 718, n=10, seed=13, speed=(20, 80), life=2.2, size=(1.0, 2.2))
    rgb = rgb + upscale(fx) * 0.8
    rgb = zoom_rgb(rgb, z, 1000, 640)
    return finish(rgb, frame, grain_amt=0.05, vignette=0.78, weave=1.2, ca=0.8,
                  exposure=1.15, lift=(0.010, 0.011, 0.014))


# ------------------------------------------------------------- fire: ember

def flame_add(buf, x, y, w, h, t, power=1.0, seed=0):
    hh, ww = buf.shape[:2]
    sx, sy = ww / W, hh / H
    cx, cy = x * sx, y * sy
    w *= sx
    h *= sy
    rng_off = seed * 7.3
    y0 = max(0, int(cy - h))
    y1 = min(hh, int(cy) + 2)
    for yy in range(y0, y1):
        u = (cy - yy) / h
        if u < 0 or u > 1:
            continue
        width = w * (1 - u) ** 0.65 * (0.75 + 0.25 * math.sin(t * 5.1 + u * 6.0 + rng_off))
        cen = cx + math.sin(t * 2.6 + u * 3.4 + rng_off) * w * 0.18 * u
        x0 = max(0, int(cen - width))
        x1 = min(ww, int(cen + width) + 1)
        if x0 >= x1 or width <= 0:
            continue
        xs = (np.arange(x0, x1) - cen) / width
        fall = np.clip(1 - np.abs(xs), 0, 1) ** 1.5
        flick = 0.62 + 0.38 * abs(math.sin(t * 9.0 + u * 11.0 + rng_off))
        k = ((1 - u) ** 1.35) * flick * power
        col = np.array([1.0, 0.52 + 0.3 * (1 - u), 0.18 + 0.55 * (1 - u) ** 2], np.float32)
        buf[yy, x0:x1] += fall[:, None] * col * k


def shot_s04_fire_ember(t, dur, frame):
    z = lerp(1.0, 1.22, ease_io(t / dur))
    rng = Rng(31)
    bg = glow_screen(t, 960, 720, 300, power=0.85, seed=41, noise=0.55)
    rgb = upscale(bg)

    board = Layer()
    board.poly([(-60, -60), (1980, -60), (1980, 1140), (-60, 1140)], (24, 16, 11, 255))
    wood_lines(board, 0, 0, 1920, 1080, Rng(32), n=140, col=(56, 34, 20),
               alpha=(50, 150), width=(0.7, 2.6), wobble=4)
    speckle(board, 0, 0, 1920, 1080, Rng(33), n=600, col=(8, 6, 4), alpha=(25, 80))
    rgb = over(rgb, shade(board.reduce(), light=(-0.2, -0.8, 0.55), point=(960, 712, 260),
                          ambient=0.02, diffuse=1.3, sigma=18, spec=0.2, gradient=1.4,
                          rim=0.4, rim_color=(1.0, 0.55, 0.25)))

    # tinder nest, closer and fuller
    nest = Layer()
    for i in range(160):
        a = rng.uniform(0, 6.28)
        r = rng.uniform(60, 300)
        x = 960 + math.cos(a) * r
        y = 722 + math.sin(a) * r * 0.34
        rr = rng.uniform(9, 28)
        pts = [(x + rr * math.cos(a + j * 0.44), y + rr * 0.34 * math.sin(a + j * 0.44)) for j in range(10)]
        nest.line(pts, (156, 104, 58, rng.uniform(120, 230)), width=rng.uniform(1.6, 3.6))
    rgb = over(rgb, shade(nest.reduce(), light=(-0.2, -0.8, 0.55), point=(960, 716, 280),
                          ambient=0.02, diffuse=1.4, sigma=6, spec=0.3, rim=0.8,
                          rim_color=(1.0, 0.6, 0.3)))

    # coal
    coal = Layer()
    coal.ellipse(960, 720, 86, 36, (14, 9, 6, 255))
    coal.ellipse(960, 718, 54, 24, (120, 44, 12, 255))
    coal.ellipse(957, 716, 28, 13, (255, 224, 164, 255))
    rgb = over(rgb, shade(coal.reduce(), light=(-0.2, -0.8, 0.6), point=(957, 716, 190),
                          ambient=0.3, diffuse=1.6, sigma=4, spec=0.9, rim=0.8,
                          rim_color=(1.0, 0.72, 0.36)))

    fx = np.zeros_like(bg)
    add_sprite(fx, 957, 714, 8.0, (1.0, 0.9, 0.72), 2.2, streak=1.0)
    grow = smooth((t - 0.6) / (dur - 0.6 + 0.1))
    if grow > 0:
        for i in range(5):
            flame_add(fx, 956 + (i - 2) * 30, 714, 56 + 40 * grow, 140 + 420 * grow,
                      t, power=0.75 * grow, seed=i)
        flame_add(fx, 956, 718, 96, 110 + 240 * grow, t, power=1.4 * grow, seed=9)
    sparks(fx, t, 960, 706, n=34, seed=19, speed=(50, 240), life=2.0, size=(1.2, 3.4))
    rgb = rgb + upscale(fx) * 0.95

    sm = smoke_layer(t, 960, 600, 80, 130, seed=15, strength=18, n=6)
    sm.offset(t * 6, -t * 36)
    sm.blur(16)
    rgb = put(rgb, np.asarray(sm.reduce(), np.float32) / 255 * 0.7)

    cy2 = lerp(700, 520, smooth((t - 1.1) / 1.4))
    rgb = zoom_rgb(rgb, z, 960, cy2)
    dark = smooth((t - (dur - 0.28)) / 0.28)
    rgb = rgb * (1 - dark)
    return finish(rgb, frame, grain_amt=0.05, vignette=0.78, weave=1.1, ca=0.9,
                  exposure=1.0, lift=(0.010, 0.007, 0.005))


# ------------------------------------------------------------------ cards

BOARD = __import__("json").loads((__import__("pathlib").Path(__file__).with_name("storyboard.json")).read_text())
TEXT = BOARD["text"]


def shot_s01_card_tool(t, dur, frame):
    return card(t, dur, frame, TEXT["card1"])


def shot_s05_card_wait(t, dur, frame):
    return card(t, dur, frame, TEXT["card2"])


# ------------------------------------------------------------ shared props

def rivets(lay, pts, r, fill):
    for x, y in pts:
        lay.circle(x, y, r, fill)


def text_lines(lay, x, y, w, rows, rng, col, lh=18, th=6, gap=0.35):
    yy = y
    for i in range(rows):
        ww = w * rng.uniform(gap, 1.0)
        lay.rect(x, yy, x + ww, yy + th, col)
        yy += lh


def flywheel(lay, cx, cy, r, angle, rim=26, spokes=8, fill=(46, 50, 54, 255), hub=0.22,
             teeth=0, ghost=0.0):
    for k in range(3 if ghost else 1):
        a0 = angle - ghost * k
        al = 255 if k == 0 else int(90 / k)
        f = (fill[0], fill[1], fill[2], al)
        # rim as ring segments so the spokes show through
        n = 72
        for i in range(n):
            a = 2 * math.pi * i / n
            b = 2 * math.pi * (i + 1) / n
            lay.poly([(cx + (r - rim) * math.cos(a), cy + (r - rim) * math.sin(a)),
                      (cx + r * math.cos(a), cy + r * math.sin(a)),
                      (cx + r * math.cos(b), cy + r * math.sin(b)),
                      (cx + (r - rim) * math.cos(b), cy + (r - rim) * math.sin(b))], f)
        for s in range(spokes):
            a = a0 + 2 * math.pi * s / spokes
            p0 = (cx + hub * r * math.cos(a), cy + hub * r * math.sin(a))
            p1 = (cx + (r - rim) * math.cos(a), cy + (r - rim) * math.sin(a))
            lay.capsule(p0, p1, rim * 0.30, rim * 0.24, f)
        lay.circle(cx, cy, hub * r, f)
        lay.circle(cx, cy, hub * r * 0.36, (12, 12, 13, 255))
        if teeth:
            for s in range(teeth):
                a = a0 + 2 * math.pi * s / teeth
                lay.capsule((cx + (r + 1) * math.cos(a), cy + (r + 1) * math.sin(a)),
                            (cx + (r + 14) * math.cos(a), cy + (r + 14) * math.sin(a)),
                    7, 5, f)


def steam_puff(lay, x, y, t, phase, strength, color=(200, 210, 220), size=60):
    u = (t * 1.2 + phase) % 1.0
    a = int(strength * (1 - u) * 120)
    if a <= 1:
        return
    px = x + 60 * u + math.sin(u * 6 + phase) * 16
    py = y - 90 * u
    r = size * (0.4 + 1.2 * u)
    lay.ellipse(px, py, r, r * 0.8, (*color, a))
    lay.ellipse(px + r * 0.5, py - r * 0.2, r * 0.7, r * 0.55, (*color, a // 2))


# --------------------------------------------------------- s06 boiler wide

def shot_s06_boiler_wide(t, dur, frame):
    pull = ease_io(clamp(t / 2.4))
    z = lerp(2.55, 1.0, pull) * lerp(1.0, 1.035, smooth((t - 2.4) / max(0.01, dur - 2.4)))
    cx = lerp(392, 960, pull)
    cy = lerp(652, 540, pull)
    theta = 2 * math.pi * 1.25 * t
    stroke = 70 * math.cos(theta)
    crank = (1580 + 82 * math.cos(theta), 560 + 82 * math.sin(theta))

    buf = new_bg((0.012, 0.010, 0.009))
    add_light(buf, 420, 600, 700, (0.46, 0.17, 0.05), 0.50)
    add_light(buf, 392, 650, 320, (1.0, 0.45, 0.12), 0.32)
    add_light(buf, 215, 300, 420, (0.10, 0.17, 0.28), 0.22)
    buf = smoke_tex(buf, t, amount=0.10, seed=61, speed=6)
    rgb = upscale(buf)

    # wall + floor
    wall = Layer()
    wall.rect(-20, 120, 1940, 780, (22, 19, 17, 255))
    rng = Rng(62)
    for row in range(20):
        y = 130 + row * 32
        wall.line([(-20, y), (1940, y)], (10, 9, 8, 130), width=2)
        off = (row % 2) * 44
        for col in range(-1, 23):
            x = col * 88 + off
            wall.line([(x, y), (x, y + 32)], (10, 9, 8, 90), width=2)
    wall.poly([(-20, 770), (1940, 770), (1940, 1100), (-20, 1100)], (18, 15, 13, 255))
    for i in range(16):
        y = 790 + i * 20
        wall.line([(-20, y), (1940, y)], (12, 10, 9, 160), width=2)
    # high window
    wall.rect(150, 200, 280, 420, (46, 68, 96, 255))
    wall.rect(210, 200, 220, 420, (14, 14, 14, 255))
    wall.rect(150, 290, 280, 300, (14, 14, 14, 255))
    rgb = over(rgb, lit(wall, light=(0.3, -0.5, 0.6), ambient=0.30, diffuse=0.45, sigma=8,
                        rim=0.0))

    # machine silhouette
    m = Layer()
    iron = (17, 19, 21, 255)
    # boiler
    m.capsule((330, 500), (740, 500), 132, 132, iron)
    for bx in (360, 450, 540, 630, 720):
        m.line([(bx, 372), (bx, 628)], (28, 30, 33, 255), width=5)
        for j in range(9):
            a = math.pi * (0.12 + 0.76 * j / 8)
            m.circle(bx + 7 * math.cos(a), 500 + 128 * math.cos(a) * 0 + 0, 0, iron)
        rivets(m, [(bx - 5, 500 + 126 * math.cos(a)) for a in
                   [math.pi * (0.1 + 0.8 * j / 8) for j in range(9)]], 3.2, (24, 26, 28, 255))
    # firebox
    m.rect(310, 590, 470, 730, (30, 32, 35, 255))
    m.poly([(348, 724), (348, 650), (432, 650), (432, 724)], (8, 6, 5, 255))
    # chimney
    m.poly([(270, 380), (272, 170), (346, 170), (348, 380)], (38, 40, 43, 255))
    m.rect(258, 158, 360, 182, (44, 47, 50, 255))
    # dome
    m.ellipse(560, 384, 54, 44, iron)
    # steam pipe
    m.line([(600, 380), (600, 322), (1040, 322), (1040, 420)], iron, width=22)
    m.line([(600, 380), (600, 322), (1040, 322), (1040, 420)], (24, 26, 28, 255), width=6)
    # cylinder + valve chest
    m.capsule((1000, 480), (1190, 480), 70, 70, iron)
    m.rect(960, 440, 990, 520, (30, 32, 35, 255))
    m.rect(1010, 386, 1170, 424, (36, 39, 42, 255))
    rivets(m, [(1010, 405), (1050, 405), (1090, 405), (1130, 405), (1170, 405)], 4, (22, 24, 26, 255))
    # guide rails and crosshead
    m.rect(1220, 438, 1460, 452, iron)
    m.rect(1220, 508, 1460, 522, iron)
    chx = 1330 + stroke
    m.rect(chx - 30, 446, chx + 30, 514, (56, 60, 64, 255))
    m.circle(chx, 480, 13, (22, 24, 26, 255))
    # piston rod
    m.rect(1190, 474, chx, 486, (120, 126, 132, 255))
    # flywheel + crank
    flywheel(m, 1580, 560, 210, theta, rim=24, spokes=8, fill=(48, 52, 56, 255), teeth=0)
    m.circle(1580, 560, 118, (40, 43, 46, 255))
    m.circle(1580, 560, 34, (60, 64, 68, 255))
    # connecting rod
    m.capsule((chx, 480), crank, 14, 11, (118, 124, 130, 255))
    m.circle(crank[0], crank[1], 16, (30, 32, 35, 255))
    # belt
    m.line([(1580, 350), (1840, 210)], (30, 30, 30, 255), width=14)
    m.line([(1690, 640), (1900, 420)], (30, 30, 30, 255), width=14)
    m.circle(1860, 200, 80, (44, 47, 50, 255))
    # gauge
    m.circle(650, 430, 38, (70, 70, 66, 255))
    m.circle(650, 430, 31, (150, 146, 130, 255))
    # base plinths
    m.rect(260, 700, 820, 772, (26, 28, 30, 255))
    m.rect(960, 560, 1220, 772, (26, 28, 30, 255))
    m.poly([(1480, 560), (1600, 560), (1640, 772), (1420, 772)], (24, 26, 28, 255))
    mi = m.reduce()
    warm = shade(mi, light=(-0.4, 0.6, 0.55), point=(392, 660, 560), ambient=0.025,
                 diffuse=1.55, sigma=10, spec=0.75, spec_power=18, rim=2.0,
                 rim_color=(1.0, 0.58, 0.26))
    cool = shade(mi, light=(0.35, -0.7, 0.55), ambient=0.0, diffuse=0.5, sigma=10,
                 tint=(0.36, 0.52, 0.8))
    warm[..., :3] += cool[..., :3] * 0.55
    rgb = over(rgb, warm)

    # gauge needle
    needle = Layer()
    ang = -2.2 + 0.35 * math.sin(t * 7) + 0.1 * math.sin(t * 23)
    needle.line([(650, 430), (650 + 24 * math.cos(ang), 430 + 24 * math.sin(ang))],
                (30, 20, 16, 255), width=2.2)
    needle.circle(650, 430, 3.5, (30, 20, 16, 255))
    rgb = put(rgb, needle.reduce())

    # firebox flames + glow + steam + puffs
    fx = np.zeros_like(buf)
    for i in range(4):
        flame_add(fx, 390 + (i - 1.5) * 18, 724, 30, 96 + 30 * math.sin(t * 9 + i),
                  t, power=1.15, seed=60 + i)
    add_sprite(fx, 392, 690, 5.0, (1.0, 0.8, 0.5), 1.6, streak=0.6)
    add_light(fx, 392, 700, 130, (1.0, 0.5, 0.16), 0.45)
    # full-frame flame wipe at the cut, fading as the camera pulls back
    wipe = 1 - smooth(t / 0.85)
    if wipe > 0.01:
        for i in range(7):
            flame_add(fx, 960 + (i - 3) * 120, 1010, 200 + 40 * (i % 3), 620 + 120 * (i % 2),
                      t, power=0.85 * wipe, seed=70 + i)
        add_light(fx, 960, 780, 700, (1.0, 0.5, 0.16), 0.45 * wipe)
    sparks(fx, t, 392, 700, n=10, seed=63, speed=(20, 90), life=1.6, size=(1.0, 2.4))

    steam = Layer()
    emit = max(0.0, abs(math.cos(theta)) - 0.8) / 0.2
    for k in range(3):
        steam_puff(steam, 1055, 400, t, k / 3, emit, size=44)
    steam_puff(steam, 330, 170, t, 0.2, 0.5, size=34)
    steam_puff(steam, 330, 170, t, 0.7, 0.5, size=34)
    steam.blur(7)
    rgb = put(rgb, np.asarray(steam.reduce(), np.float32) / 255 * 0.55)

    rgb = rgb + upscale(fx) * 0.95
    rgb = zoom_rgb(rgb, z, cx, cy)
    return finish(rgb, frame, grain_amt=0.05, vignette=0.8, weave=1.0, ca=0.8,
                  exposure=1.05, lift=(0.012, 0.010, 0.008))


# -------------------------------------------------------------- s07 piston

def shot_s07_piston(t, dur, frame):
    theta = 2 * math.pi * 2.0 * t
    chx = 860 + 130 * math.cos(theta)
    crank = (1440 + 92 * math.cos(theta), 540 + 92 * math.sin(theta))
    shake = 3.5 * (abs(math.cos(theta)) ** 18) * (1 if math.cos(theta) > 0 else -1)
    buf = new_bg((0.012, 0.010, 0.010))
    add_light(buf, 120, 560, 720, (0.42, 0.15, 0.045), 0.55)
    add_light(buf, 1500, 200, 600, (0.10, 0.15, 0.24), 0.25)
    buf = smoke_tex(buf, t, amount=0.10, seed=71, speed=8)
    rgb = upscale(buf)

    wall = Layer()
    wall.rect(-20, 120, 1940, 790, (26, 22, 19, 255))
    rng = Rng(72)
    for row in range(20):
        y = 130 + row * 34
        wall.line([(-20, y), (1940, y)], (12, 10, 9, 200), width=2)
        off = (row % 2) * 50
        for col in range(-1, 22):
            x = col * 96 + off
            wall.line([(x, y), (x, y + 34)], (12, 10, 9, 140), width=2)
    wall.poly([(-20, 780), (1940, 780), (1940, 1100), (-20, 1100)], (20, 17, 15, 255))
    rgb = over(rgb, lit(wall, light=(0.3, -0.5, 0.6), ambient=0.5, diffuse=0.5, sigma=8))

    m = Layer()
    iron = (18, 20, 22, 255)
    # cylinder body with end flange
    m.capsule((240, 540), (610, 540), 108, 108, iron)
    m.rect(220, 420, 268, 660, (34, 37, 40, 255))
    rivets(m, [(244, 452), (244, 500), (244, 540), (244, 580), (244, 628)], 5, (22, 24, 26, 255))
    m.rect(300, 424, 560, 444, (30, 32, 35, 255))
    m.rect(300, 636, 560, 656, (30, 32, 35, 255))
    # valve chest above
    m.rect(330, 360, 560, 424, (38, 41, 44, 255))
    m.rect(380, 300, 430, 360, (38, 41, 44, 255))
    m.rect(360, 286, 450, 306, (46, 50, 54, 255))
    rivets(m, [(350, 392), (400, 392), (450, 392), (500, 392), (545, 392)], 4, (22, 24, 26, 255))
    # guide rails
    m.rect(760, 494, 1120, 508, iron)
    m.rect(760, 572, 1120, 586, iron)
    m.rect(740, 470, 762, 610, (34, 37, 40, 255))
    m.rect(1118, 470, 1140, 610, (34, 37, 40, 255))
    # piston rod and crosshead
    m.rect(640, 533, chx, 547, (104, 110, 116, 255))
    m.rect(chx - 44, 494, chx + 44, 586, (62, 66, 70, 255))
    m.circle(chx, 540, 17, (24, 26, 28, 255))
    rivets(m, [(chx - 30, 512), (chx + 30, 512), (chx - 30, 568), (chx + 30, 568)], 4,
           (30, 32, 34, 255))
    # flywheel rim behind crank
    flywheel(m, 1440, 540, 300, theta, rim=34, spokes=10, fill=(40, 43, 46, 255), ghost=0.05)
    m.circle(1440, 540, 150, (34, 37, 40, 255))
    m.circle(1440, 540, 42, (58, 62, 66, 255))
    # connecting rod
    m.capsule((chx, 540), crank, 18, 14, (92, 98, 104, 255))
    m.circle(crank[0], crank[1], 20, (30, 32, 35, 255))
    m.circle(chx, 540, 12, (30, 32, 35, 255))
    # base
    m.rect(180, 640, 700, 800, (24, 26, 28, 255))
    m.rect(1180, 700, 1740, 800, (22, 24, 26, 255))
    mi = m.reduce()
    warm = shade(mi, light=(-0.55, 0.45, 0.55), point=(120, 560, 700), ambient=0.04,
                 diffuse=1.2, sigma=9, spec=0.65, spec_power=16, rim=1.5,
                 rim_color=(1.0, 0.58, 0.26))
    cool = shade(mi, light=(0.4, -0.7, 0.55), ambient=0.0, diffuse=0.55, sigma=9,
                 tint=(0.38, 0.55, 0.85))
    warm[..., :3] += cool[..., :3] * 0.55
    rgb = over(rgb, warm)

    steam = Layer()
    emit = max(0.0, abs(math.cos(theta)) - 0.75) / 0.25
    for k in range(3):
        steam_puff(steam, 415, 290, t, k / 3, emit, size=50)
        steam_puff(steam, 415, 290, t * 1.0, k / 3 + 0.15, emit * 0.7, size=64)
    steam.blur(8)
    rgb = put(rgb, np.asarray(steam.reduce(), np.float32) / 255 * 0.6)

    fx = np.zeros_like(buf)
    sparks(fx, t, 415, 300, n=6, seed=73, speed=(10, 50), life=1.2, size=(0.8, 1.8))
    rgb = rgb + upscale(fx) * 0.6
    rgb = zoom_rgb(rgb, 1.02, 960, 540, dx=0, dy=shake)
    return finish(rgb, frame, grain_amt=0.05, vignette=0.78, weave=0.8, ca=0.8,
                  exposure=1.05, lift=(0.012, 0.010, 0.008))


# ------------------------------------------------------------ s08 flywheel

def shot_s08_flywheel(t, dur, frame):
    theta = 2 * math.pi * 1.1 * t
    buf = new_bg((0.010, 0.010, 0.012))
    add_light(buf, 960, 620, 800, (0.22, 0.10, 0.04), 0.35)
    add_light(buf, 420, 240, 700, (0.12, 0.18, 0.28), 0.35)
    buf = smoke_tex(buf, t, amount=0.35, seed=81, speed=10)
    rgb = upscale(buf)

    wall = Layer()
    wall.rect(-20, 120, 1940, 1100, (22, 20, 18, 255))
    rng = Rng(82)
    for row in range(24):
        y = 130 + row * 36
        wall.line([(-20, y), (1940, y)], (10, 9, 8, 190), width=2)
    rgb = over(rgb, lit(wall, light=(0.3, -0.5, 0.6), ambient=0.5, diffuse=0.5, sigma=8))

    m = Layer()
    # shaft + pulley behind
    m.rect(100, 250, 1900, 300, (18, 20, 22, 255))
    m.circle(1650, 275, 110, (20, 22, 25, 255))
    m.circle(1650, 275, 40, (34, 36, 40, 255))
    # bearing block
    m.poly([(760, 800), (1160, 800), (1100, 700), (820, 700)], (26, 28, 30, 255))
    flywheel(m, 960, 540, 410, theta, rim=36, spokes=8, fill=(20, 22, 25, 255), ghost=0.045)
    # cogs on the rim for motion
    for i in range(48):
        a = theta + 2 * math.pi * i / 48
        m.capsule((960 + 412 * math.cos(a), 540 + 412 * math.sin(a)),
                  (960 + 430 * math.cos(a), 540 + 430 * math.sin(a)), 6, 4, (20, 22, 25, 255))
    mi = m.reduce()
    cool = shade(mi, light=(-0.45, -0.65, 0.55), ambient=0.05, diffuse=1.0, sigma=9,
                 spec=0.6, spec_power=14, rim=1.5, rim_color=(0.65, 0.8, 1.0))
    warm = shade(mi, light=(0.5, 0.55, 0.5), ambient=0.0, diffuse=0.55, sigma=9,
                 tint=(1.0, 0.6, 0.3))
    cool[..., :3] += warm[..., :3] * 0.45
    rgb = over(rgb, cool)

    steam = Layer()
    for k in range(4):
        steam_puff(steam, 250 + k * 90, 840, t, k / 4, 0.75, size=80)
    steam.blur(16)
    rgb = put(rgb, np.asarray(steam.reduce(), np.float32) / 255 * 0.7)

    fx = np.zeros_like(buf)
    add_light(fx, 960, 540, 500, (0.10, 0.12, 0.16), 0.3)
    rgb = rgb + upscale(fx) * 0.5
    p = t / dur
    rgb = zoom_rgb(rgb, 1.06, 960, 540, dx=-36 * p, dy=0)
    return finish(rgb, frame, grain_amt=0.05, vignette=0.8, weave=1.0, ca=0.9,
                  exposure=1.05, lift=(0.012, 0.012, 0.014))


def lerp_col(a, b, u):
    return tuple(int(round(lerp(a[i], b[i], u))) for i in range(3))


# ------------------------------------------------------------ s09 jenny

def draw_jenny(lay, ox, oy, sc, t, out, fill=(44, 34, 22, 255), thread=(232, 220, 196, 225)):
    def P(x, y):
        return (ox + x * sc, oy + y * sc)

    def R(x, y, w, h, f=fill):
        lay.poly([P(x, y), P(x + w, y), P(x + w, y + h), P(x, y + h)], f)

    # long low frame
    R(0, 34, 590, 16)
    R(14, 34, 16, 276)
    R(560, 34, 16, 276)
    R(14, 286, 562, 16)
    R(14, 190, 562, 8)
    # drafting rollers at the fixed head
    for k in range(3):
        lay.capsule(P(36, 66 + k * 24), P(176, 66 + k * 24), 10 * sc, 10 * sc, fill)
        ph = (t * 2 * math.pi * 3.0 + k) % (2 * math.pi)
        lay.line([P(60 + 10 * math.cos(ph), 66 + k * 24 - 7), P(60 + 10 * math.cos(ph), 66 + k * 24 + 7)],
                 (150, 140, 120, 160), width=max(1, 2 * sc))
    R(186, 52, 12, 70)
    # carriage riding out along the rails
    cx = 322 + out * 124
    R(cx, 196, 196, 84)
    R(cx + 6, 182, 184, 18)
    lay.circle(ox + (cx + 26) * sc, oy + 286 * sc, 14 * sc, (14, 12, 10, 255))
    lay.circle(ox + (cx + 166) * sc, oy + 286 * sc, 14 * sc, (14, 12, 10, 255))
    # spindles standing on the carriage, tips up
    for i in range(8):
        sx = cx + 22 + i * 22
        lay.capsule(P(sx, 180), P(sx, 116), 9 * sc, 4 * sc, fill)
        lay.circle(ox + sx * sc, oy + 112 * sc, 6 * sc, fill)
        ph = (t * 2 * math.pi * 2.2 + i * 0.8) % (2 * math.pi)
        lay.line([P(sx - 9 * math.cos(ph), 150), P(sx + 9 * math.cos(ph), 150)],
                 (160, 148, 124, 170), width=max(1, 2 * sc))
        # thread: roller -> spindle tip
        lay.line([P(178, 66 + (i % 3) * 24), P(sx, 112)], thread, width=max(1, 2 * sc))


def shot_s09_jenny_wide(t, dur, frame):
    p = t / dur
    buf = vgrad((0.016, 0.022, 0.034), (0.006, 0.007, 0.010))
    add_light(buf, 280, 300, 560, (0.28, 0.38, 0.52), 0.42)
    add_light(buf, 860, 320, 420, (0.22, 0.30, 0.42), 0.30)
    add_light(buf, 1300, 320, 340, (0.18, 0.25, 0.36), 0.24)
    add_light(buf, 500, 720, 520, (0.30, 0.18, 0.08), 0.25, aspect=0.35)
    rgb = upscale(buf)

    room = Layer()
    room.rect(-20, 120, 1940, 820, (14, 16, 20, 255))
    # tall factory windows
    for wx, ww in ((196, 170), (760, 150), (1252, 130)):
        room.poly([(wx, 420), (wx, 250), (wx + ww / 2, 190), (wx + ww, 250), (wx + ww, 420)],
                  (96, 122, 152, 255))
        room.rect(wx + ww / 2 - 4, 190, wx + ww / 2 + 4, 420, (14, 16, 20, 255))
        room.rect(wx, 300, wx + ww, 308, (14, 16, 20, 255))
        room.rect(wx, 360, wx + ww, 366, (14, 16, 20, 255))
    room.poly([(-20, 800), (1940, 800), (1940, 1100), (-20, 1100)], (20, 15, 11, 255))
    for i in range(14):
        y = 820 + i * 22
        room.line([(-20, y), (1940, y)], (8, 6, 5, 150), width=2)
    rgb = over(rgb, lit(room, light=(0.3, -0.5, 0.6), ambient=0.45, diffuse=0.55, sigma=8))

    # light shafts from the windows
    shafts = Layer()
    for wx, ww in ((196, 170), (760, 150), (1252, 130)):
        shafts.poly([(wx, 240), (wx + ww, 240), (wx + ww + 420, 900), (wx + 300, 900)],
                    (170, 200, 230, 16))
    shafts.blur(18)
    rgb = put(rgb, np.asarray(shafts.reduce(), np.float32) / 255)

    out1 = 0.5 + 0.5 * math.sin(2 * math.pi * 0.32 * t)
    out2 = 0.5 + 0.5 * math.sin(2 * math.pi * 0.32 * t + 0.9)
    out3 = 0.5 + 0.5 * math.sin(2 * math.pi * 0.32 * t + 1.8)
    far = Layer()
    draw_jenny(far, 1268, 566, 0.50, t, out3)
    rgb = over(rgb, shade(far.reduce(), light=(0.4, -0.7, 0.5), ambient=0.12, diffuse=1.0, sigma=5,
                          spec=0.4, rim=1.4, rim_color=(0.62, 0.76, 0.95)))
    mid = Layer()
    draw_jenny(mid, 800, 512, 0.70, t, out2)
    rgb = over(rgb, shade(mid.reduce(), light=(0.4, -0.7, 0.5), ambient=0.10, diffuse=1.0, sigma=6,
                          spec=0.4, rim=1.5, rim_color=(0.62, 0.76, 0.95)))
    near = Layer()
    draw_jenny(near, 70, 430, 1.0, t, out1)
    ni = near.reduce()
    cool = shade(ni, light=(0.35, -0.7, 0.55), ambient=0.06, diffuse=1.0, sigma=8, spec=0.45,
                 rim=1.6, rim_color=(0.66, 0.8, 1.0))
    warm = shade(ni, light=(0.3, 0.75, 0.4), ambient=0.0, diffuse=0.5, sigma=8, tint=(1.0, 0.6, 0.3))
    cool[..., :3] += warm[..., :3] * 0.4
    rgb = over(rgb, cool)

    # a worker silhouette tending the carriage
    w = Layer()
    w.ellipse(1110, 470, 26, 30, (18, 16, 16, 255))
    w.poly([(1092, 498), (1132, 498), (1146, 640), (1084, 640)], (18, 16, 16, 255))
    w.poly([(1084, 640), (1146, 640), (1160, 790), (1070, 790)], (18, 16, 16, 255))
    w.capsule((1100, 520), (1052, 590), 16, 13, (18, 16, 16, 255))
    w.capsule((1052, 590), (1004, 600), 13, 10, (18, 16, 16, 255))
    wi = w.reduce()
    cw = shade(wi, light=(0.4, -0.7, 0.5), ambient=0.04, diffuse=0.7, sigma=8, rim=1.6,
               rim_color=(0.66, 0.8, 1.0))
    ww = shade(wi, light=(-0.3, 0.7, 0.4), ambient=0.0, diffuse=0.6, sigma=8, tint=(1.0, 0.6, 0.3))
    cw[..., :3] += ww[..., :3] * 0.4
    rgb = over(rgb, cw)

    # floating lint in the shafts
    fx = np.zeros_like(buf)
    rng = Rng(91)
    for i in range(70):
        x = rng.uniform(180, 1500)
        y = rng.uniform(260, 780) + math.sin(t * 0.8 + i) * 12
        add_sprite(fx, x, y, rng.uniform(0.6, 1.4), (0.75, 0.85, 1.0), rng.uniform(0.06, 0.25))
    rgb = rgb + upscale(fx) * 0.8
    rgb = zoom_rgb(rgb, 1.05, 960, 540, dx=-44 * p, dy=0)
    return finish(rgb, frame, grain_amt=0.05, vignette=0.78, weave=1.0, ca=0.8,
                  exposure=1.0, lift=(0.010, 0.012, 0.016))


# ----------------------------------------------------------- s10 shuttle

def shot_s10_shuttle(t, dur, frame):
    fly = ease_io(clamp(t / 1.45))
    sx = lerp(-180, 1410, fly)
    moving = 1 - smooth((t - 1.3) / 0.2)
    vib = 6 * moving
    buf = new_bg((0.020, 0.014, 0.010))
    add_light(buf, 760, 540, 620, (0.40, 0.22, 0.10), 0.42)
    add_light(buf, 760, 540, 260, (0.8, 0.5, 0.25), 0.25)
    rgb = upscale(buf)

    # warp threads
    warp = Layer()
    n = 46
    for i in range(n):
        x = 30 + i * 42
        pts = []
        for j in range(13):
            yy = 180 + j * 56
            dx = math.sin(j * 0.9 + t * 20 + i) * vib * math.exp(-((x - sx) / 380) ** 2)
            pts.append((x + dx, yy))
        warp.line(pts, (226, 212, 186, 150), width=2.2)
    rgb = put(rgb, warp.reduce().filter(ImageFilter.GaussianBlur(0.6)), opacity=0.9)

    # weft thread trailing from the shuttle
    weft = Layer()
    tail = [(max(-20, sx - 150 - k * 90), 540 + math.sin(k * 0.7 + t * 6) * 14 + k * 1.5)
            for k in range(16)]
    weft.line(tail, (246, 230, 198, 220), width=3.0)
    rgb = put(rgb, weft.reduce(), opacity=0.8)

    # shuttle
    def shuttle(lay, x, alpha):
        f = (78, 50, 28, alpha)
        lay.poly([(x - 150, 540), (x - 96, 510), (x + 96, 510), (x + 150, 540),
                  (x + 96, 570), (x - 96, 570)], f)
        lay.ellipse(x, 540, 78, 17, (22, 13, 8, alpha))
        lay.ellipse(x, 540, 34, 9, (196, 160, 104, alpha))
        lay.ellipse(x - 34, 540, 6, 8, (60, 40, 22, alpha))
        lay.ellipse(x + 34, 540, 6, 8, (60, 40, 22, alpha))
        lay.capsule((x - 150, 540), (x - 96, 512), 3, 2, (230, 190, 130, alpha))
        lay.capsule((x - 150, 540), (x - 96, 568), 3, 2, (230, 190, 130, alpha))

    sh = Layer()
    if moving > 0.05:
        for k in (3, 2, 1):
            shuttle(sh, sx - k * 55, int(70 * moving / k))
    shuttle(sh, sx, 255)
    rgb = over(rgb, shade(sh.reduce(), light=(-0.4, 0.7, 0.5), point=(sx, 540, 260),
                          ambient=0.10, diffuse=1.4, sigma=5, spec=0.5, rim=1.2,
                          rim_color=(1.0, 0.7, 0.4)))

    # catching hand
    if t > 1.15:
        reach = smooth((t - 1.15) / 0.3)
        h = Layer()
        hx = 1760 - 180 * reach
        h.ellipse(hx + 60, 520, 56, 44, (26, 18, 13, 255))
        for i in range(3):
            h.capsule((hx + 30, 500 + i * 26), (hx - 60, 494 + i * 26), 15, 11, (26, 18, 13, 255))
        h.capsule((hx + 10, 476), (hx - 34, 462), 16, 12, (26, 18, 13, 255))
        rgb = over(rgb, shade(h.reduce(), light=(-0.4, 0.5, 0.6), point=(sx, 540, 320),
                              ambient=0.05, diffuse=1.1, sigma=8, spec=0.4, rim=1.6,
                              rim_color=(1.0, 0.68, 0.36)))

    # reed bars top and bottom
    reed = Layer()
    reed.rect(-20, 138, 1940, 188, (14, 11, 9, 255))
    reed.rect(-20, 892, 1940, 942, (14, 11, 9, 255))
    rgb = over(rgb, shade(reed.reduce(), light=(0, -0.6, 0.6), ambient=0.05, diffuse=0.8,
                          sigma=6, rim=1.0, rim_color=(0.8, 0.6, 0.4)))

    fx = np.zeros_like(buf)
    sparks(fx, t * 1.0, sx, 540, n=8, seed=101, speed=(5, 30), life=0.8, size=(0.8, 1.6),
           power=0.6 * moving)
    rgb = rgb + upscale(fx) * 0.5
    pan = -60 * fly + 60
    rgb = zoom_rgb(rgb, 1.08, 960 + (sx - 960) * 0.25, 540, dx=pan * 0.3, dy=0)
    return finish(rgb, frame, grain_amt=0.05, vignette=0.8, weave=1.0, ca=0.8,
                  exposure=1.0, lift=(0.012, 0.009, 0.006))


# ------------------------------------------------- s11 threads -> wires

def shot_s11_threads_wires(t, dur, frame):
    p = t / dur
    c0 = np.array([0.10, 0.066, 0.042])
    c1 = np.array([0.008, 0.020, 0.026])
    c2 = np.array([0.004, 0.012, 0.008])
    if p < 0.48:
        bgc = c0 + (c1 - c0) * smooth(p / 0.48)
    else:
        bgc = c1 + (c2 - c1) * smooth((p - 0.48) / 0.52)
    buf = new_bg(tuple(bgc))
    add_light(buf, 960, 540, 760, tuple(np.clip(bgc * 2.6 + 0.008, 0, 1)), 0.55)
    rgb = upscale(buf)

    lay = Layer()
    n = 44
    wire_u = smooth((p - 0.36) / 0.24)
    trace_u = smooth((p - 0.60) / 0.26)
    base = lerp_col((236, 222, 196), (214, 126, 60), smooth(p / 0.45))
    col = lerp_col(base, (255, 200, 96), trace_u)
    w = lerp(2.0, 5.2, smooth(p / 0.55))
    for i in range(n):
        a = 2 * math.pi * i / n + 0.02 * math.sin(i * 3.1)
        dx, dy = math.cos(a), math.sin(a)
        r0 = 74
        if trace_u < 1:
            al = int(255 * (1 - trace_u))
            lay.line([(960 + dx * r0, 540 + dy * r0), (960 + dx * 1300, 540 + dy * 1300)],
                     (*col, al), width=w)
            if wire_u > 0:
                px, py = -dy, dx
                lay.line([(960 + dx * r0 + px * 1.6, 540 + dy * r0 + py * 1.6),
                          (960 + dx * 1300 + px * 1.6, 540 + dy * 1300 + py * 1.6)],
                         (255, 236, 200, int(110 * wire_u * (1 - trace_u))), width=1.4)
            if p < 0.35:
                rng = Rng(500 + i)
                for k in range(4):
                    rr = rng.uniform(r0 + 60, 900)
                    ox = rng.uniform(-5, 5)
                    lay.line([(960 + dx * rr, 540 + dy * rr),
                              (960 + dx * (rr + 14) + ox, 540 + dy * (rr + 14))],
                             (250, 240, 220, 70), width=1.0)
        if trace_u > 0:
            al = int(255 * trace_u)
            # radial -> 45-degree bend -> outward
            sgn = 1 if (i % 2 == 0) else -1
            p0 = (960 + dx * 150, 540 + dy * 150)
            p1 = (960 + dx * 300, 540 + dy * 300)
            b = a + sgn * math.pi / 4
            bx, by = math.cos(b), math.sin(b)
            p2 = (p1[0] + bx * 190, p1[1] + by * 190)
            p3 = (p2[0] + dx * 700, p2[1] + dy * 700)
            lay.line([p0, p1, p2, p3], (*col, al), width=w + 0.8)
            lay.line([(p0[0] - dy * 1.6, p0[1] + dx * 1.6), (p1[0] - dy * 1.6, p1[1] + dx * 1.6),
                      (p2[0] - dy * 1.6, p2[1] + dx * 1.6), (p3[0] - dy * 1.6, p3[1] + dx * 1.6)],
                     (255, 236, 190, int(100 * trace_u)), width=1.4)
            if trace_u > 0.5:
                lay.circle(p1[0], p1[1], 9 * trace_u, (*col, al))
                lay.circle(p1[0], p1[1], 4.5 * trace_u, (10, 20, 16, al))
    rgb = over(rgb, np.asarray(lay.reduce(), np.float32) / 255)

    # the die appears in the last third
    if trace_u > 0:
        d = Layer()
        s = lerp(40, 250, trace_u)
        d.rect(960 - s / 2, 540 - s / 2, 960 + s / 2, 540 + s / 2, (24, 26, 30, 255))
        d.rect(960 - s * 0.38, 540 - s * 0.38, 960 + s * 0.38, 540 + s * 0.38, (64, 60, 48, 255))
        d.rect(960 - s * 0.24, 540 - s * 0.24, 960 + s * 0.24, 540 + s * 0.24, (20, 22, 28, 255))
        rgb = over(rgb, shade(d.reduce(), light=(-0.4, -0.6, 0.6), ambient=0.25, diffuse=1.0,
                              sigma=4, spec=0.6, rim=0.9, rim_color=(1.0, 0.78, 0.42)))

    fx = np.zeros_like(buf)
    add_light(fx, 960, 540, 220, (1.0, 0.62, 0.28), 0.35 * trace_u)
    rgb = rgb + upscale(fx) * 0.7
    rgb = zoom_rgb(rgb, lerp(1.0, 1.32, ease_io(p)), 960, 540)
    return finish(rgb, frame, grain_amt=0.05, vignette=0.8, weave=0.8, ca=1.0,
                  exposure=1.05, lift=(0.010, 0.010, 0.009))


# --------------------------------------------------------------- s12 chip

def _trace(rng, i):
    side = i % 4
    base = side * math.pi / 2 + math.pi / 4
    a = base + rng.uniform(-0.62, 0.62)
    dx, dy = math.cos(a), math.sin(a)
    r_start = 128 + rng.uniform(-10, 26)
    p0 = (960 + dx * r_start, 540 + dy * r_start)
    r1 = r_start + rng.uniform(70, 130)
    p1 = (960 + dx * r1, 540 + dy * r1)
    sgn = 1 if rng.next() > 0.5 else -1
    b = a + sgn * math.pi / 4
    L = rng.uniform(90, 300)
    p2 = (p1[0] + math.cos(b) * L, p1[1] + math.sin(b) * L)
    L2 = rng.uniform(120, 520)
    p3 = (p2[0] + dx * L2, p2[1] + dy * L2)
    return [p0, p1, p2, p3]


def _along(pts, dist):
    acc = 0.0
    for k in range(len(pts) - 1):
        x0, y0 = pts[k]
        x1, y1 = pts[k + 1]
        seg = math.hypot(x1 - x0, y1 - y0)
        if acc + seg >= dist:
            u = (dist - acc) / max(seg, 1e-6)
            return (lerp(x0, x1, u), lerp(y0, y1, u))
        acc += seg
    return pts[-1]


def shot_s12_chip(t, dur, frame):
    rng = Rng(121)
    traces = [_trace(rng, i) for i in range(52)]
    buf = new_bg((0.006, 0.016, 0.012))
    add_light(buf, 960, 540, 620, (0.05, 0.10, 0.09), 0.5)
    add_light(buf, 300, 240, 520, (0.05, 0.08, 0.12), 0.3)
    rgb = upscale(buf)

    board = Layer()
    board.rect(-40, -40, 1960, 1120, (7, 20, 15, 255))
    speckle(board, 0, 0, 1920, 1080, Rng(122), n=900, col=(18, 44, 34), alpha=(20, 70), r=(0.5, 2.0))
    rgb = over(rgb, lit(board, light=(-0.4, -0.6, 0.6), ambient=0.55, diffuse=0.5, sigma=10,
                        rim=0.0))

    lay = Layer()
    for i, pts in enumerate(traces):
        lay.line(pts, (176, 136, 62, 255), width=6.0)
        lay.line([(x - 1.6, y - 1.6) for x, y in pts], (255, 226, 150, 120), width=1.6)
        # start pad and end via
        lay.rect(pts[0][0] - 9, pts[0][1] - 9, pts[0][0] + 9, pts[0][1] + 9, (200, 160, 80, 255))
        lay.circle(pts[-1][0], pts[-1][1], 10, (196, 156, 78, 255))
        lay.circle(pts[-1][0], pts[-1][1], 4.5, (8, 20, 15, 255))
        if i % 3 == 0:
            lay.circle(pts[2][0], pts[2][1], 8, (196, 156, 78, 255))
            lay.circle(pts[2][0], pts[2][1], 3.5, (8, 20, 15, 255))
    # silkscreen marks and small parts
    for i in range(26):
        x = rng.uniform(140, 1780)
        y = rng.uniform(160, 930)
        if abs(x - 960) < 230 and abs(y - 540) < 230:
            continue
        if i % 3 == 0:
            lay.rect(x, y, x + rng.uniform(26, 60), y + 14, (170, 190, 176, 90))
        else:
            lay.rect(x, y, x + 34, y + 18, (22, 26, 26, 255))
            lay.rect(x + 3, y + 3, x + 31, y + 8, (110, 112, 104, 255))
    rgb = over(rgb, shade(lay.reduce(), light=(-0.4, -0.6, 0.65), ambient=0.30, diffuse=0.95,
                          sigma=3, spec=0.9, spec_power=24, rim=0.5,
                          rim_color=(1.0, 0.82, 0.5)))

    # package, die, bond wires
    die = Layer()
    die.rect(960 - 150, 540 - 150, 960 + 150, 540 + 150, (22, 24, 27, 255))
    die.rect(960 - 128, 540 - 128, 960 + 128, 540 + 128, (54, 52, 44, 255))
    die.rect(960 - 74, 540 - 74, 960 + 74, 540 + 74, (26, 30, 38, 255))
    for k in range(9):
        die.line([(960 - 70 + k * 17, 540 - 70), (960 - 70 + k * 17, 540 + 70)], (44, 52, 66, 150),
                 width=1.2)
        die.line([(960 - 70, 540 - 70 + k * 17), (960 + 70, 540 - 70 + k * 17)], (44, 52, 66, 150),
                 width=1.2)
    # pads around the package and bond wires
    for i in range(28):
        a = 2 * math.pi * i / 28
        px, py = 960 + 140 * math.cos(a), 540 + 140 * math.sin(a)
        die.rect(px - 6, py - 6, px + 6, py + 6, (198, 158, 80, 255))
        qx, qy = 960 + 76 * math.cos(a), 540 + 76 * math.sin(a)
        die.line([(px, py), ((px + qx) / 2, (py + qy) / 2 - 12), (qx, qy)], (236, 200, 120, 200),
                 width=1.4)
    rgb = over(rgb, shade(die.reduce(), light=(-0.4, -0.6, 0.6), ambient=0.22, diffuse=1.0,
                          sigma=4, spec=0.85, spec_power=20, rim=0.8,
                          rim_color=(1.0, 0.8, 0.45)))

    # probe
    descend = smooth((t - 0.35) / 0.85)
    tip_y = lerp(120, 468, descend)
    probe = Layer()
    probe.capsule((1062, tip_y - 190), (1062, tip_y - 26), 12, 7, (86, 92, 100, 255))
    probe.capsule((1062, tip_y - 26), (1062, tip_y), 5, 1.5, (190, 198, 208, 255))
    probe.rect(1030, tip_y - 250, 1094, tip_y - 180, (40, 44, 50, 255))
    rgb = over(rgb, shade(probe.reduce(), light=(-0.4, -0.6, 0.6), ambient=0.15, diffuse=1.1,
                          sigma=3, spec=0.8, rim=1.2, rim_color=(0.7, 0.85, 1.0)))

    # contact spark and pulses along the traces
    fx = np.zeros_like(buf)
    contact = t - 1.2
    if contact >= 0:
        add_sprite(fx, 1062, 468, 7.0, (1.0, 0.92, 0.75), 2.4, streak=1.0)
        add_light(fx, 1062, 468, 90, (1.0, 0.6, 0.25), 0.55 * max(0.0, 1 - contact * 2.2))
        d = contact * 460
        for i, pts in enumerate(traces):
            if d < 1:
                continue
            total = sum(math.hypot(pts[k + 1][0] - pts[k][0], pts[k + 1][1] - pts[k][1])
                        for k in range(3))
            if d < total:
                x, y = _along(pts, d)
                add_sprite(fx, x, y, 3.0, (1.0, 0.82, 0.45), 1.6 * (1 - d / total * 0.6))
    rgb = rgb + upscale(fx) * 0.95

    z = lerp(1.0, 1.16, ease_io(t / dur))
    rgb = zoom_rgb(rgb, z, 960, 540)
    return finish(rgb, frame, grain_amt=0.05, vignette=0.82, weave=0.8, ca=0.9,
                  exposure=1.08, lift=(0.008, 0.012, 0.010))


# ---------------------------------------------------------- s13 CRT wide

def screen_lines(lay, x0, y0, x1, y1, t, rng_seed=1, col=(150, 236, 236, 230), scroll=0.0,
                 cursor=True, rows=9):
    rng = Rng(rng_seed)
    lh = (y1 - y0) / (rows + 1)
    for i in range(rows):
        ww = (x1 - x0) * rng.uniform(0.3, 0.95)
        yy = y0 + i * lh + scroll
        if yy < y0 - lh or yy > y1:
            continue
        lay.rect(x0, yy, x0 + ww, yy + lh * 0.34, col)
    if cursor:
        yy = y0 + 4 * lh + scroll
        if y0 <= yy <= y1:
            on = (math.floor(t * 2.4) % 2) == 0
            if on:
                lay.rect(x0 + (x1 - x0) * 0.52, yy - 1, x0 + (x1 - x0) * 0.52 + lh * 0.6, yy + lh * 0.44,
                         (220, 255, 250, 255))


def shot_s13_crt_wide(t, dur, frame):
    p = t / dur
    buf = vgrad((0.010, 0.014, 0.020), (0.004, 0.005, 0.007))
    add_light(buf, 780, 560, 560, (0.16, 0.34, 0.38), 0.50)
    add_light(buf, 1310, 560, 420, (0.30, 0.20, 0.08), 0.34)
    add_light(buf, 1620, 380, 380, (0.06, 0.10, 0.18), 0.25)
    rgb = upscale(buf)

    room = Layer()
    room.rect(-20, 120, 1940, 760, (18, 20, 24, 255))
    # window at right with night sky
    room.rect(1480, 200, 1820, 610, (22, 38, 62, 255))
    room.rect(1480, 200, 1820, 610, (0, 0, 0, 0))
    room.line([(1650, 200), (1650, 610)], (12, 13, 16, 255), width=10)
    room.line([(1480, 400), (1820, 400)], (12, 13, 16, 255), width=10)
    room.rect(1460, 190, 1840, 210, (12, 13, 16, 255))
    room.rect(1460, 610, 1840, 640, (12, 13, 16, 255))
    room.poly([(1370, 180), (1450, 180), (1470, 720), (1370, 720)], (30, 26, 24, 255))
    # desk
    room.rect(260, 690, 1760, 722, (46, 34, 24, 255))
    room.rect(290, 722, 330, 1040, (26, 20, 15, 255))
    room.rect(1690, 722, 1730, 1040, (26, 20, 15, 255))
    rgb = over(rgb, lit(room, light=(0.3, -0.5, 0.6), ambient=0.30, diffuse=0.6, sigma=8))

    # window stars
    fx = np.zeros_like(buf)
    rng = Rng(131)
    for i in range(24):
        add_sprite(fx, rng.uniform(1490, 1810), rng.uniform(210, 600), rng.uniform(0.6, 1.2),
                   (0.7, 0.8, 1.0), rng.uniform(0.2, 0.6))

    # monitor body
    mon = Layer()
    mon.rect(596, 410, 964, 700, (52, 52, 50, 255))
    mon.rect(620, 434, 940, 664, (18, 20, 20, 255))
    mon.rect(650, 456, 910, 644, (10, 26, 30, 255))
    mon.poly([(700, 700), (860, 700), (900, 742), (660, 742)], (40, 40, 38, 255))
    mon.rect(640, 742, 920, 760, (34, 34, 32, 255))
    mi = mon.reduce()
    cool = shade(mi, light=(-0.3, -0.4, 0.7), ambient=0.14, diffuse=0.9, sigma=8, spec=0.5,
                 rim=1.2, rim_color=(0.55, 0.85, 0.95))
    warm = shade(mi, light=(0.6, -0.3, 0.5), ambient=0.0, diffuse=0.6, sigma=8, tint=(1.0, 0.7, 0.4))
    cool[..., :3] += warm[..., :3] * 0.5
    rgb = over(rgb, cool)

    scr = Layer()
    screen_lines(scr, 668, 474, 892, 628, t, rng_seed=3, rows=8)
    rgb = put(rgb, scr.reduce())

    # keyboard, tower, mug, lamp, chair
    props = Layer()
    props.poly([(700, 760), (990, 760), (1016, 800), (676, 800)], (36, 36, 38, 255))
    for r in range(3):
        for c in range(12):
            x = 700 + c * 23 + r * 4
            y = 766 + r * 11
            props.rect(x, y, x + 17, y + 7, (58, 60, 64, 255))
    props.rect(1110, 760, 1240, 1020, (34, 36, 40, 255))
    props.rect(1124, 780, 1226, 800, (18, 20, 22, 255))
    props.circle(1130, 950, 4, (120, 220, 150, 255))
    props.rect(1284, 640, 1336, 692, (70, 62, 54, 255))          # lamp shade
    props.poly([(1284, 692), (1336, 692), (1372, 692), (1248, 692)], (70, 62, 54, 255))
    props.rect(1306, 692, 1314, 760, (40, 36, 32, 255))
    props.rect(1290, 752, 1330, 762, (40, 36, 32, 255))
    props.rect(560, 662, 596, 690, (64, 56, 48, 255))             # mug
    rgb = over(rgb, lit(props, light=(-0.5, -0.4, 0.65), ambient=0.20, diffuse=0.9, sigma=5,
                        spec=0.4, rim=1.0, rim_color=(0.5, 0.8, 0.9)))

    # chair silhouette in the foreground
    chair = Layer()
    chair.poly([(60, 560), (250, 540), (290, 900), (90, 930)], (10, 10, 11, 255))
    chair.rect(70, 900, 120, 1080, (10, 10, 11, 255))
    chair.rect(240, 880, 290, 1080, (10, 10, 11, 255))
    chair.rect(60, 860, 560, 900, (12, 12, 13, 255))
    chair.blur(3)
    rgb = over(rgb, np.asarray(chair.reduce(), np.float32) / 255)

    add_light(fx, 780, 550, 260, (0.4, 0.85, 0.9), 0.55)
    add_light(fx, 1310, 690, 190, (1.0, 0.62, 0.3), 0.45)
    rgb = rgb + upscale(fx) * 0.85
    rgb = zoom_rgb(rgb, lerp(1.0, 1.22, ease_io(p)), 800, 560)
    return finish(rgb, frame, grain_amt=0.055, vignette=0.85, weave=0.8, ca=0.9,
                  exposure=1.0, lift=(0.008, 0.010, 0.012))


# --------------------------------------------------------- s14 CRT close

def shot_s14_crt_close(t, dur, frame):
    p = t / dur
    buf = new_bg((0.012, 0.030, 0.034))
    add_light(buf, 960, 540, 900, (0.10, 0.30, 0.32), 0.65)
    add_light(buf, 960, 540, 420, (0.22, 0.55, 0.56), 0.45)
    rgb = upscale(buf)

    scr = Layer()
    screen_lines(scr, 520, 300, 1420, 760, t, rng_seed=5, col=(160, 240, 238, 220), rows=9)
    # a second, dimmer column of text to the right
    screen_lines(scr, 1060, 300, 1460, 760, t, rng_seed=9, col=(110, 190, 190, 120), rows=9,
                 cursor=False)
    rgb = rgb + np.asarray(scr.reduce(), np.float32)[..., :3] / 255 * 1.1

    # scanlines + rolling bar
    yy = np.arange(H, dtype=np.float32)[:, None]
    scan = (0.78 + 0.22 * np.cos(yy * (2 * math.pi / 4.0)))[..., None]
    rgb = rgb * scan
    bar_y = (t * 260) % (H + 200) - 100
    bar = np.exp(-((yy - bar_y) / 70.0) ** 2) * 0.10
    rgb = rgb + bar[..., None] * np.array([0.4, 0.9, 0.9], np.float32)

    # reflection of a hand approaching the glass
    refl = Layer()
    reach = smooth((t - 0.5) / 1.6)
    hx = 1820 - 380 * reach
    refl.ellipse(hx + 120, 620, 170, 120, (0, 0, 0, 46))
    for i in range(4):
        refl.capsule((hx + 20, 540 + i * 54), (hx - 120, 520 + i * 54), 34, 24, (0, 0, 0, 44))
    refl.capsule((hx + 70, 500), (hx - 40, 470), 36, 26, (0, 0, 0, 40))
    refl.blur(12)
    rgb = put(rgb, np.asarray(refl.reduce(), np.float32) / 255)

    # curved glass edge and bezel
    bez = Layer()
    bez.poly([(-20, -20), (1940, -20), (1940, 120), (-20, 120)], (14, 14, 14, 255))
    bez.poly([(-20, 960), (1940, 960), (1940, 1100), (-20, 1100)], (14, 14, 14, 255))
    bez.poly([(-20, -20), (90, -20), (40, 1100), (-20, 1100)], (14, 14, 14, 255))
    bez.poly([(1940, -20), (1830, -20), (1880, 1100), (1940, 1100)], (14, 14, 14, 255))
    bez.blur(8)
    rgb = put(rgb, np.asarray(bez.reduce(), np.float32) / 255)

    rgb = zoom_rgb(rgb, lerp(1.0, 1.07, ease_io(p)), 960, 540)
    return finish(rgb, frame, grain_amt=0.05, vignette=0.7, weave=0.5, ca=1.2,
                  exposure=1.0, lift=(0.006, 0.010, 0.012))


# ------------------------------------------------------- s15 typing close

def shot_s15_typing_close(t, dur, frame):
    buf = new_bg((0.008, 0.010, 0.014))
    add_light(buf, 80, 300, 1000, (0.14, 0.28, 0.36), 0.55)
    add_light(buf, 1820, 380, 760, (0.36, 0.20, 0.08), 0.42)
    rgb = upscale(buf)

    keys = Layer()
    keys.poly([(120, 800), (1800, 800), (1900, 1040), (20, 1040)], (22, 24, 28, 255))
    n = 11
    press = []
    for i in range(n):
        ph = 2 * math.pi * 3.0 * t + i * 1.27
        pr = max(0.0, math.sin(ph)) ** 5
        press.append(pr)
        x = 200 + i * 140
        y = 716 + 10 * pr
        keys.poly([(x, y), (x + 118, y), (x + 128, y + 58), (x - 10, y + 58)], (36, 38, 44, 255))
        keys.poly([(x - 10, y + 58), (x + 128, y + 58), (x + 132, y + 96), (x - 14, y + 96)],
                  (26, 28, 32, 255))
        if pr > 0.2:
            keys.poly([(x, y), (x + 118, y), (x + 128, y + 58), (x - 10, y + 58)],
                      (44, 72, 84, 255))
    rgb = over(rgb, lit(keys, light=(-0.5, -0.6, 0.6), ambient=0.18, diffuse=1.0, sigma=4,
                        spec=0.5, rim=0.8, rim_color=(0.5, 0.8, 0.95)))

    hands = Layer()
    for side in (-1, 1):
        if side < 0:
            palm = (560, 560)
            wrist = (360, 180)
            bases = [(470 + i * 62, 660 + i * 6) for i in range(4)]
        else:
            palm = (1360, 560)
            wrist = (1560, 180)
            bases = [(1450 - i * 62, 660 + i * 6) for i in range(4)]
        hands.capsule(wrist, palm, 46, 82, (26, 19, 15, 255))
        hands.ellipse(palm[0], palm[1], 120, 100, (26, 19, 15, 255), rot=side * 0.2)
        for i, b in enumerate(bases):
            ph = 2 * math.pi * 3.0 * t + (i * 1.27 if side < 0 else (i + 5) * 1.27)
            pr = max(0.0, math.sin(ph)) ** 5
            tip = (b[0] + side * 14, 738 + 12 * pr)
            mid = ((b[0] + tip[0]) / 2 + side * 6, (b[1] + tip[1]) / 2 - 26)
            hands.capsule(b, mid, 21, 18, (26, 19, 15, 255))
            hands.capsule(mid, tip, 18, 14, (26, 19, 15, 255))
            hands.circle(tip[0], tip[1], 14, (26, 19, 15, 255))
        tb = (palm[0] - side * 70, palm[1] + 40)
        hands.capsule(tb, (tb[0] - side * 70, tb[1] + 66), 24, 18, (26, 19, 15, 255))
    hi = hands.reduce()
    cool = shade(hi, light=(-0.6, -0.5, 0.6), point=(120, 360, 820), ambient=0.07, diffuse=1.5,
                 sigma=12, spec=0.45, rim=1.4, rim_color=(0.55, 0.82, 0.95))
    warm = shade(hi, light=(0.6, -0.4, 0.6), point=(1800, 420, 620), ambient=0.0, diffuse=1.0,
                 sigma=12, tint=(1.0, 0.62, 0.3))
    cool[..., :3] += warm[..., :3] * 0.8
    rgb = over(rgb, cool)

    fx = np.zeros_like(buf)
    for i in range(n):
        if press[i] > 0.3:
            add_light(fx, 260 + i * 140, 720, 90, (0.35, 0.7, 0.8), 0.18 * press[i])
    rgb = rgb + upscale(fx) * 0.8
    rgb = zoom_rgb(rgb, 1.03, 960, 620, dx=math.sin(t * 0.7) * 4, dy=math.cos(t * 0.5) * 3)
    return finish(rgb, frame, grain_amt=0.055, vignette=0.82, weave=0.8, ca=0.9,
                  exposure=1.0, lift=(0.008, 0.010, 0.012))


# ------------------------------------------------------- s16 typing wide

def _typist(lay, t, rate, fill=(16, 13, 12, 255)):
    bob = math.sin(2 * math.pi * rate * t) * 3
    # side view, facing right: head, torso, upper arm, forearm, hands on the keyboard
    lay.ellipse(700, 420 + bob * 0.4, 44, 50, fill, rot=-0.1)
    lay.capsule((706, 462 + bob * 0.4), (700, 500), 22, 30, fill)
    lay.poly([(640, 500), (760, 500), (790, 760), (630, 760)], fill)
    lay.capsule((700, 740), (640, 980), 60, 44, fill)
    lay.capsule((660, 520), (700, 640), 34, 28, fill)
    lay.capsule((700, 640), (850, 716), 27, 20, fill)
    lay.ellipse(872, 722 + bob, 30, 18, fill, rot=0.15)
    lay.capsule((742, 530), (790, 650), 30, 24, fill)
    lay.capsule((790, 650), (900, 726), 22, 17, fill)
    lay.ellipse(918, 730 - bob, 26, 16, fill, rot=0.15)


def shot_s16_typing_wide(t, dur, frame):
    p = t / dur
    buf = vgrad((0.010, 0.013, 0.020), (0.004, 0.004, 0.006))
    add_light(buf, 1150, 560, 600, (0.15, 0.33, 0.37), 0.55)
    add_light(buf, 620, 640, 520, (0.30, 0.19, 0.08), 0.30)
    add_light(buf, 320, 340, 420, (0.06, 0.09, 0.16), 0.25)
    rgb = upscale(buf)

    room = Layer()
    room.rect(-20, 120, 1940, 780, (16, 18, 22, 255))
    room.rect(120, 190, 480, 610, (20, 34, 56, 255))
    room.line([(300, 190), (300, 610)], (11, 12, 15, 255), width=10)
    room.line([(120, 390), (480, 390)], (11, 12, 15, 255), width=10)
    room.poly([(-20, 960), (1940, 960), (1940, 1100), (-20, 1100)], (12, 10, 9, 255))
    rgb = over(rgb, lit(room, light=(0.3, -0.5, 0.6), ambient=0.30, diffuse=0.6, sigma=8))

    fx = np.zeros_like(buf)
    rng = Rng(161)
    for i in range(20):
        add_sprite(fx, rng.uniform(130, 470), rng.uniform(200, 600), rng.uniform(0.6, 1.2),
                   (0.7, 0.8, 1.0), rng.uniform(0.2, 0.55))

    # desk + objects (side view)
    desk = Layer()
    desk.rect(560, 760, 1620, 786, (40, 30, 21, 255))
    desk.rect(590, 786, 620, 1010, (22, 17, 12, 255))
    desk.rect(1560, 786, 1590, 1010, (22, 17, 12, 255))
    # monitor, side-on-ish with a visible screen face
    desk.poly([(1040, 470), (1300, 470), (1300, 720), (1040, 720)], (36, 36, 36, 255))
    desk.poly([(1056, 486), (1284, 486), (1284, 700), (1056, 700)], (8, 24, 28, 255))
    desk.rect(1130, 720, 1210, 752, (30, 30, 30, 255))
    desk.rect(1080, 752, 1260, 762, (26, 26, 26, 255))
    # keyboard
    desk.poly([(860, 742), (1010, 742), (1016, 762), (852, 762)], (30, 31, 34, 255))
    # books and mug
    desk.rect(1330, 700, 1460, 760, (44, 34, 30, 255))
    desk.rect(1340, 660, 1450, 700, (36, 40, 44, 255))
    desk.rect(1352, 628, 1440, 660, (48, 38, 30, 255))
    desk.rect(1486, 706, 1536, 760, (60, 52, 44, 255))
    # desk lamp
    desk.poly([(690, 640), (760, 640), (780, 690), (670, 690)], (66, 58, 50, 255))
    desk.rect(722, 690, 730, 760, (36, 32, 28, 255))
    rgb = over(rgb, lit(desk, light=(0.6, -0.4, 0.55), ambient=0.20, diffuse=0.95, sigma=6,
                        spec=0.4, rim=1.1, rim_color=(0.5, 0.8, 0.9)))

    # screen content, scrolling as the person types
    scr = Layer()
    lines = int(t * 2.4)
    for i in range(9):
        row = i + max(0, lines - 6)
        rr = Rng(1000 + row)
        ww = 190 * rr.uniform(0.3, 0.95)
        scr.rect(1074, 500 + i * 21, 1074 + ww, 500 + i * 21 + 7, (150, 236, 236, 220))
    if (math.floor(t * 2.4) % 2) == 0:
        rr = Rng(1000 + lines)
        cx0 = 1074 + 190 * rr.uniform(0.3, 0.95) + 6
        scr.rect(cx0, 500 + 8 * 21, cx0 + 14, 507 + 8 * 21, (220, 255, 250, 255))
    rgb = rgb + np.asarray(scr.reduce(), np.float32)[..., :3] / 255 * 1.1

    # typist
    man = Layer()
    _typist(man, t, 3.0)
    mi = man.reduce()
    cool = shade(mi, light=(0.7, -0.2, 0.55), ambient=0.03, diffuse=1.1, sigma=10, spec=0.3,
                 rim=1.8, rim_color=(0.5, 0.82, 0.92))
    warm = shade(mi, light=(-0.6, -0.3, 0.5), ambient=0.0, diffuse=0.6, sigma=10, tint=(1.0, 0.62, 0.3))
    cool[..., :3] += warm[..., :3] * 0.5
    rgb = over(rgb, cool)

    # chair
    chair = Layer()
    chair.poly([(520, 560), (610, 550), (640, 790), (540, 800)], (9, 9, 10, 255))
    chair.rect(540, 790, 660, 814, (10, 10, 11, 255))
    chair.rect(590, 814, 606, 1010, (9, 9, 10, 255))
    chair.rect(520, 1004, 690, 1014, (9, 9, 10, 255))
    rgb = over(rgb, np.asarray(chair.reduce(), np.float32) / 255)

    add_light(fx, 1170, 590, 300, (0.4, 0.85, 0.9), 0.55)
    add_light(fx, 725, 690, 200, (1.0, 0.62, 0.3), 0.42)
    rgb = rgb + upscale(fx) * 0.85
    rgb = zoom_rgb(rgb, lerp(1.16, 1.0, ease_io(p)), 1000, 600)
    return finish(rgb, frame, grain_amt=0.055, vignette=0.85, weave=0.8, ca=0.9,
                  exposure=1.0, lift=(0.008, 0.010, 0.012))


# --------------------------------------------------- s17 the hand leaves

def shot_s17_hand_leaves(t, dur, frame):
    # the hand lifts off the keyboard and leaves; the cursor keeps going by itself
    leave = smooth((t - 0.5) / 1.5)
    dim = 1 - 0.45 * smooth((t - 1.4) / 1.6)
    buf = new_bg((0.006, 0.009, 0.012))
    add_light(buf, 960, 420, 760, (0.14, 0.30, 0.34), 0.55 * dim)
    add_light(buf, 960, 900, 520, (0.10, 0.22, 0.26), 0.35 * dim)
    rgb = upscale(buf)

    # the screen fills the upper frame; keyboard at the bottom
    scr = Layer()
    n_rows = 11
    for i in range(n_rows):
        row = i + int(t * 5.0)
        rr = Rng(2000 + row)
        ww = 820 * rr.uniform(0.25, 0.95)
        scr.rect(520, 240 + i * 42, 520 + ww, 240 + i * 42 + 18, (150, 236, 236, 215))
    # the cursor travels on its own
    rows = int(t * 5.0)
    cy = 240 + min(n_rows - 1, 4 + int(t * 1.6)) * 42
    cxx = 520 + 820 * Rng(2000 + rows + 3).uniform(0.3, 0.9) + 16
    cxx = min(1380, cxx)
    if (math.floor(t * 4) % 2) == 0:
        scr.rect(cxx, cy - 2, cxx + 24, cy + 22, (226, 255, 250, 255))
    rgb = rgb + np.asarray(scr.reduce(), np.float32)[..., :3] / 255 * 1.15

    keys = Layer()
    keys.poly([(140, 860), (1780, 860), (1880, 1060), (40, 1060)], (20, 22, 26, 255))
    for i in range(13):
        x = 190 + i * 120
        keys.poly([(x, 780), (x + 100, 780), (x + 110, 828), (x - 10, 828)], (32, 34, 40, 255))
        keys.poly([(x - 10, 828), (x + 110, 828), (x + 114, 862), (x - 14, 862)], (22, 24, 28, 255))
    rgb = over(rgb, lit(keys, light=(0, -0.8, 0.6), ambient=0.14, diffuse=1.0, sigma=4, spec=0.5,
                        rim=0.9, rim_color=(0.5, 0.8, 0.95)))

    # one hand rests, then lifts away to the lower right
    hand = Layer()
    hx = 760 + 620 * leave
    hy = 600 + 420 * leave
    hand.capsule((hx - 250, hy - 330), (hx, hy), 44, 78, (24, 18, 14, 255))
    hand.ellipse(hx, hy, 112, 92, (24, 18, 14, 255), rot=0.15)
    for i in range(4):
        b = (hx - 70 + i * 54, hy + 70)
        tip = (b[0] + 8, b[1] + 74)
        hand.capsule(b, tip, 19, 14, (24, 18, 14, 255))
        hand.circle(tip[0], tip[1], 14, (24, 18, 14, 255))
    hand.capsule((hx - 96, hy + 20), (hx - 150, hy + 80), 22, 17, (24, 18, 14, 255))
    hi = hand.reduce()
    cool = shade(hi, light=(0.1, -0.8, 0.55), point=(960, 400, 900), ambient=0.05, diffuse=1.4,
                 sigma=12, spec=0.4, rim=1.5, rim_color=(0.55, 0.85, 0.95))
    rgb = over(rgb, cool)

    fx = np.zeros_like(buf)
    add_light(fx, 960, 440, 520, (0.3, 0.7, 0.75), 0.35 * dim)
    add_sprite(fx, cxx + 12, cy + 10, 4.0, (0.7, 1.0, 1.0), 1.2 * dim)
    rgb = rgb + upscale(fx) * 0.85
    rgb = zoom_rgb(rgb, lerp(1.0, 1.05, ease_io(t / dur)), 960, 520)
    rgb = rgb * dim
    return finish(rgb, frame, grain_amt=0.055, vignette=0.85, weave=0.8, ca=1.0,
                  exposure=1.0, lift=(0.008, 0.010, 0.012))


# ------------------------------------------------------------ s18 six questions

def shot_s18_questions(t, dur, frame):
    qs = TEXT["questions"]
    buf = new_bg((0.003, 0.003, 0.004))
    add_light(buf, W / 2, H / 2, 700, (0.12, 0.08, 0.05), 0.16)
    rgb = upscale(buf)

    hold = 3.3
    fade_first = smooth((t - hold) / 0.9)
    last_in = smooth((t - hold - 0.1) / 1.1)
    out = smooth((t - (dur - 1.0)) / 1.0)

    lay = Layer()
    f = font(L.SERIF, 46)
    fn = font(L.SERIF_LIGHT, 22)
    ys = [H / 2 - 190 + i * 76 for i in range(6)]
    for i, q in enumerate(qs[:5]):
        a = (1 - fade_first) * smooth((t - 0.15 - i * 0.09) / 0.5)
        if a <= 0.003:
            continue
        w = f.getlength(q) + 3 * (len(q) - 1)
        x = W / 2 - (w + 58) / 2
        lay.text(x, ys[i], f"{i + 1:02d}", fn, (255, 179, 71, int(170 * a)), anchor="ls")
        lay.text(x + 58, ys[i], q, f, (232, 220, 198, int(240 * a)), anchor="ls", spacing=3)

    a6 = smooth((t - 0.15 - 5 * 0.09) / 0.5) * (1 - out)
    if a6 > 0.003:
        fs = int(round(lerp(46, 64, last_in)))
        f6 = font(L.SERIF, fs)
        sp = lerp(3, 6, last_in)
        q = qs[5]
        w = f6.getlength(q) + sp * (len(q) - 1)
        y = lerp(ys[5], H / 2 + 22, last_in)
        x = W / 2 - (w + 58) / 2
        lay.text(x, y, "06", fn, (255, 179, 71, int(190 * a6)), anchor="ls")
        lay.text(x + 58, y, q, f6, (242, 231, 210, int(252 * a6)), anchor="ls", spacing=sp)
        run = smooth((t - hold - 1.2) / 1.6)
        if run > 0:
            lay.line([(W / 2 - w / 2, y + 38), (W / 2 - w / 2 + w * run, y + 38)],
                     (255, 179, 71, int(85 * (1 - out))), width=1.2)
    rgb = put(rgb, lay.reduce())
    return finish(rgb, frame, grain_amt=0.028, vignette=0.9, exposure=1.0, ca=0.0, weave=0.0)
