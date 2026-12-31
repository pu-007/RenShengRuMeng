#!/usr/bin/env bash
# Compare the assembled chapter boundaries after both local reels decode.
set -euo pipefail
cd "$(dirname "$0")"
export MAGICK_THREAD_LIMIT=1
dir=out/v8
if [[ ${1:-} == --v10 ]]; then dir=out/v10; fi
exec 9>/tmp/rsrm-121-render.lock
flock 9
ash=${ASH_FRAME:-../../../v3-paper/v3/paper/out/v8/frames/7897.png}
if [[ ! -f "$ash" && -z ${ASH_FRAME:-} ]]; then
  # The final 600-frame news segment is a stream copy starting at f7298.
  ash="$dir/ash.png"
  ffmpeg -v error -xerror -y -threads 1 \
    -ss 19 -i ../../../v3-paper/v3/paper/out/v8/work/7298.mp4 \
    -filter_threads 1 -vf 'select=eq(n\,29)' -frames:v 1 -threads 1 "$ash"
fi
room=${ROOM_FRAME:-../../../v3-fall/v3/fall/v7/out/climax-000.png}
human=${HUMAN_FRAMES:-../../../v2-human/v8/human/out/frames}
montage() {
  local name=$1 layout=$2
  shift 2
  magick montage "$@" -tile "$layout" \
    -geometry 384x216+1+1 -quality 96 "$dir/$name.jpg"
}
montage states-real 3x6 "$dir"/questions-{0040,0048,0058,0130,0138,0148,0211,0219,0229,0277,0285,0295,0346,0354,0364,0439,0447,0457}.jpg
montage actors-real 3x6 "$dir"/words-{0820,0828,0838,0887,0895,0905,0954,0962,0972,1021,1029,1039,1088,1096,1106,1131,1139,1149}.jpg
montage dive-real 3x3 "$dir"/words-{1112,1134,1141,1148,1149,1150,1153,1158,1183}.jpg
if [[ ${1:-} == --v10 ]]; then
  montage swarm-real 3x4 "$dir"/words-{0035,0148,0452,0466,0478,0486,0519,0552,0730,0773,0815,1233}.jpg
fi
montage joins 3x4 "$ash" "$dir"/words-{0000,0012,1244,1259}.jpg "$room" \
  "$human/phone-71.png" "$dir"/questions-{0000,0020,0503,0539}.jpg "$human/human-0.png"
