import { createCanvas, loadImage } from '@napi-rs/canvas';
import { once } from 'node:events';
import { writeFileSync } from 'node:fs';
import { stage, print, ease } from '../press.mjs';
import { office, january } from '../terminal.mjs';

const margin = await loadImage('../../../../v3-paper/v3/paper/out/stock.png');
const result = createCanvas(1920, 1080);
const page = result.getContext('2d');
function draw(f) {
  const t = f / 30;
  print(() => {
    if (t < 34.15) office(t);
    if (t >= 33.12) january(t);
  });
  // Land on the newspaper's inset as the date fills the page, before the figures settle.
  const p = ease(f, 1003, 1036);
  page.drawImage(margin, 0, 0, 1920, 1080);
  page.drawImage(stage, 80 * p, 0, 1920 - 160 * p, 1080 - 90 * p);
}
if (process.argv[2] === 'render') {
  for (let f = 990; f < 1140; f++) {
    draw(f);
    if (!process.stdout.write(result.data())) await once(process.stdout, 'drain');
  }
} else {
  const sheet = createCanvas(1440, 810);
  const brush = sheet.getContext('2d');
  [990, 1003, 1014, 1020, 1024, 1030, 1036, 1044, 1139].forEach((f, i) => {
    draw(f);
    brush.drawImage(result, (i % 3) * 480, Math.floor(i / 3) * 270, 480, 270);
  });
  writeFileSync('out/end.jpg', sheet.toBuffer('image/jpeg', 94));
}
