#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
lock=/tmp/rsrm-121-render.lock
flock "$lock" ffmpeg -v error -y -threads 2 -i out/opening.mp4 -c:a copy   -c:v libx264 -threads 2 -preset veryfast -crf 21 -maxrate 11M -bufsize 14M   -movflags +faststart out/opening-review.part.mp4
flock "$lock" ffmpeg -v error -xerror -threads 2 -i out/opening-review.part.mp4 -f null -
flock "$lock" python verify.py
mv out/opening-review.part.mp4 out/opening-review.mp4
