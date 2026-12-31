#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
dir=out/recut
lock=/tmp/rsrm-121-render.lock
swarm=${SWARM_DIR:-../../../v3-swarm/v3/swarm/out}
test -s "$dir/opening.mp4"
printf '%s  %s\n' \
  505995a0bf74665ddbc9d4907ff91fa4f1ee4ecbcaac16b08ee27a98ee95835a "$swarm/master.mp4" \
  3703cbd2d6b2f64665427861b28be44c5b3f50b5e1232f655e74578c8056704c "$swarm/join.mp4" | sha256sum -c -

flock "$lock" ffmpeg -v error -xerror -y -threads 2 -i "$dir/opening.mp4" \
  -c:a copy -c:v libx264 -threads:v 2 -preset veryfast -crf 20 -maxrate 12M -bufsize 14M \
  -movflags +faststart "$dir/opening-review.part.mp4"

# Keep both frames of the click. The original swarm starts on the held selection.
flock "$lock" ffmpeg -v error -xerror -y -threads 1 -ss 21.3 -i "$dir/opening.mp4" \
  -threads 1 -i "$swarm/master.mp4" -filter_complex_threads 1 -filter_complex '
    [0:v]trim=end_frame=120,setpts=PTS-STARTPTS[v0];
    [0:a]atrim=end_sample=192000,asetpts=N/SR/TB[a0];
    [1:v]trim=end_frame=180,setpts=PTS-STARTPTS[v1];
    [1:a]atrim=end_sample=288000,asetpts=N/SR/TB,afade=out:st=5.9:d=0.1[a1];
    [v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]' \
  -map '[v]' -map '[a]' -c:v libx264 -preset veryfast -crf 17 -threads:v 2 \
  -c:a aac -b:a 224k -movflags +faststart "$dir/join.part.mp4"
for clip in opening-review join; do
  flock "$lock" ffmpeg -v error -xerror -threads 2 -i "$dir/$clip.part.mp4" -map 0:v -map 0:a -f null -
  test "$(stat -c %s "$dir/$clip.part.mp4")" -lt 50000000
  mv "$dir/$clip.part.mp4" "$dir/$clip.mp4"
done
flock "$lock" python verify_recut.py "$swarm/join.mp4"
