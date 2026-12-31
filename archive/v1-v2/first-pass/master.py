from pathlib import Path
import csv,json,subprocess as sp,hashlib
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'first-pass/out';RATE=44100
CLIPS=['start','news','demo','turn','human','credits','finale']

def run(*a):return sp.check_output([str(x) for x in a])
def frames(p):return int(run('ffprobe','-v','error','-select_streams','v','-show_entries','stream=nb_frames','-of','csv=p=0',p))
def tc(f,srt=False):
 ms=round(f*1000/30);h,r=divmod(ms,3600000);m,r=divmod(r,60000);s,x=divmod(r,1000);return f'{h:02}:{m:02}:{s:02}{"," if srt else "."}{x:03}'
def ff(*a):run('ffmpeg','-nostdin','-v','error','-xerror','-y','-threads','1','-filter_threads','1','-filter_complex_threads','1',*a)
def main():
 fs={n:frames(OUT/(n+'.mp4')) for n in CLIPS};print(fs)
 assert fs['start']==1440 and fs['news']==5640 and fs['demo']==1350 and fs['turn']==1320 and fs['human']==9870 and fs['credits']==4155 and fs['finale']==1740
 off=0;rows=[]
 for n in CLIPS:
  end,cues=json.load(open(OUT/(n+'.json')));assert end==fs[n],(n,end,fs[n])
  for a,b,g,t in cues:rows.append((off+a,off+b,n,g,t))
  off+=end
 with open(OUT/'v2-first-pass.srt','w') as f:
  for i,(a,b,n,g,t) in enumerate(rows,1):f.write(f'{i}\n{tc(a,1)} --> {tc(b,1)}\n{t.replace("|",chr(10))}\n\n')
 with open(OUT/'recording-cues.csv','w',newline='') as f:
  w=csv.writer(f);w.writerow(['start_frame','end_frame','start','end','chapter','cue_type','text'])
  for a,b,n,g,t in rows:w.writerow([a,b,tc(a),tc(b),n,'screen-only' if g in ('默读','片头默读') else 'human-voice-slot',t.replace('|',' / ')])
 with open(OUT/'cut-points.csv','w',newline='') as f:
  w=csv.writer(f);w.writerow(['chapter','start_frame','start','duration_seconds'])
  off=0
  for n in CLIPS:w.writerow([n,off,tc(off),fs[n]/30]);off+=fs[n]
 marks=json.load(open(OUT/'events.json'))
 with open(OUT/'monthly-events.csv','w',newline='') as f:
  w=csv.writer(f);w.writerow(['month','start','end','hook','date','event','detail','source','transition'])
  for a,b,m,h,d,k,detail,c,q in marks:w.writerow([m,tc(1440+a),tc(1440+b),h,d,k,detail,c,q])
 lst=OUT/'video-list.txt';lst.write_text(''.join(f"file '{(OUT/(n+'.mp4')).resolve()}'\n" for n in CLIPS));ff('-f','concat','-safe','0','-i',lst,'-map','0:v','-c:v','copy','-an',OUT/'video-only.mp4')
 aud=[]
 for n in CLIPS:
  p=OUT/(n+'.wav')
  if not p.exists():
   if n=='human':ff('-i','work/rsrm-human/chapter-mix.wav','-t','329','-c:a','pcm_s16le','-ar',str(RATE),p)
   elif n=='credits':
    ff('-i','work/rsrm-vertigo/out/vertigo-v2.mp4','-map','0:a','-ar',str(RATE),'-t','138.5','-c:a','pcm_s16le',p)
   elif n=='finale':
    ff('-f','lavfi','-i',f'anullsrc=r={RATE}:cl=stereo','-t','58','-c:a','pcm_s16le',p)
  aud.append(p)
 args=[]
 for p in aud:args+=['-i',p]
 chain=''.join(f'[{i}:a]aresample={RATE},asetpts=PTS-STARTPTS[a{i}];' for i in range(len(aud)))+''.join(f'[a{i}]' for i in range(len(aud)))+f'concat=n={len(aud)}:v=0:a=1,loudnorm=I=-14:LRA=15:TP=-1.5[a]'
 ff(*args,'-filter_complex',chain,'-map','[a]','-ar',str(RATE),OUT/'mix.wav')
 ff('-f','lavfi','-i',f'anullsrc=r={RATE}:cl=stereo','-t',str(off/30),'-c:a','pcm_s16le',OUT/'narration-slot.wav')
 ff('-i',OUT/'video-only.mp4','-i',OUT/'mix.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','160k','-movflags','+faststart','-shortest',OUT/'v2-first-pass-master.mp4')
 ff('-i',OUT/'v2-first-pass-master.mp4','-vf','scale=960:540','-c:v','libx264','-threads','2','-preset','veryfast','-crf','30','-c:a','aac','-b:a','64k','-movflags','+faststart',OUT/'v2-first-pass-review.mp4')
 meta={'frames':off,'seconds':off/30,'master_sha256':hashlib.sha256((OUT/'v2-first-pass-master.mp4').read_bytes()).hexdigest(),'review_bytes':(OUT/'v2-first-pass-review.mp4').stat().st_size};(OUT/'master.json').write_text(json.dumps(meta,indent=2));print(meta)
if __name__=='__main__':main()
