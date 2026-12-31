import { readFileSync } from 'node:fs';
import {
  ink,
  blue,
  red,
  sans,
  roman,
  mix,
  ease,
  line,
  oval,
  place,
  fade,
  label,
  right,
  shape,
  hatch,
  burst,
} from '../v8/page.mjs';

const pages = JSON.parse(readFileSync('v5/names.json'));
const brass = '#9b5d21',
  paper = '#fffbed';
const xs = [395, 960, 1525],
  colors = [red, blue, brass];
const center = (text, x, y, size, color = ink, face, limit = 1800) =>
  label(text, x, y, size, color, face, 'center', limit);
function heading(i, opacity) {
  place(80, 0, 1760 / 1920, 0, () => {
    label('模型取名', 99, 136, 78, red);
    fade(opacity, () => center(pages[i].title, 960, 145, 111));
    label('公开型号 · 本片联想', 1820, 131, 50, blue, sans, 'right');
    line(100, 178, 1820, 178, ink, 7);
    line(100, 191, 1820, 191, ink, 2);
  });
}
function star(x, y, size, color, angle = 0) {
  place(x, y, size, angle, () =>
    shape('M0 -1.2 Q.12 -.1 1 0 Q.1 .12 0 1.2 Q-.12 .1 -1 0 Q-.1 -.12 0 -1.2Z', color, null),
  );
}
const stars = [
  [0, -101],
  [84, -55],
  [120, 17],
  [40, 40],
  [6, 114],
  [-87, 38],
  [-112, -34],
];
function medallion(i, f) {
  oval(9, 13, 165, 165, '#40231024');
  oval(0, 0, 165, 165, paper, colors[i], 3);
  oval(0, 0, 174, 174, null, colors[i], 1.6);
  if (i === 0) {
    place(0, 0, 1, f * 0.003, () => burst(0, 0, 92, 160, 32, red));
    const disc = oval(0, 0, 82, 82, '#ffd070', red, 5);
    hatch(disc, -85, -85, 180, 170, red, 10, -0.32, 2);
  } else if (i === 1) {
    place(0, 0, 1, -0.32 + 0.14 * Math.sin(f * 0.036), () => {
      const moon = shape('M28 -112 A116 116 0 1 0 28 112 Q-117 0 28 -112Z', blue, blue, 5);
      hatch(moon, -126, -117, 170, 234, paper, 10, 0.4, 2);
      star(53, -14, 33, brass);
      star(94, 30, 13, blue);
    });
  } else {
    place(0, 0, 1, (f - 112) * 0.003, () => {
      for (const [j, [sx, sy]] of stars.entries()) {
        if (j) line(...stars[j - 1], sx, sy, brass, 4);
        star(sx, sy, 23, colors[j % 3]);
      }
    });
  }
}

// f = 0 at the first pluck of the pen, f5808 in the chapter.
// The 118 points inherit the V9 grid's column, phase and parallax.
function dust(f) {
  let i = 0;
  for (let row = 0; row < 9; row++)
    for (let col = 0; col < 18; col++) {
      if (row === 0 && col > 0 && col < 17) continue;
      if ((row === 1 || row === 2) && col > 1 && col < 12) continue;
      if ((row === 5 || row === 6) && col === 2) continue;
      if (row >= 7 && (col < 2 || col > 16)) continue;
      const layer = (i * 13) % 7;
      const group = Math.floor(col / 6);
      const angle = i * 2.39996 + 0.21 + (82 + f) * 0.00085 * (1 + layer / 3);
      const x = xs[group] + (190 + 12 * layer) * Math.cos(angle);
      const y = 450 + (155 + 9 * layer) * Math.sin(angle);
      const land = ease(f, -38 + layer, 2 + layer);
      const dx = mix(x, 288 + (x - 130) * 0.812, land);
      const dy = mix(y, 430 + (i % 3) * 193.4, land) - 45 * Math.sin(Math.PI * land);
      fade(1 - ease(f, 4 + layer, 17 + layer), () =>
        star(dx, dy, (5 + layer) * (1 - 0.47 * land), colors[group], 0.4 * (1 - land)),
      );
      i++;
    }
  if (i !== 118) throw Error('lost a cell');
}
export function breath(f) {
  const stride = 1760 / 1920;
  dust(f);
  fade(1 - ease(f, -18, -6), () => {
    for (const [i, [name, han, date]] of pages[1].models.entries()) {
      center(name, xs[i], 756, 81, ink, roman, 535);
      center(han, xs[i], 864, 93, colors[i]);
      center(date.replace('/', '.'), xs[i], 952, 50, blue, sans);
    }
    label('OpenAI', 109, 952, 45, blue, roman);
  });
  if (f < 0) heading(1, 1 - ease(f, -9, 0));
  else heading(2, ease(f, 0, 9));
  for (const [i, x] of xs.entries()) {
    const y = (469 + i * 211) * stride;
    const travel = ease(f, -34 + i * 1.5, 0 + i * 2);
    const dx = mix(x, 80 + 223 * stride, travel);
    const dy = mix(450, y, travel) - 67 * Math.sin(Math.PI * travel);
    const radius = 1 - 0.86 * travel;
    fade(1 - ease(travel, 0.55, 1), () => place(dx, dy, radius, 0, () => medallion(i, 110 + f)));
    fade(ease(travel, 0.41, 0.95), () => star(dx, dy, mix(46, 16 * stride, travel), colors[i]));
    const stroke = ease(f, i * 2, 24 + i * 4);
    const [name, han] = pages[2].models[i];
    place(80, 0, stride, 0, () => {
      const yy = 469 + i * 211;
      if (stroke > 0) line(223, yy, 223 + 1480 * stroke, yy, colors[i], 4);
      fade(ease(f, 2 + i * 3, 14 + i * 3), () => {
        label(name, 251, yy - 43, 105, ink, roman, 'left', 1006);
        right(han, 1697, yy - 47, 95, colors[i]);
      });
      fade(Math.sin(Math.PI * stroke), () => star(223 + 1480 * stroke, yy, 13, colors[i]));
    });
  }
}
