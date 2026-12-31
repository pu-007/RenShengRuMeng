"""01:37. Units in metres. X faces the monitor, Z is up. Zero-based baked keys."""

from pathlib import Path
from math import sin, cos, pi, radians as rad, sqrt, exp, atan2, tau
import random, json
import bpy, bmesh
from mathutils import Vector as V, Quaternion, Euler
from bpy_extras.object_utils import world_to_camera_view

base = Path(__file__).parent
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE"
scene.eevee.taa_render_samples = 32
scene.eevee.shadow_ray_count = 4
scene.render.fps = 30
scene.frame_start = 0
scene.frame_end = 239
scene.render.resolution_x = 1920
scene.render.resolution_y = 1080
scene.render.resolution_percentage = 100
scene.render.filepath = "//frames/f"
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
scene.world = bpy.data.worlds.new("Indigo")
scene.world.color = (0.035, 0.059, 0.091)
scene.render.image_settings.color_mode = "RGB"
rng = random.Random(137)
O = (0, 0, 0)


def group(name):
    global collection
    collection = bpy.data.collections.new(name)
    scene.collection.children.link(collection)


def color(h):
    return tuple((int(h[i : i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)) + (1,)


def material(name, h, rough=0.6, metal=0, grain=0, glow=0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = color(h)
    m.use_nodes = True
    tree = m.node_tree
    new = tree.nodes.new
    link = tree.links.new
    p = tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = color(h)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    if glow:
        p.inputs["Emission Color"].default_value = color(h)
        p.inputs["Emission Strength"].default_value = glow
    if grain:
        tex = new("ShaderNodeTexCoord")
        n = new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = grain
        n.inputs["Detail"].default_value = 2
        link(tex.outputs["Object"], n.inputs["Vector"])
        b = new("ShaderNodeBump")
        b.inputs["Strength"].default_value = 0.22
        b.inputs["Distance"].default_value = 0.0018
        link(n.outputs["Fac"], b.inputs["Height"])
        link(b.outputs["Normal"], p.inputs["Normal"])
        ramp = new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].color = tuple(x * 0.53 for x in color(h)[:3]) + (1,)
        ramp.color_ramp.elements[1].color = color(h)
        link(n.outputs["Fac"], ramp.inputs[0])
        link(ramp.outputs[0], p.inputs["Base Color"])
    return m


ink = material("Carbon enamel", "171722", 0.28, 0.25)
steel = material("Gunmetal", "385065", 0.28, 0.68)
gold = material("Dull brass", "bc804a", 0.34, 0.61)
walnut = material("Oiled walnut", "754237", 0.42, grain=16)
saddle = material("Saddle leather", "ac5734", 0.5, grain=165)
braid = material("Piping", "e69b5b", 0.57)
navy = material("Night shirt / washed indigo", "37607a", 0.8, grain=270)
navy.node_tree.nodes["Principled BSDF"].inputs["Sheen Weight"].default_value = 0.21
seam = material("Blue seam", "1d374b", 0.8)
edge = material("Worn selvedge", "79a1a5", 0.9, grain=235)
linen = material("Parchment undershirt", "d6be95", 0.87, grain=275)
denim = material("Ink blue twill", "2b3b50", 0.84, grain=253)
shoe = material("Canvas shoe", "446072", 0.65, grain=163)
rubber = material("Gum sole", "b49474", 0.65)
skin = material("Clay skin", "e39a70", 0.50, grain=210)
skin.node_tree.nodes["Principled BSDF"].inputs["Subsurface Weight"].default_value = 0.065
blush = material("Warm cheek", "c16d53", 0.58, grain=180)
crease = material("Soft umber crease", "895046", 0.69)
lip = material("Lower lip", "d27862", 0.49)
mouth = material("Mouth cavity", "4b2123", 0.68)
hair = material("Coffee black hair", "302127", 0.47, grain=110)
silver = material("Salt and pepper", "867674", 0.54)
white = material("Warm sclera", "fff0cf", 0.29)
iris = material("Iris", "653b2a", 0.21)
pupil = material("Pupil", "130f19", 0.14)
high = material("Screen specular", "bbf6ff", 0.17, glow=1.5)
cold = material("CRT light", "72dbe1", 0.32, glow=1.6)
fire = material("Incandescent", "ffac55", 0.28, glow=5)
black = material("Midnight", "101c2d", 0.66)
wall = material("Blue plaster", "25394a", 0.9, grain=36)


def obj(name, data=None, parent=None, loc=O, mat=None):
    o = bpy.data.objects.new(name, data)
    collection.objects.link(o)
    o.parent = parent
    o.location = loc
    if mat and not data.materials:
        data.materials.append(mat)
    if data is None:
        o.empty_display_size = 0.025
    return o


def mesh(name, vertices, faces, mat, parent=None, loc=O, smooth=True):
    data = bpy.data.meshes.new(name)
    data.from_pydata(vertices, [], faces)
    data.update()
    if smooth:
        data.polygons.foreach_set("use_smooth", [True] * len(data.polygons))
    return obj(name, data, parent, loc, mat)


def bevel(o, r):
    if r:
        m = o.modifiers.new("Edge radius", "BEVEL")
        m.width = r
        m.segments = 3
        o.modifiers.new("Face normals", "WEIGHTED_NORMAL")
    return o


cubes = {}
spheres = {}


def box(name, loc, dims, mat, r=0.004, parent=None, angle=O):
    key = (dims, mat)
    if key not in cubes:
        data = bpy.data.meshes.new(name)
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1)
        bmesh.ops.scale(bm, vec=dims, verts=bm.verts[:])
        bm.to_mesh(data)
        bm.free()
        cubes[key] = data
    o = obj(name, cubes[key], parent, loc, mat)
    o.rotation_euler = angle
    return bevel(o, r)


def ball(name, loc, size, mat, parent=None, count=24):
    key = (count, mat)
    if key not in spheres:
        data = bpy.data.meshes.new(name)
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=count, v_segments=max(8, count // 2), radius=1)
        bm.to_mesh(data)
        bm.free()
        spheres[key] = data
        data.polygons.foreach_set("use_smooth", [True] * len(data.polygons))
    o = obj(name, spheres[key], parent, loc, mat)
    o.scale = size
    return o


def line(name, points, r, mat, parent=None, cycle=False, widths=None, linear=False):
    c = bpy.data.curves.new(name, "CURVE")
    c.dimensions = "3D"
    c.bevel_depth = r
    c.bevel_resolution = 2
    c.resolution_u = 5
    spline = c.splines.new("POLY" if linear else "BEZIER")
    spline.use_cyclic_u = cycle
    pts = spline.points if linear else spline.bezier_points
    pts.add(len(points) - 1)
    for i, (p, v) in enumerate(zip(pts, points)):
        if linear:
            p.co = (*v, 1)
        else:
            p.co = v
            p.handle_left_type = "AUTO"
            p.handle_right_type = "AUTO"
        if widths:
            p.radius = widths[i]
    return obj(name, c, parent, O, mat)


def rings(name, rows, mat, parent=None, closed=True):
    n = len(rows[0])
    faces = []
    for j in range(len(rows) - 1):
        for i in range(n):
            a = j * n + i
            b = j * n + (i + 1) % n
            faces.append((a, b, b + n, a + n))
    if closed:
        faces.extend([tuple(reversed(range(n))), tuple(range(n * (len(rows) - 1), n * len(rows)))])
    return mesh(name, [p for row in rows for p in row], faces, mat, parent)


def loft(name, profile, mat, parent=None, n=40, shape=None, sub=1):
    # (z, front-back radius, lateral radius, shift along X)
    rows = []
    for z, rx, ry, x in profile:
        row = []
        for i in range(n):
            a = tau * i / n
            v = (x + rx * cos(a), ry * sin(a), z)
            row.append(shape(*v, a) if shape else v)
        rows.append(row)
    o = rings(name, rows, mat, parent)
    if sub:
        m = o.modifiers.new("Silhouette", "SUBSURF")
        m.levels = sub
        m.render_levels = sub
    return o


def pole(name, a, b, r, mat, parent=None, r2=None):
    d = V(b) - V(a)
    r2 = r if r2 is None else r2
    o = loft(name, [(0, r, r, 0), (d.length, r2, r2, 0)], mat, parent, n=24, sub=0)
    o.location = a
    o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    return bevel(o, min(0.003, r * 0.2))


def label(name, value, loc, size, mat, parent=None):
    c = bpy.data.curves.new(name, "FONT")
    c.body = value
    c.size = size
    c.align_x = "CENTER"
    c.align_y = "CENTER"
    c.extrude = 0.0003
    o = obj(name, c, parent, loc, mat)
    o.rotation_euler.x = pi / 2
    return o


def key(o, f, loc=None, rot=None, scale=None):
    for prop, value in [("location", loc), ("rotation_euler", rot), ("scale", scale)]:
        if value is not None:
            setattr(o, prop, value)
            o.keyframe_insert(prop, frame=f)


def area(name, loc, target, power, tint, size):
    d = bpy.data.lights.new(name, "AREA")
    d.energy = power
    d.color = tint
    d.shape = "DISK"
    d.size = size
    if name in ("Clock pool", "Lamp brass", "Warm bounce"):
        d.use_shadow = False
    o = obj(name, d, loc=loc)
    o.rotation_euler = (V(target) - V(loc)).to_track_quat("-Z", "Y").to_euler()
    return o


group("01 / Night city, curtains, glass")
for j in range(31):
    box("Floorboard", (0.25, -2 + j * 0.162, -0.025), (7, 0.160, 0.048), wall, 0.002)
box("Clock wall", (-2.40, 1.07, 1.3), (2.35, 0.18, 2.85), wall, 0.02)
box("Below window", (0.64, 1.1, 0.18), (3.95, 0.16, 0.35), black)
box("Stone sill", (0.62, 1.04, 0.356), (3.83, 0.31, 0.05), steel)
for x in [-1.26, -0.51, 0.28, 1.07, 1.87]:
    box("Steel mullion", (x, 1.12, 1.36), (0.04, 0.083, 2.02), steel)
for z in [0.43, 1.83]:
    box("Crossbar", (0.4, 1.09, z), (3.3, 0.069, 0.045), steel)
sky = material("Sky", "3b6884", glow=0.51)
box("Blue haze", (-1, 7, 2), (17, 0.15, 12), sky)
blocks = [
    material("Blue hour %d" % i, h, glow=0.42)
    for i, h in enumerate(["244a62", "30647e", "204259", "19364b", "346479"])
]
windows = [
    material("Apartment %d" % i, h, glow=0.93)
    for i, h in enumerate(["ffc078", "86c9cf", "75aec8", "e59c5c"])
]
for j in range(2):
    for i in range(13):
        x = -4.4 + 0.55 * i + j * 0.27
        y = 5.9 - j * 2.1
        z = rng.uniform(1.0, 2.17) - j * 0.55
        box("Residential tower", (x, y, z / 2), (0.53, 0.55, z), rng.choice(blocks), 0.01)
        box("Water tower", (x + 0.06, y, z + 0.05), (0.27, 0.28, 0.12), rng.choice(blocks))
        for k in range(4):
            for l in range(int(z / 0.114)):
                if rng.random() < 0.28:
                    box(
                        "Distant room",
                        (x - 0.19 + k * 0.12, y - 0.278, 0.062 + l * 0.11),
                        (0.046, 0.004, 0.033),
                        rng.choice(windows),
                        0,
                    )
for j in range(2):
    line(
        "Telephone wire",
        [(-2, 2, 1.73 + j * 0.04), (-0.24, 2, 1.41 + j * 0.05), (1.7, 2, 1.64 + j * 0.05)],
        0.004,
        black,
    )
for i in range(10):
    x = -1.32 + i * 0.026
    line(
        "Curtain pleat",
        [(x, 0.94, 0.25), (x + 0.022, 0.965, 0.9), (x + 0.065, 0.98, 2.13)],
        0.039,
        navy if i % 2 else seam,
    )
clock = obj("Wall clock", loc=(-1.77, 0.918, 1.305))
for y, r, m in [(0, 0.222, gold), (-0.014, 0.215, ink), (-0.022, 0.193, black)]:
    pole("Bakelite", (0, y, 0), (0, y - 0.02, 0), r, m, clock)
for i in range(60):
    a = i * tau / 60
    box(
        "Minute ticks",
        (0.177 * sin(a), -0.048, 0.177 * cos(a)),
        (0.006 if i % 5 else 0.011, 0.004, 0.01 if i % 5 else 0.031),
        linen,
        0.001,
        clock,
        (0, a, 0),
    )
for a, l, r, m in [
    (37 * tau / 60, 0.152, 0.005, linen),
    ((1 + 37 / 60) * tau / 12, 0.111, 0.008, braid),
]:
    line("01:37", [(0, -0.056, 0), (l * sin(a), -0.056, l * cos(a))], r, m, clock)
ball("Clock axle", (0, -0.062, 0), (0.014, 0.01, 0.014), gold, clock)
label("Time", "01:37", (0, -0.05, -0.309), 0.108, cold, clock)
box("Bookcase", (-1.71, 0.78, 0.207), (0.808, 0.319, 0.417), walnut, 0.012)
for k in range(10):
    h = rng.uniform(0.14, 0.295)
    box(
        "Monograph",
        (-2 + 0.059 * k, 0.77, 0.416 + h * 0.5),
        (0.057, 0.16, h),
        rng.choice([walnut, navy, linen, denim]),
        0.004,
    )
    box("Spine", (-2 + 0.059 * k, 0.682, 0.47), (0.051, 0.011, 0.011), gold, 0.001)

group("02 / Workstation and practical lights")
box("Table", (0.966, 0.055, 0.752), (1.116, 0.846, 0.048), walnut, 0.012)
box("Oak edge", (0.966, -0.367, 0.754), (1.101, 0.009, 0.015), gold, 0.002)
for x in [0.716, 1.42]:
    for y in [-0.24, 0.376]:
        box("Leg", (x, y, 0.364), (0.048, 0.05, 0.728), steel, 0.008)
for i in range(3):
    line(
        "Loose cable",
        [
            (0.91, 0.13, 0.8),
            (0.88, 0.52, 0.65),
            (0.65 + i * 0.04, 0.55, 0.055),
            (1, 0.24, 0.007),
            (1.55 + i * 0.05, -0.08, 0.01),
        ],
        0.005,
        ink,
    )
monitor = obj("Display mount", loc=(0.841, 0.095, 0.781))
monitor.rotation_euler.z = rad(-39)
box("Display foot", (0, 0, 0.013), (0.31, 0.166, 0.023), steel, 0.009, monitor)
box("Display upright", (0, 0.04, 0.187), (0.055, 0.04, 0.329), steel, 0.009, monitor)
box("Monitor housing", (0, 0, 0.407), (0.657, 0.049, 0.432), ink, 0.018, monitor)
phosphor = material("Blue light glass", "123947", 0.26, glow=0.64)
box("Screen", (0, -0.0255, 0.409), (0.626, 0.006, 0.395), phosphor, 0.003, monitor)
label("Time on screen", "01:37", (0.08, -0.033, 0.51), 0.082, high, monitor)
for i, w in enumerate([0.16, 0.28, 0.123, 0.21, 0.085, 0.263]):
    box(
        "Script",
        (-0.268 + w / 2, -0.035, 0.414 - 0.027 * i),
        (w, 0.003, 0.005),
        cold if i % 3 else braid,
        0,
        monitor,
    )
blinker = box("Blink cursor", (0.051, -0.035, 0.279), (0.008, 0.003, 0.021), high, 0, monitor)
keys = obj("Keyboard", loc=(0.592, 0.016, 0.788))
keys.rotation_euler.z = rad(-76)
box("Keybed", O, (0.394, 0.159, 0.022), black, 0.008, keys)
for i in range(14):
    for j in range(5):
        box(
            "Keycap",
            (-0.167 + i * 0.025, -0.050 + j * 0.025, 0.017),
            (0.022, 0.021, 0.013),
            steel if i % 4 else shoe,
            0.003,
            keys,
        )
for j in range(3):
    box(
        "Paper",
        (1.13, -0.159, 0.781 + 0.006 * j),
        (0.184, 0.195, 0.005),
        linen,
        0.001,
        angle=(0, 0, 0.025 * j),
    )
pole("Coffee", (1.095, -0.188, 0.802), (1.095, -0.188, 0.936), 0.055, saddle, r2=0.067)
pole("Espresso", (1.095, -0.188, 0.936), (1.095, -0.188, 0.939), 0.059, hair)
line("Handle", [(1.142, -0.19, 0.92), (1.192, -0.193, 0.884), (1.146, -0.19, 0.828)], 0.011, saddle)
pole("Foot", (1.257, 0.169, 0.78), (1.257, 0.169, 0.806), 0.119, steel)
for a, b in [
    ((1.257, 0.169, 0.806), (1.47, 0.148, 1.29)),
    ((1.47, 0.148, 1.29), (1.388, -0.084, 1.513)),
]:
    for x in [-0.012, 0.012]:
        pole("Arm", V(a) + V((x, 0, 0)), V(b) + V((x, 0, 0)), 0.008, steel)
    ball("Hinge", b, (0.026,) * 3, gold)
shade = obj("Lamp shade", loc=(1.388, -0.084, 1.513))
shade.rotation_euler.y = 0.68
pole("Enamel cone", (0, 0, -0.157), O, 0.144, navy, shade, 0.037)
pole("Brass trim", (0, 0, -0.159), (0, 0, -0.151), 0.146, gold, shade)
pole("Opal diffuser", (0, 0, -0.162), (0, 0, -0.16), 0.137, fire, shade)
area("Amber key", (1.26, -0.084, 1.32), (0.38, -0.08, 0.98), 29, (1, 0.43, 0.166), 0.31)
area("Cold phosphor", (0.617, -0.146, 1.24), (-0.24, -0.02, 1.15), 6.3, (0.30, 0.78, 1), 0.43)
area("Night rim", (-0.69, 0.68, 1.8), (-0.17, 0, 1), 37, (0.39, 0.77, 1), 0.95)
area("Warm bounce", (-0.60, -1.34, 1.56), (-0.02, -0.07, 1), 20, (1, 0.56, 0.38), 1.15)
area("Clock pool", (-1.23, 0.16, 1.57), (-1.74, 0.92, 1.17), 12, (0.48, 0.66, 1), 0.69)
area("Lamp brass", (1.05, -0.8, 1.64), (1.17, 0.06, 1.1), 7, (1, 0.63, 0.38), 0.75)

group("03 / Bentwood and sprung pad")
chair = obj("Chair root")
back = obj("Back hinge", parent=chair, loc=(-0.193, 0, 0.348))
box("Bentwood shell", (0, 0, 0.343), (0.055, 0.526, 0.654), walnut, 0.026, back)
box("Tufted back", (0.038, 0, 0.361), (0.075, 0.497, 0.589), navy, 0.036, back)
for j in range(6):
    z = 0.148 + j * 0.084
    line(
        "Welt",
        [(0.07, -0.238, z), (0.075, -0.08, z + 0.006), (0.075, 0.08, z + 0.006), (0.07, 0.238, z)],
        0.0025,
        seam,
        back,
    )
for side in [-1, 1]:
    y = 0.212 * side
    for x in [-0.184, 0.177]:
        pole("Taper leg", (x * 1.24, y * 1.18, 0.014), (x, y, 0.356), 0.014, steel, chair, 0.022)
        ball("Slider", (x * 1.24, y * 1.18, 0.012), (0.022, 0.022, 0.012), ink, chair)
    pole("Seat brace", (-0.211, y, 0.338), (0.212, y, 0.338), 0.014, gold, chair)
    pole("Brass pin", (-0.193, y, 0.410), (-0.193, 0.266 * side, 0.410), 0.025, gold, chair)
box("Seat pan", (0, 0, 0.346), (0.488, 0.538, 0.048), walnut, 0.022, chair)
pad = obj("Foam", parent=chair, loc=(0, 0, 0.368))
box("Pad", (0.009, 0, 0.044), (0.507, 0.563, 0.093), saddle, 0.045, pad)


def rounded(a, b, q=0.47):
    return [
        (a * math_sign(cos(t)) * abs(cos(t)) ** q, b * math_sign(sin(t)) * abs(sin(t)) ** q)
        for t in [i * tau / 48 for i in range(48)]
    ]


def math_sign(x):
    return 1 if x >= 0 else -1


line(
    "Piped edge",
    [(x + 0.009, y, 0.061) for x, y in rounded(0.25, 0.282, 0.22)],
    0.003,
    braid,
    pad,
    True,
)

group("04 / Rig • pelvis, spine, collar and jacket")
hips = obj("Pelvis")
body = obj("Thorax")
hemi = obj("Hem inertia", parent=body)
ball("Trouser seat", O, (0.149, 0.187, 0.108), denim, hips, 40)


# Shape a single fabric shell with soft tension diagonals running from side seam to waist.
def drape(x, y, z, a):
    fold = (0.0053 * sin(82 * z + 5 * sin(a * 1.5)) + 0.0031 * sin(134 * z - 4 * cos(a * 2))) * exp(
        -(((z - 0.16) / 0.14) ** 2)
    )
    fold += 0.0028 * cos(17 * a + z * 5) * sin(z * 6)
    return (
        x + fold * cos(a),
        y + fold * sin(a),
        z + 0.011 * sin(3 * a) * exp(-(((z - 0.135) / 0.15) ** 2)),
    )


shirt_profile = [
    (-0.045, 0.119, 0.163, 0.003),
    (-0.033, 0.164, 0.187, 0.009),
    (-0.013, 0.172, 0.193, 0.012),
    (0.026, 0.158, 0.19, 0.018),
    (0.053, 0.17, 0.202, 0.022),
    (0.109, 0.188, 0.207, 0.029),
    (0.172, 0.183, 0.208, 0.022),
    (0.226, 0.166, 0.196, 0.013),
    (0.32, 0.161, 0.196, -0.008),
    (0.376, 0.166, 0.211, -0.009),
    (0.422, 0.157, 0.238, -0.008),
    (0.461, 0.143, 0.224, 0.001),
    (0.493, 0.121, 0.16, 0.018),
    (0.511, 0.09, 0.092, 0.043),
]
# Densify sections before sculpting fabric.
sections = []
for l, r in zip(shirt_profile, shirt_profile[1:]):
    for j in range(5):
        sections.append(tuple(x + (y - x) * j / 5 for x, y in zip(l, r)))
sections.append(shirt_profile[-1])
coat = loft("Rumpled indigo cardigan", sections, navy, body, 68, drape)
# Placket follows the convex stomach instead of intersecting the belly.
for side in [-1, 1]:

    def placket(z, rx, ry, x):
        a = side * (0.105 + 0.46 * max(0, (z - 0.28) / 0.23))
        return drape(x + (rx + 0.002) * cos(a), ry * sin(a), z, a)

    line("Folded edge", [placket(*row) for row in sections], 0.007, seam, body)
    line(
        "Tailor stitch",
        [(x + 0.003, y + 0.0065 * side, z) for x, y, z in [placket(*r) for r in sections]],
        0.0013,
        edge,
        body,
    )
for row in shirt_profile[3:10]:
    z, rx, ry, x = row
    if z <= 0.32:
        ball("Horn button", (rx + x + 0.005, 0, z), (0.007, 0.010, 0.010), gold, body, 16)
for z in [-0.019, -0.012, 0.002, 0.010]:
    line(
        "Ribbed hem",
        [
            (
                0.014 + 0.171 * cos(i * tau / 56),
                0.194 * sin(i * tau / 56),
                z + 0.004 * sin(i * tau * 3 / 56),
            )
            for i in range(56)
        ],
        0.0026,
        seam,
        hemi,
        True,
    )
# Cream insert of a well worn undershirt.
rows = []
for z, rx, ry, x in sections:
    if z < 0.272:
        continue
    a = 0.10 + 0.45 * (z - 0.28) / 0.23
    rows.append(
        [
            drape(x + (rx + 0.004) * cos(a * k / 8), ry * sin(a * k / 8), z, a * k / 8)
            for k in range(-8, 9)
        ]
    )
mesh(
    "Worn tee",
    [v for row in rows for v in row],
    [
        (j * 17 + k, j * 17 + k + 1, j * 17 + k + 18, j * 17 + k + 17)
        for j in range(len(rows) - 1)
        for k in range(16)
    ],
    linen,
    body,
)
neck = loft(
    "Forward neck",
    [
        (0.423, 0.076, 0.077, 0.035),
        (0.498, 0.084, 0.077, 0.054),
        (0.547, 0.071, 0.069, 0.093),
        (0.606, 0.078, 0.072, 0.123),
        (0.665, 0.078, 0.076, 0.144),
    ],
    skin,
    body,
)
for side in [-1, 1]:
    line(
        "Knit collar",
        [
            (0.154, side * 0.04, 0.40),
            (0.144, side * 0.074, 0.46),
            (0.074, side * 0.093, 0.50),
            (-0.032, side * 0.081, 0.52),
            (-0.055, 0, 0.52),
        ],
        0.014,
        edge,
        body,
    )
    line(
        "Collar crease",
        [
            (0.142, side * 0.054, 0.38),
            (0.135, side * 0.091, 0.456),
            (0.068, side * 0.108, 0.49),
            (-0.025, side * 0.096, 0.5),
        ],
        0.008,
        seam,
        body,
    )

group("05 / Expression • lids, brows, gaze and slipping acetate")
head = obj("Cranium • gaze pivot")
spec = obj("Slipping acetate", parent=head)
# Adult cheek, temples, recessed sockets, pear-shaped jaw, double chin.
face_profile = [
    (-0.173, 0.029, 0.051, 0.042),
    (-0.162, 0.076, 0.092, 0.043),
    (-0.135, 0.120, 0.122, 0.03),
    (-0.092, 0.139, 0.139, 0.015),
    (-0.054, 0.15, 0.153, 0.004),
    (0.006, 0.161, 0.155, 0),
    (0.069, 0.16, 0.151, -0.007),
    (0.119, 0.144, 0.145, -0.015),
    (0.167, 0.105, 0.115, -0.027),
    (0.195, 0.055, 0.068, -0.034),
    (0.203, 0.006, 0.009, -0.034),
]


def sculpt(x, y, z, a):
    def bulge(cz, cy, w, h):
        return exp(-(((z - cz) / h) ** 2) - ((abs(y) - cy) / w) ** 2)

    x += max(0, cos(a)) * (
        0.018 * bulge(-0.052, 0.089, 0.044, 0.044)
        - 0.023 * bulge(0.013, 0.064, 0.04, 0.032)
        + 0.013 * bulge(-0.082, 0, 0.069, 0.03)
        + 0.014 * bulge(-0.132, 0, 0.04, 0.024)
    )
    return x, y, z


profiles = []
for a, b in zip(face_profile, face_profile[1:]):
    for k in range(6):
        profiles.append(tuple(x + (y - x) * k / 6 for x, y in zip(a, b)))
profiles.append(face_profile[-1])
loft("Sculpted face", profiles, skin, head, 72, sculpt)
loft(
    "Bridge and soft nose",
    [
        (-0.066, 0.007, 0.013, 0.179),
        (-0.058, 0.028, 0.035, 0.18),
        (-0.042, 0.035, 0.033, 0.184),
        (-0.024, 0.031, 0.028, 0.178),
        (0.035, 0.014, 0.018, 0.153),
        (0.05, 0.009, 0.011, 0.148),
    ],
    skin,
    head,
)
for side in [-1, 1]:
    ball("Ala", (0.179, 0.026 * side, -0.049), (0.023, 0.017, 0.014), skin, head)
    ball("Nostril", (0.194, 0.023 * side, -0.059), (0.007, 0.009, 0.0035), crease, head)
    ear = obj("Ear", parent=head, loc=(-0.018, 0.15 * side, -0.023))
    ear.rotation_euler.x = -0.18 * side
    ball("Pinna", O, (0.034, 0.024, 0.058), skin, ear)
    ball("Concha", (0.006, side * 0.022, 0.002), (0.021, 0.006, 0.033), blush, ear)
    line(
        "Antihelix",
        [
            (0.019, side * 0.024, 0.016),
            (0.005, side * 0.025, 0.029),
            (-0.012, side * 0.024, 0.018),
            (-0.006, side * 0.024, -0.009),
            (0.005, side * 0.024, -0.015),
        ],
        0.005,
        skin,
        ear,
        widths=[0.2, 1, 1, 0.9, 0.15],
    )
# Receding horseshoe hairline, scattered greys and an unruly comb-over.
for side in [-1, 1]:
    strips = []
    for j in range(22):
        row = []
        for k in range(42):
            a = 1.08 + 2.062 * k / 41 + 0.034 * sin(j * 0.29)
            u = j / 21
            phi = 1.72 + 0.35 * k / 41 - u * (0.46 + 0.78 * sin(k / 41 * pi * 0.74) ** 0.5)
            row.append(
                (
                    -0.019 + 0.17 * cos(a) * sin(phi),
                    side * 0.16 * sin(a) * sin(phi),
                    0.004 + 0.201 * cos(phi),
                )
            )
        strips.append(row)
    hairmesh = mesh(
        "Swept temple",
        [v for row in strips for v in row],
        [
            (j * 42 + k, j * 42 + k + 1, j * 42 + k + 43, j * 42 + k + 42)
            for j in range(21)
            for k in range(41)
        ],
        hair,
        head,
    )
    for j in range(50):
        i = rng.randint(0, 16)
        k = rng.randint(0, 9)
        pts = [strips[min(21, i + q)][k + q * 4] for q in range(6)]
        line(
            "Temple lock",
            [(x, y * 1.016, z + 0.001) for x, y, z in pts],
            rng.uniform(0.001, 0.004),
            silver if j % 8 == 0 else hair,
            head,
            widths=[0.13, 0.78, 1, 0.89, 0.62, 0.08],
        )
for i in range(17):
    x = rng.uniform(-0.11, -0.034)
    j = rng.uniform(-0.012, 0.012)
    line(
        "Wispy crown",
        [
            (x, -0.135, 0.080),
            (x + 0.025, -0.10, 0.169 + j),
            (x + 0.047, -0.028, 0.211 + j),
            (x + 0.071, 0.044, 0.195 + j),
            (x + 0.082, 0.067, 0.174 + j),
        ],
        rng.uniform(0.001, 0.0028),
        hair if i % 4 else silver,
        head,
        widths=[0.8, 1, 0.88, 0.68, 0.06],
    )
# Animated eyelid shells rotate over fixed spheres. All local coordinates refer to eye centres.
eyes = []
lens = bpy.data.materials.new("Coated clear lens")
lens.use_nodes = True
nt = lens.node_tree
nt.nodes.clear()
out = nt.nodes.new("ShaderNodeOutputMaterial")
trans = nt.nodes.new("ShaderNodeBsdfTransparent")
gloss = nt.nodes.new("ShaderNodeBsdfPrincipled")
mix = nt.nodes.new("ShaderNodeMixShader")
mix.inputs[0].default_value = 0.018
gloss.inputs["Roughness"].default_value = 0.23
gloss.inputs["Base Color"].default_value = color("7cbdcb")
nt.links.new(trans.outputs[0], mix.inputs[1])
nt.links.new(gloss.outputs[0], mix.inputs[2])
nt.links.new(mix.outputs[0], out.inputs["Surface"])
if hasattr(lens, "surface_render_method"):
    lens.surface_render_method = "BLENDED"
for side in [-1, 1]:
    eye = obj("Socket", parent=head, loc=(0.136, side * 0.061, 0.009))
    eye.rotation_euler.z = side * 0.23
    ball("Eye white", O, (0.043,) * 3, white, eye, 40)
    gaze = obj("Aim", parent=eye)
    ball("Iris", (0.039, 0, 0), (0.006, 0.020, 0.021), iris, gaze)
    ball("Pupil", (0.043, 0, 0), (0.004, 0.013, 0.014), pupil, gaze)
    ball("Glint", (0.047, -0.005, 0.008), (0.0035,) * 3, high, gaze, 16)
    lids = []
    for up in [1, -1]:
        rows = []
        for j in range(12):
            row = []
            for k in range(33):
                a = (j / 11) * 1.99 + 0.01
                b = (k / 32 - 0.5) * pi
                row.append(
                    (0.0476 * cos(b) * cos(a), 0.0476 * sin(b), up * 0.0476 * cos(b) * sin(a))
                )
            rows.append(row)
        hinge = obj("Lid", parent=eye)
        mesh(
            "Lid skin",
            [v for row in rows for v in row],
            [
                (j * 33 + k, j * 33 + k + 1, j * 33 + k + 34, j * 33 + k + 33)
                for j in range(11)
                for k in range(32)
            ],
            skin,
            hinge,
        )
        line("Lash", rows[0][2:-2], 0.0022, crease if up == -1 else hair, hinge, linear=True)
        lids.append(hinge)
    line(
        "Tired arc",
        [(0.023, -0.034, -0.028), (0.029, 0.002, -0.042), (0.019, 0.032, -0.03)],
        0.0038,
        blush,
        eye,
        widths=[0.12, 1, 0.11],
    )
    brow = obj("Brow control", parent=eye)
    line(
        "Brows",
        [
            (0.025, -side * 0.042, 0),
            (0.028, -side * 0.023, 0.008),
            (0.021, side * 0.01, 0.01),
            (0.006, side * 0.041, -0.004),
        ],
        0.0085,
        hair,
        brow,
        widths=[0.6, 1, 0.83, 0.08],
    )
    eyes.append((side, gaze, lids, brow))
    frame = obj("Acetate rim", parent=spec, loc=(0.196, side * 0.065, 0.009))
    frame.rotation_euler.z = side * 0.178
    loop = [(0, y, z) for y, z in rounded(0.057, 0.046, 0.46)]
    line("Thick frame", loop, 0.0066, ink, frame, True)
    mesh(
        "Lens",
        [(0, 0, 0)] + loop,
        [(0, 1 + i, 1 + (i + 1) % len(loop)) for i in range(len(loop))],
        lens,
        frame,
    )
    line(
        "Display reflection",
        [(0.002, -0.042, 0.018), (0.004, -0.033, 0.031), (0.002, 0.018, 0.035)],
        0.0011,
        cold,
        frame,
        widths=[0.18, 1, 0.12],
    )
    line(
        "Temple",
        [
            (0.183, 0.123 * side, 0.022),
            (0.145, 0.142 * side, 0.021),
            (0.012, 0.16 * side, 0.022),
            (-0.034, 0.161 * side, 0.018),
            (-0.053, 0.16 * side, -0.018),
        ],
        0.0057,
        ink,
        spec,
    )
    ball("Hinge pin", (0.184, 0.124 * side, 0.022), (0.006, 0.007, 0.004), gold, spec)
line(
    "Bridge", [(0.197, -0.014, 0.02), (0.202, 0.0, 0.023), (0.197, 0.014, 0.02)], 0.0056, ink, spec
)
for j in range(2):
    line(
        "Forehead crease",
        [
            (0.127, -0.054, 0.099 + j * 0.012),
            (0.143, 0.0, 0.093 + j * 0.012),
            (0.127, 0.054, 0.099 + j * 0.012),
        ],
        0.0013,
        blush,
        head,
        widths=[0.08, 1, 0.08],
    )
jaw = obj("Mouth", parent=head, loc=(0.17, 0, -0.09))
ball("Breath", O, (0.009, 0.029, 0.011), mouth, jaw)
line(
    "Lip",
    [
        (-0.009, -0.034, -0.008),
        (0.004, -0.012, -0.01),
        (0.004, 0.012, -0.01),
        (-0.009, 0.034, -0.008),
    ],
    0.004,
    lip,
    jaw,
    widths=[0.08, 1, 0.9, 0.06],
)
for side in [-1, 1]:
    line(
        "Nasolabial crease",
        [
            (0.164, 0.037 * side, -0.06),
            (0.155, 0.057 * side, -0.084),
            (0.143, 0.065 * side, -0.106),
        ],
        0.0019,
        crease,
        head,
        widths=[0.08, 1, 0.09],
    )
    for i in range(19):
        y = rng.uniform(0.023, 0.082) * side
        z = rng.uniform(-0.136, -0.096)
        # Follow the local cheek, tapering both shadow and tip into its surface.
        left, right = next((a, b) for a, b in zip(profiles, profiles[1:]) if a[0] <= z <= b[0])
        u = (z - left[0]) / (right[0] - left[0])
        _, rx, ry, center = [a + (b - a) * u for a, b in zip(left, right)]
        a = atan2(y / ry, sqrt(1 - (y / ry) ** 2))
        x = sculpt(center + rx * cos(a), y, z, a)[0] - 0.0004
        line(
            "Stubble", [(x, y, z), (x + 0.001, y - side * 0.002, z + 0.005)], 0.00084, crease, head
        )

group("06 / Planted soles • bend planes • knit and denim")


def two_link(start, end, first, last, hint):
    delta = end - start
    axis = delta.normalized()
    along = (first**2 - last**2 + delta.length_squared) / (2 * delta.length)
    bend = (V(hint) - axis * axis.dot(V(hint))).normalized()
    return start + along * axis + sqrt(max(0.000001, first**2 - along**2)) * bend


# A single moving skin around each bent chain. Tight stations at the flexion
# creases and cuffs. Keep the section normal continuous across the elbow/knee.
class Skin:
    def __init__(self, name, profile, mat, arm):
        self.name, self.profile, self.mat, self.arm = name, profile, mat, arm
        self.obj = None

    def pose(self, f, start, mid, end):
        rows = []
        upper = (mid - start).normalized()
        lower = (end - mid).normalized()
        for t, radius in self.profile:
            center = start.lerp(mid, t) if t < 1 else mid.lerp(end, t - 1)
            mix = max(0, min(1, (t - 0.77) / 0.46))
            z = upper.lerp(lower, mix).normalized()
            x = V((0, 1, 0)).cross(z).normalized()
            y = z.cross(x)
            ring = []
            for k in range(24):
                a = tau * k / 24
                wrinkle = 0.0037 * sin(3 * a + t * 37) * exp(
                    -(((t - 1) / 0.45) ** 2)
                ) + 0.0018 * sin(7 * a - 3 * t)
                ring.append(center + (radius + wrinkle) * (x * cos(a) + y * sin(a) * 0.95))
            rows.append(ring)
        if self.obj is None:
            self.obj = rings(self.name, rows, self.mat)
            m = self.obj.modifiers.new("Round folds", "SUBSURF")
            m.levels = 1
            m.render_levels = 1
            self.obj.shape_key_add(name="Basis")
            self.obj.data.shape_keys.use_relative = False
            if self.arm:
                self.obj.data.materials.append(seam)
                self.obj.data.materials.append(edge)
                for p in self.obj.data.polygons:
                    row = p.index // 24
                    if row >= len(rows) - 5:
                        p.material_index = 2 if row == len(rows) - 3 else 1
        else:
            shape = self.obj.shape_key_add(name="pose %03d" % f, from_mix=False)
            shape.data.foreach_set("co", [v for row in rows for pt in row for v in pt])
            shape.interpolation = "KEY_LINEAR"
        keys = self.obj.data.shape_keys
        keys.eval_time = keys.key_blocks[-1].frame
        keys.keyframe_insert("eval_time", frame=f)


trousers = [
    (-0.16, 0.049),
    (-0.10, 0.098),
    (0.05, 0.108),
    (0.24, 0.107),
    (0.47, 0.096),
    (0.67, 0.086),
    (0.79, 0.091),
    (0.84, 0.082),
    (0.89, 0.09),
    (0.96, 0.082),
    (1, 0.085),
    (1.07, 0.085),
    (1.13, 0.077),
    (1.19, 0.082),
    (1.26, 0.076),
    (1.37, 0.078),
    (1.67, 0.061),
    (1.79, 0.064),
    (1.85, 0.053),
    (1.9, 0.06),
    (1.95, 0.066),
    (1.98, 0.058),
    (2, 0.055),
]
sleeves = [
    (-0.17, 0.025),
    (-0.13, 0.064),
    (-0.055, 0.085),
    (0.02, 0.088),
    (0.17, 0.085),
    (0.42, 0.073),
    (0.61, 0.078),
    (0.70, 0.069),
    (0.78, 0.076),
    (0.85, 0.064),
    (0.92, 0.073),
    (1, 0.069),
    (1.08, 0.067),
    (1.16, 0.061),
    (1.23, 0.065),
    (1.33, 0.063),
    (1.52, 0.058),
    (1.69, 0.05),
    (1.72, 0.057),
    (1.78, 0.055),
    (1.82, 0.047),
    (1.84, 0.047),
    (1.93, 0.044),
    (1.95, 0.044),
    (1.96, 0.042),
]
limbs = []
for side in (-1, 1):
    ankle = V((0.135 if side < 0 else 0.23, 0.159 * side, 0.092))
    foot = obj("Stationary shoe", loc=ankle)
    foot.rotation_euler.z = 0.14 * side
    loft(
        "Sole",
        [
            (-0.092, 0.135, 0.052, 0.066),
            (-0.092, 0.144, 0.06, 0.065),
            (-0.076, 0.148, 0.061, 0.066),
            (-0.065, 0.149, 0.061, 0.066),
            (-0.061, 0.146, 0.058, 0.065),
        ],
        rubber,
        foot,
    )
    loft(
        "House shoe",
        [
            (-0.069, 0.142, 0.06, 0.065),
            (-0.056, 0.147, 0.062, 0.066),
            (-0.033, 0.144, 0.061, 0.067),
            (-0.011, 0.097, 0.057, 0.035),
            (0.018, 0.06, 0.052, 0.002),
            (0.05, 0.051, 0.048, 0),
        ],
        shoe,
        foot,
    )
    for i in range(4):
        x = 0.049 + i * 0.016
        z = 0.02 - i * 0.01
        line(
            "Lacing",
            [(x, -0.047, z - 0.026), (x + 0.008, 0, z), (x, 0.045, z - 0.026)],
            0.003,
            linen,
            foot,
        )
    leg = Skin("Trouser leg", trousers, denim, False)
    arm = Skin("Gathered sleeve", sleeves, navy, True)
    hand = obj("Grip")
    palm = loft(
        "Palm",
        [
            (-0.035, 0.032, 0.035, 0),
            (0, 0.031, 0.037, 0),
            (0.029, 0.03, 0.049, 0.001),
            (0.074, 0.025, 0.054, 0.002),
            (0.095, 0.021, 0.048, 0.004),
            (0.099, 0.015, 0.039, 0.004),
        ],
        skin,
        hand,
    )
    palm.rotation_euler.y = pi / 2
    fingers = []
    for j, length in enumerate([0.088, 0.095, 0.087, 0.071]):
        basejoint = obj("Knuckle", parent=hand, loc=(0.084, side * (j - 1.5) * 0.024, -0.003))
        tipjoint = obj("Distal joint", parent=basejoint, loc=(length * 0.53, 0, 0))
        for joint in (basejoint, tipjoint):
            finger = loft(
                "Digit",
                [
                    (-0.009, 0.008, 0.009, 0),
                    (-0.004, 0.013, 0.013, 0),
                    (0.012, 0.013, 0.012, 0),
                    (length * 0.45, 0.011, 0.011, 0),
                    (length * 0.52, 0.01, 0.01, 0),
                    (length * 0.55, 0.005, 0.006, 0),
                ],
                skin,
                joint,
                n=12,
            )
            finger.rotation_euler.y = pi / 2
        ball("Nail", (length * 0.39, 0, 0.009), (0.01, 0.008, 0.0026), lip, tipjoint, 12)
        fingers.append((basejoint, tipjoint))
    thumb = obj("Thumb", parent=hand, loc=(0.032, -side * 0.031, -0.006))
    ball("Thenar", (0.014, 0, -0.002), (0.037, 0.024, 0.022), skin, thumb)
    ball("Thumb tip", (0.054, 0, 0), (0.034, 0.016, 0.015), skin, thumb)
    limbs.append((side, ankle, leg, arm, hand, thumb, fingers))

group("07 / Camera • losing the horizon")
camdata = bpy.data.cameras.new("50 mm")
camera = obj("Dolly", camdata)
scene.camera = camera
camdata.lens = 48.8
camdata.clip_start = 0.06
camdata.dof.use_dof = True
camdata.dof.focus_distance = 4.52
camdata.dof.aperture_fstop = 2.8


def ease(f, start, end):
    u = max(0, min(1, (f - start) / (end - start)))
    return u * u * (3 - 2 * u)


def curve(f, *points):
    result = points[0][1]
    for (a, x), (b, y) in zip(points, points[1:]):
        result += (y - x) * ease(f, a, b)
    return result


def project(point):
    x, y, z = world_to_camera_view(scene, camera, V(point))
    return [round(x * 1920, 2), round((1 - y) * 1080, 2)]


# Keep the tilt small: the loss of balance is in his body, not the camera.
poses = []
for f in range(240):
    push = ease(f, 0, 73) - ease(f, 82, 132)
    camera.location = (1.75 + 0.13 * push, -4.28 + 0.23 * push, 1.22 + 0.072 * push)
    target = V((-0.012, 0.016, 0.795 + 0.014 * push - 0.102 * ease(f, 95, 132)))
    roll = curve(f, (0, 0), (57, 0), (81, 0.017), (96, -0.031), (113, 0.008), (145, 0))
    angle = (target - camera.location).to_track_quat("-Z", "Y") @ Quaternion((0, 0, 1), roll)
    key(camera, f, camera.location, angle.to_euler())
    # Set matrix directly for diagnostic projection while baking, without evaluating the full graph.
    mat = angle.to_matrix().to_4x4()
    mat.translation = camera.location
    camera.matrix_world = mat
    key(blinker, f, scale=(1, 1, 1 if f % 32 < 18 else 0.002))
    slip = curve(f, (0, 0), (104, 0), (111, 0.039), (115, 0.035), (119, 0.046), (125, 0.044))
    hinge = curve(f, (0, -6), (111, -6), (120, -14), (128, -8), (137, -11), (151, -9.5))
    squash = curve(
        f, (0, 0), (104, 0), (107, 0.036), (112, 0.016), (118, 0.026), (128, 0.021), (147, 0.022)
    )
    key(chair, f, (-0.32 - slip, 0, 0))
    key(back, f, rot=(0, rad(hinge), 0))
    key(pad, f, scale=(1 + 0.49 * squash, 1 + 0.65 * squash, 1 - squash / 0.0905))
    breath = 0.005 * sin((f - 143) * tau / 87) * ease(f, 145, 177)
    reach = curve(
        f,
        (0, 0.1),
        (25, 0.49),
        (36, 0.39),
        (59, 0.73),
        (73, 1),
        (79, 0.89),
        (88, 0.41),
        (97, 0.01),
        (104, 0),
    )
    stagger = curve(
        f,
        (0, 0),
        (58, 0),
        (74, -0.009),
        (84, 0.022),
        (96, -0.039),
        (111, 0.008),
        (126, -0.013),
        (153, -0.006),
    )
    hipx = (
        curve(
            f,
            (0, -0.171),
            (32, -0.148),
            (68, -0.138),
            (78, -0.15),
            (92, -0.213),
            (104, -0.298),
            (116, -0.324),
            (130, -0.302),
            (145, -0.31),
        )
        - slip
    )
    height = curve(f, (0, 0.726), (35, 0.754), (66, 0.77), (80, 0.771), (90, 0.755), (96, 0.724))
    if f >= 96:
        height = 0.724 - (0.724 - 0.562) * ((min(f, 104) - 96) / 8) ** 1.75
    pelvis = V((hipx, stagger, height - squash))
    key(hips, f, pelvis)
    pitch = curve(
        f,
        (0, 17),
        (35, 19),
        (52, 18),
        (72, 23),
        (82, 19),
        (91, 7),
        (99, 2),
        (105, 7),
        (111, 4),
        (119, -8),
        (130, 1),
        (142, -3),
        (157, -1.5),
    )
    lean = curve(f, (0, 1), (55, 3), (73, 6), (86, -3), (97, 8), (108, 2), (124, 6), (148, 4))
    spin = curve(f, (0, -9), (68, -13), (87, -18), (105, -8), (121, -14), (143, -10))
    spine = Euler((rad(lean), rad(pitch), rad(spin)))
    tor = pelvis + V((0, 0, breath))
    key(body, f, tor, spine)
    key(
        hemi,
        f,
        (0, 0, curve(f, (0, 0), (95, 0), (104, 0.019), (109, -0.011), (116, 0.006), (126, 0))),
    )
    headpitch = curve(
        f,
        (0, 8),
        (21, 3),
        (30, 7),
        (45, 1),
        (66, 10),
        (74, 4),
        (82, 7),
        (90, -10),
        (98, -17),
        (105, -6),
        (111, 12),
        (119, -16),
        (126, -6),
        (135, 22),
        (143, 15),
        (157, 23),
        (168, 21),
    )
    yaw = curve(
        f,
        (0, -15),
        (25, -20),
        (33, -11),
        (59, -15),
        (74, -22),
        (92, -34),
        (107, -23),
        (121, -30),
        (145, -26),
    )
    tilt = curve(f, (0, 1), (51, 2), (74, 6), (86, -6), (99, 13), (108, 8), (127, 16), (147, 12))
    skull = tor + spine.to_matrix() @ V(
        (
            0.116 + 0.028 * reach,
            -0.008,
            0.667
            + curve(
                f,
                (0, 0),
                (92, 0),
                (104, 0.022),
                (110, -0.019),
                (121, 0.008),
                (139, -0.016),
                (155, -0.011),
            ),
        )
    )
    key(head, f, skull, tuple(map(rad, (tilt, headpitch, yaw))))
    slide = curve(
        f,
        (0, 0),
        (78, 0.003),
        (94, 0.007),
        (105, 0.004),
        (111, 0.02),
        (117, 0.013),
        (136, 0.024),
        (143, 0.021),
    )
    key(spec, f, (slide * 0.38, 0, -0.12 * slide), (slide * 0.9, slide * 4, 0))
    gape = curve(
        f,
        (0, 0.29),
        (72, 0.53),
        (84, 0.88),
        (91, 1.92),
        (105, 1.5),
        (113, 0.78),
        (120, 1.3),
        (147, 0.58),
        (165, 0.67),
    )
    key(jaw, f, scale=(1, 1, gape))
    eyeopen = curve(
        f,
        (0, 0.57),
        (21, 0.47),
        (24, 0),
        (26, 0.05),
        (30, 0.82),
        (60, 0.42),
        (72, 0.53),
        (79, 0.94),
        (83, 0.13),
        (87, 1),
        (97, 1.15),
        (103, 0.94),
        (106, 0),
        (113, 0.04),
        (120, 0.47),
        (130, 0.26),
        (141, 0),
        (173, 0),
        (187, 0.24),
    )
    scan = curve(
        f,
        (0, -0.16),
        (9, 0.12),
        (11, -0.18),
        (20, 0.14),
        (24, 0),
        (35, 0.2),
        (37, -0.18),
        (53, 0.2),
        (56, -0.15),
        (71, 0.12),
        (76, -0.15),
        (81, 0.21),
        (88, 0.17),
        (99, -0.16),
        (115, 0.1),
        (140, -0.02),
    )
    for side, gaze, lids, brow in eyes:
        drift = curve(f, (0, 0), (76, 0), (89, 0.23), (101, 0.15), (108, 0))
        key(
            gaze,
            f,
            rot=(
                0,
                0.07 + 0.13 * sin(f * 0.17) - drift * 1.97 if f < 140 else 0.1,
                scan - side * (0.205 - drift),
            ),
        )
        key(lids[0], f, rot=(0, 0.105 - eyeopen * 0.78, 0))
        key(lids[1], f, rot=(0, 0.105 + eyeopen * 0.38, 0))
        key(
            brow,
            f,
            (
                0,
                0,
                0.043 + 0.019 * eyeopen + 0.007 * side * sin(f * 0.135) * (1 - ease(f, 108, 140)),
            ),
            (side * (0.25 - 0.48 * eyeopen), 0, 0),
        )
    for side, ankle, leg, arm, hand, thumb, fingers in limbs:
        root = pelvis + V((0, 0.103 * side, 0.005))
        knee = two_link(root, ankle, 0.425, 0.431, (1, 0.22 * side, 0))
        leg.pose(f, root, knee, ankle)
        shrug = curve(
            f,
            (0, 0),
            (74, 0.024),
            (86, 0.004),
            (98, 0.031),
            (105, 0.05),
            (110, -0.009),
            (120, 0.013),
            (137, -0.021),
            (156, -0.03),
        )
        shoulder = tor + spine.to_matrix() @ V((0.012, 0.213 * side, 0.416 + shrug))
        if side < 0:
            wx = curve(
                f,
                (0, 0.338),
                (60, 0.355),
                (72, 0.354),
                (82, 0.381),
                (86, 0.373),
                (91, 0.293),
                (94, 0.206),
                (98, 0.173),
                (105, 0.138),
                (116, -0.046),
                (123, -0.242),
                (134, -0.157),
                (145, -0.212),
                (161, -0.193),
            )
            wz = curve(
                f,
                (0, 0.83),
                (54, 0.834),
                (74, 0.881),
                (84, 0.809),
                (89, 0.803),
                (93, 0.805),
                (97, 0.74),
                (105, 0.611),
                (116, 0.439),
                (126, 0.267),
                (136, 0.323),
                (151, 0.299),
                (166, 0.307),
            )
            wy = curve(
                f,
                (0, -0.20),
                (69, -0.186),
                (86, -0.254),
                (99, -0.334),
                (110, -0.372),
                (130, -0.356),
                (155, -0.352),
            )
            flex = curve(
                f,
                (0, 0.23),
                (68, 0.23),
                (77, 0.06),
                (86, 0.02),
                (92, 0.31),
                (100, 0.51),
                (115, 0.29),
                (131, 0.72),
                (156, 0.55),
            )
            palmangle = curve(
                f,
                (0, 3),
                (70, 1),
                (81, -9),
                (87, 0),
                (92, -19),
                (102, 19),
                (109, 34),
                (126, 92),
                (138, 62),
                (160, 78),
            )
        else:
            wx = curve(
                f,
                (0, 0.407),
                (66, 0.435),
                (77, 0.428),
                (89, 0.406),
                (97, 0.222),
                (110, 0.137),
                (122, 0.025),
                (138, 0.076),
                (163, 0.041),
            )
            wz = curve(
                f,
                (0, 0.84),
                (72, 0.838),
                (84, 0.865),
                (91, 0.843),
                (97, 0.827),
                (100, 0.805),
                (110, 0.665),
                (121, 0.611),
                (131, 0.59),
                (154, 0.589),
            )
            wy = curve(f, (0, 0.089), (79, 0.10), (99, 0.175), (125, 0.172))
            flex = curve(f, (0, 0.26), (75, 0.19), (88, 0.08), (104, 0.31), (132, 0.23))
            palmangle = curve(
                f, (0, 0), (92, 0), (99, 1), (105, 19), (112, 10), (125, 5), (139, 12)
            )
        wrist = V((wx, wy, wz))
        if (wrist - shoulder).length > 0.638:
            wrist = shoulder + (wrist - shoulder).normalized() * 0.638
        elbow = two_link(shoulder, wrist, 0.324, 0.32, (-1, 0.63 * side, -0.94))
        arm.pose(f, shoulder, elbow, wrist)
        key(hand, f, wrist, (rad(7 * side), rad(palmangle), rad(6 * side)))
        key(thumb, f, rot=(0, 0.21 + flex * 0.5, -side * (0.69 - flex * 0.25)))
        for j, (prox, dist) in enumerate(fingers):
            key(
                prox,
                f,
                rot=(
                    0,
                    flex * (0.7 + 0.11 * j),
                    side * (j - 1.5) * (0.087 + (1 - eyeopen) * 0.019),
                ),
            )
            key(dist, f, rot=(0, flex * (0.95 + 0.13 * j), 0))
        if side < 0:
            near = (wrist.copy(), shoulder.copy(), knee.copy())
    poses.append(
        dict(
            f=f,
            head=project(skull),
            seat=project(pelvis),
            hand=project(near[0]),
            shoulder=project(near[1]),
            knee=project(near[2]),
            hip_z=round(pelvis.z, 5),
            pad_z=round(0.4585 - squash, 5),
            hinge=hinge,
        )
    )
(base / "motion.json").write_text(json.dumps(poses, indent=1))
for f, name in [
    (0, "Chase"),
    (70, "Opening"),
    (88, "Blast"),
    (103, "Cut"),
    (104, "Contact"),
    (107, "Compression"),
    (120, "Backstop"),
    (135, "Overshoot"),
    (156, "Release"),
    (195, "Breath"),
]:
    scene.timeline_markers.new(name, frame=f)
scene.frame_set(0)
