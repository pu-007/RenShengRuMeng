"""One guarded Cycles invocation, or encode the completed preview, from repo root."""
import argparse
import fcntl
import json
import os
from pathlib import Path
import shutil
import subprocess as sp
import time

ROOT = Path('blender/finale')
INNER = Path('/tmp/rsrm-blender-render.lock')
OUTER = Path('/tmp/rsrm-121-render.lock')
STAGE = Path('/mnt/c/rsrm-render/finale')
GPU = 'NVIDIA GeForce RTX 5070 Ti Laptop GPU'


def acquire(lock, seconds):
    result=sp.run(['flock','-x','-w',str(seconds),str(lock.fileno())],pass_fds=(lock.fileno(),))
    if result.returncode:
        raise SystemExit(f'Busy: {lock.name}')


def read(*args):
    return sp.check_output(args, timeout=10, text=True).strip()


def telemetry():
    fields = 'name,driver_version,temperature.gpu,memory.free,utilization.gpu'
    model, driver, temp, free, util = read('nvidia-smi','--query-gpu='+fields,'--format=csv,noheader,nounits').split(', ')
    if model != GPU or float(temp) >= 78 or int(free) < 4096:
        raise RuntimeError((model, temp, free))
    return dict(driver=driver, celsius=float(temp), free_mib=int(free), utilization=int(util))


def check_host(start):
    with INNER.open('a') as lock:
        acquire(lock,0)
    # Windows System/Application log query. Treat inaccessible logs as errors.
    result=read('powershell.exe','-NoProfile','-NonInteractive','-Command',f'''
    $ErrorActionPreference='Stop'
    $since = [DateTimeOffset]::FromUnixTimeSeconds({start}).LocalDateTime
    $jobs = @(Get-Process | Where-Object {{ $_.Name -in 'blender','guard','ffmpeg' }})
    $events = @('System','Application' | ForEach-Object {{
      try {{Get-WinEvent -FilterHashtable @{{LogName=$_; StartTime=$since; Level=1,2,3}}}}
      catch {{if ($_.FullyQualifiedErrorId -notlike 'NoMatchingEventsFound*') {{throw}}}}
    }} | Where-Object {{ $_.ProviderName -match 'nvlddmkm|Display|WHEA|Kernel-Power|BugCheck|WER-SystemErrorReporting' -or $_.Message -match 'blender.exe|guard.exe|LiveKernelEvent|0x00000116' }})
    Write-Output "$($jobs.Count) $($events.Count)"
    ''')
    linux = sp.run(['pgrep','-ax','ffmpeg|blender|blender.exe|guard.exe'],capture_output=True)
    apps=read('nvidia-smi','--query-compute-apps=pid','--format=csv,noheader')
    if result!='0 0' or linux.returncode != 1 or apps:
        raise RuntimeError((result,linux.stdout,apps))
    return telemetry()


def command(args, stage):
    if args.mode == 'encode':
        count = args.last - args.first + 1
        return [
            'ffmpeg', '-nostdin', '-v', 'error', '-xerror', '-n', '-framerate', '30',
            '-start_number', str(args.first), '-start_number_range', '1',
            '-i', str(stage/'f%04d.png'), '-frames:v', str(count), '-an',
            '-vf', 'scale=out_color_matrix=bt709', '-colorspace', 'bt709',
            '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:v', 'libx264',
            '-threads', '4', '-crf', '14', '-pix_fmt', 'yuv420p', '-movflags',
            '+faststart', str(stage/'jiangyue.mp4'),
        ]
    win=read('wslpath','-m',stage)
    cli=['scripts/render_blender.sh','-b','--factory-startup','--python-exit-code','1','--debug-cycles']
    if args.mode=='still':
        shutil.copy(ROOT/'build.py',stage)
        shutil.copy('blender/stage.py',stage)
        shutil.copy(Path('../local/inspect_blender_scene.py'),stage)
    else:
        if not (stage/'v001.blend').is_file():
            raise SystemExit('Build the scene first using still mode')
        cli.append(win+'/v001.blend')
    shutil.copy(ROOT/'shoot.py',stage)
    return cli+['--python',win+'/shoot.py','--','--cycles-device','CUDA',args.mode,str(args.first),str(args.last)]


def run(args):
    stage=STAGE/args.take
    stage.mkdir(exist_ok=True,parents=True)
    tag=f'{args.mode}-{args.first:04}-{args.last:04}'
    start=int(time.time())
    before=check_host(start-120)
    if before['celsius']>=65 or before['utilization']>40:
        raise RuntimeError(before)
    print(tag,before,flush=True)
    os.environ.pop('RSRM_RENDER_LOCK',None)
    os.environ['RSRM_BLENDER_TIMEOUT']='60'
    log=stage/(tag+'.log')
    cmd=command(args,stage)
    with log.open('x') as out:
        t=time.monotonic()
        samples=[before]
        try:
            with sp.Popen(cmd,stdout=out,stderr=sp.STDOUT) as proc:
                try:
                    while proc.poll() is None:
                        if args.mode=='encode' and time.monotonic()-t>60:
                            raise TimeoutError('encode')
                        samples.append(telemetry())
                        time.sleep(.8)
                except BaseException:
                    proc.terminate()
                    raise
        finally:
            secs=round(time.monotonic()-t,2)
            after=check_host(start)
            print('post',after,flush=True)
    if proc.returncode:
        raise SystemExit(f'Job exited {proc.returncode}, see {log}')
    data=log.read_text(errors='replace')
    frames=[json.loads(line[6:]) for line in data.splitlines() if line.startswith('FRAME ')]
    if args.mode!='encode':
        # Check the backend Cycles actually traced on, in addition to preferences.
        traced = [line.split('Path tracing on: ')[1].strip()
                  for line in data.splitlines() if 'Path tracing on: ' in line]
        expected = [f"{GPU} (CUDA) [{f['device']}]" for f in frames]
        if traced != expected:
            raise RuntimeError(f'Unexpected path tracing device in {log}')
        if [f['frame'] for f in frames]!=list(range(args.first,args.last+1)) or 'Blender quit' not in data:
            raise RuntimeError(log)
    else:
        video=stage/'jiangyue.mp4'
        sp.run(['ffmpeg','-v','error','-xerror','-i',video,'-f','null','-'],timeout=60,check=True)
        if video.stat().st_size>=50000000 or read('ffprobe','-v','error','-select_streams','v','-show_entries','stream=nb_frames','-of','csv=p=0',video)!=str(args.last-args.first+1):
            raise RuntimeError(video)
    samples.append(after)
    record=dict(batch=tag,start=start,seconds=secs,peak_c=max(s['celsius'] for s in samples),min_free_mib=min(s['free_mib'] for s in samples),before=before,after=after,frames=frames)
    (stage/(tag+'.json')).write_text(json.dumps(record,indent=2)+'\n')
    print(secs,'s',record['peak_c'],'C',record['min_free_mib'],'MiB free',len(frames),'frames')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('take')
    parser.add_argument('mode',choices=['still','frames','encode'])
    parser.add_argument('first',type=int,nargs='?',default=180)
    parser.add_argument('last',type=int,nargs='?')
    args=parser.parse_args()
    args.last=args.last or args.first
    if not args.take.isalnum() or not (1<=args.first<=args.last<=300) or (args.mode=='frames' and args.last-args.first>14) or (args.mode=='still' and args.first!=args.last):
        parser.error('Choose an alphanumeric take and a single frame or batch of up to 15')
    with OUTER.open('a') as lock:
        acquire(lock,180)
        run(args)
        fcntl.flock(lock,fcntl.LOCK_UN)
        print('locks released')
