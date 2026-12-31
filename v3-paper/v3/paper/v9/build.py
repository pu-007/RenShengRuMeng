from pathlib import Path
import os, sys, json, hashlib, subprocess as sp, fcntl
from contextlib import contextmanager

out = Path("out/v9")
work = out / "work"
work.mkdir(exist_ok=True, parents=True)
base = Path("out/v8/news.mp4")
upstream = Path("../../../v3-swarm/v3/swarm/v7/out/picture-aligned.mp4")
length = 7898
entry = 2169
# Half-open intervals on the V8 closed GOP grid. The compositor needs
# at most one adjacent incoming page and a 15 frame paper swish.
changes = [(240,480),(600,720),(1080,1200),(1680,1740),(1860,1940),(2180,2760),
           (2880,3240),(3360,3810),(3810,3930),(4410,4500),(5406,5828)]
edges = sorted({0,length,*[f for window in changes for f in window]})
copy_starts = set(edges[:-1]) - {a for a,b in changes}
ff = [
    "ffmpeg",
    "-v",
    "error",
    "-xerror",
    "-y",
    "-threads",
    "2",
    "-filter_threads",
    "1",
    "-filter_complex_threads",
    "1",
]
node_env = dict(os.environ, DISABLE_SYSTEM_FONTS_LOAD="1")


@contextmanager
def lock():
    with open("/tmp/rsrm-121-render.lock", "a") as stream:
        fcntl.flock(stream, fcntl.LOCK_EX)
        yield


def digest(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def verify(path, n):
    (stream,) = json.loads(
        sp.check_output(
            ["ffprobe", "-v", "error", "-show_streams", "-of", "json", path]
        )
    )["streams"]
    assert [
        stream[k]
        for k in (
            "width",
            "height",
            "avg_frame_rate",
            "time_base",
            "color_space",
            "nb_frames",
        )
    ] == [1920, 1080, "30/1", "1/30000", "bt709", str(n)], path
    assert float(stream["start_time"]) == 0


def encode(path, a, b):
    tmp = path.with_suffix(".part.mp4")
    if a in copy_starts:
        with lock():
            sp.run(
                ff
                + [
                    "-ss",
                    str(a / 30),
                    "-i",
                    base,
                    "-map",
                    "0:v",
                    "-c:v",
                    "copy",
                    "-bsf:v",metadata,
                    "-frames:v",
                    str(b - a),
                    tmp,
                ],
                check=True,
            )
    else:
        args = [
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgba",
            "-framerate",
            "30",
            "-s",
            "1920x1080",
            "-i",
            "-",
            "-vf",
            "scale=1920:1080:out_color_matrix=bt709:out_range=tv,format=yuv420p",
            "-an",
            "-c:v",
            "libx264",
            "-threads:v",
            "3",
            "-colorspace",
            "bt709",
            "-color_primaries",
            "bt709",
            "-color_trc",
            "bt709",
            "-g",
            "120",
            "-preset",
            "fast",
            "-crf",
            "13",
            "-x264-params", "open-gop=0:scenecut=0",
            "-video_track_timescale",
            "30000",
            tmp,
        ]
        with lock(), sp.Popen(ff + args, stdin=sp.PIPE) as enc:
            for f in range(a, b, 67):
                sp.run(
                    ["node", "v9/render.mjs", str(f), str(min(b, f + 67))],
                    stdout=enc.stdin,
                    env=node_env,
                    check=True,
                )
            enc.stdin.close()
            if enc.wait():
                raise RuntimeError(path)
    verify(tmp, b - a)
    tmp.replace(path)



metadata = 'h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1'

def build(keep):
    import shutil
    assert digest(base) == '09f6aa3f6f2830be90327111e617b93a32b337de97eea2e14f9b7ea7bbb51007'
    raw = sp.check_output(['ffprobe','-v','error','-show_entries','packet=pts,flags','-of','json',base])
    idrs = {int(p['pts'])//1000 for p in json.loads(raw)['packets'] if 'K' in p['flags']}
    assert set(edges[:-1]) <= idrs
    for name in ['typewriter.wav','foley.wav','keys.csv','events.csv']:
        shutil.copyfile(base.parent/name, out/name)
    shutil.copyfile('../../../brant/v8/subtitles/film.srt',out/'film.srt')
    if not Path('out/v8/work/first.png').exists():
        raise FileNotFoundError('V8 first frame cache needed for spring.mjs, see README')
    order = []
    for a, b in zip(edges, edges[1:]):
        path = work / f"{a}.mp4"
        if not keep or a in keep:
            print(a, b, flush=True)
            encode(path, a, b)
        order.append(f"file '{path.name}'\nduration {(b-a)/30:.9f}\n")
    if keep and not all((work / f"{i}.mp4").exists() for i in edges[:-1]):
        return
    (work / "order.txt").write_text("".join(order))
    with lock():
        sp.run(
            ff
            + [
                "-f",
                "concat",
                "-safe",
                "0",
                "-i",
                work / "order.txt",
                "-c:v",
                "copy",
                "-an",
                "-bsf:v",metadata,"-color_primaries","bt709","-color_trc","bt709","-colorspace","bt709", "-movflags",
                "+faststart",
                work / "news.mp4",
            ],
            check=True,
        )
    verify(work / "news.mp4", length)
    (work / "news.mp4").replace(out / "news.mp4")


if __name__ == "__main__":
    build(set(map(int, sys.argv[1:])))
