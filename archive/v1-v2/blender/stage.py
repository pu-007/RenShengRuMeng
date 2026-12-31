"""Perspective camera faces -Z. One unit spans 200 px at the default focus plane."""

from math import cos, sin, tau
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

origin = 0
meshes = {}


def rgb(h):
    def linear(x):
        return x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4

    return tuple(linear(int(h[i : i + 2], 16) / 255) for i in (0, 2, 4)) + (1,)


def ease(x):
    x = max(0, min(1, x))
    return x * x * (3 - 2 * x)


def key(o, f, **values):
    for k, v in values.items():
        setattr(o, k, v)
        o.keyframe_insert(data_path=k, frame=f)


def setup(a, b):
    global scene, white, gold, hot, iron, brass, teal, black
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.frame_start, scene.frame_end = a, b - 1
    r = scene.render
    r.engine = "BLENDER_EEVEE"
    r.resolution_x, r.resolution_y, r.resolution_percentage = 1920, 1080, 100
    r.fps = 30
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGB"
    r.image_settings.compression = 10
    r.filepath = "//render-tmp/f"
    scene.eevee.taa_render_samples = 12
    scene.view_settings.view_transform = "Standard"
    scene.world = bpy.data.worlds.new("Night")
    scene.world.color = rgb("0C1920")[:3]
    t = bpy.data.node_groups.new("Lens diffusion", "CompositorNodeTree")
    scene.compositing_node_group = t
    t.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    rl = t.nodes.new("CompositorNodeRLayers")
    g = t.nodes.new("CompositorNodeGlare")
    g.inputs["Type"].default_value = "Fog Glow"
    g.inputs["Size"].default_value = 0.52
    g.inputs["Strength"].default_value = 0.7
    out = t.nodes.new("NodeGroupOutput")
    rl.location.x, out.location.x = -300, 300
    t.links.new(rl.outputs[0], g.inputs[0])
    t.links.new(g.outputs[0], out.inputs[0])
    white = emit("Ivory", "FFF4D6", 1.04)
    gold = emit("Amber", "FFB347", 1)
    hot = emit("Filament", "FF8022", 6)
    iron = mat("Cast steel", "52707B", 0.72, 0.32, (7, 7, 8))
    brass = mat("Bronze", "D99B52", 0.76, 0.27, (5, 5, 12))
    teal = emit("Phosphor", "64C9DA", 1)
    black = mat("Gunmetal", "182630", 0.45, 0.38)


def save(path, frame):
    scene.frame_set(frame)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                area.spaces.active.region_3d.view_perspective = "CAMERA"
    bpy.data.orphans_purge(do_recursive=True)
    bpy.ops.wm.save_as_mainfile(
        filepath=str(Path(path).with_name("v001.blend")), compress=True
    )


def group(name):
    global collection
    collection = bpy.data.collections.new(name)
    scene.collection.children.link(collection)


def world(p):
    return (p[0] + origin, p[1], p[2])


def obj(name, p=(0, 0, 0), parent=None, data=None):
    o = bpy.data.objects.new(name, data)
    collection.objects.link(o)
    o.parent = parent
    o.location = p if parent else world(p)
    return o


def shot(f, name, offset, stop=0):
    global origin, cam
    origin = offset
    group(name)
    d = bpy.data.cameras.new(name)
    d.clip_end = 60
    cam = obj(name, (0, 0, 12), data=d)
    d.lens = 45
    if stop:
        d.dof.use_dof = True
        d.dof.aperture_fstop = stop
        d.dof.aperture_blades = 8
    scene.timeline_markers.new(name, frame=f).camera = cam
    scene.camera = cam


def camera(f, x=0, y=0, z=12, width=9.6, focus=0):
    key(cam, f, location=world((x, y, z)))
    key(cam.data, f, lens=36 * z / width)
    key(cam.data.dof, f, focus_distance=z - focus)


def pixel(z):
    return (cam.location.z - z) * 36 / cam.data.lens / 1920


def screen(x, y, z=0):
    return (
        cam.location.x - origin + (x - 960) * pixel(z),
        cam.location.y + (540 - y) * pixel(z),
        z,
    )


def light(p, power, h, size, target=(0, 0, 0), point=False):
    d = bpy.data.lights.new(h, "POINT" if point else "AREA")
    d.energy = power
    d.color = rgb(h)[:3]
    if point:
        d.shadow_soft_size = size
    else:
        d.size = size
    o = obj(h, p, data=d)
    o.rotation_euler = (Vector(target) - Vector(p)).to_track_quat("-Z", "Y").to_euler()
    return o


def studio():
    light((-4, 4, 5), 680, "FFCF93", 4)
    light((4, 1, 3), 460, "7DD9FF", 3)
    light((-2, -4, 2), 210, "659EBC", 2)
    light((0, 4, -2), 700, "A4DEFF", 3)


def emit(name, h, power):
    m = bpy.data.materials.new(name)
    m.diffuse_color = rgb(h)
    t = m.node_tree
    t.nodes.remove(t.nodes.get("Principled BSDF"))
    e = t.nodes.new("ShaderNodeEmission")
    e.inputs[0].default_value = rgb(h)
    e.inputs[1].default_value = power
    t.links.new(e.outputs[0], t.nodes.get("Material Output").inputs[0])
    return m


def mat(name, h, metal=0, rough=0.4, grain=None):
    m = bpy.data.materials.new(name)
    m.diffuse_color = rgb(h)
    t = m.node_tree
    b = t.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = rgb(h)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    if grain:
        coord = t.nodes.new("ShaderNodeTexCoord")
        scale = t.nodes.new("ShaderNodeVectorMath")
        scale.operation = "MULTIPLY"
        scale.inputs[1].default_value = grain
        noise = t.nodes.new("ShaderNodeTexNoise")
        polished = metal > 0 or name == "Enamel"
        noise.inputs["Detail"].default_value = 2 if polished else 5
        noise.inputs["Roughness"].default_value = 0.46 if polished else 0.68
        bump = t.nodes.new("ShaderNodeBump")
        bump.inputs["Distance"].default_value = 0.002 if polished else 0.015
        bump.inputs["Strength"].default_value = 0.48
        ramp = t.nodes.new("ShaderNodeValToRGB")
        lo, hi = ramp.color_ramp.elements
        lo.position = 0.28
        hi.position = 0.7
        base = 0.61 if polished else 0.12
        lo.color = tuple(v * base for v in rgb(h)[:3]) + (1,)
        hi.color = rgb(h)
        for node, x in [
            (coord, -1300),
            (scale, -1080),
            (noise, -870),
            (ramp, -600),
            (bump, -550),
        ]:
            node.location.x = x
        bump.location.y = -350
        t.links.new(coord.outputs["Generated"], scale.inputs[0])
        t.links.new(scale.outputs[0], noise.inputs[0])
        t.links.new(noise.outputs[0], bump.inputs["Height"])
        t.links.new(bump.outputs[0], b.inputs["Normal"])
        t.links.new(noise.outputs[0], ramp.inputs[0])
        t.links.new(ramp.outputs[0], b.inputs[0])
    return m


def primitive(kind, p, size, m, parent, bevel, n):
    token = (kind, tuple(size), m, bevel, n)
    if token not in meshes:
        mesh = bpy.data.meshes.new(m.name + " " + kind)
        bm = bmesh.new()
        if kind == "Box":
            bmesh.ops.create_cube(bm, size=1)
        elif kind == "Drum":
            bmesh.ops.create_cone(
                bm, cap_ends=True, segments=n, radius1=1, radius2=1, depth=1
            )
        else:
            bmesh.ops.create_uvsphere(bm, u_segments=n, v_segments=n // 2, radius=1)
        bmesh.ops.scale(bm, vec=size, verts=list(bm.verts))
        bm.normal_update()
        if bevel:
            bmesh.ops.bevel(
                bm,
                geom=list(bm.edges),
                offset=bevel,
                segments=3,
                affect="EDGES",
                clamp_overlap=True,
            )
            bm.normal_update()
        for face in bm.faces:
            face.smooth = kind == "Ball" or (
                kind == "Drum" and n > 10 and abs(face.normal.z) < 0.999
            )
        bm.to_mesh(mesh)
        bm.free()
        mesh.materials.append(m)
        meshes[token] = mesh
    return obj(m.name, p, parent, meshes[token])


def box(p, size, m, parent=None, b=0):
    return primitive("Box", p, size, m, parent, b, 0)


def drum(p, r, d, m, parent=None, b=0, n=80):
    return primitive("Drum", p, (r, r, d), m, parent, b, n)


def ball(p, r, m, parent=None, n=20):
    return primitive("Ball", p, (r,) * 3, m, parent, 0, n)


def wire(points, r, m, parent=None, loop=False):
    d = bpy.data.curves.new(m.name, "CURVE")
    d.dimensions = "3D"
    d.bevel_depth = r
    d.bevel_resolution = 2
    sp = d.splines.new("POLY")
    sp.points.add(len(points) - 1)
    sp.use_cyclic_u = loop
    for v, p in zip(sp.points, points):
        v.co = (*p, 1)
    d.materials.append(m)
    return obj(m.name, parent=parent, data=d)


def ring(p, r, t, m, parent=None, n=128):
    o = wire(
        [(r * cos(tau * i / n), r * sin(tau * i / n), 0) for i in range(n)],
        t,
        m,
        parent,
        True,
    )
    o.location = p if parent else world(p)
    return o


class Pilot:
    def __init__(self, parent=None):
        self.o = obj("Singularity", parent=parent)
        ball((0, 0, 0), 0.55, white, self.o, 32)
        ring((0, 0, 0), 1, 0.078, gold, self.o, 64)
        ring((0, 0, 0), 0.53, 0.055, hot, self.o, 64)
        self.tail = wire([(0, 0, 0)] * 10, 0.005, gold, parent)
        self.history = []

    def move(self, f, p, r):
        key(self.o, f, location=p if self.o.parent else world(p), scale=(r,) * 3)
        self.history.insert(0, p)
        for i, v in enumerate(self.tail.data.splines[0].points):
            v.radius = 1 - i / 10
            key(v, f, co=(*self.history[min(i, len(self.history) - 1)], 1))

    def project(self, f, x, y, r, z=0):
        self.move(f, screen(x, y, z), pixel(z) * r)
