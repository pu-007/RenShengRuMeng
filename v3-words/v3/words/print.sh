#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
make
exec 9>/tmp/rsrm-121-render.lock
flock 9
out/press | ffmpeg -v error -y -stats_period 10 -stats -threads 1 -f rawvideo -pix_fmt bgr0 -s 1920x1080 -r 30 -i -   -filter_threads 1 -vf 'scale=out_color_matrix=bt709,format=yuv420p' -colorspace bt709 -color_primaries bt709 -color_trc bt709   -c:v libx264 -threads 2 -preset veryfast -crf 15 -g 90 out/print.tmp.mp4
mv out/print.tmp.mp4 out/print.mp4
