#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MAGICK_THREAD_LIMIT=1
version=${1:-v5}
case "$version" in
  v5) movie=out/words-v5.mp4 ;;
  v6) movie=out/v6/words.mp4 ;;
  *) exit 2 ;;
esac
dir="out/$version"
mkdir -p "$dir"
exec 9>/tmp/rsrm-121-render.lock
flock 9
bash cast.sh
make
flock -u 9
for first in {0..1319..120}; do
  part="$dir/$first.mp4"
  if [[ "$part" -nt out/press && "$part" -nt v5.sh ]] &&
    [[ -z $(find out/cast -name '*.png' -newer "$part" -print -quit) ]]; then
    continue
  fi
  flock 9
  out/press "--$version" --range "$first" "$((first+120))" |
    ffmpeg -v error -xerror -y -threads 1 -f rawvideo -pix_fmt bgr0 -s 1920x1080 -r 30 -i - \
      -filter_threads 1 -vf 'scale=out_color_matrix=bt709,format=yuv420p' -colorspace bt709 \
      -color_primaries bt709 -color_trc bt709 -an -c:v libx264 -threads 2 -preset veryfast \
      -crf 15 -g 90 "$dir/part.tmp.mp4"
  mv "$dir/part.tmp.mp4" "$part"
  flock -u 9
  echo "Printed [$first, $((first+120)))"
done
printf 'file %s.mp4\n' {0..1319..120} > "$dir/parts.txt"
flock 9
ffmpeg -v error -xerror -y -f concat -safe 1 -i "$dir/parts.txt" -an -c:v copy \
  -movflags +faststart "$dir/joined.mp4"
flock -u 9
flock 9
python verify_recut.py "$dir/joined.mp4" "--$version" | tee "$dir/check.txt"
flock -u 9
mv "$dir/joined.mp4" "$movie"
flock 9
magick montage "$dir"/frame-{815,842,875,909,945,976,1012,1043,1077,1106,1139,1170,1199,1233,1319}.jpg \
  -tile 3x5 -geometry 384x216+1+1 "$dir/motion.jpg"
flock -u 9
