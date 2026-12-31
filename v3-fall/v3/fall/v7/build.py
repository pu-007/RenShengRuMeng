"""Bake V7's two edits and screen projections in the V6 character scene."""

import json
from pathlib import Path
import bpy
from math import radians
from mathutils import Quaternion, Vector
from bpy_extras.object_utils import world_to_camera_view

s = bpy.context.scene
s.name = "01:37 / The last tab"
s.frame_end = 209
source = bpy.data.collections["13 / Hot type"]
for item in list(source.objects):
    if item.type != "LIGHT":
        bpy.data.objects.remove(item, do_unlink=True)
source.name = "13 / Screen pulse"
bpy.data.orphans_purge(do_recursive=True)
a, b = [bpy.data.objects[name] for name in ("A • Alarm", "B • Drop")]
head = bpy.data.objects["Cranium • gaze pivot"]
monitor = bpy.data.objects["Display mount"]


def smooth(f, lo, hi):
    u = min(1, max(0, (f - lo) / (hi - lo)))
    return u * u * (3 - 2 * u)


def aim(cam, f, xyz, target, mm, focus, fstop, tilt=0):
    cam.location = xyz
    cam.rotation_quaternion = (target - Vector(xyz)).to_track_quat("-Z", "Y") @ Quaternion(
        (0, 0, 1), radians(tilt)
    )
    data = cam.data
    data.lens = mm
    data.dof.focus_distance = (Vector(xyz) - focus).length
    data.dof.aperture_fstop = fstop
    for obj, fields in [
        (cam, ("location", "rotation_quaternion")),
        (data, ("lens",)),
        (data.dof, ("focus_distance", "aperture_fstop")),
    ]:
        for field in fields:
            obj.keyframe_insert(field, frame=f)


def project(cam, xyz):
    u, v, depth = world_to_camera_view(s, cam, xyz)
    return [round(1920 * u, 2), round(1080 * (1 - v), 2), round(depth, 4)]


# A: quiet dolly, a cut on the blink, then a cut to the falling glasses.
# B: the city light becomes the screen. Pan to the desk on the first burst.
shots = []
for f in range(210):
    s.frame_set(f)
    eye = head.matrix_world @ Vector((0.166, -0.035, 0.009))
    screen = monitor.matrix_world @ Vector((-0.055, -0.04, 0.406))
    if f < 83:
        u = smooth(f, 0, 39)
        rush = smooth(f, 36, 82)
        loc = Vector((0.09, -2.59, 1.11)).lerp(Vector((0.12, -2.26, 1.19)), u)
        loc = loc.lerp(Vector((0.49, -1.33, 1.53)), rush)
        target = Vector((0.16, -0.04, 0.979)).lerp(Vector((0.26, -0.04, 1.125)), u)
        target = target.lerp(Vector((0.39, -0.02, 1.295)), rush)
        aim(
            a,
            f,
            loc,
            target,
            36 + 3 * u + 3 * rush,
            eye.lerp(screen, 0.26),
            4.4 - 1.3 * rush,
            -6 * rush,
        )
    elif 123 <= f < 180:
        u = smooth(f, 123, 160)
        loc = Vector((0.66, -1.12, 1.245)).lerp(Vector((0.55, -1.0, 1.19)), u)
        aim(a, f, loc, Vector((-0.16, -0.035, 1.235)), 53 + 4 * u, eye, 3.8)
    if f < 43:
        u = smooth(f, 0, 42)
        loc = Vector((-0.05, -1.53, 1.505)).lerp(b.location, u)
        target = Vector((0.36, -0.023, 1.178)).lerp(Vector((0.224, -0.063, 1.063)), u)
        aim(b, f, loc, target, 35 + u, eye.lerp(screen, 0.7 * (1 - u)), 3.8, 3 * u)
    bpy.context.view_layer.update()
    for cam, offset in [(a, 0), (b, 180)]:
        if cam == a and f >= 180:
            continue
        shots.append(
            dict(
                index=offset + f,
                frame=f,
                eye=project(cam, eye),
                screen=project(cam, screen),
                hip=project(cam, bpy.data.objects["Pelvis"].matrix_world.translation),
                clock=project(cam, Vector((0.8, -0.366, 0.854))),
                lens=cam.data.lens,
                origin=list(cam.location),
                focus=cam.data.dof.focus_distance,
            )
        )
s.frame_set(0)
s.camera = a
for f, label in [
    (12, "B • first word"),
    (36, "A • first word"),
    (47, "B • claim"),
    (145, "Slip"),
    (157, "Breath"),
]:
    s.timeline_markers.new(label, frame=f)
Path(__file__).with_name("motion.json").write_text(
    json.dumps(sorted(shots, key=lambda p: p["index"]), indent=1)
)
