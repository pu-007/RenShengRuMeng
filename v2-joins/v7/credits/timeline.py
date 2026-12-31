"""Chapter-relative EDL and bit-verified V6 elements shared with V7."""

import csv
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "v6/credits"))
from assets import OUT as V6
from assets import render_lock, sha

OUT = HERE / "out"
PARTS = OUT / "parts"
PARTS.mkdir(exist_ok=True, parents=True)
HUMAN = ROOT.parent / "v2-human/v7/human/out"
TOOLS = ROOT.parent / "v3-swarm/v3/swarm/v7/out"
FIRST = 26193


def tc(f):
    seconds, ms = divmod(round(f * 1000 / 30), 1000)
    return f"{seconds//60:02}:{seconds%60:02}.{ms:03}"


def score():
    with (HERE / "score.tsv").open() as stream:
        data = list(csv.DictReader(stream, delimiter="	"))
    scenes = {}
    head = 0
    with (OUT / "cuts.csv").open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(
            [
                "scene",
                "in",
                "out_exclusive",
                "start",
                "film_in",
                "film_out_exclusive",
                "film_start",
                "background_phase",
                "words",
                "source",
            ]
        )
        for row in data:
            a, b, key, words, source = row.values()
            a, b = int(a), int(b)
            assert a == head and b > a and key not in scenes
            phase = (a - 870) % 240 if a >= 870 else "V6"
            writer.writerow(
                [key, a, b, tc(a), a + FIRST, b + FIRST, tc(a + FIRST), phase, words, source]
            )
            scenes[key] = a, b
            head = b
    assert head == 5400
    return scenes


def carry():
    audit = json.loads((V6 / "audio.json").read_text())
    with render_lock():
        for key in ("music", "foley"):
            filename = key + ".wav"
            temp = OUT / (key + ".tmp.wav")
            shutil.copyfile(V6 / filename, temp)
            assert sha(temp) == audit[key]["sha256"]
            temp.replace(OUT / filename)
        for key in ("river", "poem", "slate"):
            name = key + ".mp4"
            shutil.copyfile(V6 / "shore-parts" / name, PARTS / name)
        (OUT / "audio.json").write_text(json.dumps(audit, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    score()
    carry()
