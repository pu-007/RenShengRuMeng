print_part() {
  local name=$1 mode=$2 first=$3 last=$4
  local part="$dir/$name-$first.mp4"
  if [[ "$part" -nt out/press && "$part" -nt "$0" && "$part" -nt render.sh ]] &&
    [[ -z $(find out/cast "$cursor_cache" -type f -newer "$part" -print -quit) ]]; then
    return
  fi
  flock 9
  local flags=()
  if [[ $mode == v10 || $mode == questions10 ]]; then
    flags=(-video_track_timescale 30000 -x264-params open-gop=0:scenecut=0)
  fi
  out/press "--$mode" --range "$first" "$last" |
    ffmpeg -v error -xerror -y -threads 1 -f rawvideo -pix_fmt bgr0 -s 1920x1080 -r 30 -i - \
      -filter_threads 1 -vf 'scale=out_color_matrix=bt709,format=yuv420p' -colorspace bt709 \
      -color_primaries bt709 -color_trc bt709 -an -c:v libx264 -threads 2 -preset veryfast \
      -crf 15 -g 90 "${flags[@]}" "$dir/$name.tmp.mp4"
  mv "$dir/$name.tmp.mp4" "$part"
  flock -u 9
  echo "Printed $name [$first, $last)"
}

reel() {
  local name=$1 mode=$2 total=$3
  local list="$dir/$name.txt"
  : > "$list"
  for ((first=0; first<total; first+=120)); do
    last=$((first+120))
    if ((last>total)); then last=$total; fi
    print_part "$name" "$mode" "$first" "$last"
    echo "file $name-$first.mp4" >> "$list"
  done
  join_parts "$name" "$mode"
}

join_parts() {
  local name=$1 mode=$2 list="$dir/$1.txt"
  local metadata=()
  if [[ $mode == v10 || $mode == questions10 ]]; then
    metadata=(-bsf:v h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1
      -colorspace bt709 -color_primaries bt709 -color_trc bt709 -video_track_timescale 30000)
  fi
  locked ffmpeg -v error -xerror -y -f concat -safe 1 -i "$list" -an -c:v copy \
    "${metadata[@]}" -movflags +faststart "$dir/$name.joined.mp4"
  mv "$dir/$name.joined.mp4" "$dir/$name.mp4"
}
