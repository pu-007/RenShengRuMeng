#!/usr/bin/env python3
"""Render prologue frames from prologue/storyboard.json.

Usage:
  python3 prologue/render.py --frames 0,150,240 --out work/prologue/preview
  python3 prologue/render.py --all --out work/prologue/frames [--workers 2]
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import lib as L  # noqa: E402
import shots  # noqa: E402

BOARD = json.loads((HERE / "storyboard.json").read_text())
SHOTS = BOARD["shots"]
FPS = BOARD["fps"]


def find_shot(frame):
    for s in SHOTS:
        if s["start"] <= frame < s["end"]:
            return s
    return None


def render_frame(frame: int) -> np.ndarray:
    s = find_shot(frame)
    if s is None:
        return np.zeros((L.H, L.W, 3), np.uint8)
    t = (frame - s["start"]) / FPS
    dur = (s["end"] - s["start"]) / FPS
    fn = getattr(shots, "shot_" + s["id"].replace("-", "_"))
    return fn(t, dur, frame)


def work(args):
    frame, out_dir = args
    t0 = time.time()
    img = render_frame(frame)
    path = Path(out_dir) / f"f{frame:04d}.png"
    Image.fromarray(img).save(path, compress_level=1)
    return frame, time.time() - t0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--frames", help="comma separated frame numbers")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--start", type=int, default=0)
    ap.add_argument("--end", type=int, default=BOARD["durationInFrames"])
    ap.add_argument("--step", type=int, default=1)
    ap.add_argument("--out", required=True)
    ap.add_argument("--workers", type=int, default=1)
    args = ap.parse_args()
    Path(args.out).mkdir(parents=True, exist_ok=True)
    if args.frames:
        frames = [int(x) for x in args.frames.split(",") if x.strip()]
    elif args.all:
        frames = list(range(args.start, args.end, args.step))
    else:
        ap.error("give --frames or --all")
    jobs = [(f, args.out) for f in frames]
    t0 = time.time()
    if args.workers > 1:
        with Pool(args.workers) as pool:
            for i, (f, dt) in enumerate(pool.imap_unordered(work, jobs)):
                if i % 60 == 0:
                    print(f"{i + 1}/{len(jobs)} f{f} {dt:.2f}s", flush=True)
    else:
        for i, job in enumerate(jobs):
            f, dt = work(job)
            if i % 30 == 0 or len(jobs) < 20:
                print(f"{i + 1}/{len(jobs)} f{f} {dt:.2f}s", flush=True)
    print(f"done {len(jobs)} frames in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
