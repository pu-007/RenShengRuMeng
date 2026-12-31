#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 DISABLE_SYSTEM_FONTS_LOAD=1
lock=/tmp/rsrm-121-render.lock
mkdir -p out

# Bound Skia's native image caches even during a long encode.
frames() {
  local start stop
  for ((start=0; start<1182; start+=60)); do
    stop=$((start+60))
    if ((stop>1182)); then stop=1182; fi
    START_FRAME=$start STOP_FRAME=$stop node edition.mjs || return 1
    echo "Rendered $stop / 1182" >&2
  done
}

video() {
  local fps=30 target=february
  local -a encode=(-crf 16 -preset veryfast)
  if [[ $1 == proof ]]; then
    export PROOF=1
    fps=10
    target=proof
    encode=(-vf scale=768:432 -crf 18 -preset ultrafast)
  else
    unset PROOF
  fi
  frames | ffmpeg -v error -xerror -y -threads 1 -filter_threads 1 \
    -f rawvideo -pix_fmt rgba -s 1920x1080 -framerate "$fps" -i - -i out/mix.wav \
    -c:v libx264 -threads:v 2 "${encode[@]}" -pix_fmt yuv420p \
    -af 'volume=2.75dB,aresample=192000,alimiter=limit=0.78:attack=5:release=70:level=false:latency=1,aresample=48000' \
    -c:a aac -b:a 224k -threads:a 1 -movflags +faststart "out/$target.tmp.mp4"
  mv "out/$target.tmp.mp4" "out/$target.mp4"
}

case "${1:-}" in
  proof)
    flock "$lock" python prepare.py
    flock "$lock" python mix.py
    (flock 9; video proof) 9>"$lock"
    ;;
  master)
    (flock 9; video master) 9>"$lock"
    ;;
  review)
    flock "$lock" ffmpeg -loglevel error -xerror -y -threads 2 -filter_threads 1 -i out/february.mp4 \
      -vf scale=1280:720:flags=lanczos -threads:v 2 -c:v libx264 -preset veryfast -crf 17 \
      -maxrate 7800k -bufsize 7800k -c:a copy -movflags +faststart out/review.tmp.mp4
    mv out/review.tmp.mp4 out/review.mp4
    ;;
  verify)
    flock "$lock" python verify.py
    ;;
  *) echo 'Usage: bash render.sh proof|master|review|verify' >&2; exit 1 ;;
esac
