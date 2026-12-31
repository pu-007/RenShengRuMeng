"""Check the active graphics context in this Blender process before and after rendering."""

import ctypes
import json
import os
import re

import gpu


def graphics_evidence(phase):
    platform = gpu.platform
    active = {
        "pid": os.getpid(),
        "backend": platform.backend_type_get(),
        "vendor": platform.vendor_get(),
        "renderer": platform.renderer_get(),
        "device_type": platform.device_type_get(),
        "version": platform.version_get(),
    }
    print(phase, "active", json.dumps(active), flush=True)
    if (
        active["backend"] not in {"OPENGL", "VULKAN"}
        or active["device_type"] != "NVIDIA"
        or "nvidia" not in active["vendor"].lower()
        or "intel" in (active["vendor"] + active["renderer"]).lower()
        or not re.search(r"\bRTX 5070 Ti\b", active["renderer"], re.IGNORECASE)
    ):
        raise RuntimeError("Active context is not confirmed as NVIDIA RTX 5070 Ti")

    # Enumeration can load multiple driver libraries even on a single active GPU.
    available = [
        {"index": d.index, "identifier": d.identifier, "name": d.name}
        for d in platform.devices_get()
    ]
    modules = [
        name
        for name in ("nvoglv64.dll", "ig9icd64.dll", "igxelpicd64.dll", "igvk64.dll")
        if ctypes.windll.kernel32.GetModuleHandleW(name)
    ]
    print(phase, "available", json.dumps(available), "modules", modules, flush=True)
    return active


def begin():
    gpu.init()
    return graphics_evidence("before")


def finish(before):
    if graphics_evidence("after") != before:
        raise RuntimeError("GPU context changed during render")
