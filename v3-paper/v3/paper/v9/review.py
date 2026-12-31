"""Internal A/B reels. V8 left and V9 right share a single local V9 mix."""
import json
import subprocess as sp
from pathlib import Path
import numpy as np
from build import out, work, base, entry, length, digest, lock, ff
from check import downstream, movie, step

mix = Path('../../../v2-rough-cut/v9/work/mix.f32')
clips = {'may':(2160,2640), 'lab':(2900,3270), 'july':(3320,3950), 'argon':(5230,5955),'ashes':(7475,8036)}

def sample(name, a, b):
    compared=b<=length
    args=[]
    streams=[]
    inputs=[base,movie] if compared else [movie,downstream]
    for i,src in enumerate(inputs):
        start=a if compared or i==0 else 0
        count=b-a if compared else (length-a if i==0 else b-length)
        args+=['-ss',str(start/30),'-threads','2','-i',src]
        stream=f'[{i}:v]trim=end_frame={count},settb=1/30,setpts=N,setsar=1'
        if compared:
            stream+=f",scale=960:540:flags=lanczos,drawtext=text=V{8+i}:x=12:y=502:fontsize=23:fontcolor=white:box=1:boxcolor=black@0.73:boxborderw=3"
        streams.append(stream+f'[v{i}]')
    join='hstack=inputs=2' if compared else 'concat=n=2:v=1:a=0'
    streams.append(f"[v0][v1]{join},settb=1/30,setpts=N+{entry+a},subtitles={out}/film.srt:force_style='FontName=Noto Sans CJK SC,FontSize=18',setpts=PTS-STARTPTS[v]")
    args+=['-f','f32le','-ar','48000','-ac','2','-ss',str((entry+a)/30),'-i',mix]
    streams.append(f'[2:a]atrim=end_sample={(b-a)*step},asetpts=PTS-STARTPTS[a]')
    path=out/(name+'.mp4')
    tmp=work/path.name
    with lock():
        sp.run(ff+args+['-filter_complex',';'.join(streams),'-map','[v]','-map','[a]','-c:a','aac','-b:a','256k','-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-video_track_timescale','30000','-threads:v','3','-movflags','+faststart',tmp],check=True)
    with lock():
        video,audio=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',tmp]))['streams']
        assert int(video['nb_frames'])==b-a and video['avg_frame_rate']=='30/1', video
        assert int(audio['duration_ts'])==(b-a)*step and audio['channels']==2,audio
        sp.run(ff+['-i',tmp,'-map','0','-f','null','-'],check=True)
    tmp.replace(path)
    return dict(file=path.name,frame=[a,b],film=[entry+a,entry+b],audio_samples=(b-a)*step,sha256=digest(path))


def main():
    pcm=np.memmap(mix,'<f4',mode='r').reshape(-1,2)
    levels={}
    for f in [0,3360,3810,5396,5406,5588,5599,5698,7658,7898]:
        start=(entry+f)*step
        window=pcm[start-step*3:start+step*3]
        rms=20*np.log10(np.sqrt(np.mean(window**2)))
        assert np.isfinite(window).all() and rms>-65
        levels[f]=round(float(rms),3)
    report={'mix':str(mix),'sha256':digest(mix),'rms_200ms_dBFS':levels,'clips':[]}
    for name,(a,b) in clips.items():
        print(name,a,b,flush=True)
        report['clips'].append(sample(name,a,b))
    assert report['sha256']==digest(mix)
    (out/'review.json').write_text(json.dumps(report,indent=2)+chr(10))

if __name__=='__main__':
    main()
