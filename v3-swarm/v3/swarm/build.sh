#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p out/phrased
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 RAYON_NUM_THREADS=1
lock=/tmp/rsrm-121-render.lock
opening=${OPENING_MP4:-../../../v3-fall/v3/fall/out/hotspots/opening.mp4}
opening_mix=${OPENING_MIX:-${opening%/*}/mix.wav}
jan=${JAN6_MP4:-../../../v3-paper/v3/paper/out/year/jan6-633.mp4}
export JAN_FOLEY=${JAN_FOLEY:-${jan%/*}/jan6-foley.wav}
case "${1:-preview}" in
  wall)
    flock "$lock" ffmpeg -v error -xerror -y -threads 1 -filter_threads 1 \
      -ss 25.966667 -i "$opening" -frames:v 1 -threads:v 1 out/phrased/wall.png ;;
  preview) flock "$lock" node film.mjs ;;
  phrases) flock "$lock" env MPLBACKEND=Agg python phrases.py ;;
  sound) flock "$lock" python sound.py ;;
  master)
    test -s out/phrased/mix.wav
    (
      flock 9
      node film.mjs render | ffmpeg -v error -xerror -y -threads 1 -filter_threads 1 \
        -f rawvideo -pix_fmt rgba -s:v 1920x1080 -r 30 -i - -threads 1 -i out/phrased/mix.wav \
        -vf 'scale=out_color_matrix=bt709,format=yuv420p' -colorspace bt709 \
        -color_primaries bt709 -color_trc bt709 -c:v libx264 -preset veryfast -crf 16 \
        -threads:v 2 -c:a aac -b:a 224k -movflags +faststart out/phrased/master.part.mp4
      mv out/phrased/master.part.mp4 out/phrased/master.mp4
    ) 9>"$lock" ;;
  review|continuity-review)
    input=master
    if [[ $1 == continuity-review ]]; then input=continuity; fi
    (
      flock 9
      ffmpeg -v error -xerror -y -threads 1 -filter_threads 1 -i "out/phrased/$input.mp4" \
        -vf scale=1280:720:flags=lanczos -c:v libx264 -crf 18 -preset fast \
        -maxrate 4900k -bufsize 8M -threads:v 2 -c:a copy -movflags +faststart "out/phrased/$1.part.mp4"
      mv "out/phrased/$1.part.mp4" "out/phrased/$1.mp4"
    ) 9>"$lock" ;;
  continuity)
    test -s "$jan"
    test -s "$opening_mix"
    (
      flock 9
      ffmpeg -v error -xerror -y -threads 1 -i "$opening" \
        -threads 1 -i out/phrased/master.mp4 -threads 1 -i "$jan" \
        -threads 1 -i out/phrased/mix44.wav -i "$opening_mix" -filter_complex_threads 1 -filter_complex '
          [0:v]trim=end_frame=759,setpts=PTS-STARTPTS[v0];
          [1:v]trim=end_frame=1140,setpts=PTS-STARTPTS[v1];
          [2:v]trim=end_frame=180,setpts=PTS-STARTPTS[v2];
          [4:a]atrim=end_sample=1214400,asetpts=N/SR/TB[a0];
          [3:a]atrim=end_sample=2112000,asetpts=N/SR/TB[a1];
          [v0][v1][v2]concat=n=3:v=1:a=0[v];
          [a0][a1]concat=n=2:v=0:a=1[a]' \
        -map '[v]' -map '[a]' -c:v libx264 -preset veryfast -crf 16 -threads:v 2 \
        -c:a aac -b:a 224k -movflags +faststart out/phrased/continuity.part.mp4
      mv out/phrased/continuity.part.mp4 out/phrased/continuity.mp4
    ) 9>"$lock" ;;
  verify) flock "$lock" python verify.py "$opening" "$opening_mix" "$jan" ;;
  *) exit 2 ;;
esac
