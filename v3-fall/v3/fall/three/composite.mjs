// Action time only. Both cuts share identical frames [70,123).
import { loadImage } from '@napi-rs/canvas';
import { readFileSync, mkdirSync, writeFileSync, renameSync } from 'node:fs';
import {
  g,
  film,
  layer,
  W,
  H,
  box,
  oval,
  light,
  seed,
  grain,
  ease,
  text,
  opacity,
  local,
  shade,
} from '../ink.mjs';
const motion = JSON.parse(readFileSync('out/motion.json'));
const paper = grain();
const words = process.env.WORDS_DIR ?? '../../../../v3-words/v3/words/out';
const subjects = [
  ['GPT-6 Astra', 'OpenClaw', 'Codex', '千问免单', 'Claude Opus 5.6', 'Skydive', 'Seedance 2.0'],
  ['BSD 猜想', '手稿', '预印本', '形式化检查', '三维复原', '虹桥', '汴河'],
  ['取消订阅', '版权', '我们该学什么？', '交回任务', '知识属于谁？', '技术平权', '补偿计划'],
];
const colors = ['#9cefe9', '#ffcf8a', '#c5ebff'];
const ink = '#06121e';
const filename = (f) => 'f' + String(f).padStart(3, '0') + '.png';
const rnd = seed(137);
const motes = Array.from({ length: 186 }, () => [rnd(), rnd(), rnd(), rnd()]);

// The back ranks arc around the silhouette, the near ranks pass below the desk.
function tide(f) {
  const rush = ease(f, 18, 88),
    shock = ease(f, 87, 101);
  const fade = 1 - ease(f, 96, 103),
    [hx, hy] = motion[f].head;
  const rear = layer(() => {
    for (let j = 0; j < 7; j++) {
      const sign = j % 2 === 0 ? -1 : 1;
      for (let i = 0; i < 7; i++) {
        const group = (i + 2 * j) % 3;
        const d = (i / 7 + j * 0.21 + f * 0.0021 + (0.36 + 0.042 * j) * rush + 0.23 * shock) % 1;
        const angle = d * (2.43 + j * 0.107);
        const x = 1450 + Math.cos(angle) * d * 535 - 580 * d + 211 * Math.sin(j * 1.8) * d;
        const y = 322 + sign * (0.75 + 0.17 * j) * Math.sin(angle) * 364 * d ** 0.54 + (j - 2) * 16;
        const alpha = Math.sin(d * Math.PI) * (0.23 + 0.48 * rush) * fade * ease(f, j * 2, 39 + j * 3);
        const size = 18 + 61 * d * d;
        opacity(alpha, () =>
          local(x, y, sign * (angle * 6 - 3), () => {
            text(subjects[group][(j + i) % 7], 2, 3, size, ink);
            text(subjects[group][(j + i) % 7], 0, 0, size, colors[group]);
          }),
        );
      }
    }
    // Preserve both 01:37 readouts, face, shoulder and contact patch throughout focus loss.
    g.globalCompositeOperation = 'destination-out';
    for (const [x, y, r] of [
      [hx + 44, hy, 278],
      [...motion[f].shoulder, 250],
      [...motion[f].hand, 208],
      [...motion[f].seat, 225],
      [...motion[f].knee, 176],
      [425, 279, 258],
      [1480, 255, 141],
      [426, 531, 260],
    ]) {
      const mask = g.createRadialGradient(x, y, r * 0.68, x, y, r);
      mask.addColorStop(0, 'black');
      mask.addColorStop(1, 'transparent');
      box(x - r, y - r, r * 2, r * 2, mask);
    }
  });
  g.drawImage(rear, 0, 0);
  // Large foreground types pass around the lower and upper edges of the lens.
  for (let i = 0; i < 11; i++) {
    const d = (i / 11 + f * 0.0026 + 0.52 * rush + 0.21 * shock) % 1;
    const lower = i % 3 !== 0;
    const x = 1574 + 418 * Math.sin(d * 4.6) - d * d * 1890;
    const y = 421 + (lower ? 1 : -1) * (140 + 451 * Math.sin(2.08 * d)) + (i % 4) * 39;
    const size = 24 + 163 * d ** 2;
    const alpha =
      (0.19 + 0.67 * rush) *
      fade *
      ease(f, 7, 58) *
      Math.sin(Math.PI * d) *
      (lower ? 0.15 + 0.85 * ease(Math.abs(x - 1060), 112, 424) : 1);
    opacity(alpha, () =>
      local(x, y, lower ? 19 - 34 * d : -16 + 28 * d, () => {
        text(subjects[i % 3][i % 7], 3, 5, size, ink);
        text(subjects[i % 3][i % 7], 0, 0, size, colors[i % 3]);
      }),
    );
  }
  for (const [a, b, c, r] of motes) {
    const d = (a + 0.002 * f + 0.54 * rush + 0.28 * shock) % 1;
    const x = 1449 - (b * 1.5 - 0.32) * d * 1310,
      y = 318 + (c * 2 - 1) * d * 962;
    const clear = ease(Math.hypot(x - hx, y - hy), 171, 275);
    opacity(clear * fade * Math.sin(d * Math.PI) * (0.31 + rush * 0.68), () =>
      local(x, y, (Math.atan2(y - 318, x - 1449) * 180) / Math.PI, () =>
        box(0, 0, 1 + r * 3 + shock * 37, r * 2 + 1, c > 0.58 ? '#9ee9fe' : '#ffd698'),
      ),
    );
  }
}
// At action 70 the original outgoing type has reached (439,561).
// Expand the same glyphs so the cold start and the long take share one title.
const title = await loadImage(words + '/carry-70.png');
function conundrum(f) {
  const boom = ease(f, 77, 88),
    scatter = ease(f, 89, 103);
  if (f >= 70)
    opacity(1 - ease(f, 95, 103), () =>
      local(
        439 - 38 * boom - 29 * scatter,
        561 + scatter * 31,
        0,
        () => {
          g.drawImage(title, -439, -561);
        },
        1 + 0.89 * boom + 0.044 * scatter,
      ),
    );
  const blast = ease(f, 86, 88) * (1 - ease(f, 88, 97));
  if (blast > 0) {
    const r = 236 + ease(f, 85, 97) * 703;
    opacity(blast, () => {
      oval(406, 548, r, r * 0.65, null, '#ffc68759', 3);
      box(0, 0, W, H, light(406, 548, 811, '#ff9c3d4f'));
      box(0, 0, W, H, light(1457, 328, 944, '#c3edff6b'));
    });
  }
}

// Settle onto the neighbouring section's exact first plate. The travelling line
// is a feathered screen of short engraved marks, anchored in the paper grain.
let press;
async function transfer(f) {
  if (f < 207) return;
  press ??= await loadImage('out/press.png');
  if (f >= 238) {
    g.drawImage(press, 0, 0);
    return;
  }
  const u = ease(f, 207, 238),
    center = 2250 - u * 2840;
  const wipe = layer(() => {
    g.drawImage(press, 0, 0);
    g.globalCompositeOperation = 'destination-in';
    box(
      0,
      0,
      W,
      H,
      shade(center - 61, 86, center + 103, 166, '#ffffff00', '#ffffff0a', '#fffffffb', '#ffffffff'),
    );
  });
  g.drawImage(wipe, 0, 0);
  const random = seed(137);
  for (let i = 0; i < 510; i++) {
    const y = random() * 1080,
      x = center - (y - 86) * 0.49 + (random() - 0.5) * 196 + 58;
    opacity(0.16 * Math.sin(u * Math.PI), () =>
      local(x, y, -32, () =>
        box(0, 0, 13 + random() * 92, 1.6, random() > 0.57 ? '#efcf92' : '#0c2233'),
      ),
    );
  }
}

async function render(f, source, dest) {
  const input = await loadImage('out/' + source + '/' + filename(f));
  g.drawImage(input, 0, 0);
  const double = ease(f, 57, 83) * (1 - ease(f, 91, 105));
  if (double > 0) opacity(0.118 * double, () => g.drawImage(input, -28 * double, 13 * double));
  // Amber practical in the shade, cooler spill on the window and desk.
  box(0, 0, W, H, light(1727, 215, 366, '#ffab471f'));
  box(0, 0, W, H, light(1402, 344, 491, '#9aedfc13'));
  const vignette = g.createRadialGradient(995, 501, 441, 995, 501, 1161);
  vignette.addColorStop(0, '#030d1600');
  vignette.addColorStop(1, '#020b1877');
  box(0, 0, W, H, vignette);
  if (f < 104) {
    tide(f);
    if (f < 70) g.drawImage(await loadImage(words + '/carry-' + f + '.png'), 0, 0);
    conundrum(f);
    const x = 1449 + 19 * ease(f, 0, 72),
      y = 318 + 9 * ease(f, 0, 85);
    opacity(1 - ease(f, 89, 103), () => {
      box(0, 0, W, H, light(x, y, 98, '#ffbe5696'));
      oval(x, y, 16 - 8 * ease(f, 0, 21), 16 - 8 * ease(f, 0, 21), '#fff7cf');
      oval(x, y, 23, 23, null, '#ffc568ad', 2);
    });
  }
  opacity(0.67, () => g.drawImage(paper, 0, 0));
  await transfer(f);
  const target = 'out/' + dest + '/' + filename(f);
  writeFileSync(target + '.part', film.toBuffer('image/png'));
  renameSync(target + '.part', target);
}
const [source, dest, ...frames] = process.argv.slice(2);
mkdirSync('out/' + dest, { recursive: true });
for (const f of frames) await render(Number(f), source, dest);
