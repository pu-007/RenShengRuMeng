import { createCanvas, loadImage } from '@napi-rs/canvas';
import { writeFileSync, mkdirSync } from 'node:fs';
import { once } from 'node:events';
import { print, stage, ctx, ease } from './press.mjs';
import { swarm } from './swarm.mjs';
import { power, textile } from './power.mjs';
import { circuit, office, january } from './terminal.mjs';

const fps = 30,
  frames = 38 * fps;
const wall = await loadImage('out/phrased/wall.png');
function render(frame) {
  const t = frame / fps;
  print(() => {
    if (t < 8.63) swarm(t);
    if (t >= 4.43 && t < 20.3) power(t);
    if (t >= 18.9 && t < 23.7) textile(t);
    if (t >= 23 && t < 26.4) circuit(t);
    if (t >= 26.4 && t < 34.15) office(t);
    if (t >= 33.12) january(t);
  });
  // Reuse the exact selected wall, including the pointer hotspot at (1740,857).
  if (frame < 5) {
    ctx.globalAlpha = 1 - ease(frame, 0, 5);
    ctx.drawImage(wall, 0, 0);
    ctx.globalAlpha = 1;
  }
}
mkdirSync('out/phrased', { recursive: true });
if (process.argv[2] === 'render') {
  for (let f = 0; f < frames; f++) {
    render(f);
    if (!process.stdout.write(stage.data())) await once(process.stdout, 'drain');
    if (f % 150 === 0) console.error('frame', f, '/', frames);
  }
} else {
  const times =
    process.argv.length > 2
      ? process.argv.slice(2).map(Number)
      : [
          0, 0.49, 1.7, 2.59, 3.45, 4.31, 5.78, 6.53, 7.41, 8.74, 9.31, 10, 11.37, 12.23, 13.46, 14.47,
          14.5, 15, 16.5, 18.47, 19.37, 20.32, 21.1, 22.4, 23.5, 24.35, 25.8, 26.4, 27.6, 28.66, 29.87,
          30.53, 31.13, 31.9, 32.55, 33.28, 33.82, 34.75, 35.15, 37.86,
        ];
  const width = 560,
    height = 315;
  const sheet = createCanvas(3 * width, 4 * height);
  const brush = sheet.getContext('2d');
  times.forEach((s, i) => {
    if (i % 12 === 0) brush.clearRect(0, 0, sheet.width, sheet.height);
    render(Math.round(s * fps));
    brush.drawImage(stage, (i % 3) * width, Math.floor((i % 12) / 3) * height, width, height);
    if (i % 12 === 11 || i === times.length - 1)
      writeFileSync('out/phrased/pre-' + Math.floor(i / 12) + '.jpg', sheet.toBuffer('image/jpeg', 94));
  });
}
