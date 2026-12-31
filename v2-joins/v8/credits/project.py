"""V8 timeline and reproducible extracts of the paper edit from the tool-history tree."""

import csv
import json
import shutil
import subprocess as sp
import sys
from pathlib import Path

import numpy as np
from scipy.io import wavfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "v7/credits"))
from timeline import OUT as V7
from timeline import TOOLS, V6, render_lock, sha, tc

# isort: split
import render
from mix import INPUTS, RATE, STEP, ramp, read
from PIL import Image
from render import FF, check_picture

from assets import MASKS, SCREEN, ZITHER

BASE = HERE / "out"
OUT = HERE / "serif" / "out"
PARTS = OUT / "parts"
PARTS.mkdir(parents=True, exist_ok=True)
HUMAN = ROOT.parent / "v2-human/v8/human/out"
NEWS = ROOT.parent / "v3-paper/v3/paper/out/v7/news.mp4"
CUT = ROOT.parent / "v2-rough-cut/v8/out/timeline.csv"
FRAMES = 3000
DIRECT = ("river", "poem", "slate", "author")


def score():
    with CUT.open() as stream:
        entry = next(r for r in csv.DictReader(stream) if r["chapter"] == "credits")
    origin = int(entry["in"])
    assert int(entry["out_exclusive"]) - origin == FRAMES
    scenes = {}
    head = 0
    with (OUT / "cuts.csv").open("w", newline="") as target, (HERE / "score.tsv").open() as src:
        w = csv.writer(target)
        w.writerow(
            [
                "scene",
                "in",
                "out_exclusive",
                "start",
                "film_in",
                "film_out_exclusive",
                "film_start",
                "words",
                "source",
            ]
        )
        for row in csv.DictReader(src, delimiter=chr(9)):
            a, b, key, words, source = row.values()
            a, b = int(a), int(b)
            assert head == a < b and key not in scenes
            scenes[key] = a, b
            head = b
            w.writerow([key, a, b, tc(a), origin + a, origin + b, tc(origin + a), words, source])
    assert head == FRAMES
    return scenes


def stems():
    # Keep the exact V7 seam and the same low river bed. Restore the water under the new sign-off.
    with render_lock():
        previous = json.loads((V7 / "verified.json").read_text())["sha256"]
        assert sha(ZITHER) == INPUTS[ZITHER]
        for name in ("music.wav", "foley.wav"):
            assert sha(V7 / name) == previous[name]
        tail = HUMAN / "water-tail.wav"
        assert sha(tail) == sha(ROOT.parent / "v2-human/v7/human/out/water-tail.wav")
        music = read(V7 / "music.wav", 5400)[: FRAMES * STEP].copy()
        music[2760 * STEP : 2880 * STEP] *= 1 - ramp(120 * STEP)
        music[2880 * STEP :] = 0
        water = read(V7 / "foley.wav", 5400)[: FRAMES * STEP].copy()
        assert np.array_equal(water[0], read(tail, 120)[0])
        water[2700 * STEP : 2880 * STEP] *= 1 + 3 * ramp(180 * STEP)
        water[2880 * STEP :] *= 4
        water[-45 * STEP :] *= 1 - ramp(45 * STEP)
        for name, data in [("music", music), ("foley", water)]:
            tmp = OUT / (name + ".tmp.wav")
            wavfile.write(tmp, RATE, data)
            assert np.array_equal(read(tmp, FRAMES), data)
            tmp.replace(OUT / (name + ".wav"))


def reuse():
    """Stage the approved V8 inputs without opening its delivery paths for writing."""
    scenes = score()
    audit = json.loads((BASE / "verified.json").read_text())
    assert audit["sha256"]["master.mp4"] == (
        "6115586bdca6008373ff808e4ad934e19d1f559ee2e7ab3e4c964331c4d2af02"
    )
    with render_lock():
        for name in ("master.mp4", "evidence.json", "music.wav", "foley.wav"):
            assert sha(BASE / name) == audit["sha256"][name]
            if name != "master.mp4":
                shutil.copyfile(BASE / name, OUT / name)
        for key, (a, b) in scenes.items():
            if key != "orca":
                name = key + ".mp4"
                check_picture(BASE / "parts" / name, b - a)
                shutil.copyfile(BASE / "parts" / name, PARTS / name)


def git(*args):
    return sp.check_output(["git", "--no-pager", *args], text=True, cwd=ROOT)


def extract(src, at, count, width, height):
    raw = sp.check_output(
        [
            *FF,
            "-ss",
            f"{at/30:.9f}",
            "-i",
            src,
            "-frames:v",
            str(count),
            "-an",
            "-vf",
            f"scale={width}:{height}:flags=lanczos",
            "-threads",
            "1",
            "-pix_fmt",
            "rgb24",
            "-f",
            "rawvideo",
            "-",
        ]
    )
    assert len(raw) == width * height * 3 * count
    return raw


def cut_difference(src, at):
    raw = sp.check_output(
        [
            *FF,
            "-ss",
            f"{at/30:.9f}",
            "-i",
            src,
            "-frames:v",
            "1",
            "-an",
            "-vf",
            "scale=320:180:flags=area,format=gray",
            "-threads",
            "1",
            "-f",
            "rawvideo",
            "-",
        ]
    )
    return np.frombuffer(raw, np.uint8).astype(np.float32)


def prepare():
    scenes = score()
    for key in DIRECT:
        a, b = scenes[key]
        name = key + ".mp4"
        with render_lock():
            check_picture(V7 / "parts" / name, b - a)
            shutil.copyfile(V7 / "parts" / name, PARTS / name)
    assert (2700 - 5100) % 240 == 0
    old = TOOLS / "picture.mp4"
    new = TOOLS / "picture-aligned.mp4"
    check = json.loads((TOOLS / "validation.json").read_text())
    with render_lock():
        actual = Image.open(SCREEN).convert("RGB")
        for box in MASKS:
            actual.paste("#272727", box)
        assert np.array_equal(actual, Image.open(V6 / "orca-safe.png").convert("RGB"))
        assert (
            sha(V6 / "orca-safe.png")
            == "21c59e14aeeac112f17696ca94dc6c0cf3e28cee10c79c82fcd424eb7557255e"
        )
        assert sha(new) == check["sha256"]["out/picture-aligned.mp4"]
        assert sha(NEWS) == check["sha256"]["../../../../v3-paper/v3/paper/out/v7/news.mp4"]
        assert "Co-Authored-By: Claude Opus 5.6" in git("show", "-s", "--format=%B", "819e789")
        assert (
            extract(new, 510, 1, 1920, 1080)
            == Image.open(V7 / "current.png").convert("RGB").tobytes()
        )
        news = cut_difference(NEWS, 0)
        before = float(abs(news - cut_difference(old, 1139)).mean())
        after = float(abs(news - cut_difference(new, 1139)).mean())
        assert np.allclose(
            [before, after], [check["old_january_mae"], check["cut_mae"][1]], atol=0.001
        )
        for item, source, at in [("old", old, 1139), ("new", new, 1139), ("news", NEWS, 0)]:
            picture = Image.frombytes("RGB", (1920, 1080), extract(source, at, 1, 1920, 1080))
            picture.save(OUT / (item + ".png"))
        (OUT / "turn.rgb").write_bytes(extract(new, 990, 150, 960, 540))
        paths = [
            V7 / "initial.png",
            V7 / "current.png",
            V6 / "orca-safe.png",
            V6 / "shore.json",
            old,
            new,
            NEWS,
            TOOLS / "validation.json",
            HUMAN / "water-tail.wav",
            ZITHER,
        ]
        proofs = {p.name: sha(p) for p in paths}
    diff = git("diff", "--no-color", "c6d6f44:v3/swarm/film.mjs", "4ab9fd6:v3/swarm/v7/end.mjs")
    selected = [
        line
        for line in diff.splitlines()
        if "process.stdout.write(" in line or line.startswith(("+  const p = ease", "+  page.drawImage(stage"))
    ]
    assert len(selected) == 4
    (OUT / "edit.diff").write_text(diff)
    recipe = sp.check_output(["just", "--show", "build"], cwd=ROOT, text=True)
    assert all(
        s in recipe
        for s in ["build: check render", "bash scripts/mix_audio.sh", "-c:v copy -c:a aac"]
    )
    (OUT / "recipe.txt").write_text(recipe)
    assert "render end" in git("show", "4ab9fd6:v3/swarm/v7/build.sh")
    claim = next(
        c
        for c in json.loads((ROOT.parent / "content/claims.json").read_text())["claims"]
        if c["id"] == "c-028"
    )
    assert claim["reference_id"] == "r-015" and claim["value"][1] == 2530000
    for key in ("deepseek", "gemini", "yuanbao", "grok"):
        path = ROOT / "research/reports" / (key + ".md")
        assert "OpenClaw" in path.read_text()
        proofs[path.name] = sha(path)
    record = {
        "source_hashes": proofs,
        "old_january_mae": before,
        "new_january_mae": after,
        "selected": selected,
        "frames": check["frames"],
    }
    (OUT / "evidence.json").write_text(json.dumps(record, ensure_ascii=False, indent=2))
    print(before, after, selected, flush=True)


if __name__ == "__main__":
    assert not render.ASSEMBLY
    if sys.argv[1:] == ["reuse"]:
        reuse()
    else:
        stems()
        prepare()
