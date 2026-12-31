import { ashes } from './ashes.mjs';
import { loadImage } from '@napi-rs/canvas';
import { once } from 'node:events';
import { readFileSync, writeFileSync } from 'node:fs';
import { c, sheet, finish, ink, red, blue, pointer, place, fade, ease, mix, tau } from './desk.mjs';
import * as pages from './events.mjs';
const { months } = JSON.parse(readFileSync('year/plan.json'));
const [name, start, stop, step] = process.argv.slice(2);
const month = months.findIndex((row) => row[0] === name);
const length = months[month][1];
const edge =
  name === 'jan' || name === 'dec'
    ? await loadImage('out/year/' + (name === 'jan' ? 'continuous' : 'words') + '.png')
    : null;
function paint(t) {
  c.save();
  c.fillStyle = '#fff';
  c.fillRect(0, 0, 1920, 1080);
  c.lineCap = 'round';
  c.lineJoin = 'round';
  const enter = ease(t, 0, 1.05),
    end = ease(t, length - 1.1, length);
  const turn = name === 'dec' ? ease(t, 30.03, 30.97) : 0;
  const zoom = 1 + 0.036 * ease(t, 0, length);
  place(960, 540, zoom, 0, () => {
    c.translate(-960, -540);
    c.translate(0, -1080 * turn);
    if (turn < 1) pages[name](t);
  });
  if (turn > 0) {
    c.save();
    c.translate(0, 1080 * (1 - turn));
    c.fillStyle = '#fff';
    c.fillRect(0, 0, 1920, 1080);
    ashes(t);
    c.restore();
  }
  finish();
  if (name === 'jan' && enter < 1) {
    c.drawImage(edge, 0, -1080 * enter);
    if (t > 0)
      for (let i = 0; i < 6; i++) {
        const v = ease(t, 0.035 * i, 0.85 + i * 0.035);
        fade((1 - v) * 0.94, () =>
          pointer(
            mix(1811, 134 + 300 * i, v),
            mix(831, 115, v) - 137 * Math.sin(v * Math.PI),
            [red, blue, ink][i % 3],
            -0.4 + i * 0.1,
          ),
        );
      }
  }
  if (name === 'dec') fade(ease(t, 38.23, 38.96), () => c.drawImage(edge, 0, 0));
  if (name !== 'jan' && month !== 11 && enter < 1) {
    for (let j = 0; j < 7; j++) {
      const a = (tau * j) / 7;
      fade(1 - enter, () =>
        pointer(
          960 + (151 + 1199 * enter) * Math.cos(a),
          540 + (118 + 610 * enter) * Math.sin(a),
          [ink, red, blue][j % 3],
          a - 0.68,
        ),
      );
    }
  }
  if (name !== 'dec' && end > 0)
    for (let i = 0; i < 5; i++) {
      const a = (i * tau) / 5;
      fade(end, () =>
        pointer(
          960 + (906 - 780 * end) * Math.cos(a),
          540 + (461 - 365 * end) * Math.sin(a),
          [ink, blue, red][i % 3],
          a - 0.67,
        ),
      );
    }
  c.restore();
}
if (start === 'stills') {
  for (const sec of process.argv.slice(4)) {
    paint(Number(sec));
    writeFileSync('out/year/' + name + '-' + sec + '.jpg', sheet.toBuffer('image/jpeg', 89));
  }
} else
  for (let f = Number(start); f < Number(stop); f += Number(step)) {
    paint(f / 30);
    if (!process.stdout.write(sheet.data())) await once(process.stdout, 'drain');
  }
