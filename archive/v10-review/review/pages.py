from common import OUT, MOVIES, read_srt, lock, table
from pictures import sets, compare, FRAMES
from PIL import Image, ImageDraw, ImageFont
import numpy as np
import subprocess as sp
import sys

font = ImageFont.truetype(
    "/usr/share/fonts/noto-cjk/NotoSansCJK-Regular.ttc", 14, index=2
)


def page(path, tiles, columns=4):
    w, h = tiles[0][1].size
    sheet = Image.new(
        "RGB",
        (columns * w, ((len(tiles) + columns - 1) // columns) * (h + 24)),
        "#202328",
    )
    d = ImageDraw.Draw(sheet)
    for k, (label, im) in enumerate(tiles):
        x = k % columns * w
        y = k // columns * (h + 24)
        d.text((x + 6, y), label, font=font, fill="white")
        sheet.paste(im, (x, y + 24))
    sheet.save(OUT / path, quality=96, subsampling=0)


def still(tag, n):
    return (
        f"{tag}    f{n}    {n//1800:02}:{n//30%60:02}.{round(n%30*1000/30):03}",
        Image.open(FRAMES / f"{tag}-{n}.jpg").resize((400, 225)),
    )


def filmstrip(tag):
    for name, ns in sets.items():
        with lock():
            page(f"{tag}-{name}.jpg", [still(tag, n) for n in ns])


def subtitles(tag):
    path = MOVIES[tag]
    cues = read_srt(path)
    tiles = []
    rows = []
    for start in range(0, len(cues), 6):
        group = cues[start : start + 6]
        marks = [(a + b) // 2 for a, b, _ in group]
        seek = marks[0]
        select = "+".join(f"eq(n,{n-seek})" for n in marks)
        style = "FontName=Noto Sans CJK SC,FontSize=18,Alignment=2,MarginV=10"
        graph = (
            f"[0:v]settb=1/30,setpts=N+{seek},select='{select}',split[u][v];"
            f"[v]subtitles={path.with_suffix('.srt')}:force_style='{style}'[s];"
            "[u][s]hstack,scale=780:220:flags=lanczos"
        )
        with lock():
            data = sp.check_output(
                [
                    "ffmpeg",
                    "-v",
                    "error",
                    "-xerror",
                    "-threads",
                    "4",
                    "-ss",
                    f"{seek/30:.9f}",
                    "-i",
                    path,
                    "-an",
                    "-filter_complex_threads",
                    "2",
                    "-filter_complex",
                    graph,
                    "-frames:v",
                    str(len(marks)),
                    "-fps_mode",
                    "passthrough",
                    "-pix_fmt",
                    "rgb24",
                    "-f",
                    "rawvideo",
                    "-",
                ]
            )
            images = np.frombuffer(data, "u1").reshape(len(marks), 220, 780, 3)
            for i, (n, img) in enumerate(zip(marks, images)):
                clean, sub = np.split(img, 2, axis=1)
                diff = np.max(abs(clean.astype("i2") - sub), axis=2)
                y, x = np.where(diff[:, 8:-8] > 28)
                cue = start + i + 1
                tiles.append((f"{tag}    #{cue}   f{n}", Image.fromarray(sub)))
                rows.append(
                    dict(
                        cue=cue,
                        n=n,
                        x_min=x.min() + 8,
                        x_max=x.max() + 8,
                        y_min=y.min(),
                        y_max=y.max(),
                        pixels=len(y),
                    )
                )
        print(tag, start, flush=True)
    table(f"{tag}-subs.csv", rows)
    with lock():
        for p in range(0, len(tiles), 16):
            page(f"{tag}-subs-{p//16+1}.png", tiles[p : p + 16])


if __name__ == "__main__":
    for tag in sys.argv[1:] or ["hd", "small", "compare", "srt"]:
        if tag == "compare":
            with lock():
                page(
                    "compare.jpg",
                    [still(t, n) for n in compare for t in ("oldhd", "hd")],
                )
        elif tag == "srt":
            for which in ["small", "hd"]:
                subtitles(which)
        else:
            filmstrip(tag)
