import { readFileSync, writeFileSync } from 'node:fs';
import { Path2D } from '@napi-rs/canvas';
import { once } from 'node:events';
import {
  c,
  sheet,
  flow,
  label,
  shape,
  place,
  fade,
  line,
  oval,
  box,
  hatch,
  within,
  burst,
  work,
  pointer,
  setType,
  rule,
  finish,
  mix,
  ease,
  tau,
  ink,
  ivory,
  red,
  blue,
  ochre,
  sans,
  body,
  roman,
} from './press.mjs';
import { cup, film, projector, folding, swallow } from './plates.mjs';

const claims = JSON.parse(readFileSync('../../../content/claims.json')).claims;
const value = (id) => claims.find((row) => row.id === id).value;
const orders = value('c-040');
const score = value('c-001');
const inputs = value('c-070');

function seal(x, y, str, angle = -0.08) {
  place(x, y, 1, angle, () => {
    box(-56, -54, 112, 108, null, 9, red, 5);
    box(-49, -47, 98, 94, null, 6, red, 2);
    [...str].forEach((char, i) =>
      label(char, -21 + (i % 2) * 42, -7 + Math.floor(i / 2) * 43, 39, red, undefined, 'center'),
    );
  });
}
function orderChart(t) {
  setType(t, 2.76, 0.75, '千问春节免单活动', 116, 472, 56, blue);
  fade(ease(t, 3.2, 3.58), () =>
    label('平台公布的累计订单　／　每日经济新闻  2 月 6 日报道', 120, 527, 29, ink, sans),
  );
  const start = 287;
  orders.forEach((amount, i) => {
    const hit = [3.58, 5.02][i],
      y = 629 + 151 * i;
    const growth = ease(t, hit, hit + 0.94);
    const col = [blue, red][i];
    fade(ease(t, hit - 0.16, hit + 0.15), () => label(['5 小时', '9 小时'][i], 118, y, 46, ink, sans));
    const width = ((425 * amount) / orders[1]) * growth;
    if (width > 0) {
      const bar = box(start, y - 47, width, 56, col);
      hatch(bar, start, y - 47, width, 56, '#fff2ce77', 8, -0.52, 2);
      line(start, y + 13, start + width, y + 13, ink, 3);
      work(t, hit, hit + 0.94, start + width, y + 11, col, [200, 506]);
    }
    fade(ease(t, hit + 0.63, hit + 1.07), () => {
      const x = start + width + 21;
      label('超', x, y, 43, col);
      label(String(amount), x + 49, y + 5, 84, col, roman);
      label('万单', x + 59 + String(amount).length * 42, y, 43, col);
    });
  });
}
const annual = process.env.PAPER_YEAR === '1';
function tea(t) {
  // The masthead shares the same sheet as the article.
  label('2026', 118, 148, 106, blue, roman);
  label('二 月 刊', 356, 143, 53, ink);
  rule(t, 0.12, 0.94, 100, 190, 1720);
  setType(t, 0.26, 1.07, '人间消息', 963 - 232, 157, 113, ink, undefined, [1030, 490]);
  fade(ease(t, 0.18, 0.65), () => seal(1299, 104, '岁时纪事'));
  label('科技年报', 1800, 111, 40, ink, undefined, 'right');
  label('F E B R U A R Y', 1800, 157, 30, red, roman, 'right');
  if (t < 1.22) {
    for (const [i, target] of [
      [0, [115, 350]],
      [1, [1770, 485]],
      [2, [134, 845]],
      [3, [1450, 150]],
      [4, [1148, 330]],
    ]) {
      const a = (i * tau) / 5 + ease(t, 0, 0.33) * 1.25;
      const spread = ease(t, 0.27 + i * 0.03, 1.01 + i * 0.04);
      fade(1 - ease(spread, 0.79, 1), () =>
        pointer(
          mix(960 + 86 * Math.cos(a), target[0], spread),
          mix(530 + 86 * Math.sin(a), target[1], spread),
          [red, blue, ink][i % 3],
          a - 0.8,
          1.25,
        ),
      );
    }
  }
  setType(t, 1.04, 1.23, '奶茶店爆单了', 112, 360, 138);
  fade(ease(t, 1.6, 2.27), () => {
    label('2 月 6 日', 996, 352, 52, red);
    line(993, 369, 1205, 369, red, 6);
  });
  const u = ease(t, 0.25, 2.27);
  const x = 1956 - 543 * u - 120 * ease(t, 3.21, 5.71) + 110 * ease(t, 7.92, 9.49);
  const y = 633 + 70 * (1 - u);
  const scale = 0.36 + 0.64 * u;
  const angle = mix(0.4, -0.14, u) + 0.21 * ease(t, 4.28, 6.42);
  fade(0.62 * u, () => burst(x, y, 193, 308, 161, ochre));
  fade(u, () => {
    for (let i = 0; i < 13; i++) line(x - 243 + i * 13, 898 + i * 4, x + 238 - i * 13, 898 + i * 4, ink, 2);
    place(x, y, scale, angle, () => cup(t));
  });
  work(t, 0.22, 2.27, x - 132 * scale, y - 178 * scale, blue, [995, 530]);
  work(t, 3.21, 5.71, x + 149, y + 132, red, [1830, 705], -0.65);
  work(t, 7.92, 9.49, x + 149, y + 132, red, [1750, 861]);
  orderChart(annual ? t + 0.84 * ease(t, 2.3, 4.5) : t);
  fade(ease(t, 2.36, 2.95), () => {
    // Let the report wrap along the cup's curved right side as the compositor drags it.
    const margin = (base) => {
      const dy = base - y;
      const radius = dy < -179 ? Math.max(42, 174 - (Math.abs(dy) - 179) * 1.75) : 182 - 0.115 * (dy + 119);
      return Math.max(1446, x + radius + 32 - dy * angle);
    };
    flow(
      '说句话就能下单。免单卡能用来点奶茶，也能买年货、点外卖。多家茶饮店一度爆单。也有网友说，打开应用，等了好久还在加载。',
      margin,
      () => 1823,
      403,
      31,
      49,
      12,
      ease(t, 2.5, 4.54),
    );
  });
  if (annual) {
    fade(ease(t, 6.57, 6.97), () => {
      box(89, 393, 954, 591, ivory, 0);
      rule(t, 6.57, 0.51, 119, 490, 859, blue);
      label('2 月 11 日　OpenAI', 121, 598, 63, blue);
      label('Codex 有自己的工作区，', 121, 732, 68, ink);
      label('能启动应用、跑测试。', 121, 837, 68, ink);
    });
  } else {
    rule(t, 6.42, 0.61, 117, 845, 915, blue);
    setType(t, 6.84, 0.44, '2 月 11 日　技术短讯', 119, 906, 34, red, sans);
    fade(ease(t, 7.04, 7.65), () => {
      label('OpenAI 撰文介绍，Codex 能在独立工作区启动应用、跑测试。', 119, 961, 31, ink, body);
    });
  }
}
function cinema(t) {
  setType(t, 9.28, 0.78, '2 月 12 日', 110, 155, 54, red);
  setType(t, 9.49, 1.05, '拍一段燕子飞过的镜头', 477, 165, 109);
  rule(t, 9.29, 0.89, 110, 210, 1690);
  const lift = ease(t, 15.08, 16.07);
  c.save();
  c.translate(-lift * 780, 0);
  const oldInk = 1 - ease(t, 15.03, 15.52);
  fade(ease(t, 10.55, 11.2) * oldInk, () => {
    label('字节跳动发布 Seedance 2.0', 710, 310, 62, blue);
    label('据 Seed 团队公告，生成视频时可以参考', 711, 374, 38, ink, body);
  });
  const projectorX = 345 - 384 * (1 - ease(t, 9.6, 11.2));
  const beam = ease(t, 11.2, 12.28) * (1 - lift);
  fade(0.29 * beam, () => shape('M565 549L1880 211V791L565 612Z', '#f5b950', null));
  place(projectorX, 517, 0.96, -0.21 * lift, () => projector(t));
  work(t, 9.81, 11.2, projectorX + 230, 580, blue, [95, 128]);
  inputs.forEach((name, i) => {
    const on = 11.2 + i * 0.52,
      startX = 758 + i * 260;
    const u = ease(t, on, on + 0.57);
    fade(u * oldInk, () => {
      const x = startX + 47 * (1 - u),
        y = 471;
      label(name, x, y, 54, i % 2 ? red : blue, undefined, 'center');
      line(x - 69, y + 19, x + 69, y + 19, i % 2 ? red : blue, 4);
      if (i === 0) label('燕子掠过水面', x, 575, 30, ink, body, 'center');
      if (i === 1) swallow(x + 14, 567, 0.41, 0);
      if (i === 2)
        for (let j = -16; j <= 16; j++) {
          const h = 6 + 32 * Math.sin(j * 0.25 + t * 3) ** 2 * (1 - Math.abs(j) / 20);
          line(x + j * 5, 563 - h, x + j * 5, 563 + h, blue, 3);
        }
      if (i === 3) {
        for (let j = 0; j < 3; j++) {
          box(x - 88 + j * 60, 535, 55, 58, null, 0, ink, 3);
          swallow(x - 54 + j * 60, 565, 0.145, j * 1.6);
        }
      }
    });
    work(t, on, on + 0.48, startX - 47, 483, i % 2 ? red : blue, [575, 575]);
  });
  c.restore();
  const print = ease(t, 13.35, 14.76);
  if (print > 0) film(t, 615 - 691 * lift, 718 + 26 * lift, (1430 + 1220 * lift) * print, 0.75 + 0.2 * lift);
  work(t, 13.35, 14.76, 616 + 1072 * print, 718 - 80 * print, ink, [530, 553]);
  fade(ease(t, 13.7, 14.4) * oldInk, () => label('本报手绘示意', 295, 844, 30, blue, sans, 'center'));
  // The strip is pulled down by the readers' notes, then carries the eye to the next page.
  fade(ease(t, 15.5, 15.88), () => {
    line(90, 247, 1823, 247, blue, 5);
    label('同日留言', 125, 356, 61, blue);
    label('B 站旧评论', 130, 426, 36, ink, sans);
    label('匿名转述', 130, 479, 36, ink, sans);
    line(461, 293, 461, 588, blue, 2);
    if (annual) {
      const handoff = ease(t, 17.58, 17.94);
      fade(1 - 0.69 * handoff, () => label('有人想让 AI 把小说做成动画。', 519, 401 - 37 * handoff, 73, ink));
      fade(handoff, () => {
        label('也有人想自己动手改细节。', 519, 555 - 37 * handoff, 78, red);
        rule(t, 17.59, 0.53, 517, 568, 953, red);
      });
    } else {
      setType(t, 15.52, 0.78, '有人想把小说交给 AI，直接做成动画。', 520, 383, 61);
      setType(t, 16.21, 0.97, '也有人想自己改细节，省得一遍遍碰运气。', 520, 516, 57, red);
    }
    label('燕子与胶片为本报绘制', 125, 633, 28, blue, body);
  });
}
function stage(t) {
  // Hang a pair of festival lanterns from the type rule.
  for (const [x, y, s] of [
    [1451, 135, 0.82],
    [1652, 197, 1.1],
  ]) {
    place(x, y, s, 0.075 * Math.sin(t * 2), () => {
      line(0, -260, 0, -85, ink, 3);
      oval(0, 0, 84, 91, red, ink, 4);
      for (let j = 1; j < 5; j++) oval(0, 0, j * 16, 88, null, '#77271c', 2);
      for (const side of [-1, 1]) box(-33, side * 88 - 9, 66, 18, ink);
      for (let i = -4; i <= 4; i++) line(i * 3, 95, i * 4, 151 + 3 * Math.cos(i), red, 3);
    });
  }
  rule(t, 20.68, 0.68, 115, 114, 1190, red);
  setType(t, 20.58, 0.65, '2 月 16 日　除夕', 120, 225, 65, blue);
  setType(t, 20.89, 1.02, '春晚上，它在叠衣服', 111, 396, 124);
  const p = ease(t, 20.7, 22.32);
  place(1415 + 440 * (1 - p), 786, 0.89, 0, () => folding(t));
  work(t, 21.05, 22.32, 1415 + 440 * (1 - p) - 172, 699, blue, [1770, 149]);
  fade(ease(t, 22.11, 22.82), () => {
    label('银河通用的“小盖”登上总台春晚。', 118, 508, 54, ink);
    label('公司副总裁曾辉说，干这些活时，', 118, 587, 47, ink, body);
    label('机器人能自己感知、判断，再动手。', 118, 654, 47, ink, body);
    label('据《经济参考报》2 月 25 日报道　／　动作示意', 123, 717, 30, blue, sans);
  });
  rule(t, 23.73, 0.64, 122, 756, 820, ink);
  fade(ease(t, 24.09, 24.65), () => {
    label(value('c-034') + ' 家企业的机器人亮相', 120, 839, 46, red);
    label('宇树科技、松延动力和魔法原子的机器人也上了台。', 120, 902, 34, ink, body);
    label('央视网 2 月 20 日转载《联合早报》', 120, 959, 28, blue, sans);
  });
}
function grid(x, y, pattern, progress = 1) {
  for (let j = 0; j < 25; j++) {
    const row = Math.floor(j / 5),
      col = j % 5;
    const active = pattern.some(([a, b]) => a === col && b === row);
    const u = ease(progress, 0.065 * (row + col), 0.46 + 0.065 * (row + col));
    box(x + col * 44, y + row * 44, 42, 42, '#fff7db', 0, '#937957', 1);
    if (active) box(x + col * 44 + 21 * (1 - u), y + row * 44 + 21 * (1 - u), 42 * u, 42 * u, blue);
  }
}
function quiz(t) {
  setType(t, 28.02, 0.64, '2 月 19 日', 115, 146, 64, red);
  setType(t, 28.24, 1.07, '下一格，怎么填？', 564, 167, 123);
  rule(t, 28, 0.95, 116, 218, 1685);
  const pieces = [
    [
      [0, 1],
      [0, 2],
      [1, 2],
      [2, 2],
    ],
    [
      [1, 0],
      [2, 0],
      [2, 1],
      [2, 2],
      [1, 2],
    ],
  ];
  label('看例子，找规律', 146, 321, 45, blue);
  label('照着试一遍', 146, 659, 45, blue);
  pieces.forEach((pattern, i) => {
    const y = 360 + i * 333;
    const hit = 28.69 + i * 1.83;
    grid(153, y, pattern, ease(t, hit, hit + 0.74));
    grid(601, y, []);
    const u = ease(t, hit + 0.67, hit + 1.57);
    if (i === 1) fade(1 - u, () => label('?', 708, y + 172, 158, red, roman, 'center'));
    fade(ease(t, hit + 0.33, hit + 0.6), () => {
      line(415, y + 112, 556, y + 112, red, 5);
      shape('M538 ' + (y + 91) + 'l25 21 -25 21Z', red, red);
    });
    if (u > 0)
      place(mix(262, 710, u), y + 109 - 53 * Math.sin(u * Math.PI), 1, (u * Math.PI) / 2, () => {
        for (const [a, b] of pattern) box(a * 44 - 109, b * 44 - 109, 42, 42, blue);
      });
    work(t, hit + 0.67, hit + 1.57, mix(262, 710, u), y + 109, blue, [134, 706]);
  });
  label('本报自拟示例　／　顺时针转过一个直角', 152, 972, 30, ink, body);
  line(930, 295, 930, 942, ink, 2);
  fade(ease(t, 29.14, 29.75), () => {
    label('Google 发布', 1031, 352, 41, blue, sans);
    label('Gemini 3.1 Pro', 1023, 464, 94, ink, roman);
    label('预览版', 1680, 458, 40, red);
    label('图形推理测试  ARC-AGI-2', 1031, 552, 47);
  });
  const u = ease(t, 31.56, 32.65);
  const ring = new Path2D();
  ring.arc(1380, 737, 151, -Math.PI / 2, -Math.PI / 2 + (tau * u * Number(score)) / 100);
  fade(ease(t, 31.34, 31.94), () => {
    oval(1380, 737, 151, 151, null, '#dcc8a5', 28);
    shape(ring, null, red, 28);
    label(score + '%', 1380, 766, 95, ink, roman, 'center');
    label('ARC Prize 验证榜　／　semi-private 分组', 1027, 959, 35, blue, sans);
  });
  const a = -Math.PI / 2 + (tau * u * Number(score)) / 100;
  work(t, 31.56, 32.65, 1380 + 151 * Math.cos(a), 737 + 151 * Math.sin(a), red, [960, 780], a);
  fade(ease(t, 33.15, 33.69), () => {
    line(1570, 706, 1776, 706, ink, 2);
    label('榜单未细列', 1575, 762, 34, ink, body);
    label('推理强度', 1575, 813, 34, ink, body);
  });
}

function frame(t) {
  c.save();
  c.fillStyle = '#fff';
  c.fillRect(0, 0, 1920, 1080);
  c.lineJoin = 'round';
  c.lineCap = 'round';
  const down = ease(t, 9.04, 10.25),
    right = ease(t, annual ? 20.51 : 20.04, 21.42),
    back = ease(t, 27.26, 28.52);
  const pull = ease(t, 35.05, 37.64);
  const pushIn =
    ease(t, 0, 8.8) -
    down +
    ease(t, 10.25, 15.08) -
    ease(t, 15.08, 16.07) +
    ease(t, 21.42, 26.21) -
    back +
    ease(t, 28.52, 35.05);
  const scale = mix(1 + 0.041 * pushIn, 0.487, pull);
  // Interpolate in projected space so the outside edge stays in frame on pullback.
  const drift = (0.487 * pull) / scale;
  const cameraX = mix(960 + 1920 * right, 1920, drift);
  const cameraY = mix(540 + 1080 * (down - back), 1080, drift);
  c.translate(960, 540);
  c.scale(scale, scale);
  c.translate(-cameraX, -cameraY);
  for (const [x, y, draw] of [
    [0, 0, tea],
    [0, 1080, cinema],
    [1920, 1080, stage],
    [1920, 0, quiz],
  ]) {
    if (Math.abs(cameraX - x - 960) > 960 + 960 / scale || Math.abs(cameraY - y - 540) > 540 + 540 / scale)
      continue;
    place(x, y, 1, 0, () => within(box(0, 0, 1920, 1080, null), () => draw(t)));
  }
  const fly = ease(t, 18.59, 21.93);
  const swoop = ease(t, 20.2, 21.93);
  fade(ease(t, 18.59, 19.04) * (1 - ease(t, 21.45, 21.93)), () => {
    swallow(
      140 + 3310 * fly,
      1814 - 165 * Math.sin(fly * Math.PI) - 540 * swoop,
      0.78 - 0.49 * swoop,
      12 * t,
    );
  });
  if (pull > 0) {
    line(1920, 90, 1920, 2070, ink, 3);
    line(82, 1080, 3750, 1080, ink, 3);
  }
  c.restore();
  if (pull > 0) {
    fade(ease(t, 36.86, 37.65), () => place(960, 540, 1.78, -0.08, () => seal(0, 0, '二月付印', 0)));
    for (let i = 0; i < 5; i++) {
      const a = (tau * i) / 5;
      const end = ease(t, 37.82, 39.36);
      work(
        t,
        37.48 + i * 0.06,
        39.5,
        960 + 122 * Math.cos(a) + 1120 * end,
        540 + 120 * Math.sin(a) + 180 * end,
        [red, blue, ink][i % 3],
        [960 + 830 * Math.cos(a), 540 + 421 * Math.sin(a)],
        a,
      );
    }
  }
  finish();
}
if (process.argv.length > 2) {
  for (const s of process.argv.slice(2)) {
    frame(Number(s));
    writeFileSync('out/p' + s + '.jpg', sheet.toBuffer('image/jpeg', 91));
  }
} else {
  const start = Number(process.env.START_FRAME ?? 0);
  const stop = Number(process.env.STOP_FRAME ?? 1182);
  for (let f = start; f < stop; f += process.env.PROOF ? 3 : 1) {
    frame(f / 30);
    if (!process.stdout.write(sheet.data())) await once(process.stdout, 'drain');
  }
}
