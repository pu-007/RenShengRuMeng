#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
make
mkdir -p out/twelve
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
exec 9>/tmp/rsrm-121-render.lock
for first in {0..1319..120}; do
  part="out/twelve/$first.mp4"
  if [[ "$part" -nt out/press && "$part" -nt recut.sh ]]; then
    continue
  fi
  flock 9
  out/press --recut --range "$first" "$((first+120))" |
    ffmpeg -v error -xerror -y -threads 1 -f rawvideo -pix_fmt bgr0 -s 1920x1080 -r 30 -i - \
      -filter_threads 1 -vf 'scale=out_color_matrix=bt709,format=yuv420p' -colorspace bt709 \
      -color_primaries bt709 -color_trc bt709 -an -c:v libx264 -threads 2 -preset veryfast \
      -crf 15 -g 90 out/twelve/part.tmp.mp4
  mv out/twelve/part.tmp.mp4 "$part"
  flock -u 9
  echo "Printed [$first, $((first+120)))"
done
printf 'file %s.mp4\n' {0..1319..120} > out/twelve/parts.txt
flock 9
ffmpeg -v error -xerror -y -f concat -safe 1 -i out/twelve/parts.txt -an -c:v copy \
  -movflags +faststart out/twelve/joined.mp4
flock -u 9
flock 9
python verify_recut.py out/twelve/joined.mp4 | tee out/twelve/check.txt
flock -u 9
mv out/twelve/joined.mp4 out/words-12.mp4
