"""V6 desk and orbit. Blender units are metres, local action frames start at 0."""

from rig import (
    bpy,
    O,
    scene,
    base,
    V,
    Euler,
    Quaternion,
    pi,
    tau,
    rad,
    sin,
    cos,
    exp,
    random,
    json,
    color,
    material,
    obj,
    mesh,
    loft,
    rings,
    box,
    bevel,
    ball,
    line,
    pole,
    area,
    key,
    group,
    math_sign,
    ink,
    steel,
    gold,
    high,
    edge,
    cold,
    linen,
    braid,
    navy,
    seam,
    hair,
    lip,
    blush,
    shoe,
    mouth,
    crease,
    silver,
    skin,
    fire,
    monitor,
    blinker,
    jaw,
    head,
    body,
    hemi,
    shirt_profile,
    eyes,
    limbs,
    camera,
    camdata,
    curve,
    ease,
    world_to_camera_view,
    poses,
)
from math import asin

rng = random.Random(13705)
scene.name = "01:37 / Last bus home"
scene.world.color = (0.015, 0.026, 0.043)
scene.view_settings.look = "AgX - Medium High Contrast"
scene.render.image_settings.color_depth = "16"
scene.eevee.taa_render_samples = 64
scene.eevee.shadow_ray_count = 4
scene.eevee.shadow_step_count = 10
scene.eevee.use_raytracing = True
scene.eevee.ray_tracing_method = "SCREEN"
scene.eevee.ray_tracing_options.resolution_scale = "2"
scene.eevee.ray_tracing_options.screen_trace_quality = 0.75
scene.eevee.use_fast_gi = True
scene.eevee.fast_gi_distance = 0.22
scene.eevee.fast_gi_quality = 0.65
scene.render.filepath = "//out/frames/f"
letterforms = json.loads((base / "letters.json").read_text(encoding="utf8"))


def text3(name, string, mat, parent, size, pos, depth=0.016):
    data = bpy.data.curves.new(name, "CURVE")
    data.dimensions = "2D"
    data.fill_mode = "BOTH"
    data.resolution_u = 3
    data.extrude = depth
    x = -sum(letterforms[ch]["width"] for ch in string) / 2
    for ch in string:
        for contour in letterforms[ch]["paths"]:
            if len(contour) < 2:
                continue
            spline = data.splines.new("BEZIER")
            spline.use_cyclic_u = True
            spline.bezier_points.add(len(contour) - 1)
            for pt, (left, p, right) in zip(spline.bezier_points, contour):

                def v(a):
                    return ((x + a[0]) * 0.001, a[1] * 0.001 - 0.38, 0)

                pt.co = v(p)
                pt.handle_left_type = pt.handle_right_type = "FREE"
                pt.handle_left = v(left)
                pt.handle_right = v(right)
        x += letterforms[ch]["width"]
    result = obj(name, data, parent, pos, mat)
    result.scale = (size,) * 3
    result.rotation_euler.x = pi / 2
    return result


def drop(prefixes):
    for item in list(scene.objects):
        if item.name.split(".")[0] in prefixes:
            bpy.data.objects.remove(item, do_unlink=True)


def linked(name):
    return [o for o in scene.objects if o.name.split(".")[0] == name]


def change_mat(o, m):
    o.material_slots[0].link = "OBJECT"
    o.material_slots[0].material = m


def pointlight(name, loc, power, tint, radius):
    d = bpy.data.lights.new(name, "POINT")
    d.energy = power
    d.color = tint
    d.shadow_soft_size = radius
    d.use_shadow = False
    return obj(name, d, loc=loc)


def cast(name, mat, weight):
    p = mat.node_tree.nodes.get("Principled BSDF")
    p.inputs[name].default_value = weight


def smooth_path(f, anchors):
    # Cubic Hermite on unevenly timed targets, including hold poses at both ends.
    for i, (a, x) in enumerate(anchors[:-1]):
        b, y = anchors[i + 1]
        if f > b:
            continue
        t = min(1, max(0, (f - a) / (b - a)))
        p, w = anchors[max(0, i - 1)]
        q, z = anchors[min(len(anchors) - 1, i + 2)]
        return (
            x
            + (y - x) * t * t * (3 - 2 * t)
            + (b - a) * t * (1 - t) * ((y - w) * (1 - t) / (b - p) - (z - x) * t / (q - a))
        )
    return anchors[-1][1]


# Repurpose only the actor controllers, the chair suspension and workstation footprint.
drop(
    {
        "Wall clock",
        "Bakelite",
        "Minute ticks",
        "01:37",
        "Clock axle",
        "Time",
        "Time on screen",
        "Script",
        "Bookcase",
        "Monograph",
        "Spine",
        "Telephone wire",
        "Curtain pleat",
        "Clock pool",
        "Glint",
        "Display reflection",
        "Lash",
        "Temple lock",
        "Wispy crown",
        "Swept temple",
        "Sculpted face",
        "Bridge and soft nose",
        "Ala",
        "Nostril",
        "Stubble",
        "Nasolabial crease",
        "Forehead crease",
        "Tired arc",
        "Brows",
        "Lip",
        "Breath",
        "Nail",
        "Lacing",
        "Palm",
        "Digit",
        "Thenar",
        "Thumb tip",
        "Horn button",
        "Ribbed hem",
        "Worn tee",
        "Rumpled indigo cardigan",
        "Folded edge",
        "Tailor stitch",
        "Knit collar",
        "Collar crease",
        "Welt",
    }
)
group("08 / Props • brass alarm and midnight desk")
red = material("Enamel • dried persimmon", "a3412d", 0.28, 0.25, 32)
outer = material("Turquoise hammertone", "316361", 0.32, 0.31, 160)
clockface = material("Smoked acrylic", "231723", 0.19, 0.32)
led = material("Orange amber LED", "ff802c", 0.23, glow=4.9)
ledoff = material("Blank segment", "422126", 0.38)
trim = material("Polished edge", "d99654", 0.24, 0.67)
clock = obj("ALARM / physical 7-segment display", loc=(0.786, -0.298, 0.853))
clock.rotation_euler = (rad(-7), 0, rad(14))
box("Pressed case", O, (0.308, 0.097, 0.134), outer, 0.022, clock)
box("Brass bezel", (0, -0.039, 0), (0.295, 0.032, 0.122), trim, 0.015, clock)
box("Rubber seal", (0, -0.05, 0), (0.286, 0.019, 0.116), ink, 0.009, clock)
box("Black glass", (0, -0.057, 0), (0.278, 0.01, 0.109), clockface, 0.005, clock)
for x in [-0.097, 0.097]:
    ball("Rubber foot", (x, 0, -0.067), (0.022, 0.023, 0.014), ink, clock)
    for z in [-0.049, 0.049]:
        ball("Screw", (x * 1.433, -0.061, z), (0.0038, 0.002, 0.0038), gold, clock)
        box(
            "Screw slot",
            (x * 1.433, -0.063, z),
            (0.0042, 0.001, 0.0007),
            ink,
            0,
            clock,
            (0, x * 9 + z, 0),
        )
for i in range(3):
    box(
        "Alarm switch",
        (-0.107 + 0.036 * i, 0.0, 0.069),
        (0.029, 0.043, 0.012),
        linen,
        0.004,
        clock,
    )
box("Snooze", (0.064, 0, 0.07), (0.103, 0.046, 0.012), red, 0.006, clock)
for n in range(15):
    box("Vent slit", (0.154, -0.029 + n * 0.004, 0.0), (0.001, 0.002, 0.075), ink, 0.0004, clock)
for x, num in zip([-0.090, -0.036, 0.034, 0.088], ["abcdef", "bc", "abcdg", "abc"]):
    for seg, dx, dz, vertical in [
        ("a", 0, 0.036, 0),
        ("b", 0.019, 0.018, 1),
        ("c", 0.019, -0.018, 1),
        ("d", 0, -0.036, 0),
        ("e", -0.019, -0.018, 1),
        ("f", -0.019, 0.018, 1),
        ("g", 0, 0, 0),
    ]:
        points = [
            (-0.016, 0),
            (-0.012, -0.0036),
            (0.012, -0.0036),
            (0.016, 0),
            (0.012, 0.0036),
            (-0.012, 0.0036),
        ]
        if vertical:
            points = [(-v, u) for u, v in points]
        rows = [
            [(x + u + dx + (v + dz) * 0.084, y, dz + v) for u, v in points]
            for y in (-0.0625, -0.0645)
        ]
        bevel(
            rings(
                "Lit glass" if seg in num else "Dark glass",
                rows,
                led if seg in num else ledoff,
                clock,
            ),
            0.00045,
        )
for z in [-0.014, 0.014]:
    ball("Separator", (0, -0.064, z), (0.004, 0.002, 0.004), led, clock)
for i in range(4):
    box(
        "Indicator",
        (0.125, -0.063, 0.033 - i * 0.009),
        (0.007, 0.002, 0.0025),
        led if i == 0 else ledoff,
        0,
        clock,
    )
pointlight("Clock spill", (0.805, -0.406, 0.828), 0.38, (1, 0.21, 0.036), 0.07)
# A ruled notebook, thumbed corners, bookmark and a pencil with a worn eraser.
book = obj("Open notebook", loc=(0.615, -0.319, 0.782))
book.rotation_euler.z = rad(7)
box("Cover", O, (0.172, 0.098, 0.009), seam, 0.004, book)
box("Leaves", (0, 0, 0.007), (0.165, 0.096, 0.009), linen, 0.003, book)
for i in range(8):
    box("Ruling", (0.006, -0.038 + 0.01 * i, 0.012), (0.143, 0.00045, 0.00045), navy, 0, book)
for i in range(9):
    y = -0.042 + 0.01 * i
    line(
        "Wire binding", [(-0.09, y, 0), (-0.083, y, 0.022), (-0.075, y, 0.011)], 0.001, steel, book
    )
pole("Pencil", (-0.061, -0.006, 0.018), (0.074, 0.026, 0.018), 0.0045, braid, book)
pole("Graphite", (-0.072, -0.008, 0.018), (-0.061, -0.006, 0.018), 0.0003, hair, book, 0.0045)
pole("Eraser", (0.073, 0.026, 0.018), (0.084, 0.029, 0.018), 0.0046, lip, book)
for n in range(8):
    line(
        "Long grain",
        [
            (0.42, -0.370, 0.738 + 0.002 * n),
            (0.765, -0.370, 0.738 + 0.002 * n + rng.uniform(-0.001, 0.001)),
            (1.48, -0.370, 0.739 + 0.002 * n),
        ],
        0.00048,
        braid if n % 4 == 0 else hair,
        widths=[0.04, 0.6, 0.1],
    )
for p in linked("Coffee"):
    change_mat(p, red)
line(
    "Cup rim",
    [
        (1.095 + 0.065 * cos(i * pi / 24), -0.188 + 0.065 * sin(i * pi / 24), 0.938)
        for i in range(48)
    ],
    0.003,
    linen,
    cycle=True,
)
for i in range(3):
    line(
        "Glaze",
        [
            (
                1.095 + 0.062 * cos(j * tau / 48),
                -0.188 + 0.062 * sin(j * tau / 48),
                0.891 + i * 0.005,
            )
            for j in range(48)
        ],
        0.0018,
        braid,
        cycle=True,
    )
for o in linked("Screen"):
    change_mat(o, material("Editor", "0b222b", 0.47, glow=0.24))
monitor.rotation_euler.z = rad(-51)
for j in range(3):
    ball(
        "Window controls",
        (-0.286 + j * 0.016, -0.033, 0.588),
        (0.004, 0.0008, 0.004),
        [red, led, cold][j],
        monitor,
    )
for i in range(18):
    z = 0.56 - 0.019 * i
    box("Line number", (-0.286, -0.032, z), (0.012, 0.001, 0.004), shoe, 0, monitor)
    x = -0.249 + 0.019 * (i % 5)
    for part in range(rng.randint(2, 6)):
        w = rng.uniform(0.016, 0.083)
        box(
            "Syntax",
            (x + 0.5 * w, -0.033, z),
            (w, 0.001, 0.0045),
            rng.choice([edge, navy, cold, high, braid]),
            0,
            monitor,
        )
        x += w + 0.01
for i in range(4):
    for j in range(6):
        box(
            "Minimap",
            (0.265 + 0.006 * i, -0.033, 0.55 - 0.022 * j),
            (0.003, 0.002, 0.009 + rng.random() * 0.009),
            navy if i else cold,
            0,
            monitor,
        )
blinker.location = (0.064, -0.035, 0.239)
for i in range(2):
    note = obj("Post-it", parent=monitor, loc=(0.088 + i * 0.084, -0.043, 0.204 + 0.009 * i))
    note.rotation_euler.y = 0.06 - i * 0.19
    box("Folded note", O, (0.079, 0.002, 0.067), linen if i else braid, 0.0009, note)
    for j in range(3):
        box(
            "Pencil scribble",
            (-0.008, -0.0016, 0.016 - 0.009 * j),
            (0.04 - rng.random() * 0.023, 0.0006, 0.0013),
            hair,
            0,
            note,
        )

# Wood panelled room, amber wall lights and a deep window reveal.
group("09 / Rain window and shelves")
plaster = material("Ultramarine wall", "273e48", 0.96, grain=15)
wood = material("Worn mahogany", "593730", 0.58, grain=9)
maple = material("Honey maple", "985337", 0.45, grain=17)
box("End wall", (-1.88, -0.51, 1.57), (0.16, 4.9, 3.54), plaster, 0.025)
box("Return wall", (1.998, 0.61, 1.86), (0.09, 5, 4), plaster, 0.008)
box("Over window", (0, 1.155, 2.63), (4, 0.16, 1.38), plaster, 0.01)
for n in range(19):
    z = 1.958 - 0.034 * n
    x = 0.48
    box("Blind slat", (x, 0.996, z), (2.81, 0.05, 0.007), wood, 0.003, angle=(rad(-31), 0, 0))
for x in (-0.84, 0.23, 1.67):
    pole("Silk cord", (x, 0.97, 1.31), (x, 0.97, 2.12), 0.002, linen)
for i in range(15):
    x = -1.45 + i * 0.038
    line(
        "Curtain",
        [(x - 0.085, 0.96, 0.034), (x - 0.025, 0.99, 1), (x + 0.04, 0.95, 2.18)],
        0.04,
        navy if i % 2 == 0 else seam,
    )
for o in linked("Distant room"):
    o.scale = (rng.uniform(0.8, 1.26), 1, rng.uniform(0.6, 1.42))
    o.location.z += rng.uniform(-0.009, 0.009)
for o in linked("Blue haze"):
    change_mat(o, material("After midnight", "153459", glow=0.33))
for i in range(140):
    x = rng.uniform(-1, 1.85)
    z = rng.uniform(0.42, 1.86)
    ball("Raindrop", (x, 1.059, z), (0.0017, 0.001, 0.004), steel, count=8)
    if i % 3 == 0:
        line(
            "Rain trail",
            [(x, 1.059, z), (x + 0.001, 1.059, z + 0.041), (x - 0.002, 1.059, z + 0.092)],
            0.0006,
            edge,
            widths=[1, 0.4, 0.02],
        )
for i in range(12):
    x = -1.31 + i * 0.208
    box("Wainscot", (x, 1.009, 0.163), (0.201, 0.048, 0.33), wood, 0.006)
box("Upright", (-1.74, 0.17, 0.99), (0.041, 1.28, 1.968), wood, 0.012)
for side in (-0.512, 0.815):
    box("Gable", (-1.592, side, 1.023), (0.358, 0.041, 2.028), wood, 0.009)
for k in range(6):
    z = 0.139 + 0.352 * k
    box("Oak shelf", (-1.582, 0.151, z), (0.366, 1.362, 0.026), maple, 0.006)
    for j in range(18):
        if k == 5 or (k == 3 and 5 <= j < 14) or (k == 2 and j > 10):
            continue
        y = -0.44 + 0.068 * j
        h = rng.uniform(0.151, 0.302)
        w = rng.uniform(0.029, 0.066)
        book = obj("Dog-eared volume", loc=(-1.55 + rng.uniform(0, 0.037), y, z + 0.013))
        book.rotation_euler.x = 0.17 if j == 17 else rng.uniform(-0.015, 0.015)
        box(
            "Book cloth",
            (0, 0, h / 2),
            (0.205, w, h),
            rng.choice([red, navy, outer, linen, wood, shoe, maple]),
            0.006,
            book,
        )
        for a in (0.15, 0.8, 0.85):
            box("Gilt", (0.103, 0, h * a), (0.002, w * 0.88, 0.003), gold, 0.001, book)
        box("Stamped title", (0.103, 0, h * 0.58), (0.002, w * 0.23, h * 0.26), linen, 0.001, book)
# small practical shelf lamp
pole("Ceramic base", (-1.51, 0.148, 1.216), (-1.51, 0.148, 1.355), 0.052, outer, r2=0.028)
pole("Linen shade", (-1.51, 0.148, 1.305), (-1.51, 0.148, 1.48), 0.134, fire, r2=0.082)
pointlight("Sconce", (-1.27, 0.111, 1.366), 12, (1, 0.367, 0.128), 0.24)
for x, y, z, s in [
    (-0.778, 0.89, 0.383, 0.77),
    (0.113, 0.89, 0.383, 0.52),
    (1.27, 0.35, 0.78, 0.40),
    (-1.461, 0.58, 0.858, 0.45),
]:
    basepot = obj("Pothos", loc=(x, y, z))
    basepot.scale = (s,) * 3
    pole("Terracotta", (0, 0, 0), (0, 0, 0.194), 0.099, red, basepot, 0.136)
    pole("Rim", (0, 0, 0.159), (0, 0, 0.195), 0.142, maple, basepot)
    for k in range(24):
        a = k * tau / 24
        span = rng.uniform(0.09, 0.34)
        rise = rng.uniform(0.22, 0.54)
        end = (span * cos(a), span * sin(a), rise)
        line(
            "Stem",
            [(0, 0, 0.18), (0.42 * end[0], 0.42 * end[1], 0.25 + 0.48 * rise), end],
            0.004,
            outer,
            basepot,
        )
        leaf = ball("Leaf", end, (0.108, 0.041, 0.009), outer if k % 2 else seam, basepot, 12)
        leaf.rotation_euler = (0.36, rng.uniform(-0.09, 0.75), a)
for o in linked("Floorboard"):
    change_mat(o, wood)
# distressed braided rug
rug = obj("Carpet", loc=(-0.14, 0, -0.001))
rug.rotation_euler.z = 0.18
box("Rug", O, (2.3, 1.81, 0.007), material("Indigo rug", "294048", grain=203), 0.003, rug)
for i in range(8):
    for side in (-1, 1):
        xx = 1.12 - i * 0.012
        yy = 0.872 - i * 0.012
        line(
            "Woven stripe",
            (
                [(-xx, side * yy, 0.004), (xx, side * yy, 0.004), (xx * side, -yy, 0.004)]
                if side == 1
                else [(xx, -yy, 0.004), (-xx, -yy, 0.004), (-xx, yy, 0.004)]
            ),
            0.0024,
            braid if i % 4 == 0 else seam,
            rug,
            linear=True,
        )
for i in range(23):
    x = -0.94 + 0.086 * i
    for side in (-1, 1):
        line(
            "Carpet diamond",
            [
                (x + 0.032 * cos(a * pi / 2), side * 0.70 + 0.052 * sin(a * pi / 2), 0.004)
                for a in range(4)
            ],
            0.0023,
            edge,
            rug,
            cycle=True,
            linear=True,
        )
# light from the lamp hits his cheek, the keyboard projects a finer cool edge.
for lightname, power in [
    ("Amber key", 33),
    ("Cold phosphor", 5.6),
    ("Warm bounce", 11),
    ("Night rim", 43),
]:
    bpy.data.lights[lightname].energy = power
area("Window fill", (0.28, 0.738, 1.536), (-0.31, -0.1, 0.78), 13, (0.15, 0.53, 1), 0.85)
area("Bookcase edge", (-0.94, -0.734, 1.81), (-1.48, 0.35, 0.73), 7, (0.96, 0.479, 0.265), 0.72)
area("Edge of slipper", (0.506, -0.94, 0.46), (-0.22, 0.12, 0.11), 2, (1, 0.46, 0.25), 0.75)
area("Soft key", (0.34, -1.02, 2), (0.03, -0.03, 1.16), 7, (1, 0.56, 0.327), 0.72)

# Portrait. The nose, bags under the eyes, stubble and eyelid sockets share
# one field, including the colour pass. No texture files or external images.
group("10 / Portrait • short beard and reading glasses")
face_tone = material("Cheek colour", "e69768", 0.53, grain=415)
cast("Subsurface Weight", face_tone, 0.078)
cast("Specular IOR Level", face_tone, 0.27)
face_nodes = face_tone.node_tree
attribute = face_nodes.nodes.new("ShaderNodeVertexColor")
attribute.layer_name = "Complexion"
face_nodes.links.new(
    attribute.outputs["Color"], face_nodes.nodes["Principled BSDF"].inputs["Base Color"]
)
face_nodes.nodes["Bump"].inputs["Distance"].default_value = 0.00035
shape = [
    (-0.173, 0.003, 0.004, 0.052),
    (-0.165, 0.066, 0.072, 0.058),
    (-0.146, 0.108, 0.105, 0.04),
    (-0.124, 0.125, 0.135, 0.025),
    (-0.091, 0.144, 0.148, 0.012),
    (-0.048, 0.149, 0.157, 0.007),
    (-0.004, 0.153, 0.152, 0.002),
    (0.042, 0.157, 0.154, 0),
    (0.092, 0.149, 0.153, -0.004),
    (0.134, 0.132, 0.139, -0.014),
    (0.164, 0.106, 0.118, -0.029),
    (0.183, 0.072, 0.082, -0.037),
    (0.197, 0.019, 0.028, -0.039),
    (0.199, 0.004, 0.005, -0.039),
]


def section(z):
    return smooth_path(z, [(row[0], V(row[1:])) for row in shape])


def contour(z, a):
    rx, ry, offset = section(z)
    y = ry * sin(a)
    x = offset + rx * cos(a)

    def g(u, v, w, h):
        return exp(-(((z - u) / h) ** 2) - ((abs(y) - v) / w) ** 2)

    forward = max(0, cos(a)) ** 0.64
    nose = (
        0.041 * g(-0.038, 0, 0.032, 0.028)
        + 0.029 * g(0.0, 0, 0.021, 0.061)
        + 0.028 * g(-0.047, 0.028, 0.016, 0.016)
    )
    cheek = 0.022 * g(-0.045, 0.091, 0.045, 0.043) + 0.011 * g(-0.12, 0.087, 0.038, 0.036)
    socket = (
        -0.021 * g(0.009, 0.064, 0.041, 0.032)
        + 0.015 * g(0.052, 0.064, 0.04, 0.019)
        + 0.013 * g(-0.034, 0.069, 0.049, 0.016)
    )
    mouthshape = (
        0.019 * g(-0.084, 0, 0.06, 0.025)
        - 0.003 * g(-0.106, 0, 0.042, 0.012)
        + 0.017 * g(-0.133, 0, 0.049, 0.022)
    )
    x += forward * (nose + cheek + socket + mouthshape)
    return V((x, y, z))


def at(y, z):
    return contour(z, asin(max(-1, min(1, y / section(z).y))))


rows = []
complexion = []
for j in range(126):
    z = -0.173 + 0.372 * j / 125
    ring = []
    for k in range(164):
        a = (k / 164 - 0.5) * tau
        point = contour(z, a)
        ring.append(point)
        x, y, _ = point

        def tint(cz, cy, width, height):
            return exp(-(((z - cz) / height) ** 2) - ((abs(y) - cy) / width) ** 2) * max(0, cos(a))

        c = V(color("e99e74")[:3])
        c = c.lerp(
            V(color("cc5743")[:3]),
            0.65 * tint(-0.05, 0.106, 0.044, 0.037) + 0.6 * tint(-0.042, 0, 0.041, 0.025),
        )
        c = c.lerp(V(color("775052")[:3]), 0.86 * tint(-0.011, 0.068, 0.046, 0.031))
        beard = ease(-z, 0.076 + 0.018 * cos(y * 42), 0.13) * ease(x, -0.002, 0.113)
        c = c.lerp(V(color("644540")[:3]), beard * 0.47)
        complexion.extend((*c, 1))
    rows.append(ring)
face = rings("Cheek • brow • nose • chin", rows, face_tone, head)
face.data.color_attributes.new(
    name="Complexion", type="FLOAT_COLOR", domain="POINT"
).data.foreach_set("color", complexion)
for j in range(3):
    pts = [
        at(i * 0.009, 0.084 + 0.012 * j - 0.006 * cos(i * 0.27) + 0.002 * sin(i * 0.6))
        for i in range(-8, 9)
    ]
    line(
        "Expression line",
        pts,
        0.00095,
        blush,
        head,
        widths=[0.01 + sin(pi * k / 16) for k in range(17)],
    )
for side in (-1, 1):
    p = at(side * 0.023, -0.055)
    n = ball("Nostril", p, (0.003, 0.007, 0.003), crease, head)
    n.rotation_euler = (side * -0.12, 0.54, side * 0.13)
    for j in range(2):
        pts = [
            at(
                side * (0.034 + i * 0.0034),
                -0.03 - 0.008 * j - 0.007 * sin(i * pi / 16) + 0.00054 * i,
            )
            for i in range(17)
        ]
        line(
            "Laughter line",
            pts,
            0.0014,
            crease if not j else blush,
            head,
            widths=[0.02 + sin(pi * k / 16) for k in range(17)],
        )
    for j in range(128):
        y = rng.uniform(0.008, 0.127) * side
        z = rng.uniform(-0.145, -0.061)
        if (
            abs(y) > section(z).y * 0.92
            or (abs(y) < 0.05 and z > -0.106)
            or abs(y) < 0.105
            and z > -0.08
        ):
            continue
        p = at(y, z)
        b = at(y + side * 0.0005, z + rng.uniform(0.001, 0.004))
        line(
            "Pepper",
            [p, b + V((0.00045, 0, 0))],
            rng.uniform(0.00034, 0.0008),
            hair if j % 4 else crease,
            head,
            widths=[0.75, 0.15],
            linear=True,
        )
    pts = [at(side * (0.042 + 0.025 * sin(i * 0.18)), -0.057 - 0.0048 * i) for i in range(12)]
    line(
        "Smile fold",
        pts,
        0.00078,
        blush,
        head,
        widths=[0.02 + sin(pi * i / 11) for i in range(12)],
    )

# The lips and the cavity share one contour. Each corner can pull sideways
# without detaching from the skin when the upper lip catches on a breath.
jaw.animation_data_clear()
jaw.location = O
jaw.scale = (1, 1, 1)
rouge = material("Carmine lip", "9d4439", 0.54)
inside = material("Shadow under teeth", "350f1e", 0.83)
tongue = material("Lower reflected light", "8c3842", 0.55)


def lip_rows(gape, pull):
    rows = []
    for i in range(49):
        u = i / 24 - 1
        y = 0.035 * u * (1 - 0.09 * gape)
        width = max(0, 1 - u * u) ** 0.68
        centre = -0.088 + 0.002 * u + pull * (0.0035 - 0.009 * u) * (1 - width)
        top = centre + width * (0.006 * gape + 0.0014 * sin(4 * u) ** 2)
        low = centre - width * (0.010 * gape + 0.0008)
        row = []
        for z, depth in [
            (low - 0.008 * width, -0.001),
            (low - 0.004 * width, 0.0045),
            (low, 0.0035),
            (low + 0.001 * width, 0.0014),
            (low + (top - low) * 0.22, 0.0015),
            (top, 0.0012),
            (top + 0.001 * width, 0.004),
            (top + 0.004 * width, 0.0037),
            (top + 0.006 * width, -0.001),
        ]:
            row.append(at(y, z) + V((depth * width + 0.0007, 0, 0)))
        rows.append(row)
    return [pt for row in rows for pt in row]


lip_mesh = mesh(
    "Crooked smile",
    lip_rows(0.12, 0),
    [(i, i + 9, i + 10, i + 1) for i in range(48 * 9) if i % 9 != 8],
    lip,
    jaw,
)
for m in [rouge, inside, tongue]:
    lip_mesh.data.materials.append(m)
for poly in lip_mesh.data.polygons:
    poly.material_index = [0, 0, 1, 3, 2, 2, 1, 1][poly.index % 8]
lip_mesh.shape_key_add(name="Basis")
open_lip = lip_mesh.shape_key_add(name="Lost breath")
curl_lip = lip_mesh.shape_key_add(name="One corner catches")
for shape_key, coords_list in [(open_lip, lip_rows(1.75, 0)), (curl_lip, lip_rows(0.12, 1))]:
    shape_key.data.foreach_set("co", [v for pt in coords_list for v in pt])
lip_mesh.modifiers.new("Lip contour", "SUBSURF").render_levels = 2

for side, gaze, lids, brow in eyes:
    eye = gaze.parent
    eye.location = (0.121, 0.062 * side, 0.007)
    eye.scale = (0.95, 0.93, 0.91)
    for up, hinge in zip((1, -1), lids):
        arc = [
            (0.0479 * cos(b), 0.0479 * sin(b), up * 0.0006)
            for b in [(k - 12) * 0.111 for k in range(25)]
        ]
        line(
            "Lid margin",
            arc,
            0.0022,
            hair if up > 0 else crease,
            hinge,
            widths=[0.14 + sin(k * pi / 24) for k in range(25)],
        )
    for j in range(11):
        dy = rng.uniform(-0.005, 0.004)
        dx = rng.uniform(-0.002, 0.002)
        line(
            "Arch",
            [
                (0.031 + dx, -side * 0.044, -0.004 + dy),
                (0.029 + dx, -side * 0.029, 0.003 + dy),
                (0.022 + dx, side * 0.003, 0.012 + dy),
                (0.009 + dx, side * 0.037, 0.006 + dy),
                (-0.005 + dx, side * 0.052, -0.006 + dy),
            ],
            0.0037 if j == 0 else 0.0018,
            hair if j != 1 else silver,
            brow,
            widths=[0.2, 1, 0.96, 0.61, 0.05],
        )
    glint = ball("Corneal glint", (0.046, -0.006, 0.009), (0.0028, 0.0034, 0.0033), high, gaze, 20)
    ball("Key glint", (0.046, 0.008, -0.006), (0.0015, 0.0014, 0.0014), fire, gaze, 12)
    for j in range(21):
        a = j * tau / 21
        line(
            "Iris fibres",
            [(0.044, 0.014 * cos(a), 0.014 * sin(a)), (0.0417, 0.019 * cos(a), 0.019 * sin(a))],
            0.00055,
            gold if j % 3 == 1 else hair,
            gaze,
            linear=True,
        )
for o in linked("Acetate rim"):
    side = math_sign(o.location.y)
    o.location.x = 0.208
    o.location.y = side * 0.068
    o.scale.z = 0.87
    for j in range(4):
        line(
            "Reflected line",
            [
                (0.002, -0.042 + 0.0008 * j, 0.026 - 0.004 * j),
                (0.0025, -0.022 + 0.006 * sin(j), 0.028 - 0.004 * j),
            ],
            0.0008,
            cold,
            o,
            widths=[0.4, 0.96],
        )
    for z in [0.006, 0.016]:
        ball("Rivet", (0.001, side * 0.057, z), (0.003, 0.003, 0.0024), gold, o, 12)
for o in linked("Bridge"):
    o.location.x += 0.012
for o in linked("Temple"):
    o.scale.x = 1.07
for o in linked("Hinge pin"):
    o.location.x += 0.012
cast("Roughness", hair, 0.42)
# Fluted, slightly disordered locks. A high temple, a grey streak and three
# rebellious tufts make the outline readable both in profile and overhead.
charcoal = material("Blue black roots", "211c24", 0.58, grain=150)
sable = material("Warm tip", "412e2c", 0.48, grain=160)
for side in [-1, 1]:

    def lockpoint(u, v, depth):
        angle = 1.077 + 0.27 * u + 1.82 * v + 0.036 * sin(v * 15 + u * 5)
        angle = min(angle, 3.153) * side
        bottom = -0.058 + 0.097 * exp(-(((v - 0.22) / 0.195) ** 2)) - 0.056 * v
        top = 0.056 + 0.13 * sin((v**0.68) * pi * 0.61) + 0.007 * sin(17 * v)
        z = bottom + (top - bottom) * u
        return contour(z, angle) + V((cos(angle), sin(angle), u * 0.6)) * depth

    rows = [[lockpoint(j / 24, k / 62, 0.003) for k in range(63)] for j in range(25)]
    mesh(
        "Sideburn and nape",
        [v for row in rows for v in row],
        [
            (j * 63 + k, j * 63 + k + 1, j * 63 + k + 64, j * 63 + k + 63)
            for j in range(24)
            for k in range(62)
        ],
        charcoal,
        head,
    )
    for j in range(134):
        v = rng.uniform(0.003, 0.78)
        u = rng.uniform(0.05, 0.99)
        a = rng.uniform(-0.23, 0.14)
        length = rng.uniform(0.085, 0.29)
        pts = [
            lockpoint(
                min(1.009, max(-0.02, u + a * q / 5 + 0.056 * sin(q * 0.6))),
                min(1, v + q * length / 5),
                0.004 + 0.005 * sin(q * pi / 5),
            )
            for q in range(6)
        ]
        line(
            "Combed lock",
            pts,
            rng.uniform(0.0016, 0.0053),
            rng.choice([sable, hair, charcoal, hair]) if j % 11 else silver,
            head,
            widths=[0.045, 0.77, 1, 0.8, 0.49, 0.02],
        )
for i in range(41):
    off = rng.uniform(-0.041, 0.032)
    up = rng.uniform(-0.008, 0.013)
    line(
        "Whorl",
        [
            (-0.124, -0.084, 0.076),
            (-0.114 + off * 0.45, -0.099, 0.142),
            (-0.086 + off, -0.037, 0.201),
            (-0.037 + off, 0.025, 0.206 + up),
            (0.018 + off, 0.068, 0.172 + up),
        ],
        rng.uniform(0.0012, 0.0047),
        rng.choice([sable, hair, charcoal, silver if i % 5 == 0 else hair]),
        head,
        widths=[0.9, 1, 0.79, 0.56, 0.04],
    )
for i in range(6):
    line(
        "Cowlick",
        [
            (-0.107, -0.03, 0.164),
            (-0.078, -0.035, 0.197),
            (-0.035 + i * 0.003, -0.043, 0.228 - i * 0.003),
            (-0.026 + i * 0.004, -0.051, 0.219 - i * 0.004),
        ],
        0.002,
        hair,
        head,
        widths=[0.6, 0.97, 0.54, 0.05],
    )
# Broad wool over a cream waffle-knit tee, rolled seams, pocket and pencil.
group("11 / Costumes and gestures")
cast("Sheen Weight", navy, 0.33)
cord = material("Cable knit", "315165", 0.89, grain=194)
cast("Sheen Weight", cord, 0.26)


def cloth(z, a, lift=0):
    rx, ry, offset = smooth_path(z, [(s[0], V(s[1:])) for s in shirt_profile])
    tension = (
        0.005 * sin(56 * z + 6 * sin(a * 1.5)) + 0.003 * sin(97 * z - 6 * cos(a * 2))
    ) * exp(-(((z - 0.15) / 0.16) ** 2))
    fold = tension + 0.0024 * sin(27 * a + 7 * z) + 0.0025 * sin(17 * a - 4 * z)
    return V(
        (
            offset + (rx + fold + lift) * cos(a),
            (ry + fold + lift) * sin(a),
            z + 0.013 * sin(a * 3 + 0.5) * exp(-(((z - 0.145) / 0.17) ** 2)),
        )
    )


rows = [[cloth(-0.044 + 0.554 * j / 80, tau * k / 108) for k in range(108)] for j in range(81)]
jacket = rings("Heavy cable knit", rows, navy, body)
m = jacket.modifiers.new("Rounded silhouette", "SUBSURF")
m.levels = m.render_levels = 1
rows = []
for j in range(52):
    z = 0.135 + j * 0.00732
    half = 0.04 + 0.51 * ((z - 0.135) / 0.373) ** 1.44
    rows.append([cloth(z, half * k / 11, 0.003) for k in range(-11, 12)])
mesh(
    "Waffle knit",
    [v for row in rows for v in row],
    [
        (j * 23 + k, j * 23 + k + 1, (j + 1) * 23 + k + 1, (j + 1) * 23 + k)
        for j in range(51)
        for k in range(22)
    ],
    linen,
    body,
)
for side in [-1, 1]:
    points = []
    for j in range(81):
        z = -0.018 + 0.00658 * j
        half = 0.04 + 0.51 * (max(0, (z - 0.135) / 0.373)) ** 1.44
        points.append(cloth(z, half * side, 0.006))
    line("Lapelled piping", points, 0.014, cord, body)
    line("Contrast stitch", [p + V((0.01, 0.006 * side, 0)) for p in points], 0.0022, edge, body)
    line(
        "Shawl collar",
        [
            (0.14, side * 0.07, 0.438),
            (0.135, side * 0.084, 0.475),
            (0.08, side * 0.102, 0.503),
            (-0.006, side * 0.089, 0.519),
            (-0.046, 0, 0.513),
        ],
        0.024,
        cord,
        body,
        widths=[0.22, 0.85, 1, 1, 0.83],
    )
    for j in range(5):
        line(
            "Shoulder rib",
            [cloth(0.288 + 0.0049 * k, side * (1.46 + 0.031 * j), 0.0017) for k in range(35)],
            0.0022,
            seam,
            body,
        )
for j in range(5):
    line(
        "Elastic waistband",
        [cloth(-0.019 + j * 0.006, tau * k / 76, 0.004) for k in range(76)],
        0.0028,
        cord,
        hemi,
        True,
    )
for j in range(3):
    z = 0.033 + 0.058 * j
    p = cloth(z, 0, 0.012)
    ball("Horn button", p, (0.006, 0.012, 0.012), gold, body)
    line(
        "Thread",
        [p + V((0.006, -0.002, -0.003)), p + V((0.006, 0.002, 0.003))],
        0.0012,
        seam,
        body,
    )
for side, ankle, leg, arm, hand, thumb, fingers in limbs:
    # Hand planes, nails and skin creases. Flatten the palm toward the knuckles.
    palm = loft(
        "Palm heel",
        [
            (-0.033, 0.026, 0.035, 0),
            (-0.012, 0.031, 0.036, 0),
            (0.016, 0.029, 0.039, 0.001),
            (0.038, 0.029, 0.046, 0),
            (0.063, 0.025, 0.054, -0.002),
            (0.084, 0.021, 0.052, 0.001),
            (0.097, 0.017, 0.041, 0.003),
        ],
        skin,
        hand,
        n=32,
    )
    palm.rotation_euler.y = pi / 2
    for j, (prox, dist) in enumerate(fingers):
        length = [0.087, 0.095, 0.088, 0.072][j]
        for i, joint in enumerate((prox, dist)):
            r = 0.0121 * (1 - 0.062 * i - 0.026 * j)
            h = length * 0.54
            digit = loft(
                "Finger",
                [
                    (-0.010, 0.006, 0.007, 0),
                    (-0.006, r, r, 0),
                    (0.004, r * 1.06, r, 0),
                    (0.009, r * 0.94, r * 0.96, 0.0006),
                    (h * 0.62, r * 0.90, r * 0.94, 0.0003),
                    (h * 0.78, r * 0.96, r * 0.89, 0),
                    (h * 0.92, r * 0.81, r * 0.83, 0),
                    (h, r * 0.48, r * 0.67, 0),
                    (h + 0.001, 0.001, 0.001, 0),
                ],
                skin,
                joint,
                n=16,
            )
            digit.rotation_euler.y = pi / 2
        ball("Nail", (length * 0.371, 0, 0.0095), (0.009, 0.0065, 0.0016), lip, dist, 16)
        for i in range(2):
            line(
                "Fold",
                [
                    (0.001 + i * 0.004, -0.008, 0.008),
                    (-0.001 + i * 0.004, 0, 0.012),
                    (0.001 + i * 0.004, 0.008, 0.008),
                ],
                0.00063,
                blush,
                dist,
                widths=[0.15, 0.85, 0.2],
            )
        line(
            "Tendon",
            [
                (0.014, (j - 1.5) * side * 0.014, 0.023),
                (0.046, (j - 1.5) * side * 0.019, 0.024),
                (0.081, (j - 1.5) * side * 0.024, 0.018),
            ],
            0.003,
            skin,
            hand,
            widths=[0.08, 1, 0.67],
        )
    thenar = loft(
        "Opposable thumb",
        [
            (-0.017, 0.014, 0.022, 0),
            (0.004, 0.025, 0.024, 0.002),
            (0.022, 0.022, 0.023, 0.005),
            (0.043, 0.016, 0.017, 0.009),
            (0.053, 0.016, 0.016, 0.008),
            (0.069, 0.014, 0.015, 0.007),
            (0.079, 0.011, 0.012, 0.006),
            (0.082, 0.004, 0.005, 0.004),
        ],
        skin,
        thumb,
    )
    thenar.rotation_euler.y = pi / 2
    ball("Thumbnail", (0.067, 0, 0.007), (0.011, 0.008, 0.002), lip, thumb)
    for i in range(3):
        line(
            "Shoe lace",
            [
                (0.055 + i * 0.017, -0.041, 0.001 - i * 0.006),
                (0.06 + i * 0.017, 0, 0.012 - i * 0.006),
                (0.055 + i * 0.017, 0.041, 0.001 - i * 0.006),
            ],
            0.0035,
            linen,
            linked("Stationary shoe")[0 if side < 0 else 1],
        )

# Secondary deformation on the knit patterns. Pin edges to the placket,
# not the moving hem. Elbow folds are baked on the matching sleeve keys.
jacket.shape_key_add(name="Basis")
crush = jacket.shape_key_add(name="Gather at waist")
for i, vertex in enumerate(crush.data):
    a = (i % 108) * tau / 108
    z = vertex.co.z
    falloff = sin(a) ** 2 * exp(-(((z - 0.15) / 0.115) ** 2))
    ridge = 0.013 * sin(z * 81 + 5 * cos(a)) + 0.006 * sin(z * 145 - 4 * sin(a))
    vertex.co += V((ridge * cos(a), ridge * sin(a), -0.017 + 0.006 * sin(4 * a))) * falloff
for side, ankle, leg, arm, hand, thumb, fingers in limbs:
    for sleeve in (arm, leg):
        sleeve.obj.modifiers["Round folds"].render_levels = 2
    arm.obj.data.polygons[-2].material_index = 0
    for f, pose_key in enumerate(arm.obj.data.shape_keys.key_blocks):
        straighten = curve(
            f, (0, 0.5), (78, 0.7), (96, 1), (110, 0.3), (126, 0.9), (144, 0.38), (157, 0.54)
        )
        for j, (t, radius) in enumerate(arm.profile):
            if not 0.61 < t < 1.76:
                continue
            ring = pose_key.data[j * 24 : (j + 1) * 24]
            center = sum((v.co for v in ring), V(O)) / 24
            for k, v in enumerate(ring):
                a = tau * k / 24
                fold = sin(42 * t - 2.7 * cos(a) + 1.1 * straighten) * exp(
                    -(((t - 1.04) / 0.31) ** 2)
                )
                v.co += (v.co - center).normalized() * (0.0075 * fold * (1.3 - 0.57 * straighten))
    for j, (prox, dist) in enumerate(fingers):
        ball("Dorsal knuckle", (-0.003, 0, 0.008), (0.013, 0.011, 0.008), skin, prox)
        line(
            "Cuticle",
            [(0.025, -0.005, 0.009), (0.023, 0, 0.011), (0.025, 0.005, 0.009)],
            0.0008,
            blush,
            dist,
        )
    for i in range(3):
        x = 0.047 + 0.008 * i
        line(
            "Palm fold",
            [(x, -0.029, -0.017), (x + 0.006, 0, -0.023), (x + 0.012, 0.033, -0.017)],
            0.00066,
            blush,
            hand,
            widths=[0.12, 1, 0.18],
        )

# Leather rolled seams, hinge and a continuous woven welt on the backrest.
from rig import back, pad, chair, spec, walnut, saddle, lens, iris, pupil

cast("Coat Weight", saddle, 0.24)
cast("Coat Roughness", saddle, 0.39)
cast("Coat Weight", ink, 0.30)
cast("Coat Weight", clockface, 0.45)
cast("Coat Weight", iris, 0.54)
cast("Roughness", pupil, 0.1)
for item in linked("Iris") + linked("Pupil") + linked("Lid skin"):
    item.modifiers.new("Arc", "SUBSURF").render_levels = 1
for item in linked("Iris fibres"):
    item.data.bevel_depth = 0.00029
for item in linked("Pepper"):
    item.data.bevel_depth *= 0.78
for item in linked("Lid skin"):
    change_mat(item, material("Lid • flush", "d5835f", 0.56, grain=280))
for material_ in [walnut, wood, maple]:
    tree = material_.node_tree
    stretch = tree.nodes.new("ShaderNodeVectorMath")
    stretch.operation = "MULTIPLY"
    stretch.inputs[1].default_value = (0.36, 5.6, 9.2)
    tree.links.new(tree.nodes["Texture Coordinate"].outputs["Object"], stretch.inputs[0])
    tree.links.new(stretch.outputs[0], tree.nodes["Noise Texture"].inputs["Vector"])
    cast("Coat Weight", material_, 0.17)
for side in (-1, 1):
    for z in [0.185, 0.345, 0.505]:
        pole("Flush bolt", (0, side * 0.259, z), (0, side * 0.266, z), 0.008, trim, back)
    line(
        "Upholstery edge",
        [
            (0.026, side * 0.245, 0.101),
            (0.03, side * 0.25, 0.215),
            (0.03, side * 0.25, 0.575),
            (0.03, side * 0.24, 0.637),
            (0.03, side * 0.20, 0.652),
        ],
        0.0024,
        edge,
        back,
    )
    for i in range(31):
        x = -0.189 + i * 0.013
        line(
            "Saddle stitch",
            [(x, side * 0.2818, 0.046), (x + 0.008, side * 0.2818, 0.046)],
            0.00098,
            braid,
            pad,
            linear=True,
        )
    pole(
        "Recliner",
        (-0.191, 0.268 * side, 0.355),
        (-0.191, 0.279 * side, 0.355),
        0.028,
        steel,
        chair,
    )
    pole(
        "Recliner brass",
        (-0.191, 0.279 * side, 0.355),
        (-0.191, 0.281 * side, 0.355),
        0.015,
        trim,
        chair,
    )
    line(
        "Heel stitch",
        [
            (-0.064, side * 0.023, -0.058),
            (-0.026, side * 0.06, -0.058),
            (0.087, side * 0.063, -0.058),
            (0.174, side * 0.042, -0.058),
        ],
        0.0016,
        braid,
        linked("Stationary shoe")[0 if side < 0 else 1],
    )
# A dark phone on the far side of the keyboard, face-up next to the monitor.
phone = obj("Handset", loc=(0.514, 0.317, 0.782))
phone.rotation_euler.z = rad(-6)
box("Metal case", O, (0.164, 0.082, 0.012), steel, 0.005, phone)
box("Glass face", (0, 0, 0.006), (0.158, 0.078, 0.003), ink, 0.0014, phone)
phone_light = material("Wake", "281f22", 0.28, glow=0)
box("Display wake", (0, 0, 0.008), (0.146, 0.072, 0.001), phone_light, 0.0004, phone)
for f, power in [(0, 0), (155, 0), (161, 1.2), (170, 0.83), (203, 0.65)]:
    emission = phone_light.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    cast("Emission Color", phone_light, color("ff8b59"))
    emission.default_value = power
    emission.keyframe_insert("default_value", frame=f)
# Reflection changes with the pitch of the glasses. The Fresnel term is weak
# enough to preserve the iris even at the grazing angle of the orbit.
nt = lens.node_tree
fresnel = nt.nodes.new("ShaderNodeFresnel")
fresnel.inputs["IOR"].default_value = 1.5
coating = nt.nodes.new("ShaderNodeMath")
coating.operation = "MULTIPLY_ADD"
coating.inputs[1].default_value = 0.24
coating.inputs[2].default_value = 0.012
nt.links.new(fresnel.outputs[0], coating.inputs[0])
nt.links.new(coating.outputs[0], nt.nodes["Mix Shader"].inputs[0])
for item in linked("Lens"):
    item.data.vertices[0].co.x = 0.002
for rim in linked("Acetate rim"):
    line(
        "Practical glimmer",
        [(0.002, 0.039, -0.029), (0.002, 0.046, -0.022), (0.002, 0.048, -0.012)],
        0.00067,
        trim,
        rim,
        widths=[0.06, 1, 0.12],
    )
    for j in range(2):
        line(
            "Inset acetate",
            [
                (0.001, 0.042 * (-1) ** j, 0.039),
                (0.001, 0.026 * (-1) ** j, 0.043),
                (0.001, 0, 0.044),
            ],
            0.00055,
            steel,
            rim,
        )
reflections = linked("Reflected line")
for item in reflections:
    item.data.bevel_depth = 0.00057
for ear in linked("Ear"):
    side = math_sign(ear.location.y)
    line(
        "Ear rim",
        [
            (0.023, 0.013 * side, 0.011),
            (0.016, 0.013 * side, 0.04),
            (-0.012, 0.013 * side, 0.047),
            (-0.029, 0.012 * side, 0.015),
            (-0.022, 0.016 * side, -0.02),
            (-0.005, 0.018 * side, -0.036),
        ],
        0.0055,
        skin,
        ear,
        widths=[0.13, 0.98, 1, 0.84, 0.67, 0.21],
    )
    ball("Tragus", (0.021, side * 0.022, -0.006), (0.009, 0.007, 0.015), skin, ear)

# Camera tracks. The second lens uses the same live rig, selected on render.
group("12 / Two lenses, one performance")
camera.animation_data_clear()
camera.name = "B • Drop"
camdata.name = "Rain window"
hero = obj("A • Alarm", bpy.data.cameras.new("Rack focus"))
for cam in [camera, hero]:
    cam.data.dof.use_dof = True
    cam.data.clip_start = 0.012
    cam.data.dof.aperture_blades = 7
    cam.rotation_mode = "QUATERNION"


def pose(cam, f, loc, aim, mm, focus, fstop, bank):
    q = (aim - loc).to_track_quat("-Z", "Y") @ Quaternion((0, 0, 1), rad(bank))
    cam.location = loc
    cam.rotation_quaternion = q
    for name in ("location", "rotation_quaternion"):
        cam.keyframe_insert(name, frame=f)
    world = q.to_matrix().to_4x4()
    world.translation = loc
    cam.matrix_world = world
    data = cam.data
    data.lens = mm
    data.keyframe_insert("lens", frame=f)
    data.dof.focus_distance = focus
    data.dof.aperture_fstop = fstop
    for name in ("focus_distance", "aperture_fstop"):
        data.dof.keyframe_insert(name, frame=f)
    return world


def coords(cam, point):
    x, y, z = world_to_camera_view(scene, cam, V(point))
    return [round(x * 1920, 2), round((1 - y) * 1080, 2), round(z, 3)]


def sample(f, anchors):
    return smooth_path(f, [(t, V(p)) for t, p in anchors])


def eval_location(o, f, channel="location"):
    curves = (
        o.animation_data.action.layers[0]
        .strips[0]
        .channelbag(o.animation_data.action_slot)
        .fcurves
    )
    return V([curves.find(channel, index=i).evaluate(f) for i in range(3)])


positions = []
transforms = {}
for f in range(240):
    skull = eval_location(head, f)
    rot = Euler(eval_location(head, f, "rotation_euler")).to_matrix()
    eye_point = skull + rot @ V((0.166, -0.03, 0.009))
    wrist = eval_location(limbs[0][4], f)
    chest = eval_location(body, f)
    # A single attempt to sit up, the shoulders first, then the chin.
    effort = curve(f, (0, 0), (123, 0), (137, 1), (142, 0.96), (155, 0))
    chin = curve(f, (0, 0), (125, 0), (138, 1), (143, 1), (156, 0))
    chest.z += 0.022 * effort
    spine = eval_location(body, f, "rotation_euler")
    spine.y -= rad(2.9) * effort
    key(body, f, chest, spine)
    skull += V((-0.031 * effort, 0, 0.029 * effort))
    headpose = eval_location(head, f, "rotation_euler")
    headpose.y -= rad(16) * chin
    headpose.z += rad(20) * curve(f, (0, 0), (154, 0), (166, 1), (191, 0.72), (219, 0.45))
    key(head, f, rot=headpose)
    rot = Euler(headpose).to_matrix()
    eye_point = skull + rot @ V((0.166, -0.03, 0.009))
    pinch = curve(
        f,
        (0, 0.3),
        (39, 0.46),
        (74, 0.22),
        (83, 0.88),
        (90, 0.14),
        (108, 0.30),
        (120, 0.51),
        (137, 0.92),
        (144, 0.94),
        (156, 0.15),
        (176, 0.31),
    )
    gasp = curve(
        f,
        (0, 0.04),
        (46, 0.14),
        (75, 0.31),
        (83, 0.02),
        (90, 1),
        (101, 0.71),
        (107, 0.23),
        (111, 0.04),
        (120, 0.54),
        (137, 0.01),
        (144, 0.01),
        (156, 0.39),
        (174, 0.22),
    )
    for control, value in [
        (
            crush,
            curve(
                f,
                (0, 0.22),
                (77, 0.74),
                (96, 0.16),
                (109, 1),
                (119, 0.4),
                (128, 0.63),
                (140, 0.12),
                (156, 0.69),
            ),
        ),
        (open_lip, gasp),
        (curl_lip, pinch),
    ]:
        control.value = value
        control.keyframe_insert("value", frame=f)
    slide = curve(
        f,
        (0, 0),
        (78, 0.002),
        (94, 0.006),
        (105, 0.003),
        (111, 0.016),
        (117, 0.011),
        (126, 0.015),
        (140, 0.015),
        (145, 0.034),
        (148, 0.029),
        (153, 0.031),
    )
    key(spec, f, (slide * 0.29, 0, -0.23 * slide), (slide * 1.24, slide * 3.76, 0))
    for item in reflections:
        key(item, f, (0.001, 0.004 * sin(f * 0.09) - 0.006 * headpose.z, -0.019 * headpose.y))
    for side, gaze, lids, brow in eyes:
        # Saccades follow the retreating line with a two-frame binocular lag.
        lag = f - (2 if side > 0 else 0)
        line_of_sight = curve(
            lag,
            (0, -0.08),
            (8, 0.21),
            (11, -0.27),
            (17, -0.24),
            (20, 0.12),
            (36, 0.31),
            (39, -0.29),
            (57, 0.22),
            (60, -0.22),
            (70, 0.18),
            (77, -0.19),
            (81, 0.19),
            (85, 0.20),
            (89, -0.09),
            (96, -0.27),
            (109, 0.01),
            (126, 0.13),
            (139, 0.19),
            (152, -0.13),
            (164, 0.30),
            (188, 0.19),
        )
        surprise = curve(lag, (0, 0), (82, 0), (88, 1), (98, 0.78), (106, 0))
        height = curve(
            lag,
            (0, 0.09),
            (30, -0.14),
            (52, 0.16),
            (74, -0.04),
            (82, 0.11),
            (88, -0.25),
            (97, -0.15),
            (106, 0.02),
            (128, 0.12),
            (141, -0.08),
            (149, 0.24),
            (167, 0.13),
        )
        key(gaze, f, rot=(0, height, line_of_sight - side * (0.22 - 0.37 * surprise)))
        blink = curve(
            f,
            (0, 0.63),
            (19, 0.44),
            (24, 0),
            (26, 0.02),
            (30, 0.84),
            (54, 0.45),
            (73, 0.62),
            (79, 0.91),
            (83, 0),
            (87, 1.11),
            (95, 1.06),
            (102, 0.89),
            (106, 0),
            (112, 0),
            (118, 0.52),
            (124, 0.23),
            (134, 0.60),
            (142, 0.64),
            (147, 0.92),
            (154, 0),
            (157, 0),
            (164, 0.54),
            (170, 0.42),
            (186, 0.26),
            (216, 0.16),
        )
        asym = curve(
            f,
            (0, 0.02),
            (76, 0.04),
            (83, 0),
            (86, 0.16),
            (93, 0.04),
            (104, 0),
            (125, 0),
            (139, 0.11),
            (151, 0),
            (157, 0),
            (164, 0.22),
            (177, 0),
        )
        blink -= side * asym
        key(lids[0], f, rot=(0, 0.105 - blink * 0.78, 0))
        key(lids[1], f, rot=(0, 0.105 + blink * 0.38, 0))
        key(
            brow,
            f,
            (0.005, 0, 0.041 + 0.023 * blink - 0.009 * side * pinch),
            (side * (0.24 - 0.41 * blink + 0.22 * pinch), 0, 0),
        )
    for side, ankle, leg, arm, hand, thumb, fingers in limbs:
        sleeve = arm.obj.data.shape_keys.key_blocks[f]
        for j, (t, radius) in enumerate(arm.profile):
            offset = V((-0.021, 0, 0.035)) * effort * max(0, 1 - t * 0.59)
            for v in sleeve.data[j * 24 : (j + 1) * 24]:
                v.co += offset
        for j, (prox, dist) in enumerate(fingers):
            catch = curve(
                f - j,
                (0, 0),
                (88, 0),
                (94, 0.4),
                (103, 0),
                (126, 0),
                (137, 0.52),
                (143, 0.57),
                (156, 0),
            )
            curl = eval_location(dist, f, "rotation_euler")
            curl.y += catch * (0.72 if j else -0.24)
            key(dist, f, rot=curl)
        if side < 0:
            twist = eval_location(hand, f, "rotation_euler")
            twist.x += rad(36) * ease(f, 97, 125) - rad(11) * ease(f, 133, 149)
            twist.y -= rad(21) * effort
            key(hand, f, rot=twist)

    # Flatten the bracing palm until it rolls past the edge of the table.
    rest = curve(f, (0, 0), (74, 0), (81, 0.35), (84, 1), (89, 1), (93, 0))
    brace = limbs[0][4]
    twist = eval_location(brace, f, "rotation_euler")
    twist.x *= 1 - rest
    twist.y = twist.y * (1 - rest) - 0.014 * rest
    key(brace, f, rot=twist)
    # Shoulder receives the impact first; extra damping of the neck follows the pad.
    residual = 0 if f < 104 else 0.006 * exp(-(f - 104) / 15) * sin(0.73 * (f - 104))
    key(head, f, skull + V((0, 0, residual)))
    for side, ankle, leg, arm, hand, thumb, fingers in limbs:
        for j, (prox, dist) in enumerate(fingers):
            pose0 = eval_location(prox, f, "rotation_euler")
            lift = 0.22 * sin(0.26 * f + 0.81 * j) * (1 - ease(f, 70, 81)) + 0.24 * (
                j - 1.5
            ) * ease(f, 85, 95) * (1 - ease(f, 97, 110))
            pose0.y += lift
            if side < 0:
                pose0.y = pose0.y * (1 - rest) + rest * (0.058 + j * 0.009)
                curl = eval_location(dist, f, "rotation_euler")
                curl.y = curl.y * (1 - rest) + rest * 0.074
                key(dist, f, rot=curl)
            pose0.z += side * (j - 1.5) * 0.115 * ease(f, 76, 92) * (1 - ease(f, 104, 142))
            key(prox, f, rot=pose0)
    for side, gaze, lids, brow in eyes:
        # The cornea and highlights retreat inside the closed lid shell.
        angle = eval_location(lids[0], f, "rotation_euler").y
        reveal = ease(-angle, 0.012, 0.275)
        key(gaze, f, scale=(0.86 + 0.135 * reveal, 1, 1))
        for child in gaze.children:
            if "glint" in child.name:
                r = 0.003 if "Corneal" in child.name else 0.0014
                key(child, f, scale=(r * reveal,) * 3)
    # Descend over the desk. At contact the dolly hits its stop, leaving a
    # fixed camera to show the gap closing and the chair travelling backwards.
    loc = sample(
        f,
        [
            (0, (0.855, -0.8, 1.72)),
            (18, (1.06, -1.22, 1.91)),
            (43, (1.16, -1.37, 2.37)),
            (66, (0.54, -1.38, 2.02)),
            (81, (-0.23, -1.63, 1.73)),
            (93, (-0.386, -2.27, 1.39)),
            (104, (-0.305, -2.85, 0.631)),
        ],
    )
    target = sample(
        f,
        [
            (0, (0.257, -0.051, 1.36)),
            (20, (0.31, -0.017, 1.312)),
            (43, (0.224, -0.063, 1.063)),
            (64, (0.168, -0.039, 1.157)),
            (77, (0.109, 0.0, 1.173)),
            (93, (0.072, 0, 1.067)),
            (104, (0.069, 0.0, 0.746)),
        ],
    )
    mm = curve(f, (0, 34), (25, 40), (48, 36), (72, 39), (93, 32), (104, 33))
    bank = curve(f, (0, 14), (39, 3), (69, -10), (86, -14), (104, 0))
    focus = (eye_point - loc).length * (1 - ease(f, 80, 104)) + 2.875 * ease(f, 80, 104)
    stop = curve(f, (0, 1.25), (19, 1.62), (45, 2.8), (66, 1.62), (104, 2.4))
    stop += 1.15 * ease(f, 17, 26) * (1 - ease(f, 85, 101))
    world = pose(camera, f, loc, target, mm, focus, stop, bank)
    transforms[f] = (world, mm)

    def diag(cam, n):
        return dict(
            frame=n,
            action=f,
            lens=round(cam.data.lens, 2),
            focus=round(cam.data.dof.focus_distance, 4),
            origin=list(cam.location),
            eye=coords(cam, eye_point),
            hip=coords(cam, chest),
            palm=coords(cam, wrist),
            clock=coords(cam, (0.8, -0.366, 0.854)),
            pad_z=poses[f]["pad_z"],
            hip_z=poses[f]["hip_z"],
            hinge=poses[f]["hinge"],
        )

    positions.append(diag(camera, f))
    if 70 <= f < 123:
        n = f - 70
        car = sample(
            n,
            [
                (0, (1.054, -0.88, 0.932)),
                (5, (0.964, -0.85, 0.936)),
                (10, (0.832, -0.747, 1.063)),
                (15, (0.79, -0.656, 1.356)),
                (18, (0.821, -0.639, 1.418)),
                (23, (0.939, -0.846, 1.31)),
                (31, (1.036, -2.176, 0.986)),
                (37, (1.09, -2.56, 0.895)),
                (52, (1.29, -2.742, 0.863)),
            ],
        )
        aim = sample(
            n,
            [
                (0, (0.786, -0.344, 0.854)),
                (5, (0.742, -0.323, 0.857)),
                (10, (0.473, -0.143, 1.063)),
                (14, (0.348, -0.134, 1.349)),
                (17, (0.303, -0.123, 1.427)),
                (23, (0.117, -0.087, 1.294)),
                (30, (-0.012, -0.046, 1.041)),
                (36, (-0.068, -0.05, 0.756)),
                (52, (-0.068, -0.027, 0.754)),
            ],
        )
        aim = aim.lerp(eye_point, ease(n, 9, 14) * (1 - ease(n, 18, 26)) * 0.86)
        mm = curve(n, (0, 42), (6, 41), (11, 32), (16, 42), (19, 42), (31, 30), (42, 32), (52, 34))
        focus = (car - V((0.807, -0.362, 0.854))).length * (1 - ease(n, 7, 14)) + (
            eye_point - car
        ).length * ease(n, 7, 14)
        stop = curve(n, (0, 3.2), (6, 2.8), (11, 1.8), (15, 3.6), (21, 3.3), (31, 3))
        world = pose(
            hero,
            f,
            car,
            aim,
            mm,
            focus,
            stop,
            curve(n, (0, -4), (6, -3), (12, 3), (18, 6), (27, -7), (35, 0)),
        )
        transforms[n + 240] = (world, mm)
        positions.append(diag(hero, n + 240))

# Projected lettering actually travels between the lens and the room. Text is
# built as solid type, for true parallax, edge glints, depth blur and occlusion.
group("13 / Hot type")
cream = material("Type • ivory", "ffda97", 0.61, glow=0.77)
verm = material("Type • vermilion", "fd4626", 0.54, glow=1.24)
sea = material("Type • chalk", "79c6cd", 0.51, glow=0.61)
blue = material("Type • indigo", "79a2b4", 0.62, glow=0.25)
words = [
    "GPT-6 Astra",
    "虹桥",
    "OpenClaw",
    "Skydive",
    "Seedance 2.0",
    "形式化检查",
    "手稿",
    "千问免单",
    "预印本",
    "Codex",
    "三维复原",
    "版权",
    "缓存命中",
    "交回任务",
    "取消订阅",
    "技术平权",
    "汴河",
    "数学",
]


def typeset(string, mat, t0, t1, size, x, y, depth, dx, dy, tilt=0, heroic=False):
    root = obj("Flight / " + string)
    text3("Slug / " + string, string, mat, root, 1, O, 0.024)
    for f in range(0, 105):
        # Ensure a true scale-zero hold at both ends of the pass.
        if f < t0 - 1 or f > t1 + 1:
            continue
        u = min(1, max(0, (f - t0) / (t1 - t0)))
        w = u * u
        mat4, mm = transforms[f]
        z = depth * (1 - 0.81 * u) if not heroic else depth + 0.22 * ease(f, 72, 93)
        question = string.endswith("？")
        if question:
            z = positions_by_frame[f]["focus"] * 0.84
        pixel = z * 36 / (1920 * mm)
        location = mat4 @ V(((x + dx * w - 960) * pixel, (540 - y - dy * w) * pixel, -z))
        q = (
            mat4.to_quaternion()
            @ Euler(
                (-pi / 2 + rad(9 * sin(pi * u)), rad(tilt * 0.38), rad(tilt * (0.5 + u)))
            ).to_quaternion()
        )
        scale = size * pixel / (1 - u * 0.68) * ease(f, t0, t0 + 6) * (1 - ease(f, t1 - 6, t1))
        if question:
            scale = size * pixel * (1 + 0.24 * u) * ease(f, t0, t0 + 6) * (1 - ease(f, t1 - 7, t1))
        if heroic:
            scale = (
                size
                * pixel
                * (1 + 0.63 * ease(f, 78, 88) + 0.32 * ease(f, 89, 101))
                * ease(f, t0, t0 + 7)
                * (1 - ease(f, t1 - 6, t1))
            )
        key(root, f, location, q.to_euler(), (max(0.000001, scale),) * 3)
    return root


positions_by_frame = {p["frame"]: p for p in positions}
for j in range(23):
    upper = j % 2 == 0
    a = round(j * 2.79)
    b = min(102, a + rng.randrange(33, 68))
    typeset(
        words[j % len(words)],
        rng.choice([cream, blue, sea]),
        a,
        b,
        rng.uniform(22, 47),
        rng.uniform(1220, 1810),
        rng.uniform(86, 268) if upper else rng.uniform(754, 955),
        rng.uniform(1.38, 2.47),
        rng.uniform(-1830, 450),
        -rng.uniform(163, 497) if upper else rng.uniform(162, 602),
        rng.uniform(-17, 17),
    )
typeset("AI 会抢走我的工作吗？", cream, 47, 94, 47, 1580, 445, 1.47, -68, 44, -3)
typeset("我们该学什么？", sea, 18, 47, 55, 1470, 428, 1.42, 84, -32, 4)
typeset("黎曼猜想", verm, 62, 103, 89, 379, 532, 1.185, -46, 57, 8, True)
# A short screen pulse lights the sitter for both lenses at the same sound cue.
pulse = area("Overload", (0.512, -0.331, 1.1), (-0.23, 0, 1.2), 0, (0.37, 0.83, 1), 0.7)
for f, power in ((0, 0), (79, 0), (86, 2), (88, 12), (90, 6), (94, 3), (103, 0)):
    pulse.data.energy = power
    pulse.data.keyframe_insert("energy", frame=f)
scene.camera = camera
scene.frame_set(0)
(base / "motion.json").write_text(
    json.dumps(sorted(positions, key=lambda p: p["frame"]), indent=1)
)
# Purge discarded prototype meshes after the rebuild without touching other scenes.
bpy.data.orphans_purge(do_recursive=True)
