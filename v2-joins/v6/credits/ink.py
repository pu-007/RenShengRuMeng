"""Two ascending lines of running script, timed to the last eight seconds."""

import sys
from functools import cache
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.spatial import cKDTree
from assets import ROOT, font

sys.path.insert(0, str(ROOT))
from v3.credits.brush import LINES

# First contact and lift, centre of the character, em size and wrist angle.
WRITING = [
    ("人", 480, 490, 219, 165, 129, -4),
    ("生", 489, 501, 335, 168, 135, 2),
    ("如", 500, 514, 454, 160, 128, -2),
    ("梦", 512, 530, 565, 158, 144, 4),
    ("一", 541, 547, 348, 272, 123, -5),
    ("尊", 546, 564, 457, 271, 132, 2),
    ("还", 563, 574, 564, 275, 125, -5),
    ("酹", 573, 593, 668, 270, 129, 2),
    ("江", 592, 604, 774, 266, 128, 0),
    ("月", 603, 616, 870, 259, 139, 4),
]


@cache
def bristles(char):
    # Reuse the hand-marked stroke coordinates, but lay each trace as a curved
    # pressure wave. The tip accelerates out of the bend before lifting.
    mask = Image.new("L", (480, 480))
    ImageDraw.Draw(mask).text((240, 372), char, font=font(400, "ink"), fill=255, anchor="ms")
    dots = []
    tick = 0
    for stroke in LINES[char]:
        points = np.fromstring(stroke, sep=" ").reshape(-1, 2) * 2
        distances = np.linalg.norm(np.diff(points, axis=0), axis=1)
        length = distances.sum()
        s = 0
        for a, b, dist in zip(points, points[1:], distances):
            dx, dy = (b - a) / dist
            for step in range(round(dist)):
                u = step / dist
                along = (s + step) / length
                pressure = (0.56 + 0.42 * np.sin(np.pi * along) ** 0.6) * (
                    0.92 + 0.08 * np.cos(6.28 * u)
                )
                dots.append([*(a + u * (b - a)), dx, dy, tick, pressure, along])
                tick += (1.08 + 0.32 * np.cos(6.28 * u)) * (1 - 0.51 * along)
            s += dist
        tick += 16
    data = np.array(dots)
    y, x = np.nonzero(mask)
    distance, index = cKDTree(data[:, :2]).query(np.column_stack([x, y]))
    cx, cy, dx, dy, t, p, u = data[index].T
    normal = (x - cx) * dy - (y - cy) * dx
    dry = np.sin(0.88 * normal + 0.006 * t) + 0.48 * np.sin(1.62 * normal + 0.018 * t)
    fibre = np.clip((dry - 0.54) * 2.3, 0, 1) * np.clip((u - 0.17) * 1.8, 0, 1)
    density = np.asarray(mask)[y, x] * (0.8 + 0.21 * p - 0.58 * fibre)
    arrival = (t + distance * (1.2 - p * 0.68) + normal * 0.19) / tick
    return y, x, density, arrival


@cache
def stamp(char, size, angle, progress):
    y, x, density, arrival = bristles(char)
    active = np.clip((progress - arrival + 0.023) / 0.052, 0, 1)
    opacity = density * active * (0.94 + 0.06 * np.exp(-abs(progress - arrival) * 11))
    ink = np.zeros((480, 480), dtype="uint8")
    ink[y, x] = np.clip(opacity, 0, 255)
    patch = Image.fromarray(ink).resize((size, size), Image.Resampling.LANCZOS)
    return patch.rotate(angle, resample=Image.Resampling.BICUBIC)


def poem(im, f):
    if f <= 480 or f >= 703:
        return
    alpha = Image.new("L", (880, 280))
    for char, a, b, x, y, em, angle in WRITING:
        if f <= a:
            break
        u = min(1, (f - a) / (b - a))
        patch = stamp(char, em, angle, u * (0.72 + 0.41 * u))
        alpha.paste(
            patch, (x - 130 - em // 2, y - 77 - em // 2), patch.point(lambda v: 255 if v else 0)
        )
    k = min(1, (703 - f) / 28)
    k = k * k * (3 - 2 * k)
    shadow = alpha.filter(ImageFilter.GaussianBlur(4)).point(lambda v: v * 0.95 * k)
    im.paste("#081226", (130, 79, 1010, 359), shadow)
    wash = Image.blend(alpha, alpha.filter(ImageFilter.GaussianBlur(1.3)), 0.30)
    im.paste("#fff2d4", (130, 77, 1010, 357), wash.point(lambda v: 0.81 * k * v))
