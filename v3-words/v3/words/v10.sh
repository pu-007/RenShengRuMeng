#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MAGICK_THREAD_LIMIT=1
export CURSOR_DIR=${CURSOR_DIR:-../../../v2-human/v8/human/out/cursors}
dir=out/v10
mkdir -p "$dir"
exec 9>/tmp/rsrm-121-render.lock
locked() {
  flock 9
  "$@"
  flock -u 9
}
locked make
if [[ ! -f out/cast/box.png ]]; then locked bash cast.sh; fi
locked python cursors_v8.py "$CURSOR_DIR" --v10
cursor_cache="$dir/atlas.txt"
source render.sh
if [[ ${1:-} == audit ]]; then
  locked python audit_v10.py
  exit
fi

# Both image streams run on one clock. Audition the editor's V10 bus once.
comparison() {
  local mode=$1 base=$2 first=$3 count=$4
  local source=${DELIVERY_B:-../../../v2-rough-cut/v9/delivery-B/人生如梦-V9-1080p.mp4}
  local seek=$(((base+first)/30)) skip=$(((base+first)%30))
  local font=/usr/share/fonts/gsfonts/NimbusSans-Bold.otf
  out/press "--$mode" --range "$first" "$((first+count))" |
    ffmpeg -v error -xerror -y -threads 1 -ss "$seek" -i "$source" \
      -threads 1 -f rawvideo -pix_fmt bgr0 -s 1920x1080 -r 30 -i - -filter_complex_threads 1 \
      -filter_complex "[0:v]trim=start_frame=$skip,setpts=PTS-STARTPTS,scale=960:540,format=yuv420p[l];
        [1:v]scale=960:540:out_color_matrix=bt709,format=yuv420p[r];
        [l][r]hstack=shortest=1,pad=1920:588:0:48:color=0x201d1b,
        drawtext=fontfile=$font:text='V9 B':fontsize=24:fontcolor=white:x=32:y=12,
        drawtext=fontfile=$font:text='V10    $mode    f%{eif\:n+$first\:d}':fontsize=24:fontcolor=white:x=992:y=12" \
      -an -frames:v "$count" -c:v libx264 -threads 2 -preset veryfast -crf 17 -video_track_timescale 30000 "$dir/proof-$first.mp4"
  echo "file proof-$first.mp4" >> "$dir/proof.txt"
  echo "$((base+first)) $count" >> "$dir/excerpts.txt"
}
audition() {
  local bus=${BUS:-../../../v2-rough-cut/v10/work/mix.f32}
  while read -r first count; do
    dd if="$bus" bs=12800 skip="$first" count="$count" status=none
  done < "$dir/excerpts.txt" | ffmpeg -v error -xerror -y -f concat -safe 1 -i "$dir/proof.txt" \
    -f f32le -ar 48000 -ac 2 -i - -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -threads 1 \
    -movflags +faststart "$dir/compare.tmp.mp4"
  mv "$dir/compare.tmp.mp4" "$dir/compare.mp4"
}
if [[ ${1:-} == audition ]]; then
  locked audition
  exit
fi
if [[ ${1:-} == proof ]]; then
  : > "$dir/proof.txt"
  : > "$dir/excerpts.txt"
  locked comparison v10 10067 427 150
  locked comparison v10 10067 798 90
  locked comparison v10 10067 1080 120
  locked comparison questions10 11609 18 90
  locked audition
  locked ffmpeg -v error -xerror -y -threads 1 -i "$dir/compare.mp4" -filter_threads 1 \
    -vf 'select=not(mod(n\,17)),scale=768:235,tile=2x14' -frames:v 1 -threads 1 "$dir/compare.jpg"
  exit
fi
reel words v10 1260
locked ffmpeg -v error -xerror -y -threads 1 -i "$dir/words-1200.mp4" -filter_threads 1 \
  -vf 'select=eq(n\,59)' -frames:v 1 -threads 1 "$dir/last.png"
reel questions questions10 540
locked python foley_v7.py --v10
for name in words questions; do
  locked python verify_v7.py "$name" --v10
done
ASH_FRAME=${ASH_FRAME:-../../../v3-paper/v3/paper/out/v9/frames/7897.png} bash joins_v8.sh --v10
locked python audit_v10.py
