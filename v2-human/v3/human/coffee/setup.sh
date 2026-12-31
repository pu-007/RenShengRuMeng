#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p out/fall
for src in actor.mjs night.mjs ink.mjs package.json package-lock.json; do
  cp "../../../../v3-fall/v3/fall/$src" "out/fall/$src"
done
if [ ! -d out/fall/node_modules ]; then
  npm ci --prefix out/fall --prefer-offline --no-audit --no-fund
fi
# Reuse the original rig, extending only our private copy, after the last pose.
python3 - <<'PY'
from pathlib import Path
p=Path('out/fall/ink.mjs')
s=p.read_text().replace('layer(draw)', 'layer(draw, reuse)').replace('image = surface();', 'image = reuse || surface();').replace('  draw();','  if(reuse) g.clearRect(0,0,W,H);\n  draw();',1)
p.write_text(s)
p=Path('out/fall/actor.mjs')
s=p.read_text().replace('// Shape-preserving', '''keys.push(
 [239,706,631,-10,18,211,606,783,91,862,596,50],
 [300,706,631,-7,6,224,629,752,83,865,589,47],
 [355,706,631,-3,1,230,821,511,-33,897,551,12],
 [390,706,631,0,15,231,851,491,-30,910,554,14],
 [595,706,631,0,15,231,851,491,-30,910,554,14],
 [645,706,631,0,1,231,842,611,12,884,586,27],
 [900,706,631,-4,-3,235,832,613,16,882,588,30]);
// Shape-preserving''').replace('0.22 * ease(f, 141, 154)', '0.22 * ease(f, 141, 154) - .86*ease(f,271,305) + .82*ease(f,807,862)')
s=s.replace('pitch, angle, len, nx', 'pitch, headAngle, len, nx').replace('  const breath =', '  const angle = headAngle - (f>390 && f<620 ? 18*ease((f-390)%120,35,51)*(1-ease((f-390)%120,75,98)) : 0);\n  const breath =')
p.write_text(s)
PY
