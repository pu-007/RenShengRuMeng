"""Convert local STMC cursor files into video sprites without installing them."""

import fcntl, hashlib, json
from pathlib import Path
from struct import unpack_from
from PIL import Image, ImageDraw

ROOT = Path("../../../local/STMC")
DEST = Path("out/cursors")
FAMILIES = {
    3: "Genshin",
    4: "Genshin Nahida",
    5: "BTR Ahoge",
    6: "Genshin Furina",
    7: "Silent Witch",
}
STATES = ["pointer", "background", "wait", "click", "reset"]


def chunks(data):
    offset = 0
    while offset + 8 <= len(data):
        tag, size = unpack_from("<4sI", data, offset)
        yield tag, data[offset + 8 : offset + 8 + size]
        offset += 8 + size + (size % 2)


def cursor(data):
    reserved, kind, count = unpack_from("<HHH", data)
    assert (reserved, kind) == (0, 2)
    w, h, x, y, length, p = max(
        unpack_from("<BBxxHHII", data, 6 + 16 * i) for i in range(count)
    )
    assert (w, h) == (48, 48) and unpack_from("<IiiHH", data, p) == (40, 48, 96, 1, 32)
    rgba = Image.frombytes(
        "RGBA", (w, h), data[p + 40 : p + length], "raw", "BGRA", 0, -1
    )
    assert rgba.getchannel("A").getextrema() == (0, 255)
    return rgba.resize((128, 128), Image.Resampling.LANCZOS), [
        round(x * 128 / w),
        round(y * 128 / h),
    ]


def animation(data):
    if data[:4] != b"RIFF":
        return [cursor(data)]
    assert data[8:12] == b"ACON"
    fields = dict(chunks(data[12:]))
    _, count, steps, _, _, _, _, rate, _ = unpack_from("<9I", fields[b"anih"])
    assert fields[b"LIST"][:4] == b"fram" and b"rate" not in fields
    frames = [cursor(raw) for tag, raw in chunks(fields[b"LIST"][4:]) if tag == b"icon"]
    assert len(frames) == count
    indices = (
        unpack_from("<%dI" % steps, fields[b"seq "])
        if b"seq " in fields
        else range(count)
    )
    # One jiffy is 1/60s. Sample at the actual video frame rate.
    return [frames[indices[t // rate]] for t in range(0, steps * rate, 2)]


def tap(base, state):
    im, (x, y) = base
    sizes = (
        [1, 0.94, 0.84, 0.78, 0.78, 0.82]
        if state == "click"
        else [0.87, 0.95, 1.04, 1.06, 1.03, 1]
    )
    for scale in sizes:
        tile = Image.new("RGBA", (128, 128))
        n = round(128 * scale)
        tile.alpha_composite(
            im.resize((n, n), Image.Resampling.LANCZOS),
            (round(x * (1 - scale)), round(y * (1 - scale))),
        )
        yield tile, [x, y]


def make():
    manifest = {
        "credit": "© 2022 SAM TOKI STUDIO · STMC 3–7",
        "license": "CC BY-NC-SA 3.0",
        "url": "https://github.com/SamToki/Sam-Toki-Mouse-Cursors",
        "changes": "CUR/ANI to RGBA, 30 fps. Original press and return motion.",
        "size": 128,
        "fps": 30,
        "order": [3, 4, 5, 6, 7, 3],
        "themes": {},
    }
    proof = Image.new("RGB", (750, 750), "#eee2c7")
    for row, (number, family) in enumerate(FAMILIES.items()):
        theme = {}
        manifest["themes"][str(number)] = theme
        background = "Blinking Pointer" if number in (3, 4) else "Pointer with Spinner"
        for col, state in enumerate(STATES):
            source = [
                "01 Pointer.cur",
                "03 " + background + ".ani",
                "04 Spinner.ani",
                "01 Pointer.cur",
                "01 Pointer.cur",
            ][col]
            if number == 5 and state == "wait":
                source = "04 Spinner (Kita).ani"
            file = ROOT / f"STMC {family} {source}"
            data = file.read_bytes()
            frames = animation(data)
            if col >= 3:
                frames = list(tap(frames[0], state))
            directory = DEST / str(number) / state
            directory.mkdir(parents=True, exist_ok=True)
            info = {
                "source": file.name,
                "sha256": hashlib.sha256(data).hexdigest(),
                "frames": [],
            }
            theme[state] = info
            for i, (im, hot) in enumerate(frames):
                output = directory / f"{i:03}.png"
                im.save(output)
                info["frames"].append(
                    {"file": str(output.relative_to(DEST)), "hotspot": hot}
                )
            im = frames[len(frames) // 2][0]
            im.save(directory.with_suffix(".png"))
            proof.paste(im, (11 + 150 * col, 150 * row), im)
            ImageDraw.Draw(proof).text(
                (8 + 150 * col, 130 + 150 * row),
                str(number) + " " + state,
                fill="#1d1813",
            )
    proof.save(DEST / "proof.png")
    (DEST / "manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False)
    )


if __name__ == "__main__":
    with open("/tmp/rsrm-121-render.lock", "a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        make()
