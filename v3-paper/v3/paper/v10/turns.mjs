import { createCanvas, loadImage } from '@napi-rs/canvas';
import {
  c,
  box,
  line,
  oval,
  ease,
  fade,
  place,
  within,
  ink,
  red,
  blue,
  paper,
  mid,
  mix,
  mouse,
  film,
  card,
  shape,
} from '../v8/page.mjs';
import { tea, queue } from '../v8/spring.mjs';
import { double, filmPage } from './film.mjs';

// The old four columns are re-set from this year's three February plates.
// Keep the live headline and the credit on their own unbroken register.
const spread = createCanvas(1920, 1080);
const orbit = await loadImage('out/v8/work/orbit.png');
function printSpread(f) {
  const pull = ease(f, 1139, 1167);
  within(box(0, 188, 1920, 710, null), () => {
    box(0, 188, 1920, 710, '#fff');
    const height = 708 * pull * 0.49;
    const width = 1716 * 0.5;
    if (height > 0) {
      for (const [i, draw] of [tea, filmPage].entries()) {
        const x = 102 + i * width;
        within(box(x, 190, width, height, null), () => {
          place(x, 190 + height - 402, width / 1920, 0, () => draw(i ? 105 : 192));
        });
      }
      line(103, 190 + height, 1817, 190 + height, ink, 4);
    }
    const scale = 1 - 0.513 * pull;
    place(960, 888, scale, 0, () => {
      c.translate(-924 - 36 * (1 - pull), -888);
      within(box(0, 193, 1920, 702, null), () => double(f - 1008));
    });
    if (pull > 0) line(960, 191, 960, 190 + height, ink, 3 * pull);
  });
  const stamp = ease(f, 1151, 1168);
  const impact = Math.sin(Math.PI * ease(f, 1168, 1175));
  fade(stamp, () =>
    place(
      960,
      536 - 136 * (1 - stamp),
      1.86 + 0.88 * (1 - stamp) - 0.1 * impact,
      -0.08 + 0.17 * (1 - stamp),
      () => {
        box(-57, -55, 114, 110, paper, 9, red, 5);
        box(-49, -47, 98, 94, null, 6, red, 2);
        [...'二月付印'].forEach((char, i) =>
          mid(char, -21 + (i % 2) * 42, -7 + Math.floor(i / 2) * 43, 39, red),
        );
      },
    ),
  );
}
export function fold(f) {
  if (f < 1200) double(f - 1008);
  if (f < 1139) return;
  printSpread(Math.min(f, 1176));
  const g = spread.getContext('2d');
  g.drawImage(c.canvas, 0, 0);
  const u = ease(f, 1171, 1234);
  const distance = 1004 * u;
  // Pull from the middle seam; expose the queue behind the paper at f1200.
  // Only the active date and source occupy the masthead and footer.
  if (f >= 1200) {
    box(0, 0, 1920, 1080, '#fff');
    queue(f - 1200);
  }
  within(box(0, 188, 1920, 711, null), () => {
    if (f < 1200) {
      box(0, 188, 1920, 711, '#fff');
      within(box(0, 485, 1920, 404, null), () => queue(0));
    }
    for (const side of [-1, 1]) {
      const edge = 960 + side * distance;
      const x = side < 0 ? 0 : 960;
      c.drawImage(spread, x, 188, 960, 711, x + side * distance, 188, 960, 711);
      const w = 60 * Math.sin(u * Math.PI);
      if (w > 0)
        place(edge, 0, 1, 0, () => {
          c.scale(side, 1);
          const curl = c.createLinearGradient(-w, 0, w, 0);
          for (const [k, col] of [
            [0, '#40220500'],
            [0.46, '#40220560'],
            [0.5, '#a88a5d'],
            [0.68, '#fff5db'],
            [1, '#d6b98300'],
          ])
            curl.addColorStop(k, col);
          box(-w, 188, 2 * w, 711, curl);
        });
      const reach = ease(f, 1155, 1172);
      fade(reach * (1 - ease(f, 1201, 1219)), () =>
        mouse(
          edge + side * (99 + 418 * (1 - reach)),
          542 - 120 * Math.sin(reach * Math.PI),
          'background',
          f,
          107,
          side > 0 ? 0 : 1.45,
        ),
      );
    }
  });
}

export function ribbon(f) {
  const u = ease(f, 3795, 3838);
  const left = 1041 + 924 * u;
  const top = 619 - 83 * u;
  within(box(left, top - 87, 787, 347, null), () => film((f - 3660) / 30, left - 41, top, 1465, 0.77));
  fade(Math.sin(u * Math.PI), () => mouse(left, top + 21, 'background', f, 100));
}
export function mapEnd() {
  c.drawImage(orbit, 0, 0);
}
// A single printed feature on each side of the cut shares a tangent.
// Coordinates are on the 1920 x 1080 paper, never in the date or credit bands.
export const links = [
  [480, 25, 23, 'straw', [1590, 670], [80, 540], -4],
  [1740, 22, 21, 'ticket', [1256, 489], [421, 610], -120],
  [2280, 23, 26, 'proof', [1529, 655], [268, 761], 119],
  [2760, 24, 25, 'dial', [467, 561], [442, 712], 76],
  [3240, 29, 18, 'sun', [1154, 721], [584, 552], -172],
  [4500, 22, 23, 'rule', [1399, 591], [1206, 702], -56],
  [6068, 15, 23, 'mail', [1104, 423], [336, 565], 84],
  [6248, 25, 29, 'window', [336, 565], [1350, 474], -133],
  [6578, 23, 25, 'choice', [860, 792], [912, 791], -43],
];
export function relay(f) {
  for (const [edge, pre, post, kind, a, b, lift] of links) {
    const t = f - edge;
    if (t < -pre || t >= post) continue;
    const u = ease(t, -pre, post);
    const wave = Math.sin(Math.PI * u);
    let x = mix(a[0], b[0], u),
      y = mix(a[1], b[1], u) - lift * wave;
    if (kind === 'proof') {
      const sweep = ease(t, -13, post - 6);
      x = mix(a[0], b[0], sweep);
      y = mix(a[1], b[1], sweep) - lift * Math.sin(Math.PI * sweep);
    }
    const early = ['sun', 'mail', 'choice', 'window', 'ticket'].includes(kind);
    const alpha = ease(t, -pre, -pre + 8) * (1 - ease(t, early ? 1 : post - 11, early ? 10 : post));
    fade(alpha, () => {
      place(x, y, kind === 'proof' ? 0.6 : 1, -0.17 * wave, () => {
        switch (kind) {
          case 'straw':
            place(0, 0, 1, -1.28 * u, () => {
              line(-78, 0, 78, 0, ink, 22);
              line(-78, 0, 78, 0, red, 14);
            });
            break;
          case 'ticket':
            box(-90 * u, -14 - 33 * u, 180 * u, 28 + 66 * u, paper, 6, red, 5);
            oval(0, 0, 14, 14, red);
            break;
          case 'dial':
            oval(0, 0, 61 * (1 - u) + 7, 61 * (1 - u) + 7, paper, blue, 5);
            line(-71 * u, 12, 71 * u, 12, ink, 4);
            break;
          case 'sun':
            oval(0, 0, 24 + 26 * u, 24 + 26 * u, red);
            break;
          case 'rule':
            line(-147, 0, 37, 0, blue, 6);
            oval(34, 0, 9, 9, red);
            break;
          case 'choice':
            oval(0, 0, 22 - 11 * u, 22 - 11 * u, paper, ink, 4);
            break;
          default: {
            const envelope = kind === 'mail' || kind === 'window';
            const width = kind === 'window' ? 115 + 153 * u : 116;
            card(-width, -64, 2 * width, 128);
            if (envelope) shape('M-110 -53 L0 10 L110 -53', null, ink, 4);
            else for (const yy of [-27, 0, 27]) line(-83, yy, 74, yy, blue, 5);
          }
        }
      });
      const aim = kind === 'straw' ? -1.59 * (1 - ease(t, 0, 7)) : kind === 'proof' ? -1.24 : 0;
      mouse(x + 38, Math.min(y + 30, 808), t < 0 ? 'background' : 'pointer', f, 99, aim);
    });
  }
}
