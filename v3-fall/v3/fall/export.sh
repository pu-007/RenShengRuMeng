#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
clip=${1:-performance}
case "$clip" in
  performance) count=240 ;;
  opening) count=780 ;;
  *) exit 2 ;;
esac
dir=out
if [[ $clip == opening ]]; then dir=out/recut; fi
mkdir -p "$dir"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 RAYON_NUM_THREADS=1 TOKIO_WORKER_THREADS=1
exec 9>/tmp/rsrm-121-render.lock
if [[ $clip == opening ]]; then
  flock 9
  python typeface.py
  flock -u 9
fi
flock 9
python foley.py "$clip" "$dir"
flock -u 9
flock 9
node render.mjs "$clip" | ffmpeg -hide_banner -loglevel error -y -threads 1 -f rawvideo -s 1920x1080 -r 30 -pix_fmt rgba -i - -i "$dir/$clip.wav" -filter_threads 1 -vf 'scale=out_color_matrix=bt709,format=yuv420p' -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -threads 2 -preset veryfast -crf 16 -c:a aac -b:a 224k -movflags +faststart "$dir/$clip.part.mp4"
flock -u 9
flock 9
ffmpeg -v error -xerror -threads 2 -i "$dir/$clip.part.mp4" -f null -
flock -u 9
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames,duration,sample_rate,channels -of json "$dir/$clip.part.mp4" > "$dir/$clip.json"
python -c 'import json,sys
video,audio=json.load(open(sys.argv[1]))["streams"]
count=int(sys.argv[2])
assert (video["width"],video["height"],video["r_frame_rate"],int(video["nb_frames"])) == (1920,1080,"30/1",count)
assert audio["channels"]==2 and abs(float(audio["duration"])-count/30)<.025' "$dir/$clip.json" "$count"
mv "$dir/$clip.part.mp4" "$dir/$clip.mp4"
cat "$dir/$clip.json"
