"""Pin the two master clocks, the approved parts and locally supplied recordings."""

import csv
import hashlib
import json
import shutil
import subprocess as sp
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = HERE / "out"
PARTS = OUT / "parts"
PARTS.mkdir(parents=True, exist_ok=True)
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "v8/credits"))

# Import the V8 decoder before project adds the predecessor trees to sys.path.
import verify as check
from project import NEWS, TOOLS, V6, cut_difference, extract, render_lock, sha
from project import OUT as PREV

# isort: split
from render import probe

from assets import OLD, ZITHER

EDITOR = ROOT.parent / "v2-rough-cut"
SRT = ROOT.parent / "brant/v8/subtitles/film.srt"
CLOCK = EDITOR / "v9/out/timeline.csv"
FIRST = 25919
TOTAL = 3000
UPDATE = {
    "wheel": (
        "四份报告都提到了养虾　找热词　排年表　查引文　看职业变化",
        "research/reports 四稿",
    ),
    "fact": ("一月三十日 OpenClaw 微信指数 253 万", "经济参考报 c-028 r-015"),
    "jump": ("看左上角的报头　切到一月时跳了一下", "V7 工具史试片 f1139 和新闻 f0"),
    "change": (
        "把报纸两边各收进 80 像素　对齐版心",
        "c6d6f44 film.mjs 和 4ab9fd6 end.mjs 选段",
    ),
    "result": (
        "只重画最后 150 帧　再接一次　平均灰度差 26.04 降至 3.13",
        "V7 validation.json 与两次解码复测",
    ),
    "build": (
        "just build　初版构建实测　无声画面与混音合成",
        "justfile 第 38 至 45 行和 ffprobe 实测",
    ),
    "music": (
        "四首片中混音　在水一方纯筝版　我要的幸福录音来源　华纳音乐中国　BV11SsKz6EGj",
        "总剪 V9 及本地音源标签",
    ),
}


def cuts():
    with (PREV / "cuts.csv").open() as f:
        return {
            r["scene"]: (int(r["in"]), int(r["out_exclusive"]))
            for r in csv.DictReader(f)
        }


def clock():
    assert CLOCK.read_bytes() == (EDITOR / "v8/out/timeline.csv").read_bytes()
    with CLOCK.open() as stream:
        last = list(csv.DictReader(stream))[-1]
    assert last == {
        "chapter": "credits",
        "in": str(FIRST),
        "out_exclusive": str(FIRST + TOTAL),
    }
    assert (
        sha(SRT) == "411e176f35bd06dda7f5c78175600cd27c721773bc1225c0aea8514cc86c2342"
    )
    cues = SRT.read_text().strip().split("\n\n")
    assert len(cues) == 70
    assert cues[-1].splitlines() == [
        "70",
        "00:15:36,700 --> 00:15:40,467",
        "初版先渲出无声片，再把声音配上",
    ]
    local = (EDITOR / "v8/out/人生如梦-V8-江月与幕后.srt").read_text()
    assert (
        local.strip()
        == "1\n00:01:12,733 --> 00:01:16,500\n" + cues[-1].splitlines()[-1]
    )
    for file in ["review.srt", "small.srt", "master.srt"]:
        (OUT / file).write_text(local)
    with (
        (PREV / "cuts.csv").open() as src,
        (OUT / "cuts.csv").open("w", newline="") as dest,
    ):
        rows = csv.DictReader(src)
        writer = csv.DictWriter(dest, rows.fieldnames)
        writer.writeheader()
        f = 0
        for row in rows:
            key = row["scene"]
            assert f == int(row["in"]) == int(row["film_in"]) - FIRST
            f = int(row["out_exclusive"])
            if key in UPDATE:
                row["words"], row["source"] = UPDATE[key]
            writer.writerow(row)
        assert f == TOTAL


def music_sources():
    vocal = ZITHER.parent / "我要的幸福-孙燕姿-人声版.m4a"
    dylan = ZITHER.parent / "times-they-are-a-changin-bob-dylan.mp3"
    files = {vocal.name: sha(vocal), dylan.name: sha(dylan), ZITHER.name: sha(ZITHER)}
    assert (
        files[vocal.name]
        == "b13aedf4f66f2921ded7c81f2ff3332869fcea06d713471189cacba206537d98"
    )
    assert (
        files[dylan.name]
        == "87c4471af443c8d024fac734bc721ba713e25106528e97e612cad7a0464acfe6"
    )
    assert (
        files[ZITHER.name]
        == "b57845ec5b425b0787e3aba206ebb0961786d2de9fdb82eea62b95c6fae66a9e"
    )
    metadata = json.loads(
        sp.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_entries",
                "format_tags=title,artist,comment",
                "-of",
                "json",
                vocal,
            ]
        )
    )["format"]["tags"]
    assert metadata["artist"] == "华纳音乐中国" and metadata["comment"].endswith(
        "/BV11SsKz6EGj"
    )
    r3 = json.loads((EDITOR / "v8/out/measurements-V8-R3.json").read_text())
    for track in ("方大同-总结", "张震岳-很难"):
        audio = EDITOR / "v8/out" / (track + "-V8-R3.flac")
        files[audio.name] = sha(audio)
        assert files[audio.name] == r3[track]["lossless"]["sha256"]
    for label, track in [
        ("sun", "孙燕姿-我要的幸福"),
        ("dylan", "Bob Dylan-The Times They Are A-Changin"),
    ]:
        record = json.loads((EDITOR / "v9/out" / f"{label}.json").read_text())
        assert record["source"][2] == files[record["source"][0]]
        mix = EDITOR / "v9/out" / (track + "-V9.flac")
        files[mix.name] = sha(mix)
        assert files[mix.name] == record["sha"]
    return {"files": files, "vocal_tags": metadata}


def review_mix():
    # Sample-accurate 100 s extract of the editor's 48 kHz float stereo bus.
    work = EDITOR / "v9/work"
    offset = FIRST * 1600 * 8
    length = TOTAL * 1600 * 8
    hashes = {}
    for bus in ("mix", "effects", "music"):
        with (work / (bus + ".f32")).open("rb") as f:
            f.seek(offset)
            data = f.read()
        assert len(data) == length
        hashes[bus] = hashlib.sha256(data).hexdigest()
        if bus == "mix":
            (OUT / "review.f32").write_bytes(data)
        elif bus == "effects":
            assert (OUT / "foley.wav").read_bytes().endswith(data)
        else:
            signal = np.frombuffer(data, dtype="<f4").reshape(TOTAL, 1600, 2)
            assert not signal[:870].any() and not signal[2880:].any()
            assert signal[870].any() and signal[2879].any()
    return hashes


def inspect_build():
    recipe = sp.check_output(["just", "--show", "build"], cwd=ROOT, text=True)
    assert "build: check render" in recipe and "-c:v copy -c:a aac" in recipe
    assert "--muted" in sp.check_output(
        ["just", "--show", "render"], cwd=ROOT, text=True
    )
    raw = OLD.with_name("remotion-raw.mp4")
    rows = {}
    for src in (raw, OLD):
        streams = probe(src)
        v = streams[0]
        assert (v["width"], v["height"], v["avg_frame_rate"], v["nb_frames"]) == (
            1920,
            1080,
            "30/1",
            "10500",
        )
        codecs = [s["codec_name"] for s in streams]
        assert codecs == (["h264"] if src == raw else ["h264", "aac"])
        rows[src.name] = {
            "sha256": sha(src),
            "streams": codecs,
            "frames": int(v["nb_frames"]),
            "width": v["width"],
            "height": v["height"],
        }
    (OUT / "recipe.txt").write_text(recipe)
    return rows


def prepare():
    clock()
    audit = json.loads((PREV / "verified.json").read_text())["sha256"]
    assert (
        audit["master.mp4"]
        == "55795f974c76c3280b4ffadb25c99a8ae1299eea5d48011a8f288d64d289b72a"
    )
    with render_lock():
        for name in [
            "master.mp4",
            "cuts.csv",
            "music.wav",
            "foley.wav",
            "evidence.json",
        ]:
            assert sha(PREV / name) == audit[name]
        for name in ["music.wav", "foley.wav"]:
            shutil.copyfile(PREV / name, OUT / name)
        for key, (a, b) in cuts().items():
            if key not in UPDATE:
                p = PREV / "parts" / (key + ".mp4")
                check.check_picture(p, b - a)
                shutil.copyfile(p, PARTS / p.name)
        evidence = {
            "clock": sha(CLOCK),
            "srt": sha(SRT),
            "audio": music_sources(),
            "build": inspect_build(),
            "bus": review_mix(),
        }
    with render_lock():
        log = json.loads((PREV / "evidence.json").read_text())
        old, new = TOOLS / "picture.mp4", TOOLS / "picture-aligned.mp4"
        for src in (old, new, NEWS, TOOLS / "validation.json", V6 / "shore.json"):
            assert sha(src) == log["source_hashes"][src.name]
        news = cut_difference(NEWS, 0)
        for name, src in [("old", old), ("new", new)]:
            assert (
                abs(
                    float(abs(news - cut_difference(src, 1139)).mean())
                    - log[name + "_january_mae"]
                )
                < 0.00001
            )
        for name, src, f in [("old", old, 1139), ("news", NEWS, 0)]:
            Image.frombytes("RGB", (1920, 1080), extract(src, f, 1, 1920, 1080)).save(
                OUT / (name + ".png")
            )
        # Load the actual full-resolution 150 frame retake instead of the V8 half-size preview.
        for start in range(990, 1140, 30):
            data = extract(new, start, 30, 1920, 1080)
            (OUT / f"turn-{start}.rgb").write_bytes(data)
        evidence["paper"] = log
    (OUT / "sources.json").write_text(
        json.dumps(evidence, ensure_ascii=False, indent=2)
    )
    print(evidence["audio"], evidence["build"], flush=True)


if __name__ == "__main__":
    prepare()
