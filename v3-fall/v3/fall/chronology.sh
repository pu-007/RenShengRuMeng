#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 RAYON_NUM_THREADS=1 TOKIO_WORKER_THREADS=1
lock=/tmp/rsrm-121-render.lock
dir=out/chronology
swarm=../../../v3-swarm/v3/swarm/out/phrased
jan=../../../v3-paper/v3/paper/out/year/jan6-633.mp4
mkdir -p "$dir"

publish() {
  local name=$1
  flock "$lock" ffmpeg -v error -xerror -threads 2 -i "$dir/$name.part.mp4" -map 0:v -map 0:a -f null -
  mv "$dir/$name.part.mp4" "$dir/$name.mp4"
}

case "${1:-opening}" in
  opening)
    flock "$lock" python typeface.py
    flock "$lock" python dylan.py chronology
    (
      flock 9
      node render.mjs chronology | ffmpeg -v error -xerror -y -threads 1 -f rawvideo -s 1920x1080 -r 30 \
        -pix_fmt rgba -i - -threads 1 -i "$dir/mix.wav" -map 0:v -map 1:a -filter_threads 1 \
        -vf 'scale=out_color_matrix=bt709,format=yuv420p' -colorspace bt709 -color_primaries bt709 \
        -color_trc bt709 -c:v libx264 -threads:v 2 -preset veryfast -crf 16 -c:a aac -b:a 256k \
        -movflags +faststart "$dir/opening.part.mp4"
    ) 9>"$lock"
    publish opening
    flock "$lock" ffmpeg -v error -xerror -y -threads 2 -i "$dir/opening.mp4" \
      -c:a copy -c:v libx264 -threads:v 2 -preset veryfast -crf 20 -maxrate 12M -bufsize 14M \
      -movflags +faststart "$dir/opening-review.part.mp4"
    publish opening-review ;;
  continuity)
    printf '%s  %s\n' \
      b498ef381c57215ef16f22c260358dedab63905fb758f978852569f2c9a5c6c9 "$swarm/master.mp4" \
      fdc28ce01cb448217d88f757701e2ff4e09833748754e0b3fa3c766b1c68e352 "$swarm/mix44.wav" \
      fae255b74be66433253301e8fe02a051c4e634f65b9943db5d97a78cec7f3e96 "$jan" | sha256sum -c -
    flock "$lock" ffmpeg -v error -xerror -y -threads 1 -i "$dir/opening.mp4" \
      -threads 1 -i "$swarm/master.mp4" -threads 1 -i "$jan" \
      -threads 1 -i "$swarm/mix44.wav" -i "$dir/mix.wav" -filter_complex_threads 1 -filter_complex '
        [0:v]trim=end_frame=759,setpts=PTS-STARTPTS[v0];
        [1:v]trim=end_frame=1140,setpts=PTS-STARTPTS[v1];
        [2:v]trim=end_frame=180,setpts=PTS-STARTPTS[v2];
        [4:a]atrim=end_sample=1214400,asetpts=N/SR/TB[a0];
        [3:a]atrim=end_sample=2112000,asetpts=N/SR/TB[a1];
        [v0][v1][v2]concat=n=3:v=1:a=0[v];
        [a0][a1]concat=n=2:v=0:a=1[a]' \
      -map '[v]' -map '[a]' -c:v libx264 -preset veryfast -crf 16 -threads:v 2 \
      -c:a aac -b:a 224k -movflags +faststart "$dir/continuity.part.mp4"
    publish continuity
    flock "$lock" ffmpeg -v error -xerror -y -threads 1 -filter_threads 1 -i "$dir/continuity.mp4" \
      -vf scale=1280:720:flags=lanczos -c:v libx264 -crf 18 -preset fast \
      -maxrate 4900k -bufsize 8M -threads:v 2 -c:a copy -movflags +faststart "$dir/continuity-review.part.mp4"
    publish continuity-review ;;
  verify) flock "$lock" python verify_chronology.py ;;
  *) exit 2 ;;
esac
