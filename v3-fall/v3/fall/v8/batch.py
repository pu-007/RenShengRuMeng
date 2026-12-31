"""WSL supervisor. Same Job, host checks and lock order as the Jiangyue shoot."""

import os
from pathlib import Path
import sys
import time
import subprocess as sp
import json
import shutil

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, os.environ.get("FINALE_DIR", str(ROOT.parent / "v2-finale/blender/finale")))
from preview import acquire, check_host, telemetry, OUTER

STAGE = Path("/mnt/c/rsrm-render/midnight-v008")
OUT = HERE / "out"
OUT.mkdir(exist_ok=True)
mode = sys.argv[1]
frames = [int(i) for i in sys.argv[2:]]
assert mode in ("probe", "build", "wb", "look", "check", "motion", "final")
assert len(frames) <= 15 and all(0 <= n < 270 for n in frames)
assert frames or mode in ("build", "probe")
key = mode + "-" + str(frames[0] if frames else 0) + "-" + str(time.time_ns())
log = OUT / (key + ".log")
os.environ.pop("RSRM_RENDER_LOCK", None)
os.environ["RSRM_BLENDER_TIMEOUT"] = "60"


def idle_host(since):
    # A concurrent CPU encoder may still be draining a pipe. Wait for its exit
    # before admitting a batch, retaining all Windows and GPU checks.
    for attempt in range(10):
        try:
            return check_host(since)
        except RuntimeError as error:
            state = error.args[0]
            if not (
                isinstance(state, tuple)
                and len(state) == 3
                and state[0] == "0 0"
                and not state[2]
                and state[1]
                and all(b" ffmpeg " in row for row in state[1].splitlines())
            ):
                raise
            if attempt == 9:
                raise
            time.sleep(1)


with OUTER.open("a") as lock:
    acquire(lock, 900)
    start = int(time.time())
    before = idle_host(start - 120)
    for _ in range(12):
        if before["celsius"] < 65 and before["utilization"] <= 40:
            break
        time.sleep(1)
        before = telemetry()
    else:
        print("GPU busy before launch, requeue", before, flush=True)
        sys.exit(75)
    print("start", key, before, flush=True)
    STAGE.mkdir(exist_ok=True, parents=True)
    win = sp.check_output(["wslpath", "-m", STAGE], text=True).strip()
    for path in [
        ROOT / "blender/device.py",
        ROOT.parent / "local/inspect_blender_scene.py",
        HERE / "shoot.py",
        HERE / "build.py",
    ]:
        shutil.copy(path, STAGE)
    if mode == "build":
        shutil.copy(HERE.parent / "v7/midnight-v007.blend", STAGE)
    cmd = [
        ROOT / "scripts/render_blender.sh",
        "-b",
        "--factory-startup",
        "-t",
        "3",
        "--python-exit-code",
        "1",
        "--log",
        "gpu,render",
        "--log-level",
        "info",
    ]
    if mode not in ("build", "probe"):
        scene = OUT / "midnight-v008.blend"
        if (
            not (STAGE / scene.name).exists()
            or scene.read_bytes() != (STAGE / scene.name).read_bytes()
        ):
            shutil.copy(scene, STAGE / scene.name)
        cmd.append(win + "/midnight-v008.blend")
    cmd.extend(["--python", win + "/shoot.py", "--", mode, *map(str, frames)])
    readings = [before]
    t = time.monotonic()
    with log.open("x") as f:
        try:
            with sp.Popen(cmd, cwd=ROOT, stdout=f, stderr=sp.STDOUT) as proc:
                try:
                    while proc.poll() is None:
                        readings.append(telemetry())
                        time.sleep(0.7)
                except BaseException:
                    proc.terminate()
                    raise
        finally:
            elapsed = round(time.monotonic() - t, 2)
            readings.append(idle_host(start))
    data = log.read_text(errors="replace")
    if proc.returncode or "Blender quit" not in data:
        print(data[-1700:])
        raise RuntimeError(log)
    active = [
        json.loads(line.split(" active ")[1])
        for line in data.splitlines()
        if line.startswith(("before active ", "after active "))
    ]
    stats = [json.loads(line[6:]) for line in data.splitlines() if line.startswith("FRAME ")]
    assert len(active) == 2 and active[0] == active[1]
    if frames:
        assert [item["f"] for item in stats] == frames
    report = dict(
        tag=key,
        seconds=elapsed,
        peak_c=max(s["celsius"] for s in readings),
        free_mib=min(s["free_mib"] for s in readings),
        before=before,
        after=readings[-1],
        device=active[0],
        frames=stats,
    )
    (OUT / (key + ".json")).write_text(json.dumps(report, indent=2))
    print(key, elapsed, "s peak", report["peak_c"], "C", stats, flush=True)
    if mode == "build":
        for name in ["scene-report.json", "motion.json", "midnight-v008.blend"]:
            shutil.copy(STAGE / name, OUT / name)
    else:
        dest = OUT / mode
        dest.mkdir(exist_ok=True)
        for item in stats:
            name = "f%03d.png" % item["f"]
            shutil.copy(STAGE / mode / name, dest / (name + ".part"))
            (dest / (name + ".part")).replace(dest / name)
