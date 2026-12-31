// Rebuild the first GOP. All positions are relative to the tools cut.
import { once } from 'node:events';
import { writeFileSync } from 'node:fs';
import { createCanvas, loadImage } from '@napi-rs/canvas';
import {
  ctx,
  print,
  stage,
  pointer,
  mix,
  ease,
  sin,
  group,
  text,
  line,
  rect,
  path,
  red,
  blue,
  ink,
  mono,
} from '../press.mjs';
import { swarm } from '../swarm.mjs';
import { power } from '../power.mjs';

const wall = await loadImage('../out/phrased/wall.png');
const keys = [9, 11, 14, 18, 21, 23, 26, 29, 32, 36];
function command(f) {
  if (f < 9) {
    const u = ease(f, 2, 9);
    pointer(mix(1740, 513, u), mix(857, 515, u), red, 59);
    return;
  }
  const n = keys.filter((at) => f >= at).length;
  const move = ease(f, 9, 41);
  const settle = ease(f, 68, 92);
  const press = ease(f, 93, 96) - ease(f, 96, 102);
  const blink = ease(f, 49, 53) - ease(f, 62, 66);
  group(
    () => {
      line(-462, 91, 479, 91, '#947249', 2);
      text('›', -484, 40, 138, red, 'left', mono);
      text('just build'.slice(0, n), -353, 40, 130, ink, 'left', mono);
      group(() => rect(-353 + 78 * n, -59, 10, 119, red), 0, 0, 1, 0, 1 - blink);
      group(
        () => path('M517 -31 V9 H459 M480 -11 L459 9 L480 29', null, blue, 10),
        0,
        5 * press,
        1,
        0,
        ease(f, 36, 44),
      );
      pointer(
        mix(-447, 516, move) - 57 * settle,
        mix(-25, 69, move) + 64 * sin(move * Math.PI) - 60 * settle + 5 * press,
        red,
        59 - 7 * press,
        0,
        (f - 96) / 9,
      );
    },
    960,
    540,
  );
}
function paint(f) {
  // Group flight takes 24 frames. Give print and engraving the next 69 frames.
  const t = f < 198 ? 2.01 + ((f - 105) * (6.6 - 2.01)) / 93 : f / 30;
  print(() => {
    if (f < 105) command(f);
    else swarm(t);
    if (t >= 4.43) power(t);
  });
  if (f < 5) {
    ctx.globalAlpha = 1 - ease(f, 0, 5);
    ctx.drawImage(wall, 0, 0);
    ctx.globalAlpha = 1;
  }
}
if (process.argv[2] === 'render') {
  for (let f = 0; f < 250; f++) {
    paint(f);
    if (!process.stdout.write(stage.data())) await once(process.stdout, 'drain');
  }
} else {
  const sheet = createCanvas(1600, 1125);
  const brush = sheet.getContext('2d');
  [0, 5, 9, 21, 36, 54, 69, 90, 96, 104, 105, 110, 117, 129, 137, 153, 176, 191, 198, 249].forEach(
    (f, i) => {
      paint(f);
      brush.drawImage(stage, (i % 4) * 400, Math.floor(i / 4) * 225, 400, 225);
    },
  );
  writeFileSync('out/preview.jpg', sheet.toBuffer('image/jpeg', 94));
}
