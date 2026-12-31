"""Retiming original dry sound only. The assembly owns the music."""

import shutil
import fcntl
import numpy as np
from scipy.io import wavfile
from timeline import OUT, BASE, read, prepare

shots = prepare()
with open("/tmp/rsrm-121-render.lock", "a") as lock:
    fcntl.flock(lock, fcntl.LOCK_EX)
    rate, old = wavfile.read(BASE / "chapter-foley.wav", mmap=True)
    step = 1600
    assert rate == 48000 and old.dtype == np.float32
    oldframes = {x["镜头"]: int(x["入帧"]) for x in read(BASE / "events.csv")}
    chapter = np.zeros((13770 * step, 2), dtype=np.float32)

    def insert(dest, start, length, gain=1):
        segment = old[start * step : (start + length) * step].copy()
        fade = np.linspace(0, 1, 240)[:, None]
        segment[:240] *= fade
        segment[-240:] *= fade[::-1]
        chapter[dest * step : (dest + length) * step] += gain * segment

    for shot in shots:
        name = shot["kind"]
        f = shot["start"]
        if shot["q"] == 6:
            break
        if name in oldframes and name not in ("exam", "lyrics", "reel", "course"):
            insert(f, oldframes[name], shot["stop"] - f)
        elif shot["pointer"] is None:
            insert(f + 6, 5406, 12, 0.65)
        if shot["pointer"] is not None:
            insert(f + shot["pointer"] + 36, 45, 6, 0.66)
    chapter[12150 * step : 13050 * step] = old[10080 * step : 10980 * step]
    insert(13157, 11160, 12, 0.58)
    chapter[13290 * step :] = old[11040 * step :]
    assert np.array_equal(
        chapter[45 * step : 57 * step], chapter[12870 * step : 12882 * step]
    )
    assert abs(chapter).max() < 1
    phone = np.zeros((72 * step, 2), dtype=np.float32)
    phone[25 * step : 46 * step] = old[354 * step : 375 * step] * 0.54
    assert phone.any()
    wavfile.write(OUT / "phone-foley.wav", rate, phone)
    wavfile.write(OUT / "chapter-foley.wav", rate, chapter)
    shutil.copyfile(BASE / "phone/phone.mp4", OUT / "phone.mp4")
    shutil.copyfile(BASE / "water-tail.wav", OUT / "water-tail.wav")
