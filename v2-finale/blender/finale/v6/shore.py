"""V6 finishing pass. Low asymmetric capes break up the mirror at the foot of the gorge."""

from math import cos, sin, pi
from random import Random
from mathutils import Vector, noise
import bpy
import build
import stage as st


def ledge_shader(distance):
    s = build.Shader(f'Wet slate and willow • {distance} m')
    grain = s.texture((0.63, 0.52, 0.93), (0, 0, 0), 4)
    folds = s.texture((0.095, 0.13, 0.35), (0, 0, 0), 5)
    damp = s.math('ADD', s.height, s.math('MULTIPLY', grain, 0.64))
    stone = s.ramp(folds, (0.24, '070f14'), (0.49, '15202b'), (0.74, '3e5365'))
    wet = s.ramp(damp, (0.25, '3e4b53'), (0.64, '86939a'), (1, 'ffffff'))
    face = s.vector('MULTIPLY', stone, wet)
    bump = s.node('Bump')
    bump.inputs['Strength'].default_value = 0.46
    bump.inputs['Distance'].default_value = 0.18
    s.tree.links.new(grain, bump.inputs['Height'])
    rock = s.node('BsdfDiffuse', face, 0.91, bump.outputs[0])
    # Shoreward haze picks up the lighter sky, breaking at the waterline.
    air = s.texture((0.019, 0.022, 0.21), (-0.11, 0.02, 0), 5)
    tint = s.ramp(air, (0.31, '172639'), (0.58, '374c63'), (0.78, '747891'))
    haze = s.node('Emission', s.vector('MULTIPLY', tint, wet), 0.75)
    return s.finish(
        s.node('MixShader', 0.065 + distance * 0.00049, rock.outputs[0], haze.outputs[0]).outputs[0]
    )


def formation(side, distance, tip, width, height, seed):
    """Narrow gravel apron, notched cliffs, talus and a ragged treeline."""
    rng = Random(seed)
    mat = ledge_shader(distance)

    def point(t, across):
        angle = tip + (0.74 - tip) * t
        y = distance * (1 - 0.47 * t + 0.047 * sin(19 * t + seed) + 0.16 * across)
        x = side * angle * y + across * width
        rough = noise.fractal(Vector((x * 0.064, y * 0.067, seed)), 0.81, 2.07, 5)
        spine = 0.69 + 0.17 * sin(13 * t + seed) + 0.15 * cos(37 * t + seed) + 0.31 * rough
        cross = 1 - (across + 0.19 * rough) ** 2
        z = height * (st.ease(t * 4.6) * spine * cross - 0.035) + 0.38 * rough
        return (x, y, z)

    rows = [[point(i / 230, j / 22 - 1.5) for i in range(231)] for j in range(67)]
    build.grid(f'Rock spit • {distance}', rows, mat)
    # Low faceted rock masses and individual brush crowns, combined into one
    # mesh per cape to keep scene sync costs bounded in background renders.
    vertices, faces = [], []
    for i in range(1400):
        t = rng.uniform(0.005, 0.88)
        x, y, z = point(t, rng.uniform(-1.14, 1.14))
        if z < -0.52 or abs(x) > y * 0.59:
            continue
        radius = rng.uniform(0.14, 0.82) * (0.49 + 0.0011 * distance)
        reach = radius * rng.uniform(0.62, 1.43)
        length = radius * rng.uniform(0.5, 1.4)
        if z < 0.36:
            reach *= 0.39
            length *= 1.65
        start = len(vertices)
        for j, (r, h) in enumerate(((0.97, -0.44), (0.83, 0.49), (0.28, 0.97))):
            for k in range(6):
                a = k * pi / 3 + 0.29 * j
                size = r * rng.uniform(0.64, 1.27)
                vertices.append(
                    (
                        x + length * cos(a) * size,
                        y + radius * sin(a) * size,
                        z + reach * (h + rng.uniform(-0.18, 0.19)),
                    )
                )
                if j:
                    a0 = start + 6 * j + k
                    b0 = start + 6 * j + (k + 1) % 6
                    faces.append((a0 - 6, b0 - 6, b0, a0))
        faces.append(tuple(range(start + 12, start + 18)))
    build.mesh(f'Talus • {distance}', vertices, faces, mat, True)
    foliage = st.mat(f'Riparian canopy • {distance}', '101e23', rough=0.98)
    vertices, faces = [], []
    for i in range(860):
        t = rng.uniform(0.15, 0.77)
        x, y, z = point(t, rng.uniform(-0.75, 0.85))
        if z < 0.69 or abs(x) > y * 0.57:
            continue
        crown_height = (0.56 + 0.004 * distance) * rng.uniform(0.33, 1.2) * (1 + 0.51 * sin(44 * t))
        crown_width = crown_height * rng.uniform(0.16, 0.43)
        base = len(vertices)
        for j in range(9):
            r = crown_width * (1 - j / 9) ** 0.68 * (1 if j % 2 == 0 else 0.62)
            for k in range(7):
                a = 2 * pi * k / 7 + 0.27 * j
                size = r * rng.uniform(0.66, 1.3)
                vertices.append(
                    (
                        x + size * cos(a),
                        y + size * sin(a),
                        z + crown_height * (j / 8 - 0.11 + rng.uniform(-0.08, 0.08)),
                    )
                )
                if j:
                    a0 = base + 7 * j + k
                    b0 = base + 7 * j + (k + 1) % 7
                    faces.append((a0 - 7, b0 - 7, b0, a0))
    build.mesh(f'Woodland • {distance}', vertices, faces, foliage, True)


def river_mist(distance, altitude, density, color):
    """Patchy translucent mist crossing the channel and its reflection."""
    s = build.Shader(f'River fog • {distance}')
    wind = s.texture((0.004, 0.014, 0.069), (-0.08, 0.01, 0), 6)
    billows = s.texture((0.022, 0.01, 0.12), (-0.15, 0.01, 0), 4)
    base = s.math('ADD', wind, s.math('MULTIPLY', billows, 0.44))
    height = s.math('MULTIPLY', s.height, 1 / altitude)
    visibility = s.math('SUBTRACT', base, height)
    alpha = s.ramp(visibility, (0.13, '000000'), (0.67, 'e5e5e5'), (0.95, 'ffffff'))
    fog = s.node('Emission', st.rgb(color), density)
    glass = s.node('BsdfTransparent')
    shader = s.node('MixShader', s.math('MULTIPLY', alpha, 0.56), glass.outputs[0], fog.outputs[0])
    material = s.finish(shader.outputs[0])
    build.grid(
        'Low vapour',
        [[(-distance, distance, z), (distance, distance, z)] for z in (-4, altitude * 1.6)],
        material,
    )


def detail():
    river_mist(1320, 45, 0.84, 'bc9da0')
    river_mist(690, 20, 0.58, '938899')
    st.group('07 • Gravel bars, drowned rocks and willow islands')
    for params in [
        (-1, 185, 0.347, 5, 2.8, 13),
        (1, 246, 0.284, 8, 4.6, 21),
        (-1, 384, 0.18, 14, 6.8, 7),
        (1, 490, 0.119, 18, 5.7, 57),
        (-1, 720, 0.026, 21, 8.2, 24),
        (1, 1090, 0.018, 22, 13.8, 37),
    ]:
        formation(*params)
    # Subtle, closed-period wind ripples. Broad swells still carry the highlight.
    s = build.Shader.__new__(build.Shader)
    s.mat = bpy.data.objects['River'].data.materials[0]
    s.tree = s.mat.node_tree
    s.position = next(n for n in s.tree.nodes if n.type == 'NEW_GEOMETRY').outputs['Position']
    bump = next(n for n in s.tree.nodes if n.type == 'BUMP')
    surface = next(n for n in s.tree.nodes if n.type == 'OUTPUT_MATERIAL')
    shade = surface.inputs['Surface'].links[0].from_socket
    s.tree.nodes.remove(surface)
    reflection = next(n for n in s.tree.nodes if 'Roughness' in n.inputs and 'Normal' in n.inputs)
    reflection.inputs['Roughness'].default_value = 0.024
    old = bump.inputs['Height'].links[0].from_socket
    chops = s.texture((1.85, 7.5, 0.3), (-0.31, 1.46, 0), 2)
    swell = s.texture((0.071, 0.37, 0.06), (0.23, -0.51, 0), 3)
    texture = s.math('ADD', s.math('MULTIPLY', chops, 0.103), s.math('MULTIPLY', swell, 0.88))
    s.tree.links.new(s.math('ADD', old, texture), bump.inputs['Height'])
    s.finish(shade)
    for mat in bpy.data.materials:
        if not mat.name.startswith('Mist •'):
            continue
        s.mat = mat
        s.tree = mat.node_tree
        geom = next(n for n in s.tree.nodes if n.type == 'NEW_GEOMETRY')
        s.position = geom.outputs['Position']
        height = s.node('SeparateXYZ', s.position).outputs[2]
        surface = next(n for n in s.tree.nodes if n.type == 'OUTPUT_MATERIAL')
        shade = surface.inputs['Surface'].links[0].from_socket
        s.tree.nodes.remove(surface)
        distance = int(mat.name.split()[2])
        variation = s.texture((0.012, 0.009, 0.125), (0.047, 0, 0), 5)
        local = s.math(
            'ADD',
            s.math('MULTIPLY', height, 1 / (1.3 + distance * 0.005)),
            s.math('MULTIPLY', variation, 0.63),
        )
        factor = s.ramp(local, (0.20, '101010'), (0.48, '848484'), (1, 'ffffff'))
        foot = s.node('Emission', st.rgb('1c3349'), 0.15 + distance * 0.00028)
        s.finish(s.node('MixShader', factor, foot.outputs[0], shade).outputs[0])
