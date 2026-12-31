#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MAGICK_THREAD_LIMIT=1
export CURSOR_DIR=${CURSOR_DIR:-../../../v2-human/v8/human/out/cursors}
dir=out/v8
mkdir -p "$dir"
exec 9>/tmp/rsrm-121-render.lock
locked() {
  flock 9
  "$@"
  flock -u 9
}
locked make
if [[ ! -f out/cast/box.png ]]; then locked bash cast.sh; fi
locked python cursors_v8.py "$CURSOR_DIR"
cursor_cache="$dir/atlas.txt"
source render.sh

if [[ ${1:-} == proof ]]; then
  workshop=(0 51 142 221 290 386 454 645 774)
  actors=(822 828 838 889 895 905 956 962 972 1023 1029 1039 1090 1096 1106 1133 1139 1149 1158 1183 1259)
  bridge=(40 48 58 130 138 148 211 219 229 277 285 295 346 354 364 439 447 457 479 503 539)
  locked out/press --v8 "${workshop[@]}" "${actors[@]}"
  locked out/press --questions8 "${bridge[@]}"
  proof() {
    local tag=$1 name=$2
    shift 2
    local files=()
    for f in "$@"; do files+=("$dir/$tag-$f.png"); done
    locked magick montage "${files[@]}" -tile 3x -geometry 384x216+1+1 "$dir/$name-proof.jpg"
  }
  proof w workshop "${workshop[@]}"
  proof w actors "${actors[@]}"
  proof q questions "${bridge[@]}"
  exit
fi

reel words v8 1260
locked ffmpeg -v error -xerror -y -threads 1 -i "$dir/words-1200.mp4" -filter_threads 1 \
  -vf 'select=eq(n\,59)' -frames:v 1 -threads 1 "$dir/last.png"
reel questions questions8 540
locked python foley_v7.py --v8
for reel in words questions; do
  locked python verify_v7.py "$reel" --v8
done
