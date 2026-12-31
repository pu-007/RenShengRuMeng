"""Gauge to flywheel to spindle. The shared wheel plane is at z=0."""

import sys
from math import cos, pi, sin, tau
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage as s

s.setup(840, 1032)
face = s.mat("Enamel", "CDB993", 0, 0.55, (1, 1, 2))
walnut = s.mat("Oiled walnut", "9B5C34", 0.12, 0.46, (1, 15, 6))
yarn = s.mat("Flax", "E8D3A8", 0, 0.58, (2, 12, 8))
red = s.mat("Limit", "B13D17", 0.12, 0.43)
center = (2, 0, 0)
radius = 1.5
speed = 0.071


def rotor(spindle):
    wheel = s.obj("Spindle" if spindle else "Flywheel", center)
    if spindle:
        s.drum((0, 0, -0.28), 1.52, 0.36, walnut, wheel, 0.065, 128)
        for i in range(20):
            s.ring((0, 0, -0.074), 0.46 + i * 0.046, 0.022, yarn, wheel)
    else:
        for i in range(8):
            a = i * tau / 8
            spoke = s.box(
                (0.84 * cos(a), 0.84 * sin(a), -0.12),
                (1.26, 0.17, 0.19),
                s.iron,
                wheel,
                0.05,
            )
            spoke.rotation_euler.z = a
    s.ring((0, 0, -0.1), radius, 0.135, s.iron, wheel)
    s.ring((0, 0, 0.025), radius, 0.037, s.brass, wheel)
    s.drum((0, 0, 0), 0.39, 0.47, s.brass, wheel, 0.045)
    s.drum((0, 0, 0.27), 0.24, 0.12, s.iron, wheel, 0.02, 6)
    for j in range(12):
        a = j * tau / 12
        s.drum(
            (1.37 * cos(a), 1.37 * sin(a), 0.006),
            0.043,
            0.065,
            s.brass,
            wheel,
            0.007,
            6,
        )
    return wheel


s.shot(840, "Steam · pressure gauge", 0, 0.85)
s.studio()
s.box((0, 0, -3), (18, 10, 0.5), s.black, b=0.12)
s.drum((2, 0, -1.4), 0.19, 2.5, s.iron, b=0.02)
for y in (-1.66, 1.66):
    s.drum((2, y, -2), 0.23, 6.5, s.iron, b=0.03).rotation_euler.y = pi / 2
    for x in (0.8, 2.8, 4.55):
        s.drum((x, y, -2), 0.29, 0.19, s.brass, b=0.025).rotation_euler.y = pi / 2
s.drum((-2, -0.1, -1.65), 2.43, 1.7, s.iron, b=0.15, n=128)
for r in (2.04, 2.28):
    s.ring((-2, -0.1, -0.81), r, 0.05, s.brass)
for j in range(48):
    a = j * tau / 48
    s.drum(
        (-2 + 2.16 * cos(a), -0.1 + 2.16 * sin(a), -0.78),
        0.062,
        0.08,
        s.iron,
        b=0.016,
        n=8,
    )
for x in (-4.7, -0.43, 0.1, 3.95):
    s.drum((x, 0, -1.23), 0.17, 8, s.brass, b=0.03).rotation_euler.x = pi / 2
    for y in (-1.74, 1.65):
        s.drum((x, y, -1.23), 0.23, 0.18, s.iron, b=0.02).rotation_euler.x = pi / 2
s.group("Porcelain and needle")
gauge = s.obj("Bourdon dial", (-2, 0.18, 0))
s.drum((0, 0, -0.39), 1.31, 0.87, s.brass, gauge, 0.11, 128)
s.drum((0, 0, 0.05), 1.15, 0.06, face, gauge, 0.02, 128)
s.ring((0, 0, 0.1), 1.13, 0.047, s.black, gauge)
s.ring((0, 0, 0.085), 0.76, 0.008, s.iron, gauge)
for j in range(7):
    angle = 1.2 * pi - 1.4 * pi * j / 6
    s.drum(
        (0.67 * cos(angle), 0.67 * sin(angle), 0.087),
        0.028,
        0.012,
        s.black,
        gauge,
        n=16,
    )
for j in range(8):
    angle = tau * j / 8
    bolt = (1.205 * cos(angle), 1.205 * sin(angle), 0.046)
    s.drum(bolt, 0.044, 0.033, s.iron, gauge, 0.005, 16)
    s.box(
        (*bolt[:2], 0.064), (0.069, 0.011, 0.005), s.black, gauge
    ).rotation_euler.z = angle
for j in range(61):
    angle = 1.2 * pi - 1.4 * pi * j / 60
    length = 0.2 if j % 5 == 0 else 0.09
    mark = s.box(
        ((1.06 - length / 2) * cos(angle), (1.06 - length / 2) * sin(angle), 0.09),
        (length, 0.026 if j % 5 == 0 else 0.012, 0.01),
        red if j > 48 else s.black,
        gauge,
    )
    mark.rotation_euler.z = angle
needle = s.obj("Pivot", (0, 0, 0.14), gauge)
s.box((0.32, 0, 0), (1.09, 0.046, 0.036), s.black, needle, 0.014)
s.drum((0, 0, 0.05), 0.13, 0.1, s.brass, needle, 0.025)
s.drum((-0.22, 0, 0), 0.084, 0.04, s.black, needle)
s.group("Steam · rotation")
wheel = rotor(False)
point = s.Pilot()
for f in range(840, 936):
    t = s.ease((f - 840) / 87)
    angle = pi * (0.82 - 0.7 * s.ease((f - 840) / 57))
    phase = (935 - f) * speed
    s.key(needle, f, rotation_euler=(0, 0, angle))
    s.key(wheel, f, rotation_euler=(0, 0, phase))
    tip = (-2 + 0.86 * cos(angle), 0.18 + 0.86 * sin(angle), 0.19)
    # Frame 839 ends at (1200,360), 14 px. Offset by the actual tip depth.
    width = 2.5 + 5.9 * t
    opening = 2.5 * (1 - 0.19 / 12) / 1920
    s.camera(
        f,
        (tip[0] - 240 * opening) * (1 - t) + 2 * t,
        (tip[1] - 180 * opening) * (1 - t),
        width=width,
        focus=0.19 * (1 - t),
    )
    rim = (2 - radius * sin(phase), radius * cos(phase), 0.09)
    transfer = s.ease((f - 889) / 26)
    pos = tuple(a + (b - a) * transfer for a, b in zip(tip, rim))
    point.move(f, pos, 14 * s.pixel(pos[2]))

s.shot(936, "Thread · horizontal tracking", 24, 0.85)
s.studio()
s.box((6, 0, -3), (21, 10, 0.5), s.black)
s.light((10, 2, 4), 390, "FFE6B8", 5, (9, 1, 0))
s.light((11, -1, 2), 160, "92DFF9", 3, (8, 1, 0))
spindle = rotor(True)
s.group("Reed and thread")
for x in (-1, 0, 1, 5, 6, 7, 8, 10, 11, 12):
    s.box((x, 0, -1.6), (0.22, 6, 0.29), walnut, b=0.055)
    for y in (-1.8, 1.8):
        s.drum((x, y, -1.42), 0.065, 0.12, s.brass, n=6)
for j in range(-34, 21):
    y = radius + j * 0.12
    if j == 0:
        continue
    s.wire([(-4, y, -0.96), (2, y, -0.6), (4.1, y, 0.09), (13, y, 0.09)], 0.009, yarn)
s.wire([(2, radius, 0.09), (13, radius, 0.09)], 0.019, s.gold)
point = s.Pilot()
for f in range(936, 1032):
    t = s.ease((f - 936) / 95)
    s.key(spindle, f, rotation_euler=(0, 0, -speed * (f - 935)))
    width = 8.4 - 2.4 * t
    s.camera(
        f,
        2 + 7 * t,
        (radius - 108 * 6 * (1 - 0.09 / 12) / 1920) * t,
        width=width,
        focus=0.09 * t,
    )
    point.move(
        f, (2 + 7 * t + 249.6 * s.pixel(0.09) * t, radius, 0.09), 14 * s.pixel(0.09)
    )

s.save(__file__, 876)
