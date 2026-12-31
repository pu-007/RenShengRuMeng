"""Render the V10 f118 title layer and compare the two upload JPEGs."""
import fcntl
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image, ImageChops

from make import HERE, SOURCE, SOURCE_HASH, digest, draw_card, export_jpg, render_frame, thumbnail


def compare(left, right, phone, labels):
    page = Image.new('RGB', (780, 380), 'white')
    draw_card(page, thumbnail(left), 0, labels[0] + '   f118')
    draw_card(page, thumbnail(right), 1, labels[1] + '   f118')
    page.resize((390, 190), Image.Resampling.LANCZOS).save(phone)


def render(folder):
    original = folder / '01-opening.png'
    cover = folder / 'annual.png'
    jpg = folder / 'annual.jpg'
    phone = folder / 'annual-phone.png'
    render_frame(original, 118)
    render_frame(cover, 118, 'annual.ass')
    rows = (HERE / 'SHA256SUMS').read_text().splitlines()
    hashes = {name: checksum for checksum, name in map(str.split, rows)}
    assert digest(original) == hashes[original.name]
    with Image.open(original) as before, Image.open(cover) as after:
        assert after.size == (1920, 1080) and after.mode == 'RGB'
        delta = ImageChops.difference(before, after)
        # Only the two side columns above the duration badge may change.
        for start, stop in [(80, 510), (1410, 1840)]:
            box = (start, 80, stop, 810)
            bounds = delta.crop(box).getbbox()
            assert bounds, 'Missing title column'
            left, top, right, bottom = bounds
            print('Title bounds:', start + left, 80 + top, start + right, 80 + bottom)
            delta.paste(0, box)
        assert delta.getbbox() is None, 'Overlay outside title columns'
        print('JPEG bytes:', export_jpg(after, jpg))
        reference = original.with_suffix('.jpg')
        export_jpg(before, reference)
        assert digest(reference) == hashes[reference.name]

    compare(reference, jpg, phone, ['原帧', '大字版'])
    sprout = folder / 'sprout.png'
    sprout_jpg = folder / 'sprout.jpg'
    sprout_phone = folder / 'sprout-phone.png'
    render_frame(sprout, 118, 'annual.ass', 'sprout.ass')
    with Image.open(cover) as before, Image.open(sprout) as after:
        delta = ImageChops.difference(before, after)
        print('Sprout bounds:', delta.getbbox())
        assert delta.getbbox() is not None
        # The grass narrows between the brows just above the glasses.
        delta.paste(0, (510, 60, 1440, 340))
        delta.paste(0, (952, 340, 1210, 370))
        delta.paste(0, (985, 370, 1100, 406))
        assert delta.getbbox() is None, 'Sprout outside forehead region'
        print('Sprout JPEG bytes:', export_jpg(after, sprout_jpg))
    compare(jpg, sprout_jpg, sprout_phone, ['大字版', '眉心长草版'])
    for path in (cover, jpg, phone, sprout, sprout_jpg, sprout_phone):
        path.replace(HERE / path.name)


if __name__ == '__main__':
    with open('/tmp/rsrm-121-render.lock', 'a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        assert digest(SOURCE) == SOURCE_HASH
        with TemporaryDirectory(dir=HERE) as folder:
            render(Path(folder))
