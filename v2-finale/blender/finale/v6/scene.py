"""V6 continuation of the 037bb2e river. Camera and timeline are zero based."""

from math import cos, sin, pi, tau
from random import Random

import bpy
from mathutils import Vector
import build
import stage as st


def periodic_drift():
    # Carry the current through the cut. Every displacement describes a closed
    # path, so f720 is f480, and the texture never stops or plays in reverse.
    for mat in bpy.data.materials:
        if not mat.node_tree:
            continue
        for node in mat.node_tree.nodes:
            if node.type != 'TEX_NOISE':
                continue
            move = node.inputs['Vector'].links[0].from_node
            offset = move.inputs[1]
            velocity = Vector(offset.default_value) * 0.5
            if velocity.length == 0:
                continue
            offset.keyframe_delete(data_path='default_value', frame=1)
            offset.keyframe_delete(data_path='default_value', frame=360)
            transverse = Vector((-velocity.y, velocity.x, 0)) * 0.52
            for f in range(-10, 731, 10):
                angle = tau * (f % 240) / 240
                delta = (velocity * sin(angle) + transverse * (1 - cos(angle))) * 0.265
                st.key(offset, f, default_value=delta)


def ripple():
    # Project the first camera's image plane onto the 3D river. A fixed
    # projector rather than live screen coordinates lets the camera leave it.
    mat = bpy.data.objects['River'].data.materials[0]
    s = build.Shader.__new__(build.Shader)
    s.mat = mat
    s.tree = mat.node_tree
    geometry = next(n for n in s.tree.nodes if n.type == 'NEW_GEOMETRY')
    xyz = geometry.outputs['Position']
    bump = next(n for n in s.tree.nodes if n.type == 'BUMP')
    old = bump.inputs['Height'].links[0].from_node
    current = old.inputs[0].links[0].from_socket
    surface = next(n for n in s.tree.nodes if n.type == 'OUTPUT_MATERIAL')
    reflection = surface.inputs['Surface'].links[0].from_socket
    s.tree.nodes.remove(surface)
    yaw = 0.183
    pitch = 0.255
    relative = s.vector('SUBTRACT', xyz, (0, 0, 0.64))

    def project(axis):
        dot = s.node('VectorMath', relative, axis)
        dot.operation = 'DOT_PRODUCT'
        return dot.outputs[1]

    right = project((cos(yaw), -sin(yaw), 0))
    forward = project((sin(yaw) * cos(pitch), cos(yaw) * cos(pitch), -sin(pitch)))
    up = project((sin(yaw) * sin(pitch), cos(yaw) * sin(pitch), cos(pitch)))
    scale = s.math('DIVIDE', 1920 * 50 / 36, s.math('MAXIMUM', 0.1, forward))
    x = s.math('MULTIPLY', right, scale)
    y = s.math('ADD', s.math('MULTIPLY', up, scale), 130)
    radius = s.vector('LENGTH', s.node('CombineXYZ', x, s.math('DIVIDE', y, 0.3), 0).outputs[0])
    outer = s.node('Value').outputs[0]
    fade = s.node('Value').outputs[0]
    scatter = s.node('Value').outputs[0]
    for frame in range(121):
        st.key(outer, frame, default_value=468 + 1.3 * frame)
        st.key(fade, frame, default_value=1 - st.ease((frame - 5) / 78))
        st.key(scatter, frame, default_value=st.ease((frame - 4) / 58))
    offset = s.math('SUBTRACT', radius, outer)
    # As the title disappears the three clean crests break into the current.
    chop = s.math('SUBTRACT', current, 0.56)
    distortion = s.math('MULTIPLY', chop, s.math('MULTIPLY', scatter, 145))
    offset = s.math('ADD', offset, distortion)
    nearest = s.math('ABSOLUTE', offset)
    for spacing in (32, 64):
        other = s.math('ABSOLUTE', s.math('ADD', offset, spacing))
        nearest = s.math('MINIMUM', nearest, other)
    crest = s.math('EXPONENT', s.math('MULTIPLY', -0.048, s.math('MULTIPLY', nearest, nearest)))
    crest = s.math('MULTIPLY', crest, fade)
    height = s.math('ADD', current, s.math('MULTIPLY', 0.018, crest))
    s.tree.links.new(height, bump.inputs['Height'])
    glint = s.node('Emission', (0.55, 0.79, 1, 1), s.math('MULTIPLY', crest, 0.85)).outputs[0]
    s.finish(s.node('AddShader', reflection, glint).outputs[0])
    # Remove the disconnected V5 phase and its unused branches.
    for node in list(s.tree.nodes):
        if node.type == 'VALUE' and node.outputs[0] not in (outer, fade, scatter):
            for frame in (1, 300):
                node.outputs[0].keyframe_delete(data_path='default_value', frame=frame)
    while True:
        dead = [
            n
            for n in s.tree.nodes
            if n.type != 'OUTPUT_MATERIAL' and not any(o.is_linked for o in n.outputs)
        ]
        if not dead:
            break
        for node in dead:
            s.tree.nodes.remove(node)


def bank():
    # Thin, curved stems and tapered blades, kept outside the matching ellipse.
    rng = Random(630)
    st.group('05 • Reed fringe')
    stem = st.mat('Wet rushes', '30241f')
    seed = st.mat('Plumes', '755532')
    for side in (-1, 1):
        for clump in range(3):
            y = 1.8 + clump * 0.87
            root = st.obj('Breeze', ((0.16 + side * (0.40 + 0.05 * clump)) * y, y, 0))
            for f in range(-10, 731, 10):
                angle = tau * (f % 240) / 240
                tilt = 0.036 * sin(2 * angle + clump) + 0.014 * cos(3 * angle + side)
                st.key(root, f, rotation_euler=(0, tilt, 0))
            for i in range(8):
                x, depth = rng.uniform(-0.2, 0.2), rng.uniform(-0.16, 0.16)
                height, lean = rng.uniform(0.47, 1.24), rng.uniform(-0.32, 0.31)

                def point(t):
                    return Vector(
                        (x + lean * t * t + 0.035 * sin(pi * t), depth + 0.06 * t, height * t - 0.035)
                    )

                st.wire([point(k / 16) for k in range(17)], 0.002, stem, root)
                for k in range(4):
                    origin = point(0.17 + k * 0.155)
                    dx = (-1) ** k * rng.uniform(0.14, 0.34)
                    blade = []
                    for j in range(19):
                        t = j / 18
                        mid = origin + Vector((dx * t * t, 0.09 * t, 0.47 * t - 0.42 * t**3))
                        width = Vector((0.003, 0.006, 0.005)) * sin(pi * t) ** 0.72
                        blade.append([mid - width, mid + width])
                    build.grid('Rush blade', blade, stem).parent = root
                if i % 3:
                    continue
                for j in range(34):
                    base = 0.83 + 0.17 * j / 34
                    tuft = Vector((rng.uniform(-0.027, 0.027), rng.uniform(-0.018, 0.018), 0.05))
                    st.wire(
                        [point(base), point(base + 0.045) + tuft, point(base + 0.09) + 1.22 * tuft],
                        0.0008,
                        seed,
                        root,
                    )


def animate(scene):
    hull = bpy.data.objects['Drift']
    cam = scene.camera
    for obj in (cam, cam.data, hull):
        obj.animation_data_clear()
    for f in range(-6, 727, 6):
        a = tau * (f % 240) / 240
        drift = st.ease(f / 465)
        st.key(
            hull,
            f,
            location=(-8 + 1.16 * drift + 0.13 * sin(a), 39 + 0.05 * cos(a), 0.032 * sin(3 * a)),
            rotation_euler=(0.022 * sin(3 * a), 0.012 * cos(2 * a), -0.17 + 0.008 * cos(a)),
        )
    for f in range(481):
        rise = st.ease((f - 42) / 438)
        st.key(
            cam,
            f,
            location=(0.055 * rise, -2.3 * rise, 0.64 + 4.94 * rise),
            rotation_euler=(pi / 2 - 0.255 + 0.274 * rise, 0, -0.183 * (1 - rise)),
        )
        st.key(cam.data, f, lens=50 - 15 * rise)
    scene.frame_start = 0
    scene.frame_end = 719
    scene.frame_set(0)


def create(path, master):
    # Use the same river, lights, mountains and sampan as the approved study.
    build.reeds = bank
    build.create(path.with_name('layout.blend'))
    scene = bpy.context.scene
    ripple()
    if master:
        import shore

        shore.detail()
        scene.cycles.samples = 128
        scene.cycles.use_adaptive_sampling = True
        scene.cycles.adaptive_threshold = 0.009
        scene.cycles.adaptive_min_samples = 32
        scene.cycles.pixel_filter_type = 'BLACKMAN_HARRIS'
        scene.cycles.filter_width = 1.35
        scene.cycles.use_animated_seed = False
    scene.frame_set(360)
    periodic_drift()
    animate(scene)
    scene.cycles.use_denoising = True
    scene.cycles.denoising_use_gpu = True
    scene.render.image_settings.compression = 12
    bpy.ops.wm.save_as_mainfile(filepath=str(path), compress=True)
