"""2.5D drawing, lighting and film-finishing used by the prologue.

Everything is procedural: shapes are drawn as flat silhouettes with PIL at a
supersampled resolution, then lit from the silhouette's own blurred alpha as a
height field.  That gives soft, embossed volume without a 3D renderer.

Coordinates are logical 1920x1080.  The picture area is 1920x804 (2.39:1)
centred in the frame; the bars are added at the very end.
"""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy.ndimage import gaussian_filter

W, H = 1920, 1080
PW, PH = 1920, 804
PY = (H - PH) // 2
S = 2  # supersampling for crisp geometry

SERIF = "/usr/share/fonts/noto-cjk/NotoSerifCJK-Regular.ttc"
SERIF_LIGHT = "/usr/share/fonts/noto-cjk/NotoSerifCJK-Light.ttc"
SERIF_MED = "/usr/share/fonts/noto-cjk/NotoSerifCJK-Medium.ttc"
SANS = "/usr/share/fonts/noto-cjk/NotoSansCJK-Regular.ttc"
MONO = str(Path(__file__).resolve().parents[3] / "v2-joins/assets/fonts/jetbrains-mono/JetBrainsMono.ttf")

_font_cache: dict[tuple[str, int, int], ImageFont.FreeTypeFont] = {}


def font(path: str, size: int, index: int = 2) -> ImageFont.FreeTypeFont:
    key = (path, size, index)
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(path, size, index=index)
    return _font_cache[key]


# ---------------------------------------------------------------- math helpers

def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def lerp(a, b, t):
    return a + (b - a) * t


def smooth(t):
    t = clamp(t)
    return t * t * (3 - 2 * t)


def ease_io(t):
    t = clamp(t)
    return 0.5 - 0.5 * math.cos(math.pi * t)


def pulse(t, start, attack, hold, release):
    """0..1 envelope: attack, hold, release, all in seconds."""
    x = t - start
    if x < 0:
        return 0.0
    if x < attack:
        return smooth(x / attack) if attack else 1.0
    if x < attack + hold:
        return 1.0
    if x < attack + hold + release:
        return 1.0 - smooth((x - attack - hold) / release)
    return 0.0


def hash01(*args, seed=0):
    h = seed
    for a in args:
        h = (h * 374761393 + int(a * 1000) * 668265263) & 0xFFFFFFFF
        h = (h ^ (h >> 13)) * 1274126177 & 0xFFFFFFFF
    return ((h ^ (h >> 16)) & 0xFFFFFF) / 0xFFFFFF


class Rng:
    def __init__(self, seed):
        self.s = seed & 0xFFFFFFFF

    def next(self):
        self.s = (self.s * 1664525 + 1013904223) & 0xFFFFFFFF
        return self.s / 0xFFFFFFFF

    def uniform(self, a, b):
        return a + (b - a) * self.next()

    def choice(self, seq):
        return seq[min(len(seq) - 1, int(self.next() * len(seq)))]


# ---------------------------------------------------------------- 2D primitives

def _hull(points):
    pts = sorted(set((round(x, 3), round(y, 3)) for x, y in points))
    if len(pts) <= 2:
        return pts
    lower, upper = [], []
    for p in pts:
        while len(lower) >= 2 and ((lower[-1][0] - lower[-2][0]) * (p[1] - lower[-2][1])
                                   - (lower[-1][1] - lower[-2][1]) * (p[0] - lower[-2][0])) <= 0:
            lower.pop()
        lower.append(p)
    for p in reversed(pts):
        while len(upper) >= 2 and ((upper[-1][0] - upper[-2][0]) * (p[1] - upper[-2][1])
                                   - (upper[-1][1] - upper[-2][1]) * (p[0] - upper[-2][0])) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def limb_pts(p0, p1, r0, r1, n=10):
    """Polygon of a tapered capsule from p0 (r0) to p1 (r1)."""
    x0, y0 = p0
    x1, y1 = p1
    dx, dy = x1 - x0, y1 - y0
    d = math.hypot(dx, dy) or 1e-6
    nx, ny = -dy / d, dx / d
    pts = []
    for i in range(n + 1):
        a = math.pi * i / n
        pts.append((x0 + nx * r0 * math.cos(a) + dx / d * r0 * math.sin(a) * 0.0,
                    y0 + ny * r0 * math.cos(a)))
    # simple two-circle hull; arcs sampled around each centre
    pts = []
    for i in range(n + 1):
        a = math.pi * i / n
        pts.append((x0 + nx * r0 * math.cos(a), y0 + ny * r0 * math.cos(a)))
        pts.append((x1 + nx * r1 * math.cos(a), y1 + ny * r1 * math.cos(a)))
    return _hull(pts)


def bezier(p0, p1, p2, p3, n=24):
    out = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        out.append((u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0],
                    u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1]))
    return out


def catenary(p0, p1, sag, n=24):
    out = []
    for i in range(n + 1):
        t = i / n
        x = lerp(p0[0], p1[0], t)
        y = lerp(p0[1], p1[1], t) + sag * (1 - (2 * t - 1) ** 2)
        out.append((x, y))
    return out


def _c(fill):
    if isinstance(fill, tuple):
        return tuple(int(round(v)) for v in fill)
    return int(round(fill))


class Layer:
    """A supersampled RGBA layer in logical 1920x1080 space."""

    def __init__(self, w=W, h=H, s=S):
        self.s = s
        self.img = Image.new("RGBA", (w * s, h * s), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.img)

    # -- primitives -------------------------------------------------------
    def poly(self, pts, fill):
        self.d.polygon([(x * self.s, y * self.s) for x, y in pts], fill=_c(fill))

    def rect(self, x0, y0, x1, y1, fill):
        self.d.rectangle([x0 * self.s, y0 * self.s, x1 * self.s, y1 * self.s], fill=_c(fill))

    def ellipse(self, cx, cy, rx, ry, fill, rot=0.0):
        if rot == 0:
            self.d.ellipse([(cx - rx) * self.s, (cy - ry) * self.s,
                            (cx + rx) * self.s, (cy + ry) * self.s], fill=_c(fill))
        else:
            self.poly(ellipse_pts(cx, cy, rx, ry, rot), fill)

    def circle(self, cx, cy, r, fill):
        self.ellipse(cx, cy, r, r, fill)

    def line(self, pts, fill, width=1.0):
        self.d.line([(x * self.s, y * self.s) for x, y in pts],
                    fill=_c(fill), width=max(1, int(width * self.s)), joint="curve")

    def capsule(self, p0, p1, r0, r1, fill, n=10):
        self.poly(limb_pts(p0, p1, r0, r1, n), fill)

    def ribbon(self, pts, widths, fill):
        left, right = [], []
        n = len(pts)
        for i, (x, y) in enumerate(pts):
            if i == 0:
                dx, dy = pts[1][0] - x, pts[1][1] - y
            elif i == n - 1:
                dx, dy = x - pts[-2][0], y - pts[-2][1]
            else:
                dx, dy = pts[i + 1][0] - pts[i - 1][0], pts[i + 1][1] - pts[i - 1][1]
            d = math.hypot(dx, dy) or 1e-6
            nx, ny = -dy / d, dx / d
            w = widths[i] if hasattr(widths, "__len__") else widths
            left.append((x + nx * w, y + ny * w))
            right.append((x - nx * w, y - ny * w))
        self.poly(left + right[::-1], fill)

    def text(self, x, y, s, f, fill, anchor="mm", spacing=0):
        fill = _c(fill)
        if spacing:
            # manual tracking: draw glyph by glyph
            widths = [f.getlength(ch) for ch in s]
            total = sum(widths) + spacing * (len(s) - 1)
            if anchor[0] == "m":
                x -= total / 2
            elif anchor[0] == "r":
                x -= total
            for ch, w in zip(s, widths):
                self.d.text((x * self.s, y * self.s), ch, font=f, fill=fill, anchor="l" + anchor[1])
                x += w + spacing
        else:
            self.d.text((x * self.s, y * self.s), s, font=f, fill=fill, anchor=anchor)

    def mask(self):
        return self.img.getchannel("A")

    def blur(self, radius):
        self.img = self.img.filter(ImageFilter.GaussianBlur(radius * self.s))
        self.d = ImageDraw.Draw(self.img)
        return self

    def offset(self, dx, dy):
        out = Image.new("RGBA", self.img.size, (0, 0, 0, 0))
        out.paste(self.img, (int(dx * self.s), int(dy * self.s)))
        self.img = out
        self.d = ImageDraw.Draw(self.img)
        return self

    def reduce(self):
        return self.img.reduce(self.s)

    def alpha(self):
        a = np.asarray(self.reduce().getchannel("A"), dtype=np.float32) / 255.0
        return a


def ellipse_pts(cx, cy, rx, ry, rot=0.0, n=40):
    out = []
    c, s = math.cos(rot), math.sin(rot)
    for i in range(n):
        a = 2 * math.pi * i / n
        x, y = rx * math.cos(a), ry * math.sin(a)
        out.append((cx + x * c - y * s, cy + x * s + y * c))
    return out


# ---------------------------------------------------------------- lighting

def shade(rgba: Image.Image, light=(-0.55, 0.62, 0.56), sigma=7.0, ambient=0.26,
          diffuse=1.05, spec=0.35, spec_power=18.0, rim=0.0, rim_color=(1, 1, 1),
          height=1.0, tint=None, point=None, point_gamma=1.0, gradient=1.0):
    """Light a flat silhouette using its blurred alpha as a height field.

    rgba: 1920x1080 RGBA image (after .reduce()).
    light: direction towards the light, image coords (y down).
    point: optional (x, y, radius) of a local light; falls off with distance.
    Returns RGBA float32 array 0..1 with soft volume shading.
    """
    arr = np.asarray(rgba, dtype=np.float32) / 255.0
    rgb = arr[..., :3]
    a = arr[..., 3]
    if tint is not None:
        rgb = rgb * np.asarray(tint, dtype=np.float32)
    lw, lh = W // 2, H // 2
    small = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).resize((lw, lh), Image.BILINEAR),
                       dtype=np.float32) / 255.0
    h = gaussian_filter(small, sigma * 0.5) * height
    gy, gx = np.gradient(h)
    nx, ny, nz = -gx * 3.2 * gradient, -gy * 3.2 * gradient, np.ones_like(gx)
    ln = np.sqrt(nx * nx + ny * ny + nz * nz)
    nx, ny, nz = nx / ln, ny / ln, nz / ln
    lx, ly, lz = light
    ll = math.sqrt(lx * lx + ly * ly + lz * lz)
    lx, ly, lz = lx / ll, ly / ll, lz / ll
    lam = np.clip(nx * lx + ny * ly + nz * lz, 0, 1)
    lam = lam ** 0.9
    sp = np.clip(nx * lx + ny * ly + nz * lz, 0, 1) ** spec_power
    field = 1.0
    if point is not None:
        px, py, pr = point
        ys = (np.arange(lh) + 0.5) * (H / lh)
        xs = (np.arange(lw) + 0.5) * (W / lw)
        d2 = ((xs[None, :] - px) ** 2 + (ys[:, None] - py) ** 2) / (pr * pr)
        field = (1.0 / (1.0 + d2)) ** point_gamma
        shade_small = ambient + diffuse * lam * field
    else:
        shade_small = ambient + diffuse * lam
    shade_img = np.asarray(Image.fromarray((np.clip(shade_small, 0, 3) * 85).astype(np.uint8))
                           .resize((W, H), Image.BILINEAR), dtype=np.float32) / 85.0
    spec_img = np.asarray(Image.fromarray((np.clip(sp * spec, 0, 1) * 255).astype(np.uint8))
                          .resize((W, H), Image.BILINEAR), dtype=np.float32) / 255.0
    if point is not None:
        spec_img = spec_img * np.asarray(Image.fromarray(
            (np.clip(field, 0, 1) * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR),
            dtype=np.float32) / 255.0
    out_rgb = rgb * shade_img[..., None] + spec_img[..., None] * np.asarray(rim_color, np.float32)
    if rim:
        # rim only where the silhouette edge faces the light
        gmag = np.sqrt(gx * gx + gy * gy) * gradient * 3.2
        facing = np.clip(lam, 0, 1) ** 0.7
        edge = np.clip(gmag * 0.6, 0, 1) * facing
        edge_img = np.asarray(Image.fromarray((edge * 255).astype(np.uint8))
                              .resize((W, H), Image.BILINEAR), dtype=np.float32) / 255.0
        out_rgb = out_rgb + edge_img[..., None] * rim * np.asarray(rim_color, np.float32)
    out = np.dstack([np.clip(out_rgb, 0, 4), a])
    return out


def over(dst: np.ndarray, src: np.ndarray):
    """Alpha-over src (RGBA float) onto dst (RGB float)."""
    a = src[..., 3:4]
    dst = dst * (1 - a) + src[..., :3]
    return dst


def add_light(buf: np.ndarray, x, y, radius, color, power=1.0, aspect=1.0):
    """Additive radial light on a low-res float RGB buffer (H/4 x W/4)."""
    h, w = buf.shape[:2]
    sx, sy = w / W, h / H
    cx, cy = x * sx, y * sy
    r = radius * sx
    x0, x1 = max(0, int(cx - r)), min(w, int(cx + r) + 1)
    y0, y1 = max(0, int(cy - r / aspect)), min(h, int(cy + r / aspect) + 1)
    if x0 >= x1 or y0 >= y1:
        return
    xs = (np.arange(x0, x1) - cx) / r
    ys = (np.arange(y0, y1) - cy) / (r / aspect)
    d = np.sqrt(xs[None, :] ** 2 + ys[:, None] ** 2)
    fall = np.clip(1 - d, 0, 1) ** 2.2
    buf[y0:y1, x0:x1] += fall[..., None] * np.asarray(color, np.float32) * power


def add_sprite(buf: np.ndarray, x, y, size, color, power=1.0, streak=0.0):
    """A tiny point of light: hot core + soft halo."""
    h, w = buf.shape[:2]
    sx, sy = w / W, h / H
    cx, cy = x * sx, y * sy
    r = max(1.2, size * sx)
    x0, x1 = max(0, int(cx - r * 3)), min(w, int(cx + r * 3) + 2)
    y0, y1 = max(0, int(cy - r * 3)), min(h, int(cy + r * 3) + 2)
    if x0 >= x1 or y0 >= y1:
        return
    xs = (np.arange(x0, x1) - cx)
    ys = (np.arange(y0, y1) - cy)
    d = np.sqrt(xs[None, :] ** 2 + ys[:, None] ** 2)
    core = np.clip(1 - d / (r * 0.85), 0, 1) ** 1.6
    halo = np.clip(1 - d / (r * 3.2), 0, 1) ** 2.6
    c = np.asarray(color, np.float32)
    buf[y0:y1, x0:x1] += (core * 2.6 + halo * 0.9)[..., None] * c * power
    if streak:
        # anamorphic horizontal streak
        yy = int(cy)
        x0s, x1s = max(0, int(cx - r * 16)), min(w, int(cx + r * 16) + 2)
        xs = (np.arange(x0s, x1s) - cx) / (r * 16)
        fall = np.clip(1 - np.abs(xs), 0, 1) ** 3
        buf[max(0, yy - 1):yy + 1, x0s:x1s] += fall[None, :, None] * c * power * streak * 0.5


def upscale(buf: np.ndarray):
    """Bilinear upscale of a low-res float RGB buffer to 1920x1080."""
    out = np.empty((H, W, 3), np.float32)
    for c in range(3):
        im = Image.fromarray(np.ascontiguousarray(buf[..., c], dtype=np.float32))
        out[..., c] = np.asarray(im.resize((W, H), Image.BILINEAR), dtype=np.float32)
    return out


def bloom(rgb: np.ndarray, threshold=0.72, radius=18, strength=0.55):
    lum = rgb[..., 0] * 0.2126 + rgb[..., 1] * 0.7152 + rgb[..., 2] * 0.0722
    bright = np.clip(lum - threshold, 0, None)
    small = Image.fromarray((np.clip(bright, 0, 1) * 255).astype(np.uint8)).resize((W // 4, H // 4),
                                                                                  Image.BILINEAR)
    b = np.asarray(small.filter(ImageFilter.GaussianBlur(radius / 4)), dtype=np.float32) / 255
    b = np.asarray(Image.fromarray((b * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR),
                   dtype=np.float32) / 255
    return rgb + b[..., None] * np.array([1.0, 0.82, 0.62], np.float32) * strength


_GRAIN = None


def grain_fields(n=12, seed=121):
    global _GRAIN
    if _GRAIN is None:
        rng = np.random.default_rng(seed)
        _GRAIN = []
        for i in range(n):
            g = rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32)
            g = gaussian_filter(g, 0.6)
            g = np.asarray(Image.fromarray(((g * 0.5 + 0.5) * 255).clip(0, 255).astype(np.uint8))
                           .resize((W, H), Image.BILINEAR), dtype=np.float32) / 255 - 0.5
            _GRAIN.append(g)
    return _GRAIN


def finish(rgb, frame, grain_amt=0.045, vignette=0.55, exposure=1.0, bars=True,
           weave=0.0, flash=0.0, ca=0.7, lift=(0.012, 0.010, 0.008), grade=(1.0, 0.98, 0.94)):
    """Film-finishing: grade, bloom, vignette, grain, chromatic aberration, bars."""
    rgb = np.clip(rgb * exposure * np.asarray(grade, np.float32), 0, None)
    rgb = np.clip(rgb * 1.16 - 0.012, 0, None)
    rgb = np.power(rgb, 1.06)
    rgb = bloom(rgb, threshold=0.80, strength=0.36)
    # vignette
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dx = (xx - W / 2) / (W / 2)
    dy = (yy - H / 2) / (H / 2)
    r2 = dx * dx * 0.75 + dy * dy
    vig = np.clip(1 - vignette * r2, 0.18, 1.0)
    rgb = rgb * vig[..., None]
    # chromatic aberration: scale R and B very slightly
    if ca:
        r = rgb[..., 0]
        b = rgb[..., 2]
        rgb[..., 0] = np.roll(r, int(round(ca)), axis=1)
        rgb[..., 2] = np.roll(b, -int(round(ca)), axis=1)
    # grain
    g = grain_fields()[(frame * 7) % 12]
    rgb = rgb + g[..., None] * grain_amt * (0.6 + 0.8 * np.clip(rgb.mean(axis=2, keepdims=True), 0, 1))
    # lift shadows slightly towards warm brown
    rgb = rgb + np.asarray(lift, np.float32) * (1 - np.clip(rgb, 0, 1))
    if flash:
        rgb = rgb + flash * np.array([1.0, 0.92, 0.8], np.float32)
    if weave:
        im = Image.fromarray((np.clip(rgb, 0, 1) * 255).astype(np.uint8))
        ox = int(round(math.sin(frame * 0.31) * weave))
        oy = int(round(math.cos(frame * 0.23) * weave * 0.6))
        im = im.transform(im.size, Image.AFFINE, (1, 0, ox, 0, 1, oy), resample=Image.BILINEAR)
        rgb = np.asarray(im, dtype=np.float32) / 255
    rgb = np.clip(rgb, 0, 1)
    if bars:
        rgb[:PY] = 0
        rgb[PY + PH:] = 0
    return (rgb * 255 + 0.5).astype(np.uint8)


def downsample2x(img: Image.Image):
    return img.reduce(2)
