"""V8. A new street outside the window, a side master and one long exhale."""

import bpy
import json
import random
from math import radians, pi
from mathutils import Vector
from pathlib import Path
from bpy_extras.object_utils import world_to_camera_view

scene = bpy.context.scene
scene.name = "01:37 / Night route"
scene.frame_start = -30
scene.frame_end = 239
objects = bpy.data.objects
cam = objects["A • Alarm"]
scene.camera = cam
head = objects["Cranium • gaze pivot"]
body = objects["Thorax"]
monitor = objects["Display mount"]


def smooth(f, lo, hi):
    t = max(0, min(1, (f - lo) / (hi - lo)))
    return t * t * (3 - 2 * t)


def curve(f, *pairs):
    return pairs[0][1] + sum(
        (b - a) * smooth(f, t1, t2) for (t1, a), (t2, b) in zip(pairs, pairs[1:])
    )


def key(obj, f, *fields):
    for field in fields:
        obj.keyframe_insert(field, frame=f)


def aim(f, loc, look, mm, focus, stop):
    cam.location = loc
    cam.rotation_quaternion = (look - loc).to_track_quat("-Z", "Y")
    cam.data.lens = mm
    cam.data.dof.focus_distance = (loc - focus).length
    cam.data.dof.aperture_fstop = stop
    key(cam, f, "location", "rotation_quaternion")
    key(cam.data, f, "lens")
    key(cam.data.dof, f, "focus_distance", "aperture_fstop")


def project(xyz):
    x, y, z = world_to_camera_view(scene, cam, xyz)
    return [round(x * 1920, 2), round((1 - y) * 1080, 2), round(z, 4)]


# Near tenements, a flyover, the opposite bank, the distant haze. Shared meshes
# per finish, geometry measured in miniature perspective metres beyond the glass.
rng = random.Random(13708)
for obj in list(scene.objects):
    if obj.name.split(".")[0] in {"Distant room", "Blue haze", "Residential tower", "Water tower"}:
        objects.remove(obj, do_unlink=True)


def collection(name):
    c = bpy.data.collections.new(name)
    scene.collection.children.link(c)
    return c


city = collection("14 / Across the river")
road = collection("15 / Last bus home")
near = collection("16 / Sleepless neighbours")
shapes = {}


def mesh(kind, tint):
    if (kind, tint) in shapes:
        return shapes[kind, tint]
    if kind == "box":
        bpy.ops.mesh.primitive_cube_add(size=1)
    else:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=0.5)
    item = bpy.context.object
    data = item.data
    objects.remove(item, do_unlink=True)
    mat = bpy.data.materials.new("Night pigment / " + tint)
    mat.use_nodes = True
    shader = mat.node_tree.nodes["Principled BSDF"]
    rgb = tuple((int(tint[i : i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)) + (1,)
    shader.inputs["Base Color"].default_value = rgb
    shader.inputs["Emission Color"].default_value = rgb
    shader.inputs["Emission Strength"].default_value = 1.55 if tint[0] in "fde" else 0.85
    mat.diffuse_color = rgb
    data.materials.append(mat)
    data.name = "Linked " + kind + " " + tint
    shapes[kind, tint] = data
    return data


def place(c, name, loc, size, color, parent=None, roll=0, kind="box"):
    o = objects.new(name, mesh(kind, color))
    c.objects.link(o)
    o.parent = parent
    o.location = loc
    o.scale = size
    o.rotation_euler.y = radians(roll)
    return o


place(city, "Night air", (0, 12, 1), (40, 0.1, 18), "264c72")
for row, y in enumerate((9.5, 6.5, 4.7)):
    width = (0.42, 0.59, 0.69)[row]
    top = (1.64, 1.35, 1.04)[row]
    color = ("366189", "224767", "132e4c")[row]
    shade = ("32577c", "193755", "11263d")[row]
    for i in range(-12, 13):
        x = i * width + 0.17 * row
        h = top + rng.uniform(-0.25, 0.64)
        place(city, "Tower", (x, y, h / 2 - 0.4), (width * 0.94, 0.33, h + 0.8), color)
        place(
            city,
            "Service shaft",
            (x - width * 0.29, y - 0.171, h / 2 - 0.4),
            (width * 0.16, 0.036, h + 0.8),
            shade,
        )
        place(city, "Roofline", (x, y - 0.033, h + 0.031), (0.52 * width, 0.21, 0.062), shade)
        if i % 3 == 1:
            place(city, "Aerial", (x, y, h + 0.12), (0.009, 0.009, 0.19), shade)
            place(city, "Beacon", (x, y, h + 0.219), (0.017, 0.017, 0.019), "f55639")
        for level in range(int(h / 0.113)):
            z = h - 0.06 - level * 0.113
            if rng.random() < 0.35:
                continue
            panes = range(5) if rng.random() < 0.12 else [rng.randrange(5)]
            glow = rng.choice(("6193ad", "5792ab", "91b0bc", "e79950", "b67b5b"))
            for j in panes:
                place(
                    city,
                    "Night shift",
                    (x + width * (-0.115 + j * 0.127), y - 0.17, z),
                    (width * 0.079, 0.009, 0.036),
                    glow,
                )

# A tiny late bus crosses the lit bridge. Head and tail lamps travel with the cabin.
for z, depth, color in [
    (0.595, 0.065, "152138"),
    (0.634, 0.012, "6fa2b9"),
    (0.55, 0.023, "182e40"),
]:
    place(road, "Viaduct", (0, 3.36, z), (9, 0.23, depth), color)
for i in range(-6, 7):
    x = 0.72 * i
    place(road, "Bridge pier", (x, 3.36, 0.30), (0.086, 0.17, 0.48), "16293f")
    place(road, "Lamp post", (x, 3.44, 0.75), (0.009, 0.011, 0.25), "0e1e34")
    place(road, "Lantern", (x + 0.016, 3.43, 0.876), (0.049, 0.017, 0.011), "ffc77b")
bus = objects.new("Night route", None)
road.objects.link(bus)
for f in (-30, 239):
    bus.location = (-0.62 + 0.014 * (f + 30), 3.29, 0.684)
    key(bus, f, "location")
for path in (
    bus.animation_data.action.layers[0].strips[0].channelbag(bus.animation_data.action_slot).fcurves
):
    for pt in path.keyframe_points:
        pt.interpolation = "LINEAR"
place(road, "Coach", (0, 0, 0), (0.34, 0.123, 0.092), "397782", bus)
place(road, "Carriage stripe", (0, -0.063, -0.019), (0.34, 0.004, 0.009), "f6bd65", bus)
for i in range(7):
    place(
        road,
        "Passengers",
        (-0.141 + i * 0.047, -0.063, 0.014),
        (0.036, 0.005, 0.034),
        "edb477",
        bus,
    )
for side in (-1, 1):
    place(
        road,
        "Running lamp",
        (0.165 * side, -0.064, -0.026),
        (0.016, 0.008, 0.013),
        "fff4da" if side > 0 else "ff4d39",
        bus,
    )
    place(
        road,
        "Tyre",
        (0.102 * side, -0.054, -0.037),
        (0.044, 0.022, 0.044),
        "121b2d",
        bus,
        kind="ball",
    )

# Profiles against lit curtains: balcony railings, a cat, a line of laundry,
# a kitchen plant and a late reader’s light.
for block, (x, top) in enumerate([(-1.075, 1.41), (1.39, 1.25), (0.76, 0.59)]):
    y = 2.29 + block * 0.11
    ink = "12243b"
    place(near, "Walk-up", (x, y + 0.21, top / 2), (0.84, 0.4, top), ink)
    place(near, "Cornice", (x, y, top), (0.9, 0.13, 0.045), "335873")
    for k in range(3):
        z = top - 0.18 - k * 0.314
        place(near, "Slab", (x, y - 0.06, z - 0.129), (0.875, 0.19, 0.03), "25455c")
        for side in (-1, 1):
            cx = x + 0.191 * side
            warm = (side == -1 and block == 1 and k == 1) or (block == 0 and side == 1 and k == 0)
            tint = (
                "efac63" if warm else rng.choice(["284966", "1f3755", "386883", "21344a", "81b2c5"])
            )
            place(near, "Window light", (cx, y, z), (0.307, 0.012, 0.208), tint)
            for offset in (-0.15, -0.046, 0.149):
                place(near, "Window jamb", (cx + offset, y - 0.009, z), (0.009, 0.012, 0.216), ink)
            place(near, "Fanlight", (cx, y - 0.012, z + 0.065), (0.305, 0.012, 0.009), ink)
            if not warm:
                continue
            for j in range(4):
                place(
                    near,
                    "Curtain fold",
                    (cx - 0.143 + 0.014 * j, y - 0.02, z),
                    (0.016, 0.01, 0.21),
                    "9a5139" if j % 2 else "693f43",
                )
            place(near, "Planter", (cx + 0.092, y - 0.055, z - 0.089), (0.047, 0.041, 0.035), ink)
            for j in range(6):
                place(
                    near,
                    "Geranium",
                    (
                        cx + 0.092 + 0.008 * (j - 2),
                        y - 0.055,
                        z - 0.04 + rng.uniform(-0.018, 0.015),
                    ),
                    (0.016, 0.012, 0.081),
                    ink,
                    roll=18 * (j - 2),
                    kind="ball",
                )
            if block == 0:
                for dx, dz, w, h in [
                    (0, 0, 0.051, 0.077),
                    (0.012, 0.042, 0.049, 0.047),
                    (-0.036, -0.027, 0.064, 0.013),
                ]:
                    place(
                        near,
                        "Window cat",
                        (cx + dx, y - 0.042, z - 0.073 + dz),
                        (w, 0.037, h),
                        ink,
                        kind="ball",
                    )
                for angle in (-18, 18):
                    place(
                        near,
                        "Pointed ears",
                        (cx + 0.012 + angle * 0.0009, y - 0.04, z - 0.009),
                        (0.012, 0.019, 0.025),
                        ink,
                        roll=-angle,
                    )
        for i in range(18):
            place(
                near,
                "Rail",
                (x - 0.41 + i * 0.048, y - 0.15, z - 0.076),
                (0.004, 0.004, 0.089),
                ink,
            )
        place(near, "Handrail", (x, y - 0.154, z - 0.033), (0.84, 0.012, 0.009), "426078")
    if block == 1:
        for dx in (-0.31, 0.31):
            place(near, "Line support", (x + dx, y, top + 0.091), (0.009, 0.009, 0.20), ink)
        place(near, "Clothes line", (x, y, top + 0.165), (0.63, 0.006, 0.005), ink)
        for j in range(4):
            place(
                near,
                "Washing",
                (x - 0.235 + 0.105 * j, y, top + 0.107),
                (0.073, 0.008, 0.11 - 0.016 * (j % 2)),
                "507999" if j % 2 else "34506c",
                roll=4 - j * 3,
            )

# Open a little more sky over the neighbouring flats.
for blind in scene.objects:
    if blind.name.startswith("Blind slat"):
        blind.location.z += 0.122 * (1.958 - blind.location.z) / 0.612
bpy.data.orphans_purge(do_recursive=True)

# Anchor cloth at the waist and cuff. The sleeve cap follows the shoulder.
sleeves = [o for o in scene.objects if o.name.startswith("Gathered sleeve")]
lids = [o for o in scene.objects if o.name.split(".")[0] == "Lid"]
gazes = [o for o in scene.objects if o.name.split(".")[0] == "Aim"]
lips = objects["Crooked smile"].data.shape_keys.key_blocks["Lost breath"]
assert len(sleeves) == 2 and len(lids) == 4 and len(gazes) == 2


def sigh(f):
    inhale = smooth(f, 157, 177)
    release = curve(f, (180, 0), (201, 0.71), (226, 1))
    lift = inhale - release
    relax = smooth(f, 180, 220)
    old = body.location.z - objects["Pelvis"].location.z
    delta = 0.019 * lift - 0.004 * relax - old * smooth(f, 155, 167) + 0.0018 * smooth(f, 226, 239)
    body.location.z += delta
    body.scale.x = 1 + 0.034 * lift - 0.009 * relax
    body.scale.z = 1 + 0.031 * lift - 0.012 * relax
    body.rotation_euler.y += radians(-2.1 * lift + 2.5 * relax)
    key(body, f, "location", "scale", "rotation_euler")
    offset = Vector((-0.018 * lift + 0.021 * relax, 0, delta + 0.019 * lift - 0.014 * relax))
    for arm in sleeves:
        for n, v in enumerate(arm.data.shape_keys.key_blocks[f].data):
            v.co += offset * (1 - smooth(n // 24, 3, 22))
    head.location += offset
    head.rotation_euler.y += radians(-14 * lift + 4 * relax)
    head.rotation_euler.z -= radians(14 * smooth(f, 156, 180) - 6 * relax)
    key(head, f, "location", "rotation_euler")
    lips.value = curve(
        f,
        (154, 0.36),
        (166, 0.085),
        (176, 0.03),
        (185, 0.65),
        (196, 0.57),
        (214, 0.32),
        (228, 0.05),
    )
    key(lips, f, "value")
    if f >= 169:
        close = smooth(f, 169, 181) * (1 - smooth(f, 210, 224))
        for lid in lids:
            lid.rotation_euler.y += (0.105 - lid.rotation_euler.y) * close
            key(lid, f, "rotation_euler")
        for gaze in gazes:
            gaze.scale.x -= 0.137 * close
            key(gaze, f, "scale")
            for child in gaze.children:
                if "glint" in child.name:
                    child.scale *= 1 - close
                    key(child, f, "scale")


scene.timeline_markers.clear()
for f, label in [
    (-30, "01:37"),
    (36, "Screen"),
    (83, "Blink"),
    (88, "Blast"),
    (90, "Side master"),
    (103, "Mute"),
    (104, "Seat"),
    (107, "Compression"),
    (120, "Recoil"),
    (133, "Cut to face"),
    (145, "Slip"),
    (157, "Draw breath"),
    (180, "Sigh"),
    (230, "Pause"),
]:
    scene.timeline_markers.new(label, frame=f)
# A small breath and a reading saccade during the added quiet second.
scene.frame_set(0)
rest = head.location.copy()
rest_angle = head.rotation_euler.copy()
reading = [g.rotation_euler.copy() for g in gazes]
for f in range(-30, 0):
    head.location = rest + Vector((-0.006, 0, 0.005)) * (1 - smooth(f, -30, 0))
    head.rotation_euler = rest_angle
    head.rotation_euler.y += radians(curve(f, (-30, 3), (-12, -1), (0, 0)))
    key(head, f, "location", "rotation_euler")
    for g, angle in zip(gazes, reading):
        g.rotation_euler = angle
        g.rotation_euler.z += curve(f, (-30, 0.18), (-20, 0.22), (-17, -0.09), (-2, 0))
        key(g, f, "rotation_euler")
rows = []
for f in range(-30, 240):
    scene.frame_set(f)
    if f >= 154:
        sigh(f)
        bpy.context.view_layer.update()
    eye = head.matrix_world @ Vector((0.166, -0.035, 0.009))
    screen = monitor.matrix_world @ Vector((-0.055, -0.04, 0.406))
    if f < 36:
        u = smooth(f, -30, 38)
        loc = Vector((-0.58, -2.012, 1.092)).lerp(Vector((0.12, -2.26, 1.19)), u)
        look = Vector((-0.289, 0.022, 1.144)).lerp(Vector((0.26, -0.04, 1.125)), u)
        focus = Vector((-0.58, 2.1, 1)).lerp(eye.lerp(screen, 0.26), smooth(f, -26, 3))
        aim(f, loc, look, 42 - 3 * u, focus, 6.7 - 2.3 * u)
    if 90 <= f < 133:
        aim(
            f,
            Vector((0.43, -3.12, 0.845)),
            Vector((0.073, 0, 0.827)),
            32.7,
            Vector((-0.11, -0.04, 0.8)),
            5.2,
        )
    if f >= 133:
        u = smooth(f, 149, 177)
        loc = Vector((0.73, -1.07, 1.251)).lerp(Vector((0.83, -1.40, 1.15)), u)
        look = Vector((-0.165, -0.052, 1.195)).lerp(Vector((-0.165, -0.047, 1.122)), u)
        aim(f, loc, look, 51 - 3 * u, eye, 4.6)
    bpy.context.view_layer.update()
    origin = objects["Pelvis"].matrix_world.translation
    shoulder = body.matrix_world @ Vector((0.015, -0.21, 0.406))
    rows.append(
        dict(
            index=f + 30,
            frame=f,
            eye=project(eye),
            screen=project(screen),
            clock=project(Vector((0.8, -0.366, 0.854))),
            hip=project(origin),
            hip_z=origin.z,
            seat_z=0.368 + 0.0905 * objects["Foam"].scale.z,
            hinge=objects["Back hinge"].rotation_euler.y * 180 / pi,
            shoulder=project(shoulder),
            shoulder_z=shoulder.z,
            glasses=objects["Slipping acetate"].location.z,
            shoe=project(Vector((0.184, -0.15, 0))),
            lips=lips.value,
            origin=list(cam.location),
            lens=cam.data.lens,
            focus=cam.data.dof.focus_distance,
        )
    )
scene.frame_set(-30)
Path(__file__).with_name("motion.json").write_text(json.dumps(rows, indent=1))
