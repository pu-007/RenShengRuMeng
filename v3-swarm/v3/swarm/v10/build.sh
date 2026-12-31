#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export RAYON_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
lock=/tmp/rsrm-121-render.lock
ff=(ffmpeg -v error -y -xerror -threads 1 -filter_threads 1)
base=../v7/out/picture-aligned.mp4
mkdir -p out
render() (
  flock 9
  mkdir -p out/stage/v7
  cp ../{press,swarm,power,carving}.mjs out/stage/
  cp ../v7/head.mjs out/stage/v7/
  cp ensemble.mjs out/stage/
  patch -s --fuzz=0 -d out/stage -p0 < scene.patch
  options=(-an -crf 9 -g 240 -keyint_min 240 -sc_threshold 0 -x264-params open-gop=0)
  inputs=()
  if [[ $1 == preview ]]; then
    inputs=(-ss 2.5 -t 5 -i ../v7/out/foley.wav)
    options=(-c:a aac -b:a 192k -crf 15)
  fi
  node out/stage/v7/head.mjs "$1" | "${ff[@]}" -f rawvideo -pixel_format rgba -s:v 1920x1080 -r 30 -i - \
    "${inputs[@]}" -vf 'scale=out_color_matrix=bt709,format=yuv420p' -colorspace bt709 \
    -color_primaries bt709 -color_trc bt709 -c:v libx264 -preset veryfast -threads:v 2 \
    "${options[@]}" -video_track_timescale 30000 -movflags +faststart "out/$1.part.mp4"
  mv "out/$1.part.mp4" "out/$1.mp4"
) 9>"$lock"
head_only() {
  render first250
  flock "$lock" "${ff[@]}" -i out/first250.mp4 -frames:v 240 -c copy -video_track_timescale 30000 -movflags +faststart out/head.part.mp4
  mv out/head.part.mp4 out/head.mp4
}
case "$1" in
  head) head_only ;;
  preview) render preview ;;
  master)
    printf '%s  %s\n' 63138de25c7d7005ea8ea963ceec763513acd2ffd006b194c7c7f0f26c4a6924 "$base" | sha256sum -c -
    head_only
    flock "$lock" "${ff[@]}" -ss 8.333333 -i "$base" -c copy -video_track_timescale 30000 out/tail.mp4
    printf "file 'first250.mp4'\nduration 8.333333\nfile 'tail.mp4'\n" >out/concat.txt
    flock "$lock" "${ff[@]}" -f concat -i out/concat.txt -c copy \
      -bsf:v h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1 \
      -video_track_timescale 30000 -movflags +faststart out/picture.part.mp4
    mv out/picture.part.mp4 out/picture.mp4 ;;
  verify) flock "$lock" python verify.py ;;
  *) exit 2 ;;
esac
