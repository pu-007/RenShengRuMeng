"""Verify and sample the actual V9 master, including the full-film subtitle placement."""

import csv
import json
import os
import re
import subprocess as sp
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from PIL import Image, ImageDraw
from build import (
    base,
    out,
    work,
    length,
    entry,
    lock,
    digest,
    ff,
    verify,
    edges,
    copy_starts,
    upstream,
)

movie = out / "news.mp4"
proofs = out / "frames"
proofs.mkdir(exist_ok=True)
subs = Path("../../../brant/v8/subtitles")
clock = Path("../../../v2-rough-cut/v9/out/timeline.csv")
downstream = Path("../../../v3-words/v3/words/out/v8/words.mp4")
cast = Path(os.getenv("PAPER_CAST", "../../../v3-words/v3/words/out/cast"))
cursors = Path(os.getenv("PAPER_CURSORS", "../../../v2-human/v8/human/out/cursors"))
step = 1600


def table(path, separator=","):
    with path.open() as f:
        return list(csv.DictReader(f, delimiter=separator))


def tables():
    assert clock.read_bytes() == Path('../../../v2-rough-cut/v8/out/timeline.csv').read_bytes()
    srt=out/'film.srt'
    assert digest(srt) == '411e176f35bd06dda7f5c78175600cd27c721773bc1225c0aea8514cc86c2342'
    def marks(time):
        h,m,s,ms=map(int,re.split('[:,]',time))
        return round((h*3600+m*60+s+ms/1000)*30)-entry
    actual=[]
    blocks=srt.read_text().strip().split(chr(10)*2)
    assert len(blocks)==70
    for cue in blocks:
        _, times, text=cue.splitlines()
        a,b=map(marks,times.split(' --> '))
        if 0<=a<length:
            actual.append((a,b,text))
    timeline = table(clock)
    assert next(
        (int(r["in"]), int(r["out_exclusive"]))
        for r in timeline
        if r["chapter"] == "news"
    ) == (entry, entry + length)
    assert (
        next(int(r["in"]) for r in timeline if r["chapter"] == "words")
        == entry + length
    )
    rows = table(Path("v8/events.csv"))
    captions = table(subs / "news.tsv", chr(9))
    assert len(rows) == len(captions) == 44
    last = 0
    for row, cue in zip(rows, captions):
        a, b = int(row["in"]), int(row["out"])
        assert last == a < b and all(row.values())
        assert (a, b) == (int(cue["in"]), int(cue["out_exclusive"])), cue
        if cue["text"]:
            assert a <= int(cue["start"]) < int(cue["stop"]) <= b, cue
        for url in row["sources"].split():
            assert url.startswith("https://") or Path(url).is_file(), url
        row.update(film_in=a + entry, film_out=b + entry)
        last = b
    assert actual==[(int(c["start"]),int(c["stop"]),c["text"]) for c in captions if c["text"]]
    assert last == length
    assert [row["film_in"] for row in rows[26:29]] == [7575, 7757, 7867]
    actors = json.loads(Path("v8/cues.json").read_text())
    atlas = json.loads((cursors / "manifest.json").read_text())
    assert atlas["license"] == "CC BY-NC-SA 3.0"
    assert {r["cast"] for r in actors} == {
        "rice",
        "box",
        "claude",
        "chatgpt",
        "gemini",
        "grok",
    }
    month = 0
    theme = 0
    for row in actors:
        segment = next(x for x in rows if int(x["in"]) == row["at"])
        m = int(segment["month"])
        if m != month:
            assert m == month + 1 and row["theme"] != theme
        else:
            assert row["theme"] == theme
        theme = row["theme"]
        month = m
        assert all(
            atlas["themes"][str(theme)][s]["frames"]
            for s in ["pointer", "background", "wait", "click", "reset"]
        )
    assert month == 12
    assert table(out/'events.csv') == [{k:str(v) for k,v in row.items()} for row in rows]
    return len(rows), sum(bool(c["text"]) for c in captions)


def stems():
    tracks = {}
    for name in ["typewriter", "foley"]:
        hz, data = wavfile.read(out / (name + ".wav"), mmap=True)
        assert (
            hz == 48000
            and data.shape == (length * step, 2)
            and data.dtype == np.float32
        )
        assert np.isfinite(data).all() and abs(data).max() < 1
        tracks[name] = data
        assert digest(out/(name+'.wav'))==digest(base.parent/(name+'.wav'))
    keys = tracks["typewriter"]
    rows = table(out / "keys.csv")
    last = 0
    for row in rows:
        a, b = int(row["sample_in"]), int(row["sample_out"])
        assert (int(row["in"]), int(row["out"])) == (a // step, (b + step - 1) // step)
        assert not keys[last:a].any() and keys[a:b].any(), row
        last = b
    assert not keys[last:].any() and len(rows)==325
    return dict(
        rate=hz,
        format="float32",
        channels=2,
        samples=length * step,
        strikes=len(rows),
        peaks={k: float(abs(t).max()) for k, t in tracks.items()},
    )


def payloads(path):
    # SPS fields change when BT.709 metadata is repaired. Compare the
    # encoded slices only, in presentation order, including the IDRs.
    result=sp.check_output(ff+['-i',path,'-map','0:v','-c:v','copy','-bsf:v','filter_units=pass_types=1-5','-f','framehash','-'],text=True)
    frames=[None]*length
    for i,line in enumerate(x for x in result.splitlines() if not x.startswith('#')):
        _,dts,pts,dur,_,fingerprint=line.split(',')
        assert int(dts)==(i-2)*1000 and int(pts)%1000==0 and int(dur)==1000
        frames[int(pts)//1000]=fingerprint.strip()
    assert all(frames)
    return frames


def compare():
    verify(movie,length)
    stream,=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',movie]))['streams']
    assert stream['color_primaries']==stream['color_transfer']=='bt709'
    assert stream['has_b_frames']==2 and stream['codec_name']=='h264' and stream['pix_fmt']=='yuv420p'
    old=payloads(base)
    new=payloads(movie)
    total=0
    with (out/'cuts.csv').open('w') as file:
        writer=csv.writer(file,lineterminator=chr(10))
        writer.writerow(['in','out','film_in','film_out','method'])
        for a,b in zip(edges,edges[1:]):
            if a in copy_starts:
                assert new[a:b]==old[a:b],(a,b)
                total+=b-a
            writer.writerow([a,b,a+entry,b+entry,'copy' if a in copy_starts else 'render'])
    return total

# Capture both the plain frames and a 390 px player simulation with libass.
samples = [
    0,
    175,
    299,
    311,
    328,
    408,
    646,
    943,
    1096,
    1178,
    1218,
    1339,
    1498,
    1665,
    1774,
    1865,
    2056,
    2192,
    2444,
    2556,
    2632,
    2871,
    2971,
    3110,
    3146,
    3275,
    3456,
    3611,
    3779,
    3861,
    3953,
    4096,
    4250,
    4393,
    4462,
    4523,
    4775,
    4921,
    4952,
    4994,
    5143,
    5206,
    5350,
    5406,
    5438,
    5534,
    5588,
    5627,
    5698,
    5754,
    5869,
    6002,
    6053,
    6060,
    6112,
    6201,
    6380,
    6452,
    6554,
    6643,
    6809,
    6958,
    7129,
    7264,
    7318,
    7406,
    7483,
    7573,
    7657,
    7658,
    7743,
    7813,
    7866,
    7897,
]


turns=[270,480,720,1200,1740,1940,2280,2600,2760,3240,3810,4500]
samples=sorted(set(samples+[2395,2410,2486,2588,2598,2981,3044,3093,3515,3557,3742,3795,3802,3824,5396,5574,5587,5599,5681,5692,5707,5787,5804,5814,5827,5828]+[f+delta for f in turns for delta in [-1,0]]))

def decode():
    total = 0
    tiny=[]
    sheet = Image.new("RGB", (390 * 4, 240 * ((len(samples) + 3) // 4)), "#28221a")
    for a, b in [(0, 2760), (2760, 5406), (5406, length)]:
        marks = [f for f in samples if a <= f < b]
        select = "+".join("eq(n," + str(f - a) + ")" for f in marks)
        graph = (
            f"[0:v]trim=end_frame={b-a},settb=1/30,setpts=N,split[full][subset];"
            f"[full]scale=160:90,format=gray[check];[subset]select='{select}',split[frame][player];"
            f"[player]setpts=PTS+{entry+a},subtitles={subs}/film.srt:force_style='FontName=Noto Sans CJK SC,FontSize=18',scale=390:220:flags=lanczos[phone]"
        )
        with lock():
            raw = sp.check_output(
                ff
                + [
                    "-ss",
                    str(a / 30),
                    "-i",
                    movie,
                    "-filter_complex",
                    graph,
                    "-map",
                    "[check]",
                    "-fps_mode",
                    "passthrough",
                    "-threads:v",
                    "1",
                    "-f",
                    "rawvideo",
                    "-",
                    "-map",
                    "[frame]",
                    "-fps_mode",
                    "passthrough",
                    "-threads:v",
                    "2",
                    "-compression_level",
                    "1",
                    "-start_number",
                    "0",
                    work / "still-%d.png",
                    "-map",
                    "[phone]",
                    "-fps_mode",
                    "passthrough",
                    "-threads:v",
                    "1",
                    "-start_number",
                    "0",
                    work / "phone-%d.png",
                ]
            )
            small = np.frombuffer(raw, "u1").reshape(b - a, 90, 160)
            tiny.append(small)
            assert small.mean(axis=(1, 2)).min() > 45
            for j, f in enumerate(marks):
                (work / f"still-{j}.png").replace(proofs / f"{f}.png")
                pos = samples.index(f)
                x = pos % 4 * 390
                y = pos // 4 * 240
                with Image.open(work / f"phone-{j}.png") as image:
                    sheet.paste(image, (x, y))
                ImageDraw.Draw(sheet).text(
                    (x + 8, y + 221),
                    f"f{f}   /   film f{f+entry}",
                    fill="white",
                    font_size=13,
                )
            total += len(small)
        print("decoded", total, flush=True)
    sheet.save(out / "phone.jpg", quality=95, subsampling=0)
    thumb=np.concatenate(tiny)
    luma=thumb[5406:5829].mean(axis=(1,2))
    assert abs(np.diff(luma)).max()<16
    coverage={str(f):int(np.count_nonzero(thumb[f-1]<128)) for f in turns}
    assert min(coverage.values())>110
    return dict(frames=total, max_step_8bit_names=round(float(abs(np.diff(luma)).max()),3),ink_pre_cut=coverage)


def joins():
    sheet = Image.new("RGB", (960, 540))
    for i, (file, f) in enumerate(
        [(upstream, 1139), (movie, 0), (movie, length - 1), (downstream, 0)]
    ):
        raw = sp.check_output(
            ff
            + [
                "-ss",
                str(f / 30),
                "-i",
                file,
                "-vf",
                "scale=480:270,format=rgb24",
                "-frames:v",
                "1",
                "-threads:v",
                "1",
                "-f",
                "rawvideo",
                "-",
            ]
        )
        sheet.paste(
            Image.frombytes("RGB", (480, 270), raw), (i % 2 * 480, i // 2 * 270)
        )
    sheet.save(out / "joins.jpg", quality=97)


def main():
    windows, titles = tables()
    with lock():
        audio = stems()
        identical = compare()
        joins()
    report = dict(
        film=[entry, entry + length],
        fps=30,
        chapter=[0, length],
        windows=windows,
        subtitles=titles,
        audio=audio,
        copied_vcl_frames=identical,
        decoded=decode(),
        proofs=samples,
    )
    paths = [
        base,
        Path("out/v8/foley.wav"),
        Path("out/v8/typewriter.wav"),
        Path("out/v5/manifest.json"),
        upstream,
        downstream,
        clock,
        subs / "news.tsv",
        subs / "film.srt",
        cursors / "manifest.json",
        cast / "eyes.json",
        *sorted(cast.glob("*.png")),
    ]
    report["inputs"] = {str(p): digest(p) for p in paths}
    names = [
        "news.mp4",
        "typewriter.wav",
        "foley.wav",
        "keys.csv",
        "events.csv",
        "phone.jpg",
        "film.srt",
        "cuts.csv",
        "joins.jpg",
    ]
    report["sha256"] = {p: digest(out / p) for p in names}
    (out / "manifest.json").write_text(json.dumps(report, indent=2) + chr(10))
    print(report["sha256"])


if __name__ == "__main__":
    main()
