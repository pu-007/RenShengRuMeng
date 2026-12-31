"""Render one f118 upload and check the two centered Bilibili crops."""
import fcntl
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from PIL import Image, ImageChops, ImageDraw, ImageFont

from make import FONT, HERE, SOURCE, SOURCE_HASH, digest, export_jpg, render_frame


def check_title(base, cover):
    delta = ImageChops.difference(base, cover)
    # Include the full shadow. The centered 4:3 viewport spans [240, 1680).
    for char, box in [('年', (300, 80, 530, 473)), ('度', (300, 473, 530, 800)),
                      ('总', (1395, 80, 1620, 503)), ('结', (1395, 503, 1620, 800))]:
        bounds = delta.crop(box).getbbox()
        assert bounds, f'Missing character: {char}'
        left, top, right, bottom = bounds
        print(char, box[0] + left, box[1] + top, box[0] + right, box[1] + bottom)
        delta.paste(0, box)
    assert not delta.getbbox(), 'Title exceeds crop, face or duration margins'


def preview(home, space, target):
    page = Image.new('RGB', (776, 426), 'white')
    draw = ImageDraw.Draw(page, 'RGBA')
    label = ImageFont.truetype(FONT, 16, index=2)
    clock = ImageFont.truetype(FONT, 10, index=2)
    for image, name, x, width in [(home, '首页推荐  4:3', 16, 312),
                                  (space, '个人空间  16:9', 344, 416)]:
        draw.text((x, 13), name, '#22262b', label, anchor='lt')
        page.paste(image.resize((width, 234), Image.Resampling.LANCZOS), (x, 42))
        small = width * 90 // 234
        draw.text((x, 292), f'{small} × 90', '#505865', label, anchor='lt')
        page.paste(image.resize((small, 90), Image.Resampling.LANCZOS), (x, 320))
        right = x + small - 3
        draw.rounded_rectangle((right - 32, 392, right, 407), radius=2, fill=(0, 0, 0, 172))
        draw.text((right - 16, 399), '16:04', 'white', clock, anchor='mm')
    page.save(target)


def render(folder):
    base = folder / 'base.png'
    cover = folder / 'cover.png'
    upload = folder / 'sprout-safe-upload.jpg'
    crop = folder / 'sprout-safe-home-4x3.jpg'
    proof = folder / 'sprout-safe-preview.png'
    render_frame(base, 118, 'sprout.ass')
    render_frame(cover, 118, 'sprout-safe.ass', 'sprout.ass')
    with Image.open(base) as before, Image.open(cover) as after:
        check_title(before, after)
        print('Upload bytes:', export_jpg(after, upload))

    # The crop starts on a JPEG block boundary. Keep the actual upload's coefficients.
    subprocess.run(['jpegtran', '-perfect', '-crop', '1440x1080+240+0', '-optimize',
                    '-outfile', crop, upload], check=True)
    with Image.open(upload) as space, Image.open(crop) as home:
        assert space.size == (1920, 1080) and home.size == (1440, 1080)
        assert home.tobytes() == space.crop((240, 0, 1680, 1080)).tobytes()
        preview(home, space, proof)
    for path in (upload, crop, proof):
        path.replace(HERE / path.name)


if __name__ == '__main__':
    with open('/tmp/rsrm-121-render.lock', 'a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        assert digest(SOURCE) == SOURCE_HASH
        with TemporaryDirectory(dir=HERE) as folder:
            render(Path(folder))
