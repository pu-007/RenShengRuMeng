import { once } from 'node:events';
import { readFileSync, writeFileSync } from 'node:fs';
import {
  c,
  sheet,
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
  within,
} from '../press.mjs';
import { oct } from '../year/autumn.mjs';

const pages = JSON.parse(readFileSync('v5/names.json'));
const brass = '#9b5d21',
  purple = '#684777',
  paper = '#fffbed';
const xs = [395, 960, 1525],
  colors = [red, blue, brass];
const center = (text, x, y, size, color = ink, face, limit = 1800) =>
  label(text, x, y, size, color, face, 'center', limit);
function heading(i, f) {
  const appear = ease(f, 0, 12);
  fade(appear, () => {
    label(i === 3 ? '社区梗' : '模型取名', 99, 136, 78, red);
    center(pages[i].title, 960, 145, 111);
    label(i === 3 ? '人间消息' : '公开型号 · 本片联想', 1820, 131, 50, blue, sans, 'right');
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
    const j = row === 0 && col === 0 ? 0 : row === 1 && col === 13 ? 1 : row === 1 && col === 17 ? 2 : -1;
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
      center('Gemini 4', 470, 905, 110, blue, roman);
    });
    for (const p of cells.filter((p) => p.j >= 0)) {
      const j = p.j;
      const u = ease(f, 1 + j * 3, 17 + j * 3);
      const k = ease(f, 91, 115);
      const y = mix(p.y, 331 + j * 247, u);
      const [name, cn] = pages[0].models[j];
      fade(u, () => {
        label(name, 1148, y + 14, 70, ink, roman, 'left', 543);
        center(cn, 1760, y + 24, 87, colors[j]);
        line(1148, y + 75, 1802, y + 75, colors[j], 3);
      });
      place(mix(p.x, 1023, u), y, (0.13 + 0.48 * u) * (1 - k), k * 0.5, () => {
        box(-142, -149, 302, 322, '#72562744');
        box(-151, -161, 302, 322, paper, 0, ink, 6);
        box(-138, -148, 276, 296, null, 0, colors[j], 2);
        center(['H', 'C', 'Ne'][j], 0, 65, 190, colors[j], roman);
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
function verse(f) {
  const roll = ease(f, 305, 342);
  fade(1 - ease(f, 308, 328), () => heading(2, f - 214));
  for (const [j, [name, cn]] of pages[2].models.entries()) {
    const u = ease(f, 216 + j * 4, 231 + j * 4),
      y = 469 + j * 211;
    fade(u * (1 - ease(f, 306 + j * 3, 324 + j * 3)), () => {
      label(name, 251 + 38 * (1 - u), y - 43, 105, ink, roman, 'left', 1006);
      label(cn, 1697, y - 47, 95, colors[j], undefined, 'right');
    });
    // The line underneath each name bends continuously into one of the three orbits.
    const rx = 170 + j * 187,
      ry = 116 + j * 116;
    const points = [];
    for (let k = 0; k <= 144; k++) {
      const a = k / 144,
        theta = a * tau + Math.PI;
      const px = mix(223 + 1480 * a * u, 710 + rx * Math.cos(theta), roll);
      const py = mix(y, 585 + ry * Math.sin(theta), roll);
      points.push([px, py]);
    }
    fade(u, () => {
      c.beginPath();
      c.moveTo(...points[0]);
      for (const point of points.slice(1)) c.lineTo(...point);
      c.strokeStyle = colors[j];
      c.lineWidth = 4;
      c.stroke();
      if (f >= 234 + j * 4) star(...points[0], 16, colors[j]);
    });
  }
}
function body(x, y, rad, color, rotation) {
  place(x, y, rad, rotation, () => {
    const orb = oval(0, 0, 1, 1, paper, color, 0.09);
    within(orb, () => {
      oval(-0.85, 0.15, 0.96, 1.5, color);
      line(-1, -0.42, 1, -0.19, color, 0.08);
      line(-1, 0.15, 1, 0.38, color, 0.12);
    });
  });
}
function satellite(f) {
  place(
    1096 + 24 * Math.sin(f * 0.034),
    415 + 13 * Math.cos(f * 0.045),
    1,
    0.25 * Math.sin(f * 0.03),
    () => {
      for (const side of [-1, 1]) {
        box(51 * side - 29, -15, 58, 30, ink, 0, ink, 3);
        for (const x of [-12, 8]) line(51 * side + x, -13, 51 * side + x, 13, paper, 2);
        line(51 * side - 28, 0, 51 * side + 28, 0, paper, 2);
      }
      box(-24, -24, 48, 48, paper, 6, ink, 5);
      oval(0, 0, 12, 12, ink);
      shape('M-19 -52 Q0 -9 19 -52Z', paper, ink, 4);
      line(0, -38, 0, -58, ink, 4);
      oval(0, -59, 5, 5, red);
    },
  );
}
function orbits(f) {
  const time = f - 332;
  heading(3, time + 12);
  fade(ease(f, 323, 341), () => {
    for (let i = 0; i < 66; i++) {
      const a = i * 8.5 + f * 0.23;
      const x = 187 + (a % 536),
        y = 851 - (x - 187) * 0.82 + 31 * Math.sin(i * 73);
      place(x, y, 0.5 + (i % 7) * 0.16, i + time * 0.018, () =>
        shape('M-8 4 L-7 -6 L1 -9 L9 -5 L6 4 L0 9Z', i % 3 ? purple : paper, purple, 2.2),
      );
    }
    for (const [i, speed] of [0.043, 0.043, 0.022, 0.012].entries()) {
      const j = Math.max(0, i - 1),
        a = [0, Math.PI, 0.68, 3.18][i] + time * speed;
      const x = 710 + (170 + j * 187) * Math.cos(a),
        y = 585 + (116 + j * 116) * Math.sin(a);
      const col = colors[j];
      if (i === 2)
        place(x, y, 1, a, () => {
          oval(0, 0, 44, 44, paper, blue);
          star(0, 0, 34, blue);
        });
      else if (i === 1)
        place(x, y, 1, a, () => {
          oval(0, 0, 40, 40, paper, red);
          for (let n = 0; n < 12; n++) place(0, 0, 1, (n * tau) / 12, () => line(0, -10, 0, -30, red, 7));
        });
      else body(x, y, i === 3 ? 41 : 38, col, time * 0.069);
    }
    center('自转', 710, 606, 61, red);
    satellite(time);
    const legend = [
      ['GPT、Claude', '自转', red],
      ['Gemini', '公转', blue],
      ['DeepSeek', '外轨', brass],
      ['Grok', '观测卫星', ink],
      ['千问', '小行星带', purple],
    ];
    for (const [i, [name, action, col]] of legend.entries()) {
      const y = 307 + 139 * i;
      line(1310, y + 29, 1820, y + 29, col, 2);
      label(name, 1310, y, 66, col, sans, 'left', i === 0 ? 335 : 223);
      label(action, 1820, y, 65, ink, undefined, 'right');
    }
    label(pages[3].credit, 1817, 1011, 51, blue, sans, 'right');
  });
}
function frame(f) {
  c.save();
  c.fillStyle = '#fff';
  c.fillRect(0, 0, 1920, 1080);
  c.lineJoin = 'round';
  c.lineCap = 'round';
  const wipe = ease(f, 464, 476);
  if (wipe < 1)
    place(-1920 * wipe, 0, 1, 0, () => {
      if (f < 242) field(f);
      if (f <= 108) elements(f);
      if (f >= 102 && f < 243) sky(f);
      if (f >= 215) verse(f);
      if (f >= 320) orbits(f);
    });
  if (wipe > 0)
    place(1920 * (1 - wipe) + 960, 540, 1 + 0.036 * ease(f / 30, 0, 22), 0, () => {
      c.translate(-960, -540);
      within(box(0, 0, 1920, 1080, '#fff'), () => oct(f / 30));
    });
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
const [start, end, ...stills] = process.argv.slice(2);
if (start === 'stills')
  for (const f of [end, ...stills]) {
    frame(Number(f));
    writeFileSync('out/v5/test-' + f + '.jpg', sheet.toBuffer('image/jpeg', 91));
  }
else
  for (let f = +start; f < +end; f++) {
    frame(f);
    if (!process.stdout.write(sheet.data())) await once(process.stdout, 'drain');
  }
