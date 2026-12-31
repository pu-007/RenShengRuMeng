import {
  g,
  layer,
  local,
  opacity,
  oval,
  box,
  path,
  line,
  shade,
  light,
  text,
  grain,
  seed,
  ice,
  black,
  ease,
} from './ink.mjs';
import { actor, chair } from './actor.mjs';

function room() {
  const rnd = seed(36);
  box(0, 0, 1920, 1080, shade(0, 300, 1920, 400, '#080e1a', '#193149', '#192938'));
  box(385, 0, 1290, 760, shade(0, 0, 0, 730, '#0e263e', '#488696', '#e5b691'));
  box(370, 0, 1300, 730, light(984, 300, 600, '#9be6e782'));
  for (let j = 0; j < 3; j++) {
    for (let x = 390; x < 1650; ) {
      const w = 50 + rnd() * 91,
        y = 141 + j * 128 + rnd() * 196;
      const c = ['#366077', '#213f56', '#132a3f'][j];
      box(x, y, w, 750 - y, c);
      box(x + 6, y - 13, 31, 14, c);
      box(x + 14, y - 57, 3, 53, c);
      for (let u = x + 7; u < x + w - 10; u += 19)
        for (let v = y + 12; v < 719; v += 23) {
          if (rnd() < 0.31) box(u, v, 10, 6, rnd() < 0.29 ? '#ffcb84a6' : '#a2e1e46a');
        }
      x += w + 6;
    }
  }
  for (const x of [359, 615, 1340, 1634]) {
    box(x, 0, 38, 738, '#0c1928');
    box(x + 35, 0, 4, 731, '#54818f');
  }
  for (let j = 0; j < 3; j++) line('M372 ' + (32 + j * 17) + 'q540 141 1287 -70', '#122a40', 3);
  path(
    'M375 0 L560 0 Q512 387 471 725 L346 793Z',
    shade(350, 0, 516, 6, '#102235', '#263d51', '#121f31', '#334b5c'),
  );
  for (let i = 0; i < 5; i++) line('M' + (374 + i * 38) + ' 0 l-57 730', '#11192a98', 9);
  box(354, 719, 1340, 55, '#0a192a');
  box(355, 719, 1321, 6, '#8bb4ba');
  oval(213, 198, 122, 122, '#193447', '#81a4ab', 7);
  for (let i = 0; i < 60; i++) local(213, 198, i * 6, () => box(-1, -116, 2, 6, '#a1b5af'));
  for (let i = 0; i < 12; i++) local(213, 198, i * 30, () => box(-3, -115, 6, 18, '#ffe3aa'));
  local(213, 198, 48.5, () => line('M0 0 V-63', '#fff0c4', 10));
  local(213, 198, 222, () => line('M0 0 V-95', '#fff0c4', 6));
  oval(213, 198, 9, 9, '#e28353');
  text('01:37', 217, 390, 59, '#f4dec0', 'Noto Sans Mono');
  box(0, 796, 1920, 284, shade(0, 796, 0, 1080, '#0e2335', '#304554', '#102133'));
  path('M408 796 L1647 796 1390 1080 -123 1080Z', shade(0, 790, 0, 1080, '#5b96954d', '#6eb6cf48'));
  for (let i = 0; i < 14; i++)
    line('M' + (i * 185 - 120) + ' 796 l' + (i * 43 - 399) + ' 296', '#0b1b2c73', 3);
  for (let i = 0; i < 480; i++) box(rnd() * 1920, 803 + rnd() * 276, rnd() * 91, 1, '#9bd1ce24');
  oval(757, 940, 474, 63, '#06101c83');
  oval(1230, 907, 292, 32, '#08152581');
  for (let i = 0; i < 6; i++) {
    const x = 24 + i * 50;
    box(x, 671 - rnd() * 90, 46, 200, ['#192d42', '#423139', '#375166'][i % 3]);
    box(x, 705, 45, 3, '#c48654');
  }
  box(0, 761, 337, 250, '#08101d');
  box(0, 755, 346, 10, '#2f3d49');
  for (const x of [1272, 1824]) {
    path('M' + x + ' 455 l40 14 9 484 -39 0Z', '#0a1020');
    box(x + 32, 495, 6, 451, '#334858');
  }
  line('M1600 377 C1590 895 1371 712 1364 916 Q1424 955 1758 955', '#0b1421', 8);
  path('M1169 477 L1282 394 1920 397 1920 522 1169 497Z', '#221f2a', black, 4);
  path(
    'M1169 477 L1282 394 1920 397 1920 501Z',
    shade(1216, 465, 1810, 443, '#88becc', '#4a6c80', '#a47454'),
  );
  line('M1169 477 L1920 501', '#e6b383', 4);
  path('M1270 448 L1334 417 1502 421 1448 455Z', '#152636', ice, 2);
  for (let j = 0; j < 4; j++)
    for (let i = 0; i < 12; i++) box(1295 + i * 13 + j * 14, 445 - j * 8 + i * 0.25, 11, 4, '#7194a2');
  path('M1520 432 L1568 394 1570 306 1608 312 1616 405 1688 443Z', '#091623', '#5b8999', 3);
  path('M1400 84 L1681 145 1687 374 1402 354Z', shade(1400, 0, 1690, 0, '#153442', '#071721'), ice, 5);
  path('M1681 146 L1703 139 1707 361 1687 374Z', black);
  local(1584, 210, 8, () => text('01:37', 0, 0, 45, ice, 'Noto Sans Mono'));
  for (let i = 5; i < 10; i++)
    line('M1428 ' + (129 + 20 * i) + ' l' + (rnd() * 115 + 69) + ' ' + (24 - i * 2), '#80bbcb7d', 4);
  line('M1876 421 L1910 172 1774 108', '#080f19', 20);
  line('M1876 415 L1906 176 1774 111', '#af7856', 3);
  path('M1782 97 Q1706 134 1725 235 L1854 168 Q1849 123 1782 97Z', '#101825', '#81563d', 4);
  path('M1727 234 L1850 169 2039 642 1280 521Z', shade(1790, 183, 1590, 531, '#ffbf7040', '#ffd38000'));
  local(1788, 201, -28, () => oval(0, 0, 69, 9, '#ffe0a8'));
  box(1450, 0, 470, 520, light(1788, 208, 268, '#ffb76264'));
  oval(1746, 461, 78, 11, '#131522bd');
  oval(1790, 425, 20, 22, null, '#cc8961', 9);
  path(
    'M1700 389 L1782 389 1770 456 Q1736 472 1709 453Z',
    shade(1700, 0, 1782, 0, '#55373c', '#c47650', '#efbb83'),
    black,
    2,
  );
  oval(1741, 390, 41, 7, '#362933', '#ffd4a3');
  box(0, 0, 1920, 1080, shade(0, 600, 1920, 600, '#03081888', '#06091400', '#06091400', '#080f2136'));
}
const words = [
  ['GPT-6 Astra', 'V4.1 Flash', 'Grok 4.7', 'Claude Opus 5.6', 'Codex', 'Skydive', 'OpenClaw', '千问免单'],
  ['BSD 猜想', '形式化检查', '带外力的方程', '手稿', '预印本', '人工队', '汴河', '虹桥', '三维复原'],
  ['版权', '补偿计划', '取消订阅', '技术平权', '我们该学什么？', '知识属于谁？', '缓存命中', '交回任务'],
];
function tide(f, front) {
  const close = ease(f, 20, 84),
    vanish = 1 - ease(f, 97, 104);
  if (!vanish) return;
  const rand = seed(front ? 84 : 29);
  for (let i = 0; i < (front ? 12 : 68); i++) {
    const row = i % 3;
    const depth = (rand() * 0.94 + f * 0.0027 + close * 0.62 + ease(f, 87, 101) * 0.24) % 1;
    const dy = rand() * 2 - 1,
      dx = rand() * 1210 + 444;
    const x = 1530 - depth * dx,
      y = 344 + dy * (184 + depth * 564);
    const w =
      (front ? 0.36 : 0.76) *
      Math.sin(depth * Math.PI) *
      vanish *
      (0.19 + 0.81 * ease(f, row * 13, 63 + row * 8));
    if (front && x < 1320 && x > 385 && y < 768) continue;
    if ((x < 585 && y < 423) || (x > 1320 && y < 255)) continue;
    opacity(w, () =>
      local(x, y, -dy * 12, () => {
        text(
          words[row][i % words[row].length],
          0,
          0,
          24 + depth ** 2 * (front ? 146 : 85),
          ['#c0eff9', '#ffdeae', '#d1f6eb'][row],
        );
      }),
    );
  }
}
function riemann(f) {
  const boom = ease(f, 80, 89),
    drift = ease(f, 88, 103);
  opacity(ease(f, 70, 80) * (1 - ease(f, 95, 103)), () => {
    local(
      439 - 22 * drift,
      561 + 23 * drift,
      -9,
      () => {
        text('黎曼猜想', 4, 8, 148, black);
        text('黎曼猜想', 0, 0, 148, '#ff8c4b');
      },
      0.53 + 0.47 * boom + 0.035 * drift,
    );
  });
}
let bg, texture;
export function night(f) {
  bg ??= layer(room);
  texture ??= grain();
  const tilt =
    ease(f, 58, 75) * 2.9 - 6.6 * ease(f, 75, 98) + 4.5 * ease(f, 98, 115) - 0.8 * ease(f, 115, 131);
  const zoom = 1 + ease(f, 50, 80) * 0.065 - 0.065 * ease(f, 100, 129);
  const blur = ease(f, 58, 81) * (1 - ease(f, 99, 108));
  local(
    960,
    540,
    tilt,
    () => {
      g.translate(-960, -540);
      g.drawImage(bg, 0, 0);
      if (blur)
        opacity(blur * 0.32, () =>
          g.drawImage(bg, 392, 0, 1005, 1080, 392 + 47 * blur, -23 * blur, 1005, 1080),
        );
      tide(f, false);
      chair(f);
      riemann(f);
      if (blur) opacity(0.19 * blur, () => local(-33 * blur, 17 * blur, 0, () => actor(f - 3)));
      actor(f);
      box(680, 0, 1050, 760, light(1360, 267, 596, '#92e8fb25'));
      tide(f, true);
      const x = 1448 + 113 * ease(f, 0, 120) + Math.sin(f * 0.09) * 15;
      box(x - 70, 241, 144, 144, light(x, 319, 65, '#ffd47391'));
      oval(x, 319, 8, 8, '#fffadb');
      oval(x, 319, 16, 16, null, '#ffd198a1');
    },
    zoom,
  );
  g.drawImage(texture, 0, 0);
}
