#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 RAYON_NUM_THREADS=1 TOKIO_WORKER_THREADS=1
lock=/tmp/rsrm-121-render.lock
dir=out/hotspots
mkdir -p "$dir"
for name in mix foley; do
  cp "out/dylan/$name.wav" "$dir/$name.part.wav"
  mv "$dir/$name.part.wav" "$dir/$name.wav"
done
flock "$lock" python typeface.py
(
  flock 9
  node render.mjs hotspots | ffmpeg -v error -xerror -y -threads 1 -f rawvideo -s 1920x1080 -r 30 \
    -pix_fmt rgba -i - -threads 1 -i out/dylan/opening.mp4 -map 0:v -map 1:a -filter_threads 1 \
    -vf 'scale=out_color_matrix=bt709,format=yuv420p' -colorspace bt709 -color_primaries bt709 \
    -color_trc bt709 -c:v libx264 -threads:v 2 -preset veryfast -crf 16 -c:a copy \
    -movflags +faststart "$dir/opening.part.mp4"
) 9>"$lock"
flock "$lock" ffmpeg -v error -xerror -y -threads 2 -i "$dir/opening.part.mp4" \
  -c:a copy -c:v libx264 -threads:v 2 -preset veryfast -crf 20 -maxrate 12M -bufsize 14M \
  -movflags +faststart "$dir/opening-review.part.mp4"
for name in opening opening-review; do
  flock "$lock" ffmpeg -v error -xerror -threads 2 -i "$dir/$name.part.mp4" -map 0:v -map 0:a -f null -
  mv "$dir/$name.part.mp4" "$dir/$name.mp4"
done
flock "$lock" python verify_dylan.py hotspots
