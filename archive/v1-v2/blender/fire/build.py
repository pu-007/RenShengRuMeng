import sys
from math import cos, pi, sin, tau
from pathlib import Path
from random import Random

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage as s

rng = Random(750)
u = rng.uniform
s.setup(750, 840)
s.shot(750, "Char · macro", 0, 0.38)
cedar = s.mat("Split cedar", "99552C", 0, 0.72, (1, 30, 26))
bark = s.mat("Bark", "8F5233", 0, 0.8, (20, 18, 1))
char = s.mat("Cinder", "291814", 0, 0.7, (5, 14, 8))
s.box((0, -2.35, -1), (16, 3.85, 5), cedar, b=0.12).rotation_euler.z = 0.055
drill = s.obj("Fire drill", (-0.56, 1.8, -0.52))
drill.rotation_euler.x = -pi / 2
drill.rotation_euler.z = 0.21
s.drum((0, 0, 0), 0.85, 5, bark, drill, 0.15)
s.drum((0, 0, -2.13), 0.87, 0.58, char, drill, 0.1)
# Spin in the drill's own frame so the charred tip stays on the board.
s.key(drill, 750, rotation_euler=(-pi / 2, 0, 0.21))
s.key(drill, 839, rotation_euler=(-pi / 2, 18, 0.21))
s.group("Tinder · curled shavings")
for i in range(240):
    x = u(-4, 4)
    z = u(-1.6, 1.7)
    y = -0.39 + 0.06 * x + u(-0.12, 0.16)
    m = rng.choice([cedar, char, char, bark])
    chip = s.box((x, y, z), (0.5, 0.08, 0.14), m, b=0.018)
    chip.rotation_euler = (u(-1, 1), u(-0.6, 0.6), u(-0.55, 0.55))
    chip.scale = (u(0.3, 2), u(0.2, 2), u(0.3, 2))
for i in range(44):
    x = u(-3.5, 3.5)
    r = u(0.04, 0.18)
    z = u(-1, 1.3)
    curl = s.wire(
        [
            (
                x + 0.018 * j + r * cos(j * 0.23),
                -0.36 + r * (1 + sin(j * 0.23)),
                z + 0.01 * j,
            )
            for j in range(30)
        ],
        0.013,
        cedar,
    )
for i in range(48):
    x = u(-2.6, 2.6)
    z = u(-0.4, 1.2)
    s.wire(
        [(x + 0.035 * j, -0.28 + u(-0.04, 0.04), z + 0.01 * j) for j in range(6)],
        0.009,
        rng.choice([s.hot, char]),
    )
s.group("Rising sparks")
for i in range(110):
    x = u(-2.1, 1.1)
    z = u(-3, 2.2)
    t = u(-0.7, 0.6)
    speed = u(1.1, 2.6)
    chip = i % 6 == 0
    o = (
        s.box((0, 0, 0), (0.15, 0.038, 0.025), cedar, b=0.008)
        if chip
        else s.ball((0, 0, 0), 0.012, rng.choice([s.hot, s.gold, s.hot]), n=10)
    )
    size = u(0.35, 1.35)
    for f in range(750, 844, 3):
        v = t + (f - 750) / 89 * speed
        k = size * max(0.001, min(1, v * 6, 2.1 - v))
        s.key(
            o,
            f,
            location=(
                x + v * 1.4 + 0.17 * sin(v * 5 + i),
                -0.34 + v * 1.95,
                z + v * 0.42,
            ),
            scale=(k, k * (1 if chip else 2.5), k),
            rotation_euler=(
                v * i if chip else 0,
                v,
                -0.42 + (0.6 * sin(i + v) + v * 4 if chip else 0),
            ),
        )
s.group("Smoke and embers")
s.box((0, 0, -7), (32, 22, 0.3), s.emit("Night", "06121B", 1))
for i in range(140):
    x = u(-5, 5)
    y = u(-0.6, 4)
    z = u(-6.5, -3)
    o = s.ball((x, y, z), 0.03, rng.choice([s.hot, s.gold, s.gold]), n=8)
    k = u(0.08, 0.8)
    o.scale = (k,) * 3
    s.key(o, 750, location=(x, y, z))
    s.key(o, 839, location=(x + 0.8, y + 1.4, z))
for i in range(4):
    smoke = s.wire(
        [
            (0.55 + 0.13 * i + 0.27 * sin(j * 0.18 + i), 0.05 + j * 0.055, -1.2)
            for j in range(56)
        ],
        0.13,
        s.emit("Smoke", "142532", 0.65 + i * 0.18),
    )
    for j, p in enumerate(smoke.data.splines[0].points):
        p.radius = sin(pi * j / 55) ** 2
    for f in range(750, 842, 5):
        s.key(
            smoke,
            f,
            location=(0.25 * sin(i + f * 0.09), 0.35 * sin(i + f * 0.07), -2.3),
        )
s.group("Heat · turbulent filaments")
for i in range(11):
    x = u(0.22, 0.9)
    z = u(-0.7, -0.2)
    flame = s.wire(
        [
            (x + 0.075 * sin(j * 0.26 + i) + j * 0.015, -0.35 + j * 0.05, z)
            for j in range(24)
        ],
        0.088,
        s.hot,
    )
    for j, p in enumerate(flame.data.splines[0].points):
        p.radius = (1 - j / 24) ** 2
    for f in range(750, 844, 3):
        v = (f - 750) / 89
        s.key(
            flame,
            f,
            scale=(1, 0.34 + v * (0.45 + 0.4 * sin(i + f * 0.34)), 1),
            location=(0.1 * sin(f * 0.17 + i), -0.25 * (1 - v), 0),
        )
s.light((-3, 3, -3), 610, "71BAD8", 4)
s.light((1, 3, 3), 65, "FFD09F", 3)
fire = s.light((0.25, 0.05, 0.55), 25, "FF6917", 0.35, point=True)
pilot = s.Pilot()
for f in range(750, 840):
    t = (f - 750) / 89
    s.camera(f, 1.22 * t, 0.78 * t, 7 - 0.6 * t, 5.4 + 0.65 * t, 0.85)
    pilot.project(
        f,
        998.4 + 201.6 * t + 54 * sin(t * pi),
        561.6 - 201.6 * t - 48 * sin(t * tau),
        14 + 6 * sin(t * pi),
        0.85,
    )
    s.key(fire.data, f, energy=17 + 24 * t + 4 * sin(f * 0.52))
s.save(__file__, 788)
