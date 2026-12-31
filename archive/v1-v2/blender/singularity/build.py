"""Montage and timeline inserts, addressed by absolute film frame."""

import sys
from math import cos, sin, tau
from pathlib import Path

folder = Path(__file__).resolve().parent
sys.path[:0] = [str(folder.parent), str(folder)]
import ring
import stage as s

s.setup(1494, 1950)
night = s.emit("Night glass", "071722", 1)
steel = s.mat("Brushed casing", "58717E", 0.64, 0.26)


def backdrop():
    s.box((0, 0, -5), (17, 10, 0.04), night)
    for x in range(-6, 7):
        s.box((x, 0, -4.7), (0.86, 9, 0.07), s.black, b=0.025)
        for y in (-2.8, -2.55, 2.55, 2.8):
            s.box((x, y, -4.62), (0.55, 0.04, 0.07), s.iron, b=0.01)


def pedestal(height):
    s.box((0, 0, height - 0.08), (5.2, 3.7, 0.24), s.black, b=0.12)
    s.box((0, 0, height + 0.055), (4.75, 3.2, 0.055), s.brass, b=0.025)
    for x in (-2.1, 2.1):
        for y in (-1.18, 1.18):
            s.drum((x, y, height + 0.12), 0.125, 0.1, s.black, b=0.025)


s.shot(1494, "Terminal cell to wireframe", 0)
s.studio()
s.box((0, 0, -4), (19, 12, 0.1), s.black)
for i in range(-12, 13):
    s.wire([(i * 0.56, -5, -3.9), (i * 0.56, 5, -3.9)], 0.006, s.iron)
    s.wire([(-9, i * 0.56, -3.9), (9, i * 0.56, -3.9)], 0.006, s.iron)
cell = s.obj("Cell")
s.box((0, 0, 0), (1.94,) * 3, s.black, cell, 0.06)
for i in (-1, 1):
    for j in (-1, 1):
        for axis in range(3):
            ends = []
            for k in (-1, 1):
                p = [i, j]
                p.insert(axis, k)
                ends.append(p)
            s.wire(ends, 0.017, s.teal, cell)
point = s.Pilot()
for f in range(1494, 1590):
    t = (f - 1494) / 95
    turn = s.ease(t)
    flatten = s.ease((f - 1561) / 28)
    size = 0.24 * 12 / 12.24 * (1 - turn) + 1.18 * turn
    s.key(
        cell,
        f,
        scale=(
            size + 2.32 * flatten,
            size + 0.52 * flatten,
            size * (1 - 0.97 * flatten),
        ),
        rotation_euler=(
            turn * 0.57 * (1 - flatten),
            turn * 1.35 * (1 - flatten),
            -turn * 0.37 * (1 - flatten),
        ),
    )
    # Cross behind the opaque faces, then emerge beside the connection grid.
    phase = t * tau
    point.project(
        f,
        1008 + 452 * sin(phase) * (1 - flatten) - 710 * flatten,
        588 - 190 * sin(phase * 0.5) - 48 * flatten,
        14,
        2.4 * cos(phase),
    )

s.shot(1590, "Neural lattice", 20, 0.65)
s.studio()
backdrop()
node = s.mat("Neural nodes", "398190", 0.42, 0.25)


def position(col, row):
    return (-3.5 + col, -1.7 + row * 0.85, 0.28 * sin(col + row))


for col in range(8):
    for row in range(5):
        start = position(col, row)
        bead = s.ball(start, 0.09, node, n=24)
        s.ring(start, 0.109, 0.006, s.teal, n=32)
        s.key(bead, 1590 + col * 12, scale=(0.55,) * 3)
        s.key(bead, 1595 + col * 12, scale=(1,) * 3)
        if col == 7:
            continue
        for target in dict.fromkeys((row, (row + col + 1) % 5)):
            end = position(col + 1, target)
            link = s.wire(
                [(0, 0, 0), tuple(b - a for a, b in zip(start, end))],
                0.009,
                s.teal if target == row else s.brass,
            )
            link.location = s.world(start)
            s.key(link, 1597 + col * 12, scale=(0.001,) * 3)
            s.key(link, 1609 + col * 12, scale=(1,) * 3)
point = s.Pilot()
for f in range(1590, 1686):
    t = (f - 1590) / 95
    s.camera(f, t - 0.5, 0, 11, 9, 0)
    progress = min(7, (f - 1590) / 12)
    point.move(f, (-3.5 + progress, 0, 0.28 * sin(2 + progress) + 0.12), 0.085)

s.shot(1686, "Turning torso", 40, 0.9)
s.studio()
backdrop()
body = s.obj("Shoulder pivot")
s.box((0, 0, -0.37), (3.52, 3.32, 1.05), steel, body, 0.33)
s.box((0, 1.85, -0.31), (1.24, 0.87, 0.91), s.black, body, 0.13)
s.box((0, 2.55, -0.09), (2.23, 1.21, 1.16), steel, body, 0.23)
s.box((0, 2.51, 0.52), (1.79, 0.55, 0.17), s.black, body, 0.075)
for y in (-1.46, -1.35, 1.33, 1.44):
    s.box((0, y, 0.158), (1.75, 0.042, 0.05), s.black, body, 0.014)
for side in (-1, 1):
    s.box((side * 0.47, 2.43, 0.62), (0.45, 0.045, 0.045), s.teal, body, 0.018)
    s.drum((2 * side, 0.83, -0.33), 0.66, 0.94, s.iron, body, 0.14)
    for r, m in ((0.47, s.black), (0.36, s.brass), (0.25, s.iron)):
        s.ring((2 * side, 0.83, 0.15), r, 0.037, m, body)
    s.drum((2 * side, 0.83, 0.18), 0.2, 0.08, s.black, body, 0.022, 6)
    for i in range(6):
        s.box(
            (side * 2.38, -0.19 - i * 0.16, 0.11),
            (0.53, 0.056, 0.13),
            steel,
            body,
            0.025,
        )
    for y in (-1.22, 1.22):
        s.drum((side * 1.39, y, 0.18), 0.074, 0.056, s.black, body, 0.013, 6)
    s.box((2.37 * side, -0.66, -0.36), (0.84, 2.26, 0.9), s.black, body, 0.21)
    for y in (-1, -0.7, -0.4):
        s.box((1.4 * side, y, 0.18), (0.38, 0.08, 0.08), s.brass, body, 0.025)
s.drum((0, 0, 0.18), 1.13, 0.19, s.black, body, 0.035)
for r, m in [(1.11, s.brass), (0.93, s.teal), (0.74, s.iron), (0.62, s.brass)]:
    s.ring((0, 0, 0.36), r, 0.045, m, body)
for i in range(24):
    a = tau * i / 24
    s.box(
        (0.84 * cos(a), 0.84 * sin(a), 0.32), (0.11, 0.03, 0.06), s.brass, body
    ).rotation_euler.z = a
lens = s.mat("Chest window", "64BBCF", 0.1, 0.18)
lens.surface_render_method = "BLENDED"
lens.node_tree.nodes.get("Principled BSDF").inputs["Alpha"].default_value = 0.085
s.drum((0, 0, 0.49), 0.95, 0.05, lens, body)
point = s.Pilot(body)
for f in range(1686, 1800):
    t = s.ease((f - 1686) / 113)
    s.camera(f, y=0.94 * (1 - t), width=8.4 - 2.4 * t, focus=0.36)
    s.key(body, f, rotation_euler=(0, -0.59 * (1 - t), 0))
    pulse = max(0, 1 - abs(f - 1740) / 21)
    point.move(
        f,
        (
            2.69 * (1 - s.ease((f - 1686) / 54)),
            0.94 * (1 - s.ease((f - 1686) / 54)),
            0.38 + 0.51 * (1 - s.ease((f - 1686) / 54)),
        ),
        0.081 + 0.11 * pulse,
    )

s.shot(1800, "Object stage", 60, 0.82)
s.studio()
backdrop()
s.box((0, 0, -0.85), (9, 6, 0.38), steel, b=0.08)
pedestal(-1.04)
for y in (-0.84, 0.84):
    s.box((0, y, -0.4), (8, 0.18, 0.32), s.black, b=0.05)
    s.box((0, y, -0.23), (8, 0.033, 0.02), s.brass)
for x in (-2.13, 2.13):
    for y in (-1.26, 1.26):
        s.drum((x, y, -0.51), 0.15, 0.4, s.black, b=0.016)
        s.drum((x, y, -0.28), 0.079, 0.06, s.iron, n=6)
slide = s.obj("Sample slide")
s.box((0, 0, -0.15), (3.74, 1.38, 0.17), s.black, slide, 0.06)
for i in range(-12, 13):
    s.box(
        (i * 0.117, 0, 0.03), (0.018, 0.4 if i % 5 else 0.9, 0.02), s.brass, slide
    ).rotation_euler.z = -0.47
for r, m in [(1.11, s.brass), (1.22, s.iron), (1.37, s.black), (1.48, s.iron)]:
    s.ring((0, 0, 0.36), r, 0.076, m)
for i in range(120):
    a = tau * i / 120
    s.box(
        (1.37 * cos(a), 1.37 * sin(a), 0.437),
        (0.12 if i % 5 == 0 else 0.06, 0.012, 0.01),
        s.brass,
    ).rotation_euler.z = a
point = s.Pilot()
for f in range(1800, 1875):
    slide_x = -3.6 * (1 - s.ease((f - 1800) / 52))
    s.key(slide, f, location=s.world((slide_x, 0, 0)))
    s.camera(f, width=6 - 2 * s.ease((f - 1854) / 21), focus=0.36)
    point.move(f, (0, 0, 0.38), 0.08)

s.shot(1875, "Eyepiece", 80, 0.5)
s.studio()
s.box((0, 0, -0.35), (9, 6, 0.15), s.black)
for i in range(-28, 29):
    s.box(
        (i * 0.106, 0, 0.03), (0.016, 3, 0.04), s.iron if i else s.brass, b=0.006
    ).rotation_euler.z = -0.47
for i in range(12):
    s.ring((0, 0, 0.36), 1.11 + 0.14 * i, 0.079, s.iron if i < 2 else s.black)
point = s.Pilot()
for f in range(1875, 1950):
    t = s.ease((f - 1875) / 74)
    s.camera(f, width=4 - 0.66 * t, focus=0.36 - 0.26 * t)
    point.project(f, 960 + 230.4 * t, 540 - 75.6 * t, 38 - 18 * t, 0.1)

# The empty time between inserts belongs to Remotion. Keep the default
# render range on the montage and address the ring using explicit -s/-e.
ring.build(range(7431, 7548))
s.save(__file__, 1740)
