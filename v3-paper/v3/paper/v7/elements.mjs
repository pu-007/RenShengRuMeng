import { readFileSync } from 'node:fs';
import {
  c,
  ink,
  blue,
  red,
  sans,
  roman,
  tau,
  mix,
  ease,
  line,
  oval,
  box,
  place,
  fade,
  label,
  finish,
  shape,
  hatch,
  pointer,
  burst,
} from '../press.mjs';

const pages = JSON.parse(readFileSync('v5/names.json'));
const brass = '#9b5d21',
  purple = '#684777',
  paper = '#fffbed';
const xs = [395, 960, 1525],
  colors = [red, blue, brass, purple];
pages[0].models.push(['Gemini Helium', '氦']);
const center = (text, x, y, size, color = ink, face, limit = 1800) =>
  label(text, x, y, size, color, face, 'center', limit);
function heading(i, f) {
  const appear = ease(f, 0, 12);
  fade(appear, () => {
    label('模型取名', 99, 136, 78, red);
    center(pages[i].title, 960, 145, 111);
    label('公开型号 · 本片联想', 1820, 131, 50, blue, sans, 'right');
    line(100, 178, 100 + 1720 * appear, 178, ink, 7);
    line(100, 191, 100 + 1720 * appear, 191, ink, 2);
  });
}
function star(x, y, size, color, angle = 0) {
  place(x, y, size, angle, () =>
    shape('M0 -1.2 Q.12 -.1 1 0 Q.1 .12 0 1.2 Q-.12 .1 -1 0 Q-.1 -.12 0 -1.2Z', color, null),
  );
}
function skyLabels(f) {
  pages[1].models.forEach(([name, cn], j) => {
    const u = ease(f, 8 + 3 * j, 17 + 3 * j);
    fade(u, () =>
      place(xs[j], 22 * (1 - u), 1, 0, () => {
        center(name, 0, 792, 81, ink, roman, 545);
        center(cn, 0, 945, 112, colors[j]);
      }),
    );
  });
}
// Long-form periodic table. The two detached series occupy the two gaps in group 3.
const cells = [];
for (let row = 0; row < 9; row++)
  for (let col = 0; col < 18; col++) {
    if (row === 0 && col > 0 && col < 17) continue;
    if ((row === 1 || row === 2) && col > 1 && col < 12) continue;
    if ((row === 5 || row === 6) && col === 2) continue;
    if (row >= 7 && (col < 2 || col > 16)) continue;
    const j = [0, 31, 35, 17].indexOf(row * 18 + col);
    const i = cells.length;
    cells.push({
      x: 116 + 42 * col,
      y: 360 + 42 * row + (row > 6 ? 24 : 0),
      j,
      starX: 150 + ((i * 631) % 1620),
      starY: 246 + ((i * 401) % 415),
    });
  }
if (cells.length !== 118) throw Error('table');
function field(f) {
  const land = ease(f, 201, 237);
  for (const [i, p] of cells.entries()) {
    const fly = ease(f, 91 + (i % 9), 120 + (i % 11));
    const x = mix(mix(p.x, p.starX, fly), 260 + (i % 39) * 35, land);
    const y =
      mix(mix(p.y, p.starY, fly), 477 + Math.floor(i / 40) * 212, land) -
      Math.sin(fly * Math.PI) * (42 + (i % 7) * 13) -
      Math.sin(land * Math.PI) * 76;
    fade(ease(f, 0, 12) * (1 - ease(f, 222, 241)), () => {
      if (fly < 1)
        place(x, y, 1 - fly, fly * 2.7, () =>
          box(-17, -17, 34, 34, p.j < 0 ? '#ead7a6' : colors[p.j], 0, blue, 1.8),
        );
      if (fly > 0)
        star(x, y, (4 + (i % 9)) * fly * (1 + 0.21 * Math.sin(i + f * 0.12)), i % 2 ? brass : blue);
    });
  }
}
function elements(f) {
  fade(1 - ease(f, 92, 109), () => {
    heading(0, f);
    fade(ease(f, 12, 26), () => {
      for (const cell of cells.filter((cell) => cell.j >= 0)) {
        const { x, y, j } = cell;
        oval(x, y, 26, 26, null, colors[j], 4);
      }
      label('12 月 18 日　氦发布', 103, 824, 73, purple, sans);
      label('免费版按提问自动选用', 103, 924, 65, ink, undefined, 'left', 760);
      label('Gemini 应用　／　据 Google 公告', 103, 1002, 43, blue, sans);
      const pulse = ease(f, 22, 41) - ease(f, 52, 76);
      oval(830, 360, 23 + 15 * pulse, 23 + 15 * pulse, null, purple, 4);
    });
    for (const p of cells.filter((p) => p.j >= 0)) {
      const j = p.j;
      const u = ease(f, 1 + j * 3, 17 + j * 3);
      const k = ease(f, 91, 115);
      const y = mix(p.y, 305 + j * 200, u);
      const [name, cn] = pages[0].models[j];
      // Keep the type on its own baseline while the metal sorts fly out.
      const baseline = 305 + j * 200;
      fade(ease(u, 0.58, 1), () => {
        label(name, 1148, baseline + 14, 70, ink, roman, 'left', 543);
        center(cn, 1760, baseline + 24, 87, colors[j]);
        line(1148, baseline + 75, 1802, baseline + 75, colors[j], 3);
      });
      place(mix(p.x, 1023, u), y, (0.13 + 0.39 * u) * (1 - k), k * 0.5, () => {
        box(-142, -149, 302, 322, '#72562744');
        box(-151, -161, 302, 322, paper, 0, ink, 6);
        box(-138, -148, 276, 296, null, 0, colors[j], 2);
        center(['H', 'C', 'Ne', 'He'][j], 0, 65, 190, colors[j], roman);
        line(-80, 104, 80, 104, colors[j], 5);
      });
    }
  });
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
function sky(f) {
  const ending = ease(f, 201, 222);
  fade(1 - ending, () => {
    heading(1, f - 103);
    skyLabels(f - 104);
  });
  for (const [i, x] of xs.entries()) {
    const arrive = ease(f, 101 + i * 2, 121 + i * 2);
    const u = ease(f, 201 + i * 3, 226 + i * 4);
    place(mix(x, 225, u), mix(467, 469 + 211 * i, u), arrive * (1 - 0.84 * u), 0, () => {
      fade(1 - u, () => {
        oval(0, 0, 165, 165, paper, colors[i], 3);
        oval(0, 0, 174, 174, null, colors[i], 1.6);
        if (i === 0) {
          place(0, 0, 1, f * 0.008, () => burst(0, 0, 92, 160, 58, red));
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
              star(sx, sy, 23 + 6 * Math.sin(j + f * 0.13), colors[j % 3]);
            }
          });
        }
      });
      star(0, 0, 100 * u, colors[i]);
    });
  }
}
export function elementsPage(f) {
  c.save();
  c.fillStyle = '#fff';
  c.fillRect(0, 0, 1920, 1080);
  c.lineJoin = 'round';
  c.lineCap = 'round';
  field(f);
  if (f <= 108) elements(f);
  if (f >= 102) sky(f);
  finish();
  if (f < 32)
    for (let j = 0; j < 7; j++) {
      const a = (tau * j) / 7,
        u = ease(f, 0, 31.5);
      fade(1 - u, () =>
        pointer(
          960 + (151 + 1199 * u) * Math.cos(a),
          540 + (118 + 610 * u) * Math.sin(a),
          [ink, red, blue][j % 3],
          a - 0.68,
        ),
      );
    }
  c.restore();
}
