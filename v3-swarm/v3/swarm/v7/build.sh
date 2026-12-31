#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p out
export RAYON_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
lock=/tmp/rsrm-121-render.lock
ff=(ffmpeg -v error -xerror -y -threads 1 -filter_threads 1)
base=../out/phrased/master.mp4
render() (
  flock 9
  node "$1.mjs" render | "${ff[@]}" -f rawvideo -pix_fmt rgba -s:v 1920x1080 -r 30 -i - \
    -vf 'scale=out_color_matrix=bt709,format=yuv420p' -colorspace bt709 \
    -color_primaries bt709 -color_trc bt709 -c:v libx264 -preset veryfast -crf 15 \
    -threads:v 2 "out/$1.mp4"
) 9>"$lock"
case "$1" in
  preview)
    flock "$lock" node head.mjs
    flock "$lock" node end.mjs ;;
  picture)
    printf '%s  %s\n' b498ef381c57215ef16f22c260358dedab63905fb758f978852569f2c9a5c6c9 "$base" | sha256sum -c -
    render head
    # Keep the original packets from its first nonzero IDR, including all flywheel frames.
    flock "$lock" "${ff[@]}" -ss 8.333333 -i "$base" -map 0:v -c copy out/tail.mp4
    printf "file 'head.mp4'\nduration 8.333333\nfile 'tail.mp4'\n" > out/clips.txt
    flock "$lock" "${ff[@]}" -f concat -i out/clips.txt -c copy -video_track_timescale 30000 \
      -movflags +faststart out/picture.part.mp4
    test "$(ffprobe -v error -show_entries stream=nb_frames -of csv=p=0 out/picture.part.mp4)" = 1140
    mv out/picture.part.mp4 out/picture.mp4 ;;
  align)
    render end
    flock "$lock" "${ff[@]}" -i out/picture.mp4 -frames:v 990 -c copy -video_track_timescale 15360 out/body.mp4
    printf "file 'body.mp4'\nduration 33\nfile 'end.mp4'\n" > out/aligned.txt
    flock "$lock" "${ff[@]}" -f concat -i out/aligned.txt -c copy -video_track_timescale 30000 \
      -movflags +faststart out/picture-aligned.part.mp4
    test "$(ffprobe -v error -show_entries stream=nb_frames -of csv=p=0 out/picture-aligned.part.mp4)" = 1140
    mv out/picture-aligned.part.mp4 out/picture-aligned.mp4 ;;
  sound) flock "$lock" python sound.py ;;
  frames) python frames.py ;;
  verify) flock "$lock" python verify.py ;;
  *) exit 2 ;;
esac
