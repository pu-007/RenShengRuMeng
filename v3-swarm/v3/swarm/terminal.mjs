import {
  ctx,
  ink,
  red,
  blue,
  paper,
  light,
  tau,
  sin,
  cos,
  mix,
  rand,
  ease,
  ramp,
  mono,
  roman,
  group,
  line,
  rect,
  oval,
  path,
  gradient,
  hatch,
  trace,
  text,
  pointer,
  pen,
} from './press.mjs';
import { typingHand } from './carving.mjs';

function die(t) {
  const made = ease(t, 23.38, 24.46);
  group(
    () => {
      for (let i = 0; i < 17; i++) {
        for (let r = 0; r < 4; r++)
          group(
            () => {
              const n = i - 8,
                x = n * 26;
              const d = 'M' + x + ' -244 v-92 l' + n * 20 + ' ' + -Math.abs(n * 20) + ' v-298';
              trace(
                d,
                ramp(t, 23.53 + 0.035 * Math.abs(n), 24.83),
                i % 3 ? blue : red,
                6,
                Math.abs(n) === 6 ? ink : null,
              );
              rect(x - 8, -279, 16, 76, '#b4762e', ink, 2, 4);
              oval(x + n * 20, -336 - Math.abs(n * 20), 7, 7, paper, ink, 3);
            },
            0,
            0,
            1,
            (r * tau) / 4,
          );
      }
      rect(-246, -246, 492, 492, '#182c2c', ink, 9, 34);
      rect(-210, -210, 420, 420, '#235664', light, 3, 13);
      for (let i = 0; i < 16; i++)
        for (let j = 0; j < 16; j++) {
          const x = -192 + i * 24,
            y = -192 + j * 24;
          const lit = Math.abs(i + j - (((t - 23.45) * 17) % 35)) < 2;
          rect(x, y, 20, 20, lit ? light : rand(i * 70 + j) > 0.62 ? '#51878a' : '#172f35');
        }
      for (let i = 0; i < 12; i++) {
        const x = -207 + i * 36;
        line(x, -210, x, -238, '#bd9b57', 3);
        line(-210, x, -238, x, '#bd9b57', 3);
      }
      oval(-225, -224, 8, 8, light);
    },
    960,
    540,
    0.57 + 0.43 * made,
    0,
    made,
  );
}
const bitmap = [
  '1000000000',
  '1100000000',
  '1110000000',
  '1111000000',
  '1111100000',
  '1111110000',
  '1111111000',
  '1111111100',
  '1111111110',
  '1111111111',
  '1111110000',
  '1110110000',
  '1100111000',
  '1000011000',
  '0000011100',
  '0000001100',
];
function pixels(t, x, y, unit, amount) {
  bitmap.forEach((row, j) =>
    [...row].forEach((bit, i) => {
      if (bit === '0') return;
      const p = ease(amount, rand(i * 39 + j) * 0.54, 0.62 + rand(i + j) * 0.38);
      if (p <= 0) return;
      rect(
        x + i * unit + (1 - p) * 224 * sin(i * j),
        y + j * unit + (1 - p) * 245 * cos(i * 66 + j),
        unit * 0.95 * p,
        unit * 0.95 * p,
        i + j === Math.floor(t * 12) % 27 ? '#ffae5b' : light,
      );
    }),
  );
}
export function circuit(t) {
  const pull = ease(t, 23, 23.89);
  const zoom = 1 + ease(t, 24.8, 26.36) * 2.55;
  group(
    () => {
      for (let i = -7; i <= 7; i++) {
        const y = 540 + i * 6;
        const v = 540 + i * (6 + 20 * pull);
        const bend = Math.abs(y - v);
        path(
          'M-30 ' +
            y +
            ' H341 L' +
            (341 + bend) +
            ' ' +
            v +
            ' H1488 L' +
            (1488 + bend) +
            ' ' +
            y +
            ' H2010',
          null,
          i === 0 ? red : blue,
          i ? 3 : 9,
        );
        const x = ((t - 23) * 814 + i * 117 + 1940) % 1940;
        const b = ramp(x, 341, 341 + bend + 0.01) - ramp(x, 1488, 1488 + bend + 0.01);
        oval(x, mix(y, v, b), 7, 7, light, red, 3);
      }
      die(t);
      const screen = ease(t, 25.03, 26.35);
      group(
        () => {
          rect(642, 336, 636, 408, '#0f3037');
          pixels(t, 920, 474, 8.5, ease(t, 25.08, 26.12));
        },
        0,
        0,
        1,
        0,
        screen,
      );
    },
    960 * (1 - zoom),
    540 * (1 - zoom),
    zoom,
  );
}
export const taps = [28.07, 28.43, 28.72, 29.12, 29.54, 29.92, 30.38];
const letters = '2026.01';
const keyIds = [4, 2, 4, 8, 12, 2, 3];
function keyboard(t) {
  const leave = ease(t, 30.62, 31.87);
  let index = keyIds[0],
    press = 0;
  taps.forEach((k, i) => {
    index = mix(index, keyIds[i], ease(t, k - 0.21, k - 0.06));
    press += ease(t, k - 0.1, k) * (1 - ease(t, k, k + 0.11));
  });
  const keyX = (i) => 296 + 98 * i;
  const base = path(
    'M319 744 H1597 L1778 955 L1756 993 H155 L138 955 Z',
    gradient(0, 742, 0, 982, [light, '#b09776', '#61492e']),
    ink,
    8,
  );
  hatch(base, [119, 948, 1660, 52], 6, 0.8, ink);
  line(155, 953, 1769, 953, ink, 6);
  ['QWERTYUIOP[]+-', '  0123456789. ', 'ASDFG     JKLM'].forEach((row, j) => {
    for (let i = 0; i < 14; i++) {
      const hit = j === 1 && i === Math.round(index);
      const w = 91 + j * 8,
        x = keyX(i) + (i - 6.5) * 8 * (j - 1),
        y = 758 + j * 61 + (hit ? press * 13 : 0);
      rect(x - w / 2, y, w, 59, '#64523d', ink, 3, 7);
      rect(x - w / 2 + 2, y - 5, w - 4, 45, hit && press > 0.22 ? red : light, ink, 3, 7);
      text(row[i], x, y + 29, 34, hit && press > 0.22 ? light : ink, 'center', mono);
    }
  });
  rect(707, 875, 512, 51, paper, ink, 4, 9);
  if (leave < 1)
    typingHand(keyX(index) + leave * 1460, 818 - 143 * sin(leave * Math.PI) - leave * 142, press);
}
export function office(t) {
  const pull = ease(t, 26.4, 27.94);
  const close = ease(t, 28.3, 29.78) * (1 - ease(t, 30, 31.82));
  const scale = mix(2.63, 1, pull) + close * 0.35;
  group(
    () => {
      for (let i = 0; i < 135; i++) {
        const x = 44 + rand(i) * 1787,
          y = 732 + rand(i + 75) * 295;
        line(x, y, x + rand(i + 8) * 205, y - 9, '#53351cd9', 1.4);
      }
      for (const d of ['M1408 512 C2040 648 1789 881 1446 805', 'M500 510 C-164 690 420 764 122 840']) {
        path(d, null, ink, 19);
        path(d, null, '#ae8c66', 4);
      }
      const pedestal = path(
        'M657 633 H1275 L1357 775 H574 Z',
        gradient(0, 630, 0, 775, [ink, '#80644b', paper]),
        ink,
        7,
      );
      hatch(pedestal, [581, 655, 764, 120]);
      const housing = rect(
        380,
        38,
        1160,
        658,
        gradient(0, 0, 0, 698, [light, '#e5c798', '#9b774e']),
        ink,
        9,
        61,
      );
      hatch(housing, [374, 612, 1176, 93], 5, -0.5, ink, 1.8);
      rect(405, 63, 1109, 592, paper, ink, 4, 51);
      rect(480, 91, 961, 531, gradient(0, 90, 0, 624, ['#463c2f', '#9e8058', '#fff3d3']), ink, 6, 69);
      for (let i = 0; i < 18; i++) {
        line(427, 174 + i * 19, 458, 174 + i * 19, ink, 6);
        line(1463, 174 + i * 19, 1495, 174 + i * 19, ink, 6);
      }
      const screen = rect(
        508,
        112,
        904,
        495,
        gradient(0, 102, 0, 640, ['#0f3037', '#164450', '#0e2730']),
        ink,
        8,
        60,
      );
      group(() => {
        ctx.clip(screen);
        for (let y = 110; y < 610; y += 7) line(487, y, 1419, y, '#121e2466', 2);
        const n = taps.filter((k) => k <= t).length;
        const x = mix(906, 675, ease(t, 26.91, 27.97));
        const y = mix(272, 301, ease(t, 26.91, 27.97));
        const unit = mix(11.5, 3.1, ease(t, 26.91, 27.97));
        if (t < 28.07) pixels(t, x, y, unit, 1);
        if (n) {
          text(letters.slice(0, n), 661, 381, 119, light, 'left', mono);
          if (t < 31.62) rect(665 + 71.42 * n, 397, 66, 12, light);
          else {
            const at = (s) => [
              1161 + 95 * ease(s, 31.62, 32.04) - 624 * ease(s, 32.06, 33.02),
              396 + 88 * ease(s, 31.62, 32.35) - 338 * ease(s, 32.43, 33.16),
            ];
            if (t > 32.06) rect(at(t)[0], 278, 1262 - at(t)[0], 134, '#5ac7c76b');
            pen(at, t, red, 65, (t - 32.03) * 4);
          }
        }
      });
      boltOn(1479, 585);
      keyboard(t);
    },
    960 - 960 * scale,
    540 - scale * (mix(359, 540, pull) + close * 87),
    scale,
  );
}
function boltOn(x, y) {
  oval(x, y, 19, 19, blue, ink, 4);
  oval(x, y, 9, 9, '#ffd264');
}

export function january(t) {
  const unfold = ease(t, 33.12, 34.15);
  const scale = mix(0.053, 1, unfold) + 0.04 * ease(t, 34.15, 38.3);
  group(
    () => {
      ctx.fillStyle = '#fbebc7';
      ctx.fillRect(0, 0, 1920, 1080);
      for (const y of [107, 122, 389, 400, 890, 969]) {
        const extent = ease(t, 33.33, 34.5);
        line(108, y, 108 + 1704 * extent, y, ink, y === 389 ? 10 : 3);
      }
      text('二〇二六', 128, 263, 73, ink);
      text('年度回顾', 128, 346, 53, blue);
      text('一 月', 969, 342, 224, ink, 'center');
      text('JAN.', 1783, 314, 132, red, 'right', roman, 'italic');
      line(552, 162, 552, 354, ink, 2);
      line(1416, 162, 1416, 354, ink, 2);
      const p = ease(t, 33.92, 34.78);
      const headline = '微信指数上出现 OpenClaw 的记录';
      text(headline.slice(0, Math.floor(p * headline.length)), 132, 562, 101, ink);
      const redline = ease(t, 34.68, 35.64);
      line(131, 603, 131 + 1549 * redline, 603, red, 6);
      group(
        () => {
          text('1 月 29 日', 142, 798, 67, ink);
          text('0', 679, 818, 167, blue, 'right', roman);
          line(791, 757, 1020, 757, ink, 6);
          path('M983 731 L1024 757 L983 783', null, ink, 6);
          text('1 月 30 日', 1085, 798, 64, ink);
          text('253 万', 1780, 801, 113, red, 'right');
          text('据《经济参考报》2026 年 3 月 17 日报道', 130, 948, 36, ink);
        },
        0,
        40 * (1 - p),
        1,
        0,
        p,
      );
      if (t >= 34.07) {
        const next = ease(t, 35.86, 36.91);
        const x = 131 + 1549 * redline - 77 * next;
        const y = 603 + 213 * next;
        pointer(
          x + 86 * sin(Math.PI * next) + 170 * ease(t, 36.96, 37.74),
          y,
          red,
          57,
          0,
          (t - 36.91) * 3,
        );
        const mark = ease(t, 36.96, 37.74);
        if (mark) line(1602, 823, 1602 + 170 * mark, 823, red, 4);
      }
    },
    mix(631, 0, unfold) - 960 * Math.max(0, scale - 1),
    mix(146, 0, unfold) - 540 * Math.max(0, scale - 1),
    scale,
    -0.17 * (1 - unfold),
  );
}
