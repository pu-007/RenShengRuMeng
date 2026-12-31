#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MAGICK_THREAD_LIMIT=1
bash v5.sh v6
cp words.srt out/v6/words.srt
exec 9>/tmp/rsrm-121-render.lock
flock 9
python mix.py "${FALL_DIR:-/var/tmp/rsrm-v3-fall}/performance-v2.mp4" --v6
flock -u 9
flock 9
python verify_v6.py
flock -u 9
# Adjacent reels are supplied by the news and 3D teams in their own trees.
ash="${ASH_FRAME:-../../../v3-paper/v3/paper/out/v6/frames/8261.png}"
room="${ROOM_FRAME:-../../../v3-fall/v3/fall/v5/out/stills/climax-000.jpg}"
if [[ -f "$ash" && -f "$room" ]]; then
  flock 9
  magick montage "$ash" out/v6/frame-{0,12,1298,1319}.jpg "$room" \
    -tile 3x2 -geometry 480x270+1+1 out/v6/joins.jpg
  flock -u 9
fi
