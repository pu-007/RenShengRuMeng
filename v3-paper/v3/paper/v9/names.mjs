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
  box,
  place,
  fade,
  label,
  right,
  drag,
  title,
  head,
  shape,
  hatch,
  burst,
} from '../v8/page.mjs';

const pages = JSON.parse(readFileSync('v5/names.json'));
const brass = '#9b5d21',
  purple = '#684777',
  paper = '#fffbed';
const xs = [395, 960, 1525],
  colors = [red, blue, brass, purple];
pages[0].models.push(['Gemini Helium', '氦', '12/18']);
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
// Long-form periodic table. The two detached series occupy the two gaps in group 3.
const cells = [];
for (let row = 0; row < 9; row++)
  for (let col = 0; col < 18; col++) {
    if (row === 0 && col > 0 && col < 17) continue;
    if ((row === 1 || row === 2) && col > 1 && col < 12) continue;
    if ((row === 5 || row === 6) && col === 2) continue;
    if (row >= 7 && (col < 2 || col > 16)) continue;
    const j = [0, 31, 35, 17, 53].indexOf(row * 18 + col);

    cells.push({
      x: 130 + 42 * col,
      y: 307 + 42 * row + (row > 6 ? 24 : 0),
      j,
      row,
      col,
    });
  }
if (cells.length !== 118) throw Error('table');

const ar = cells.find((cell) => cell.j === 4);
const symbols = ['H', 'C', 'Ne', 'He', 'Ar'];
function argon(f) {
  const fold = ease(f, 146, 182);
  fade(1 - ease(f, 164, 182), () => {
    head(
      9,
      '9 月 30 日',
      '模型取名',
      'Google　／　Gemini 4 安全报告第 6 页　·　9 月 30 日、10 月 13 日官方公告',
    );
    title(f, '这个名字，在哪儿见过？', 103, 318, 107);
    label('Gemini 4 Argon', 886, 443, 100, ink, roman);
    label('Gemini 4 系列首款模型', 888, 530, 64, blue, sans, 'left', 606);
    label('9 月 30 日公布', 888, 644, 63, red);
    label('先给部分网络防御团队试用', 868, 732, 60, ink, undefined, 'left', 577);
    fade(ease(f, 64, 86), () => {
      label('10 月 13 日', 888, 852, 63, red);
      label('付费 API 开放', 1280, 852, 66, ink);
    });
  });
  const x = mix(421, ar.x, fold);
  const y = mix(617, ar.y, fold) - 9 * Math.sin(Math.PI * fold);
  const half = mix(227, 18, fold) * (0.85 + 0.15 * ease(f, 0, 18));
  const z = 1 - fold;
  place(x, y, 1, -0.065 * z, () => {
    const h = half * (1 + z * 0.09);
    const lift = 12 * z + 23 * Math.sin(Math.PI * fold);
    box(-half + lift, -h + lift * 1.3, 2 * half, 2 * h, '#57351839', 3);
    box(-half, -h, 2 * half, 2 * h, paper, 3, blue, 3 + z * 3);
    fade(1 - ease(fold, 0.53, 0.91), () => {
      box(-half + 11, -h + 11, 2 * half - 22, 2 * h - 22, null, 0, blue, 2);
      center('Argon', 0, -0.55 * h, half * 0.34, ink, roman);
      line(-half * 0.7, 0.34 * h, half * 0.7, 0.34 * h, red, 4);
      center('氩', 0, 0.84 * h, half * 0.47, red);
    });
    center('Ar', 0, half * (0.42 - z * 0.21), half * (1.23 - 0.1 * z), blue, roman);
  });
  drag(f, 133, 181, 311, 789, ar.x - 20, ar.y + 25, 12);
}
function legend(f) {
  fade(ease(f, -5, 7) * (1 - ease(f, 95, 106)), () => {
    for (const [i, [name, han, date]] of pages[0].models.entries()) {
      const y = 295 + i * 164;
      const col = colors[i];
      center(symbols[i], 1016, y + 29, 76, col, roman);
      label(name, 1102, y + 25, 66, ink, roman, 'left', 545);
      center(han, 1747, y + 26, 83, col);
      line(960, y + 63, 1806, y + 63, col, 3);
      center(date.replace('/', '.'), 1016, y - 41, 41, col, sans);
    }
    label('12 月 18 日，氦开始推送', 108, 771, 61, purple, undefined, 'left', 765);
    label('免费版按提问自动选用', 109, 862, 63, ink);
    line(100, 907, 1820, 907, ink, 3);
    label('Google　／　Gemini 应用与模型公告', 104, 958, 44, blue, sans);
  });
}
// Each column fans into the nearest of three elliptical rings. Front rows
// lift later and cast deeper shadows. Keep trajectories outside the header.
function grid(f) {
  for (const [i, { x, y, j, col, row }] of cells.entries()) {
    if (j === 4 && f < 0) continue;
    const enter = j === 4 ? 1 : ease(f, -18 + (17 - col) * 0.48, -1 + (17 - col) * 0.48);
    if (enter <= 0) continue;
    const layer = (i * 13) % 7;
    const fly = ease(f, 74 + layer * 2 + col * 0.52, 110 + layer * 2 + col * 0.45);
    const group = Math.floor(col / 6);
    const angle = i * 2.39996 + ease(f, 113, 139) * 0.21 + (f - 138) * 0.00085 * (1 + layer / 3);
    const px = xs[group] + (190 + 12 * layer) * Math.cos(angle);
    const py = 450 + (155 + 9 * layer) * Math.sin(angle);
    const lift = Math.sin(Math.PI * fly);
    const dx = mix(x, px, fly) + lift * 11 * (row - 4);
    const dy = mix(y, py, fly) - lift * (24 + 7 * layer) + (1 - enter) * 27;
    const tint = j === 4 ? blue : colors[j] || colors[group];
    const r = mix(18, 3 + layer * 0.7, fly);
    fade(enter * (1 - ease(dx, 897, 935) * (1 - ease(f, 106, 114))), () => {
      fade(1 - ease(fly, 0.38, 0.96), () =>
        place(dx, dy, 1, (fly * Math.PI) / 2, () => {
          const shadow = 1 + lift * (5 + layer);
          box(-r + shadow, -r + shadow * 1.5, r * 2, r * 2, '#482d2030');
          box(
            -r,
            -r,
            2 * r,
            2 * r,
            j < 0 ? '#f2dfb3' : paper,
            2,
            j < 0 ? '#836340' : tint,
            j < 0 ? 1.8 : 3,
          );
          if (j >= 0) center(symbols[j], 0, r * 0.42, r * 1.23, tint, roman);
        }),
      );
      fade(ease(fly, 0.4, 0.92), () => star(dx, dy, 5 + layer, tint, 0.4 * fly));
    });
  }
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

function sky(t) {
  fade(ease(t, -4, 6) * (1 - ease(t, 88, 104)), () => {
    for (const [i, [name, han, date]] of pages[1].models.entries()) {
      center(name, xs[i], 756, 81, ink, roman, 535);
      center(han, xs[i], 864, 93, colors[i]);
      center(date.replace('/', '.'), xs[i], 952, 50, blue, sans);
    }
    label('OpenAI', 109, 952, 45, blue, roman);
  });
  // Match the retained poetry plate's inset and rule baselines exactly.
  place(80, 0, 1760 / 1920, 0, () => {
    for (const [i, [name, han]] of pages[2].models.entries()) {
      const u = ease(t, 103 + i * 3, 119 + i * 3);
      const y = 469 + i * 211;
      fade(u, () => {
        line(223, y, 223 + 1480 * u, y, colors[i], 4);
        label(name, 251, y - 43, 105, ink, roman, 'left', 1006);
        right(han, 1697, y - 47, 95, colors[i]);
      });
    }
  });
  if (t < 104) heading(1, ease(t, -4, 6) * (1 - ease(t, 94, 104)));
  else heading(2, ease(t, 104, 113));
  for (const [i, x] of xs.entries()) {
    const enter = ease(t, -6, 13 + i * 2);
    const travel = ease(t, 86 + i * 2, 109 + i * 2);
    const y = ((469 + i * 211) * 1760) / 1920;
    const dx = mix(x, 80 + (223 * 1760) / 1920, travel);
    const dy = mix(450, y, travel) - 83 * Math.sin(travel * Math.PI);
    fade(enter * (1 - ease(travel, 0.42, 1)), () =>
      place(dx, dy, (0.28 + 0.72 * enter) * (1 - 0.87 * travel), 0, () => medallion(i, t)),
    );
    fade(ease(travel, 0.38, 0.95), () =>
      star(dx, dy, mix(54, (16 * 1760) / 1920, travel), colors[i]),
    );
  }
}
export function names(f) {
  const frame = f - 182;
  if (frame >= -18 && frame < 217) fade(1 - ease(frame, 196, 217), () => grid(frame));
  if (frame < 0) argon(f);
  if (frame >= 0 && frame < 110) {
    heading(0, ease(frame, -5, 5) * (1 - ease(frame, 99, 111)));
    legend(frame);
    drag(frame, 0, 24, ar.x - 20, ar.y + 25, ar.x + 20, ar.y - 81, 9);
  }
  if (frame >= 110) sky(frame - 110);
}
