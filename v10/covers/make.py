"""Extract the selected V10 presentation frames and render a mobile comparison."""
import csv
import fcntl
import hashlib
from pathlib import Path
import subprocess

import av
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[1] / 'v2-rough-cut/v10/out/人生如梦-V10-1080p.mp4'
SOURCE_HASH = '1c26f59dd0e15500b4c028cc6ed88411f220dcc21a0cf7ac2af1b2cc2c3a89a4'
PICKS = [('01-opening', 118), ('02-rose', 10616), ('03-moon', 26559),
         ('04-sora', 4360), ('05-math', 9770), ('06-chair', 123)]
FONT = '/usr/share/fonts/noto-cjk/NotoSansCJK-Medium.ttc'
TOP = ['01-opening', '02-rose', '04-sora']
RGB = 'scale=iw:ih:in_color_matrix=bt709:in_range=tv:out_range=pc:flags=accurate_rnd+full_chroma_int,format=rgb24'


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def clock(frame):
    return f'{frame // 1800:02d}:{frame % 1800 / 30:06.3f}'


def render_frame(target, frame, *overlays):
    filters = f"select='eq(pts,{frame * 1000})'," + RGB
    for overlay in overlays:
        filters += ',ass=' + overlay
    subprocess.run([
        'ffmpeg', '-nostdin', '-v', 'error', '-xerror', '-y', '-copyts', '-threads', '3',
        '-ss', str(frame // 30 - 1), '-i', SOURCE, '-map', '0:v:0', '-an', '-sn',
        '-vf', filters, '-frames:v', '1',
        '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'rgb',
        '-color_range', 'pc', '-update', '1', '-c:v', 'png', target,
    ], check=True, cwd=HERE)


def thumbnail(target):
    with Image.open(target) as image:
        assert image.size == (1920, 1080) and image.mode == 'RGB'
        return image.resize((352, 198), Image.Resampling.LANCZOS)


def draw_card(page, thumb, i, caption):
    draw = ImageDraw.Draw(page, 'RGBA')
    label = ImageFont.truetype(FONT, 23, index=2)
    title = ImageFont.truetype(FONT, 28, index=2)
    x, y = 26 + 376 * (i % 2), 26 + 356 * (i // 2)
    draw.text((x, y), caption, '#505865', label, anchor='lt')
    page.paste(thumb, (x, y + 36))
    draw.rounded_rectangle((x + 270, y + 191, x + 345, y + 227), radius=5, fill=(0, 0, 0, 172))
    draw.text((x + 307, y + 207), '16:04', 'white', label, anchor='mm')
    draw.text((x, y + 249), '眩晕瘫坐，人生如梦？', '#16181d', title, anchor='lt')
    draw.text((x, y + 287), '年度AI新闻大盘点！', '#16181d', title, anchor='lt')


def make_page():
    page = Image.new('RGB', (780, 1092), 'white')
    (HERE / 'thumbs').mkdir(exist_ok=True)
    for i, (name, frame) in enumerate(PICKS):
        target = HERE / (name + '.png')
        render_frame(target, frame)
        thumb = thumbnail(target)
        thumb.save(HERE / 'thumbs' / (name + '.png'))
        draw_card(page, thumb, i, f'{i + 1:02}   {clock(frame)}   f{frame}')
    page.save(HERE / 'compare.png')
    page.resize((390, 546), Image.Resampling.LANCZOS).save(HERE / 'phone.png')


def export_jpg(image, jpg):
    image.save(jpg, quality=96, subsampling=0, optimize=True)
    size = jpg.stat().st_size
    assert size < 2_000_000
    return size


def verify_frame(movie, index, image):
    track = movie.streams.video[0]
    assert track.frames == 28919 and track.average_rate == 30
    assert track.time_base * 30000 == 1
    pts = index * 1000
    movie.seek(max(pts - 90000, 0), stream=track)
    frame = next(frame for frame in movie.decode(track) if frame.pts >= pts)
    assert frame.pts == pts and frame.format.name == 'yuv420p'
    assert (frame.width, frame.height) == (1920, 1080)
    assert (frame.colorspace, frame.color_range, frame.color_primaries, frame.color_trc) == (1, 1, 1, 1)
    assert frame.chroma_location == 1  # MPEG-2/H.264 left chroma siting
    yuv = frame.to_ndarray().tobytes()
    pixels = subprocess.check_output([
        'ffmpeg', '-nostdin', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'yuv420p',
        '-chroma_sample_location', 'left', '-color_trc', 'bt709', '-color_range', 'tv',
        '-color_primaries', 'bt709', '-colorspace', 'bt709',
        '-s', '1920x1080', '-i', '-', '-vf', RGB, '-frames:v', '1', '-f', 'rawvideo', '-',
    ], input=yuv)
    assert image.tobytes() == pixels, index
    return hashlib.sha256(yuv).hexdigest(), hashlib.sha256(pixels).hexdigest()


def verify_and_export():
    paths = [HERE / 'compare.png', HERE / 'phone.png']
    with av.open(str(SOURCE)) as movie, (HERE / 'frames.csv').open('w', newline='') as file:
        table = csv.writer(file, lineterminator='\n')
        table.writerow(['name', 'frame', 'time', 'pts_30000', 'yuv420p_sha256', 'rgb24_sha256', 'jpg_bytes'])
        for name, frame in PICKS:
            original = HERE / (name + '.png')
            thumb = HERE / 'thumbs' / original.name
            paths.extend([original, thumb])
            with Image.open(original) as image:
                yuv_hash, rgb_hash = verify_frame(movie, frame, image)
                size = ''
                if name in TOP:
                    jpg = original.with_suffix('.jpg')
                    size = export_jpg(image, jpg)
                    paths.append(jpg)
                table.writerow([name, frame, clock(frame), frame * 1000, yuv_hash, rgb_hash, size])
    with (HERE / 'SHA256SUMS').open('w') as checks:
        for path in paths:
            with Image.open(path) as image:
                image.load()
                if path.parent.name == 'thumbs':
                    assert image.size == (352, 198)
                elif path.stem not in ('compare', 'phone'):
                    assert image.size == (1920, 1080) and image.mode == 'RGB'
            checks.write(f'{digest(path)}  {path.relative_to(HERE)}\n')
        checks.write(f"{digest(HERE / 'frames.csv')}  frames.csv\n")


if __name__ == '__main__':
    with open('/tmp/rsrm-121-render.lock', 'a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        assert digest(SOURCE) == SOURCE_HASH
        make_page()
        verify_and_export()
