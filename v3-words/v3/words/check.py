"""Decode both deliverables and label frames read back from the master."""
from pathlib import Path
import hashlib
import json
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont
import numpy as np

out = Path('out')
master = out/'words-1080p.mp4'
review = out/'words-review.mp4'
frames = [15, 64, 144, 236, 319, 403, 447, 478, 563, 620, 656, 744,
          811, 882, 949, 997, 1106, 1169, 1231, 1288, 1319, 1320, 1347, 1390,
          1407, 1408, 1416, 1423, 1424, 1427, 1477, 1515]
font = ImageFont.truetype('/usr/share/fonts/gsfonts/NimbusMonoPS-Bold.otf', 22)
contact = Image.new('RGB', (1920, 8*302), '#f4e7cc')


def tc(f):
    return f'00:00:{f//30:02}:{f%30:02}'


def probe(path):
    return json.loads(subprocess.check_output([
        'ffprobe', '-v', 'error', '-show_entries',
        'stream=width,height,r_frame_rate,nb_frames,duration,sample_rate,channels,codec_name',
        '-of', 'json', path]))['streams']


def decode(path, width):
    video, audio = probe(path)
    assert (video['width'], video['height'], video['r_frame_rate'], video['nb_frames']) == (
        width, width*9//16, '30/1', '1560')
    assert audio['channels'] == 2 and audio['sample_rate'] == '48000'
    assert all(abs(float(s['duration'])-52) < .002 for s in [audio,video])
    subprocess.run(['ffmpeg','-v','error','-xerror','-threads','2','-i',path,
                    '-map','0:v','-map','0:a','-f','null','-'],check=True)
    print(path, path.stat().st_size,'bytes',video, audio,'decode OK')


def digest(path):
    with path.open('rb') as src:
        print(hashlib.file_digest(src,'sha256').hexdigest(),path)


def levels(path):
    raw = subprocess.check_output(['ffmpeg','-v','error','-xerror','-i',path,
                                    '-map','0:a','-ac','2','-ar','48000','-f','f32le','-'])
    return np.frombuffer(raw,'<f4').reshape(-1,2)


def evidence():
    previous = None
    motion = []
    with subprocess.Popen(['ffmpeg','-v','error','-xerror','-threads','2','-i',master,
                           '-filter_threads','1','-vf','scale=480:270:flags=lanczos',
                           '-pix_fmt','rgb24','-f','rawvideo','-'],stdout=subprocess.PIPE) as pipe:
        for f in range(1560):
            raw = pipe.stdout.read(480*270*3)
            sample = np.frombuffer(raw,'uint8').reshape(270,480,3)[::2,::2].astype('int16')
            if previous is not None:
                motion.append(np.abs(sample-previous).mean())
            previous = sample
            if f in frames:
                i = frames.index(f)
                x, y = i%4*480, i//4*302
                contact.paste(Image.frombytes('RGB',(480,270),raw),(x,y))
                ImageDraw.Draw(contact).text((x+12,y+273),f'{tc(f)}    f{f}',font=font,fill='#191e25')
        assert not pipe.stdout.read(1) and pipe.wait()==0
    print('Motion min / median / max',min(motion),np.median(motion),max(motion))
    print('Identical adjacent frames',np.flatnonzero(np.array(motion)==0).tolist())
    contact.save(out/'frames.jpg',quality=93,subsampling=0)
    with (out/'motion.csv').open('w') as dst:
        print('frame,timecode,mean_abs_delta',file=dst)
        for f, delta in enumerate(motion,1):
            print(f'{f},{tc(f)},{delta:.5f}',file=dst)


if __name__ == '__main__':
    assert review.stat().st_size < 50_000_000
    fall = Path(sys.argv[1])
    for path in [master,review,fall,fall.with_name('cue-v2.txt')]:
        digest(path)
    decode(master,1920)
    decode(review,1280)
    evidence()
    audio = levels(master)[1320*1600:1560*1600]
    ref = levels(fall)[:len(audio)]
    for a,b in [(88,89),(103,104),(104,105),(157,185),(195,220)]:
        clip = audio[a*1600:b*1600]
        print('rms dBFS',tc(1320+a),round(10*np.log10(np.mean(clip**2)+1e-12),2))
    corr = np.corrcoef(audio[104*1600:].flatten(),ref[104*1600:].flatten())[0,1]
    print('Seat and breath correlation against performance-v2',corr)
    assert corr > .96
    result = subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',master,'-vn',
                             '-af','ebur128=peak=true:framelog=verbose','-f','null','-'],
                            check=True,stderr=subprocess.PIPE,text=True)
    print(result.stderr.split('Summary:')[-1])
