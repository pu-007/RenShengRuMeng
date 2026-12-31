import { loadImage } from '@napi-rs/canvas';
import {
  c,
  box,
  line,
  oval,
  ink,
  paper,
  ivory,
  red,
  blue,
  roman,
  sans,
  place,
  ease,
  mix,
  label,
  mid,
  right,
  badge,
  title,
  tag,
  fade,
  mouse,
  head,
  drag,
  within,
  shape,
  hatch,
  film,
  swallow,
  card,
  screw,
  folding,
  cup,
  val,
  print,
} from './page.mjs';
const first = await loadImage('out/v8/work/first.png');
export function shopping(f) {
  head(1, '1 月 20 日', '千问购物', '苏星河牛通　1 月 20 日体验视频　／　次日 B 站留言，匿名转述');
  title(f - 21, '买东西，先选哪家？');
  const open = ease(f, 39, 98),
    choose = ease(f, 114, 172);
  place(1411, 584 + 300 * (1 - open), 1, -0.075 + 0.04 * choose, () => {
    card(-299, -297, 598, 573);
    mid('购物小票', 0, -192, 75);
    line(-244, -160, 244, -160, ink, 4);
    for (let j = 0; j < 2; j++) {
      const y = -39 + 132 * j;
      box(-230, y - 62, 64, 65, null, 1, ink, 4);
      label(j ? '再选商品' : '先选应用', -110, y, 65, j ? ink : blue);
      const u = ease(f, 106 + 55 * j, 124 + 55 * j);
      if (u) shape('M-219 ' + (y - 34) + 'l19 18 56 -66', null, j ? blue : red, 11 * u);
    }
    for (let j = 0; j < 65; j++) line(-216 + j * 6.6, 152, -216 + j * 6.6, 225, ink, 1 + (j % 5));
  });
  print(f / 30, 1.74, '1 月 21 日　有人留言', 101, 500, 56, blue, sans);
  print(f / 30, 2.33, '让千问帮我买，', 96, 623, 83);
  print(f / 30, 2.75, '以后只逛淘宝了？', 96, 745, 86);
  fade(choose, () => label('这位观众想先挑购物软件。', 99, 864, 65, red));
  drag(f, 55, 112, 1724, 309, 1228, 514);
  drag(f, 126, 172, 1228, 514, 1215, 656);
  if (f < 32) {
    const u = ease(f, 0, 31);
    place(0, -1080 * u, 1, 0, () => {
      c.drawImage(first, 0, 0);
    });
  }
}
export function january(f) {
  head(
    1,
    '1 月 25 日',
    'Claude Code 教程留言',
    '马克的技术工作坊　B 站教程下的留言，匿名转述　／　月之暗面技术博客',
  );
  title(f, '公司统一买了 Claude');
  label('一位观众说，公司今年开始考核', 100, 465, 64, ink, undefined, 'left', 1200);
  const p = ease(f, 24, 55);
  box(104, 578, 807 * p, 32, '#d7b26b8a');
  label('AI 代码覆盖率。', 98, 600, 107, red);
  line(95, 686, 1825, 686, ink, 4);
  fade(ease(f, 83, 102), () => {
    badge(106, 816, 340, '1 月 27 日');
    label('Kimi K2.5 发布，几个助手分头干活。', 486, 821, 69, ink, undefined, 'left', 1315);
  });
  drag(f, 83, 106, 1639, 675, 130, 763, 28);
}
export function tea(f) {
  head(
    2,
    '2 月 6 日',
    '千问春节免单',
    '《每日经济新闻》2 月 6 日报道　／　千问公布的活动累计订单，含各类商品',
  );
  title(f, '一杯奶茶，排到几号？');
  for (let i = 0; i < 3; i++) {
    const u = ease(f, i * 18, 58 + i * 18);
    const x = 252 + i * 265;
    place(x - 770 * (1 - u), 657 + 38 * Math.sin(u * Math.PI), 0.74, i * 0.05 - 0.048, () =>
      cup(1 + f / 38 - i * 0.49),
    );
  }
  for (let j = 0; j < 2; j++) {
    const u = ease(f, 54 + 78 * j, 75 + 78 * j);
    fade(u, () =>
      place(1042, 461 + j * 208 + 35 * (1 - u), 1, 0, () => {
        label(j ? '9 小时' : '5 小时', 0, 0, 58, blue, sans);
        line(0, 30, 738, 30, ink, 3);
        label(j ? '破 1,000 万单' : '超 500 万单', 0, 145, 97, j ? red : ink);
      }),
    );
  }
  drag(f, 54, 127, 861, 704, 990, 625);
  fade(ease(f, 165, 183), () => tag(f - 168, 589, 697, '门店爆单'));
}
export function filmPage(f) {
  head(
    2,
    '2 月 12 日',
    'Seedance 2.0',
    '字节跳动 Seed 团队　／　同日 B 站留言匿名转述　／　燕子为手绘示意　／　OpenAI 工程文章',
  );
  title(f, '燕子飞过，能只改一拍吗？');
  const stop = Math.min(f, 139),
    a = ease(f, 138, 193);
  place(-80, 410, 1, 0.075, () => film(stop / 30, 0, 0, 2320, 0.92));
  fade(a, () => {
    box(759, 418, 338, 247, paper, 7, red, 8);
    oval(992, 517, 50, 50, red);
    swallow(
      919 + 470 * ease(f, 180, 254),
      578 - 68 * Math.sin(ease(f, 180, 254) * Math.PI),
      0.67,
      f * 0.28,
    );
  });
  drag(f, 81, 138, 1733, 595, 1088, 641, 22);
  fade(1 - a, () => {
    label('文字、图片、音频、视频都能作输入。', 112, 764, 68, ink);
    label('2 月 11 日快讯　Codex 能在独立工作区跑测试。', 112, 867, 52, blue, sans);
  });
  fade(a, () => {
    label('有人想让 AI 把小说拍成动画。', 104, 781, 68);
    label('也有人想亲手改细节。', 104, 875, 67, red);
  });
}
export function double(f) {
  head(
    2,
    '2 月 16 日至 19 日',
    '除夕与新题',
    '《经济参考报》与 ARC Prize　／　半私有验证分组，榜单未细列推理档　／　动作示意',
  );
  line(924, 212, 924, 893, ink, 3);
  badge(103, 298, 304, '2 月 16 日');
  label('春晚，小盖叠衣服', 101, 422, 79, ink, undefined, 'left', 774);
  place(478, 734, 0.55, 0, () => folding(21.3 + f / 31));
  fade(ease(f, 47, 71), () => {
    badge(997, 299, 301, '2 月 19 日', red);
    label('Gemini 3.1 Pro', 992, 420, 72, ink, roman);
    label('预览版', 998, 506, 52, ink);
    label('ARC-AGI-2', 995, 661, 65, blue, roman);
    label('77.1%', 990, 804, 118, red, roman);
  });
  tag(f - 152, 1598, 791, '二月付印');
  drag(f, 149, 166, 1778, 737, 1777, 733);
}
export function queue(f) {
  head(
    3,
    '3 月 6 日',
    '深圳　装机现场',
    '深圳新闻网　3 月 6 日现场报道　／　“龙虾”指 OpenClaw　·　队伍为示意',
  );
  title(f, '排队，给电脑装一只“龙虾”');
  const step = ease(f, 5, 54) + ease(f, 90, 124) + ease(f, 151, 190);
  within(box(92, 350, 1732, 550, null), () => {
    for (let i = 0; i < 9; i++) {
      const x = -423 + 215 * i + 154 * step;
      if (x > 1230) continue;
      place(x, 701 + 8 * Math.sin(step * 6 + i), 1, 0, () => {
        oval(0, -169, 58, 61, ivory, ink, 6);
        shape('M-57 -179 Q-55 -244 24 -234 L81 -199 L-13 -191 L-38 -141 Z', ink);
        const body = box(-84, -105, 163, 256, [blue, red, '#967143'][i % 3], 50, ink, 6);
        hatch(body, -81, -102, 166, 256, ivory, 8, 0.48, 1.4);
        place(38, 5, 1, -0.2, () => {
          box(-72, -77, 151, 161, paper, 7, ink, 6);
          oval(0, 0, 13, 13, red);
        });
      });
    }
  });
  fade(ease(f, 85, 104), () => place(1534, 656, 0.71, -0.08, () => lobster(f / 30, 0, 0)));
  label('OpenClaw', 97, 435, 74, red, roman);
  line(96, 857, 1822, 857, ink, 9);
  drag(f, 99, 161, 1249, 674, 1429, 546);
}
export function graph(f) {
  head(
    3,
    '3 月 10 日',
    'OpenClaw　微信指数',
    '《经济参考报》3 月 17 日回顾　／　同一关键词的三次观测，虚线跨过缺测日期',
  );
  title(f, '这张图快装不下了');
  const scale = ease(f, 113, 188),
    limit = 3000000 * (200000000 / 3000000) ** scale;
  const [zero, jan, mar] = val(28),
    y = (n) => 809 - (389 * n) / limit,
    x = 878 - 210 * scale;
  for (let i = 0; i < 5; i++) {
    const n = (limit * i) / 4;
    line(275, y(n), 1360, y(n), i ? '#784c2c88' : ink, i ? 2 : 5);
    right(n ? Math.round(n / 10000) + ' 万' : '0', 251, y(n) + 13, 39, ink, sans);
  }
  line(275, 413, 275, 810, ink, 5);
  const a = ease(f, 27, 94),
    b = ease(f, 187, 242),
    px = mix(365, x, a),
    py = y(jan * a);
  line(365, 809, px, py, blue, 8);
  oval(365, 809, 12, 12, ink);
  mid('0', 365, 761, 59);
  mid('1 月 29 日', 365, 877, 44, blue, sans);
  if (f > 27 && f < 94) mouse(px, py, 'background', f);
  fade(ease(f, 86, 103), () => {
    oval(x, y(jan), 12, 12, blue);
    mid('253 万', x, y(jan) - 39, 66, blue);
    mid('1 月 30 日', x, 877, 44, blue, sans);
  });
  if (b > 0) {
    c.save();
    c.setLineDash([17, 17]);
    line(x, y(jan), mix(x, 1256, b), y(mix(jan, mar, b)), red, 7);
    c.restore();
    if (b < 1) mouse(mix(x, 1256, b), y(mix(jan, mar, b)), 'pointer');
  }
  fade(ease(f, 235, 250), () => {
    oval(1256, y(mar), 14, 14, red);
    mid('1.656 亿', 1247, y(mar) - 42, 76, red);
    mid('3 月 10 日', 1256, 877, 44, red, sans);
  });
  place(1595, 642, 0.65 + 0.11 * b, -0.12 * b, () => lobster(f / 30, 0, 0));
}
export function bills(f) {
  head(
    4,
    '4 月 4 日',
    '接入与计费',
    'TechCrunch　4 月 4 日　／　OpenClaw 版本记录　／　月之暗面　4 月 20 日技术博客',
  );
  title(f, '已经订了 Claude，还要付钱？', 98, 324, 93, 1310);
  label('在 OpenClaw 等第三方工具里调用', 102, 472, 64, ink, undefined, 'left', 1125);
  const v = ease(f, 11, 73);
  place(415, 608, 0.93, -0.08 * v, () => {
    card(-316, -70, 632, 141);
    mid('订阅额度', 0, 25, 70);
  });
  place(444 + 558 * v, 608, 0.93, 0.063 * v, () => {
    card(-291, -70, 582, 141);
    mid('另外付费', 0, 25, 70, red);
  });
  drag(f, 43, 90, 886, 652, 1130, 646);
  fade(ease(f, 79, 101), () => {
    line(98, 732, 1826, 732, ink, 3);
    badge(105, 840, 345, '4 月 20 日');
    label('Kimi K2.6 开放权重，支持长程编程。', 493, 855, 69, ink, undefined, 'left', 1293);
  });
}
function lobster(t, x, y) {
  place(x, y, 0.91, -0.18, () => {
    for (const sign of [-1, 1]) {
      c.save();
      c.scale(sign, 1);
      for (let i = 0; i < 4; i++) shape('M73 ' + (i * 44 - 43) + ' q103 -25 149 83 l54 3', null, ink, 7);
      line(83, -96, 172, -167, ink, 45);
      line(78, -96, 171, -167, red, 34);
      place(180, -166, 1, 0.27 * Math.sin(2.5 * t), () => {
        const claw = shape(
          'M-14 18Q-105 -35 -43 -180L-30 -78Q-4 -132 48 -169C119 -37 87 22 -14 18Z',
          red,
          ink,
          7,
        );
        hatch(claw, 5, -178, 76, 210, ink, 7, -0.32);
        screw(2, -14, 19);
      });
      shape('M20 -123Q110 -275 -61 -344', null, ink, 4);
      c.restore();
    }
    for (let i = 4; i >= 0; i--) {
      const shell = oval(0, 103 + i * 33, 98 - i * 11, 61, red, ink, 5);
      hatch(shell, -100, 125 + i * 33, 200, 64, ink, 8, 0.4);
    }
    const body = oval(0, -15, 128, 173, red, ink, 7);
    hatch(body, 0, -170, 145, 330, ink, 9, -0.38, 2);
    for (const s of [-1, 1]) {
      oval(54 * s, -105, 35, 41, ivory, ink, 4);
      oval(54 * s + 10 * Math.sin(2 * t), -109, 16, 21, ink);
      oval(54 * s + 4, -113, 6, 6, paper);
    }
    shape('M-27 -36Q0 -12 27 -36', null, ink, 7);
  });
}
