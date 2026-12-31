#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
fall=${FALL_DIR:-/var/tmp/rsrm-v3-fall}/performance-v2.mp4
[[ -r "$fall" && -r "$(dirname "$fall")/cue-v2.txt" ]]
if [[ ${1:-} != --resume ]]; then
  bash print.sh
fi
make
lock() {
  flock /tmp/rsrm-121-render.lock "$@"
}
lock python mix.py "$fall"
lock out/press carry
lock ffmpeg -v error -xerror -y -threads 1 -i "$fall" \
  -threads 1 -framerate 30 -i out/carry-%d.png -filter_complex_threads 1 \
  -filter_complex '[0:v][1:v]overlay=eof_action=pass:repeatlast=0:format=yuv420[v]' \
  -map '[v]' -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
  -c:v libx264 -threads 2 -preset veryfast -crf 15 -g 90 out/night.mp4
printf '%s\n' 'file print.mp4' 'file night.mp4' > out/join.txt
lock ffmpeg -y -v error -xerror -threads 1 -f concat -safe 1 -i out/join.txt -i out/mix.wav \
  -map 0:v -map 1:a -c:v copy -c:a aac -b:a 224k -af volume=-0.4dB -movflags +faststart out/master.tmp.mp4
mv out/master.tmp.mp4 out/words-1080p.mp4
lock ffmpeg -y -v error -xerror -threads 2 -i out/words-1080p.mp4 \
  -filter_threads 1 -vf scale=1280:720:flags=lanczos -c:v libx264 -threads 2 \
  -preset veryfast -crf 19 -maxrate 6250k -bufsize 8M -c:a copy -movflags +faststart out/review.tmp.mp4
mv out/review.tmp.mp4 out/words-review.mp4
lock python check.py "$fall" | tee out/validation.txt
