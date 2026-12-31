#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p out/cast
make out/cut
export MAGICK_THREAD_LIMIT=1
base=${CAST_ROOT:-../../../local/cast}
source_frame() {
  local name=$1 src="$base/$2"
  if [[ ! -e "$src" ]]; then src="$base/${2##*/}"; fi
  if [[ -e "$src" && "out/cast/$name.png" -nt "$src" && "out/cast/$name.png" -nt out/cut && "out/cast/$name.png" -nt cast.sh ]]; then
    return
  fi
  magick "$src" -strip PNG24:"out/cast/$name-src.png"
  out/cut "$name"
}
cp eyes.json out/cast/
source_frame claude claude.jpg
source_frame gemini gemini.jpg
source_frame chatgpt chatgpt.jpg
source_frame grok grok.jpg
source_frame rice rice.jpg
source_frame box box.jpg
magick montage out/cast/{claude,gemini,chatgpt,grok,rice,box}.png -tile 3x2 \
  -geometry 480x480+1+1 -background '#547667' -alpha remove out/cast/proof.jpg
