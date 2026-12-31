#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
lock=/tmp/rsrm-121-render.lock
dir=out/dylan
flock "$lock" python dylan.py
for name in opening opening-review; do
  flock "$lock" ffmpeg -v error -xerror -y -threads 1 -i "out/recut/$name.mp4" \
    -threads 1 -i "$dir/mix.wav" -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 256k \
    -movflags +faststart "$dir/$name.part.mp4"
  flock "$lock" ffmpeg -v error -xerror -threads 2 -i "$dir/$name.part.mp4" -map 0:v -map 0:a -f null -
  mv "$dir/$name.part.mp4" "$dir/$name.mp4"
done
flock "$lock" python verify_dylan.py
