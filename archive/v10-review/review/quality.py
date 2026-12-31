from common import MOVIES, N, lock, save, table
from pictures import marks, raw, FRAMES
import subprocess as sp
from pages import page, still
import av
import numpy as np
import re

critical = [
    3337,
    24639,
    24640,
    24658,
    24662,
    24814,
    24815,
    24827,
    24846,
    24847,
    24870,
    24879,
    25080,
    25100,
    25120,
    25140,
    25160,
]
checks = sorted(marks.union(critical, range(0, N, 30), [11295, 12045, 26025]))


def ssim():
    rows = []
    for start in range(0, N, 2400):
        selected = [n for n in checks if start <= n < start + 2400]
        cond = "not(mod(n,30))" + "".join(
            f"+eq(n,{n-start})" for n in selected if n % 30
        )
        cmd = ["ffmpeg", "-v", "error", "-xerror", "-filter_complex_threads", "3"]
        for tag in ("hd", "small"):
            cmd += [
                "-threads",
                "3",
                "-ss",
                f"{start/30:.9f}",
                "-t",
                f"{(selected[-1]+1-start)/30:.9f}",
                "-i",
                MOVIES[tag],
            ]
        filters = (
            f"[0:v]select='{cond}',scale=1280:720:flags=lanczos[ref];[1:v]select='{cond}'[check];"
            "[check][ref]ssim=stats_file=-:shortest=1"
        )
        with lock():
            log = sp.check_output(
                cmd
                + [
                    "-filter_complex",
                    filters,
                    "-an",
                    "-fps_mode",
                    "passthrough",
                    "-f",
                    "null",
                    "-",
                ],
                text=True,
            )
        for n, line in zip(selected, log.splitlines(), strict=True):
            values = {
                k: float(v) for k, v in re.findall(r"(Y|U|V|All):([0-9.]+)", line)
            }
            rows.append(dict(frame=n, **values))
        print(start, len(rows), flush=True)
    table("quality.csv", rows)
    for item in sorted(rows, key=lambda x: x["Y"])[:5]:
        print(item)
    return sorted(rows, key=lambda x: x["Y"])[:5]


def extract(which, indices):
    with av.open(str(MOVIES[which])) as c:
        v = c.streams.video[0]
        v.thread_count = 3
        for n in sorted(indices):
            c.seek(1000 * n, stream=v)
            f = next(f for f in c.decode(v) if f.pts >= 1000 * n)
            assert f.pts == n * 1000
            im = f.to_image()
            if n in raw:
                im.save(FRAMES / f"{which}-{n}.png", compress_level=2)
            im.resize((640, 360)).save(
                FRAMES / f"{which}-{n}.jpg", quality=95, subsampling=0
            )


def payloads(tag):
    a = 40510464
    paths = [MOVIES[t] for t in (tag, "old" + tag)]

    def packets(c):
        return (p for p in c.demux(audio=0) if p.size and p.pts >= 40491008)

    changed = []
    with av.open(str(paths[0])) as x, av.open(str(paths[1])) as y:
        count = 0
        for p, q in zip(packets(x), packets(y), strict=True):
            assert (p.pts, p.dts, p.duration) == (q.pts, q.dts, q.duration)
            count += 1
            if bytes(p) != bytes(q):
                changed.append(p.pts)

    def decode(path):
        return np.frombuffer(
            sp.check_output(
                [
                    "ffmpeg",
                    "-v",
                    "error",
                    "-xerror",
                    "-i",
                    path,
                    "-vn",
                    "-af",
                    f"atrim=start_sample={a}:end_sample={N*1600}",
                    "-f",
                    "f32le",
                    "-",
                ]
            ),
            "<f4",
        ).reshape(-1, 2)

    left, right = map(decode, paths)

    def seek(path):
        return sp.check_output(
            [
                "ffmpeg",
                "-v",
                "error",
                "-xerror",
                "-ss",
                "923",
                "-t",
                "10",
                "-i",
                path,
                "-vn",
                "-f",
                "f32le",
                "-",
            ]
        )

    restarted = seek(paths[0]) == seek(paths[1])
    delta = left - right
    mismatch = np.flatnonzero(np.any(delta != 0, axis=1))
    if len(mismatch):
        delta = delta[mismatch[0] : mismatch[-1] + 1]
    return dict(
        start=40491008,
        packets=count,
        different=changed,
        pcm_start=a,
        restart_923_933_equal=restarted,
        pcm_mismatch_samples=len(mismatch),
        pcm_range=(
            [int(mismatch[0] + a), int(mismatch[-1] + a + 1)] if len(mismatch) else []
        ),
        peak=float(abs(delta).max()),
        rms=float(np.sqrt(np.mean(delta**2))),
    )


if __name__ == "__main__":
    report = {}
    for tag in ["small", "hd"]:
        with lock():
            report[tag] = payloads(tag)
            print(report[tag], flush=True)
        with lock():
            extract(tag, critical)
            page(f"{tag}-overlap.jpg", [still(tag, n) for n in critical])
    save("aac-tail.json", report)
    worst = ssim()
    with lock():
        chosen = [item["frame"] for item in worst] + [11295, 12045, 26025]
        for tag in ["small", "hd"]:
            extract(tag, chosen)
        page("detail.jpg", [still(tag, n) for n in chosen for tag in ["hd", "small"]])
