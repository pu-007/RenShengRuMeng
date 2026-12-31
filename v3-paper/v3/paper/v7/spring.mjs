import { loadImage } from '@napi-rs/canvas';
import {
  c,
  label,
  box,
  line,
  ink,
  blue,
  red,
  ivory,
  paper,
  sans,
  ease,
  mix,
  place,
  fade,
  within,
  kicker,
  pointer,
  tau,
  dial,
  hatch,
  strip,
  finish,
  print,
} from '../year/desk.mjs';
import { jan, mar } from '../year/spring.mjs';

function comment(f) {
  const t = (f - 245) / 30;
  kicker(
    t * 1.65,
    1,
    '公司统一买了 Claude',
    '1 月 25 日　Claude Code 教程',
    'B 站「马克的技术工作坊」教程下的留言　／　匿名转述',
  );
  print(t, 0.46, '一位观众在教程下留言', 112, 476, 61, blue, sans);
  print(t, 0.78, '公司今年开始考核', 112, 618, 74);
  print(t, 0.9, 'AI 代码覆盖率。', 112, 730, 84, red);
  print(t, 1.32, '这位观众有些担心。', 112, 896, 63, ink, undefined, 965);
  place(1411 + 232 * (1 - ease(f, 248, 273)), 665, 1, 0, () => {
    const clock = box(-312, -264, 624, 527, blue, 54, ink, 8);
    hatch(clock, -312, -264, 624, 527, ink, 11, 0.35);
    dial(0, -74, 166, ease(f, 247, 337), red, -Math.PI * 0.9, Math.PI * 1.66);
    strip(-236, 119, 472, 88, ivory);
    label('考  核', 0, 182, 46, ink, undefined, 'center');
    box(-186, 202, 372, 1 + 58 * ease(f, 297, 340), paper, 3, ink, 3);
  });
}

function kimi(f) {
  const t = (f - 361) / 30;
  kicker(
    t * 1.7,
    1,
    '几个助手，分头干活',
    '1 月 27 日　Kimi K2.5',
    '月之暗面　Kimi K2.5 技术博客　／　分工示意',
  );
  print(t, 0.59, '月之暗面发布 Kimi K2.5', 111, 504, 75, blue, sans);
  print(t, 0.92, '它能把一个任务拆开，', 111, 661, 70);
  print(t, 1.08, '交给多个助手一起做。', 111, 766, 70);
  const u = ease(f, 371, 392);
  box(1260, 389, 470, 141, blue, 10, ink, 6);
  label('一项任务', 1495, 484, 70, ivory, undefined, 'center');
  line(1495, 530, 1495, 530 + 111 * u, ink, 6);
  for (let j = -1; j <= 1; j++) {
    const x = 1495 + 239 * j;
    const p = ease(f, 385 + j * 3, 405 + j * 3);
    fade(p, () => {
      line(1495, 641, mix(1495, x, p), 641, ink, 5);
      line(x, 641, x, 641 + 92 * p, ink, 5);
      place(x, 803 - 72 * (1 - p), 0.65 + 0.35 * p, 0, () => {
        box(-98, -71, 196, 142, paper, 7, ink, 4);
        for (let i = 0; i < 3; i++)
          line(-62, -30 + 30 * i, 63 - (i === 2 ? 43 : 0), -30 + 30 * i, i === 0 ? red : blue, 8);
      });
    });
  }
}

export async function january(f) {
  place(960, 540, 1 + 0.036 * ease(f, 0, 480), 0, () => {
    c.translate(-960, -540);
    if (f < 248) jan(f / 30);
    else if (f < 264) {
      const turn = ease(f, 248, 264);
      fade(1 - turn, () => jan(247 / 30));
      fade(turn, () => comment(f));
    } else {
      const move = ease(f, 355, 375);
      if (move < 1) place(0, -1080 * move, 1, 0, () => comment(f));
      if (move > 0)
        place(0, 1080 * (1 - move), 1, 0, () => {
          within(box(0, 0, 1920, 1080, '#fff'), () => kimi(f));
          if (move < 1) line(0, 0, 1920, 0, blue, 6);
        });
    }
  });
  finish();
  if (f >= 375 && f < 449) c.drawImage(await loadImage('out/v7/work/kimi-' + f + '.png'), 1384, -58);
  const end = ease(f, 447, 480);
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
}

// The two cursors on the seal pull the sheets apart along the printed centre rule.
export async function fold(f) {
  const progress = ease(f, 1613, 1676);
  // Start setting March underneath the spread. Keep type and graph moving
  // at the same positive rate until the original curve resumes at f1725.
  const marchTime = ((Math.min(f, 1725) - 1605) * 0.525) / 30;
  place(960, 540, 1 + 0.036 * ease(marchTime, 0, 14), 0, () => {
    c.translate(-960, -540);
    mar(marchTime);
  });
  finish();
  if (progress === 1) return;
  const seal = await loadImage('out/v7/work/seal-' + Math.min(f, 1613) + '.png');
  for (const side of [-1, 1]) {
    const edge = 960 + side * 999 * progress;
    const width = 64 * Math.sin(progress * Math.PI);
    place(edge, 0, 1, 0, () => {
      const left = side < 0 ? -960 : 0;
      c.drawImage(seal, left + 960, 0, 960, 1080, left, 0, 960, 1080);
      c.scale(side, 1);
      if (width > 0) {
        const curl = c.createLinearGradient(-width, 0, width, 0);
        for (const [pos, color] of [
          [0, '#40220500'],
          [0.46, '#40220560'],
          [0.5, '#a88a5d'],
          [0.68, '#fff5db'],
          [1, '#d6b98300'],
        ])
          curl.addColorStop(pos, color);
        box(-width, 0, 2 * width, 1080, curl);
      }
    });
  }
}
