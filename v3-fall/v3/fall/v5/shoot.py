import sys, time, json
from pathlib import Path
import bpy

folder = Path(__file__).resolve().parent
sys.path.insert(0, str(folder))
import device

mode, *frames = sys.argv[sys.argv.index("--") + 1 :]
print("ENV", bpy.app.version_string, list(bpy.context.preferences.addons.keys()), flush=True)
if mode == "probe":
    bpy.ops.wm.save_as_mainfile(filepath=str(folder / "probe.blend"))
    bpy.ops.wm.open_mainfile(filepath=str(folder / "probe.blend"))
    frames = ["0"]
if mode == "build":
    import build

    bpy.ops.wm.save_as_mainfile(filepath=str(folder / "midnight-v005.blend"), compress=True)
    bpy.ops.wm.open_mainfile(filepath=str(folder / "midnight-v005.blend"))
    from inspect_blender_scene import build_report

    (folder / "scene-report.json").write_text(json.dumps(build_report(), indent=2))
s = bpy.context.scene
before = device.begin()
s.render.engine = "BLENDER_WORKBENCH" if mode == "wb" else "BLENDER_EEVEE"
s.render.resolution_percentage = {"wb": 42, "probe": 20, "motion": 40, "look": 65}.get(mode, 100)
s.eevee.taa_render_samples = {"probe": 1, "motion": 4, "look": 12}.get(mode, 32)
s.render.image_settings.file_format = "PNG"
s.render.image_settings.color_mode = "RGB"
s.render.image_settings.compression = 12
(folder / mode).mkdir(exist_ok=True)
for num in map(int, frames):
    start = time.monotonic()
    opening = num >= 240
    s.camera = (
        bpy.data.objects["A • Alarm" if opening else "B • Drop"] if mode != "probe" else s.camera
    )
    s.frame_set(num - 170 if opening else num)
    if mode != "probe":
        bpy.data.collections["13 / Hot type"].hide_render = opening
    target = folder / mode / ("f%03d.png" % num)
    s.render.filepath = str(target)
    assert bpy.ops.render.render(write_still=True) == {"FINISHED"} and target.is_file()
    print(
        "FRAME",
        json.dumps(
            dict(
                f=num,
                sec=round(time.monotonic() - start, 3),
                samples=s.eevee.taa_render_samples,
                engine=s.render.engine,
            )
        ),
        flush=True,
    )
device.finish(before)
