"""TimelineRing.tsx at 010f46c. Pixel coordinates use a top-left origin."""

from math import cos, pi, radians, sin
from typing import NamedTuple


class Projection(NamedTuple):
    x: float
    turn: float
    flare: float
    width: float
    height: float
    post: float
    point_x: float
    point_y: float


def projection(frame):
    delta = frame - 7431
    t = min(1, max(0, delta / 70))
    turn = t * t * (3 - 2 * t)
    x = 990 + 6 * delta
    width, height = 330 - 95 * turn, 265 * turn
    angle = turn * pi * 0.47
    return Projection(
        x,
        turn,
        max(0, 1 - abs(frame - 7437) / 6),
        width,
        height,
        x + 74 - 34 * delta,
        x + width * sin(angle),
        440 + height * cos(angle),
    )


def arc_point(view, angle, near):
    # Project each half onto its own depth plane along the camera ray. The
    # thin projected ellipse can close at f7431 without collapsing the tube.
    dx = view.width * cos(angle)
    dy = view.height * sin(angle) * (1 if near else -1)
    tilt = radians(-32 * view.turn)
    x = view.x + dx * cos(tilt) - dy * sin(tilt)
    y = 440 + dx * sin(tilt) + dy * cos(tilt)
    depth = (0.55 - 0.32 * view.turn) * sin(angle)
    return x, y, depth if near else -depth


def build(frames):
    import stage as s

    s.shot(7431, "Time axis through the window", 90)
    # Emissive radial backdrop, independent of local lights in the montage.
    sky = s.emit("Night window", "07131E", 1)
    tree = sky.node_tree
    coords = tree.nodes.new("ShaderNodeTexCoord")
    distance = tree.nodes.new("ShaderNodeVectorMath")
    distance.operation = "DISTANCE"
    distance.inputs[1].default_value = (0.6, 0.35, 0)
    ramp = tree.nodes.new("ShaderNodeValToRGB")
    inner, outer = ramp.color_ramp.elements
    inner.color = s.rgb("254454")
    outer.color = s.rgb("07131E")
    outer.position = 0.63
    tree.links.new(coords.outputs["Window"], distance.inputs[0])
    tree.links.new(distance.outputs["Value"], ramp.inputs[0])
    tree.links.new(ramp.outputs[0], tree.nodes.get("Emission").inputs[0])
    s.box((0, 0, -3), (16, 10, 0.04), sky)
    axis = s.emit("Timeline", "6FD3E8", 1)
    ticks = s.emit("Divisions", "539EB4", 1)
    track = s.obj("Time scale", s.screen(0, 441, -1))
    unit = s.pixel(-1)
    s.box((960 * unit, 0, 0), (1920 * unit, 2 * unit, 0.002), axis, track)
    marks = s.obj("Moving ticks", parent=track)
    for i in range(30):
        h = 12 if i % 5 else 30
        s.box(
            ((74 * i + 1) * unit, (-25 - h / 2) * unit, 0),
            (2 * unit, h * unit, 0.002),
            ticks,
            marks,
        )

    s.group("Front and back arcs")
    edge = s.emit("Gold leaf", "FFB347", 1)
    nodes = edge.node_tree.nodes
    gradient = nodes.new("ShaderNodeValToRGB")
    gradient.color_ramp.elements[0].color = s.rgb("FFB347")
    gradient.color_ramp.elements[1].color = s.rgb("CB742D")
    gradient.color_ramp.elements.new(0.53).color = s.rgb("FFF4D6")
    tex = nodes.new("ShaderNodeTexCoord")
    split = nodes.new("ShaderNodeSeparateXYZ")
    edge.node_tree.links.new(tex.outputs["Generated"], split.inputs[0])
    edge.node_tree.links.new(split.outputs[0], gradient.inputs[0])
    edge.node_tree.links.new(gradient.outputs[0], nodes.get("Emission").inputs[0])
    back = s.emit("Reverse bronze", "A96537", 1)
    arcs = [s.wire([(0, 0, 0)] * 65, 0.01, m) for m in (back, edge)]
    point = s.Pilot()
    shadow = s.obj("Penumbra")
    # Nest shallow ellipses so the soft contact shadow follows the projection.
    for i in range(12):
        disk = s.drum(
            (0, 0, 0.003 * i), 1, 0.002, s.emit("Cast", "02090E", 1), shadow, n=64
        )
        disk.scale = (1 - i / 12, 1 - i / 12, 1)
        color = disk.data.materials[0].node_tree.nodes.get("Emission").inputs[0]
        color.default_value = tuple(
            a + (b - a) * (i + 1) / 12 for a, b in zip(s.rgb("203D4C"), s.rgb("02090E"))
        )
    s.group("Passing mullion")
    post = s.obj("Mullion")
    scale = s.pixel(2)
    s.box((0, 0, -0.05), (55 * scale, 6, 0.1), s.emit("Frame", "030B11", 1), post)
    s.box(
        (25 * scale, 0, 0.002), (2 * scale, 6, 0.002), s.emit("Rim", "37525D", 1), post
    )
    for f in frames:
        v = projection(f)
        s.key(marks, f, location=(-(f - 7314) * unit, 0, 0))
        for m in (axis, ticks):
            s.key(
                m.node_tree.nodes.get("Emission").inputs[1], f, default_value=1 - v.turn
            )
        s.key(track, f, scale=(1, max(0.0001, 1 - v.turn), 1))
        s.key(post, f, location=s.world(s.screen(v.post, 540, 2)))
        s.key(
            shadow,
            f,
            location=s.world(s.screen(v.x, 752, -1.7)),
            scale=(310 * s.pixel(-1.7) * v.turn, 55 * s.pixel(-1.7) * v.turn, 1),
        )
        s.key(nodes.get("Emission").inputs[1], f, default_value=1 + 3 * v.flare)
        for near, arc in enumerate(arcs):
            width = 5 + 11 * v.turn + 8 * v.flare if near else 4 + 8 * v.turn
            s.key(arc.data, f, bevel_depth=width * s.pixel(0) / 2)
            for j, p in enumerate(arc.data.splines[0].points):
                x, y, z = arc_point(v, pi * j / 64, near)
                s.key(p, f, co=(*s.screen(x, y, z), 1))
        # The source rotates the arcs alone. The point is a sibling in screen space.
        point.project(f, v.point_x, v.point_y, 16 + 15 * v.flare, 0.72 - 0.86 * v.turn)
