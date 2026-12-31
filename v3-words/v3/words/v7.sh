#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MAGICK_THREAD_LIMIT=1
dir=out/v7
mkdir -p "$dir"
exec 9>/tmp/rsrm-121-render.lock
locked() {
  flock 9
  "$@"
  flock -u 9
}
locked make
if [[ ! -f out/cast/box.png ]]; then locked bash cast.sh; fi
source_dir=${CURSOR_DIR:-../../../v2-human/v7/human/out/cursors}
mkdir -p "$dir/cursors"
for image in "$source_dir"/{1..6}.png; do
  if ! cmp -s "$image" "$dir/cursors/${image##*/}"; then
    cp "$image" "$dir/cursors/"
  fi
done
locked out/press --phone
if [[ ${1:-} == proof ]]; then
  locked out/press --v7 1095 1106 1124 1134 1139 1143 1146 1149 1153 1158 1183 1201
  locked out/press --questions 40 46 59 130 136 149 211 217 230 277 283 296 346 352 365 439 445 458
  locked magick montage "$dir"/w-{1095,1106,1124,1134,1139,1143,1146,1149,1153,1158,1183,1201}.png \
    -tile 3x4 -geometry 384x216+1+1 "$dir/words-proof.jpg"
  locked magick montage "$dir"/q-{40,46,59,130,136,149,211,217,230,277,283,296,346,352,365,439,445,458}.png \
    -tile 3x6 -geometry 384x216+1+1 "$dir/questions-proof.jpg"
  exit
fi

cursor_cache="$dir/cursors"
source render.sh

# Send the match frame to the actor before rendering the rest of the reel.
print_part words v7 1200 1260
locked ffmpeg -v error -xerror -y -threads 1 -i "$dir/words-1200.mp4" -filter_threads 1 \
  -vf 'select=eq(n\,59)' -frames:v 1 -threads 1 "$dir/last.png"
reel words v7 1260
reel questions questions 540
locked python foley_v7.py
for reel in words questions; do
  locked python verify_v7.py "$reel"
done
