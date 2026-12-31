"""Windows Blender entry point. The wrapper supplies an explicit CUDA-only override."""

import json
import os
from pathlib import Path
import sys
import time
import bpy

here = Path(__file__).parent
sys.path.insert(0, str(here))
quality, mode, first, last = sys.argv[-4:]
if sys.argv[-6:-4] != ['--cycles-device', 'CUDA']:
    raise RuntimeError('Expected --cycles-device CUDA')
if mode == 'still':
    import scene as build

    build.create(here / 'v006.blend', quality == 'master')
    bpy.ops.wm.open_mainfile(filepath=str(here / 'v006.blend'))
    from inspect_blender_scene import build_report

    (here / 'scene-report.json').write_text(json.dumps(build_report(), indent=2) + '\n')

scene = bpy.context.scene
prefs = bpy.context.preferences.addons['cycles'].preferences
prefs.compute_device_type = 'CUDA'
devices = prefs.get_devices_for_type('CUDA')
model = 'NVIDIA GeForce RTX 5070 Ti Laptop GPU'
if [d.name for d in devices if d.type == 'CUDA'] != [model]:
    raise RuntimeError('Expected exactly one RTX 5070 Ti Laptop CUDA device')
for d in prefs.devices:
    d.use = d.type == 'CUDA' and d.name == model
scene.cycles.device = 'GPU'


def check():
    enabled = [d.id for d in prefs.devices if d.use]
    if (
        scene.render.engine != 'CYCLES'
        or scene.cycles.device != 'GPU'
        or len(enabled) != 1
        or not enabled[0].startswith('CUDA_' + model)
    ):
        raise RuntimeError(enabled)
    return enabled[0]


selected = check()
print(
    'DEVICE',
    os.getpid(),
    bpy.app.version_string,
    selected,
    [(d.name, d.type, d.use) for d in prefs.devices],
    flush=True,
)
scene.render.resolution_percentage = 100 if mode == 'frames' else 25
if mode != 'frames':
    scene.cycles.samples = 8
    scene.cycles.use_adaptive_sampling = False
elif quality == 'assembly':
    scene.cycles.samples = 24
elif scene.cycles.samples != 128:
    raise ValueError('Expected 128-sample master scene')
scene.cycles.use_denoising = True
scene.cycles.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
scene.cycles.denoising_use_gpu = True
scene.render.use_persistent_data = True
for frame in range(int(first), int(last) + 1):
    target = here / f'{mode[0]}{frame:04}.png'
    if target.exists():
        raise FileExistsError(target)
    scene.frame_set(frame)
    if scene.frame_end != 719:
        raise ValueError('Unexpected V6 camera range')
    scene.render.filepath = str(target)
    t = time.monotonic()
    result = bpy.ops.render.render(write_still=True)
    if 'FINISHED' not in result or not target.exists() or check() != selected:
        raise RuntimeError(result)
    print(
        'FRAME',
        json.dumps(
            dict(frame=frame, seconds=round(time.monotonic() - t, 3), pid=os.getpid(), device=selected)
        ),
        flush=True,
    )
