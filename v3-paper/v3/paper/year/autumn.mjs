import {
  val,
  relay,
  pval,
  paper,
  ink,
  blue,
  red,
  ivory,
  ochre,
  sans,
  roman,
  place,
  line,
  label,
  shape,
  box,
  oval,
  fade,
  hatch,
  work,
  ease,
  kicker,
  print,
  copy,
  stamp,
  path,
  screw,
  strip,
  pan,
  rule,
} from './desk.mjs';
import { gate } from './summer.mjs';

function audience(t) {
  kicker(
    t,
    10,
    '《持械入宋》播了多少次？',
    '10 月　AI 短剧回访',
    '新榜 10 月 28 日报道　／　播放量转引发布账号“老十一剧场”　／　两项均按剧集累计',
  );
  gate(1476, 801, 0.76, t);

  relay(
    t,
    3.76,
    () => {
      print(t, 1.24, '10 月 8 日　发布账号称', 112, 440, 45, blue, sans);
      print(t, 1.84, '全网累计播放超', 111, 582, 68, ink);
      print(t, 1.73, pval('paper-03') + ' 亿次', 653, 585, 94, red, undefined, 389);
    },
    () => {
      rule(t, 3.79, 0.52, 114, 655, 938, blue);
      print(t, 3.76, '10 月 28 日　新榜发稿前', 115, 748, 45, blue, sans);
      print(t, 4.2, '红果站内收藏', 116, 887, 67, ink);
      print(t, 4.14, pval('paper-04') + ' 万', 648, 891, 94, red, undefined, 402);
    },
  );
  for (let j = 0; j < 10; j++) {
    const x = 1119 + j * 74,
      y = 416 - 33 * Math.sin((Math.PI * j) / 9);
    fade(ease(t, 3.3 + j * 0.16, 3.64 + j * 0.16), () => {
      box(x, y - 23, 51, 51, red, 5, ink, 3);
      label(String(j + 1), x + 25, y + 15, 32, ivory, roman, 'center');
    });
  }
}
function exam(t, answers) {
  if (answers)
    kicker(
      t,
      11,
      '物理题，答对了多少道？',
      '11 月 12 日　TheoPhysEval 修订稿',
      '预印本作者评测　／　可上网查资料、运行脚本　／　按最终答案计分',
    );
  else
    kicker(
      t,
      10,
      '研究级的物理题，怎么考？',
      '10 月 9 日　TheoPhysEval 初稿',
      '据 arXiv 预印本初稿，左侧校样为示意　／　月之暗面官网 Kimi K3.1 Pro 技术博客',
    );
  const turn = ease(t, 1.21, 3.87);
  for (let i = 3; i >= 0; i--) {
    const tilt = (i - 1.5) * 0.052 * turn;
    place(523 - 32 * i * turn, 678, 1, tilt, () => {
      const leaf = box(-284, -259, 654, 497, paper, 4, ink, 4);
      line(-252, -178, 339, -178, ink, 3);
      label('TheoPhysEval', -243, -204, 41, blue, roman);
      for (let j = 0; j < 50; j++) {
        const x = -222 + (j % 10) * 58,
          y = -119 + 62 * Math.floor(j / 10);
        oval(x, y, 17, 17, ivory, ink, 2);
        if (answers && j < 49)
          path(
            'M' + (x - 13) + ' ' + y + ' l10 11 26 -34',
            ease(t, 1.35 + j * 0.053, 1.58 + j * 0.053),
            red,
            6,
          );
      }
      if (!i) work(t, 1.31, 3.91, -274, -226, blue, [422, -123]);
    });
  }
  if (answers) {
    print(t, 0.97, 'GPT-6 Astra + Codex', 1012, 487, 63, blue, roman, 772);
    print(t, 2.19, val(23), 1004, 678, 147, red, roman, 762);
    copy(t, 2.92, ['按用量和 API 价格估算，', '平均每题不到 3 美元。'], 1014, 801, 56, 788);
  } else {
    relay(
      t,
      3.42,
      () => {
        print(t, 1.28, '50 道未发表的理论物理题', 1007, 491, 64, blue, undefined, 792);
        copy(t, 1.52, ['能查文献、写脚本。', '按最终答案评分。'], 1014, 592, 55, 783);
      },
      () => {
        rule(t, 3.43, 0.52, 1013, 730, 771, red);
        label('24 日　Kimi K3.1 Pro 发布', 1013, 825, 59, red);
        label('在 K3 上继续做后训练。', 1013, 916, 55, ink);
      },
    );
  }
}
function post(t) {
  kicker(
    t,
    10,
    '独立开工单，做完交回报告',
    '10 月 31 日　DeepSeek Harness Team',
    'dsh-superagent 首次公开提交　／　仓库自述为研究原型',
  );
  const a = ease(t, 1.13, 3.67),
    b = ease(t, 3.91, 5.77);
  for (const [i, x] of [338, 1518].entries()) {
    const post = box(x - 183, 558, 366, 289, blue, 22, ink, 6);
    hatch(post, x - 183, 716, 366, 137, ink, 9, 0.48);
    strip(x - 157, 591, 314, 39, ink);
    label(i ? '独立会话' : '主会话', x, 753, 58, ivory, undefined, 'center');
    screw(x - 148, 803);
    screw(x + 148, 803);
  }
  const u = a - b;
  const x = 338 + 1180 * u,
    y = 544 - 109 * Math.sin(u * Math.PI);
  place(x, y, 1, -0.25 * Math.cos(Math.PI * u) * (1 - b), () => {
    box(-136, -77, 272, 154, paper, 5, ink, 4);
    shape('M-136 -77 L0 4 L136 -77', null, ink, 3);
    label(a < 1 ? '工单' : '报告', 0, 54, 41, a < 1 ? blue : red, undefined, 'center');
  });
  work(t, 1.13, 5.78, x + 87, y + 45, red);
  print(t, 1.3, 'dsh-superagent', 959, 738, 76, blue, roman, 744, 'center');
  stamp(959, 841, '研究原型', t, 4.11, red, 41);
  print(t, 2.31, '请求可从 GitHub 发来，也可选用飞书。', 116, 943, 39, ink);
}
export function oct(t) {
  if (t < 13)
    return pan(
      t,
      8,
      [0, 1],
      () => audience(t),
      () => exam(t - 7.7, false),
    );
  pan(
    t,
    14.8,
    [1, 0],
    () => exam(t - 7.7, false),
    () => post(t - 14.55),
  );
}
function readers(t) {
  kicker(
    t,
    11,
    '看完短剧，有人做了宋史网站',
    '11 月 11 日　新华网主创访谈',
    '《持械入宋》　／　集数、单集时长据 11 月 8 日《中国经营报》',
  );
  gate(502, 785, 0.8, t);
  relay(
    t,
    3.05,
    () => {
      copy(t, 1.22, ['前十季约一千集，', '每集不到两分钟。'], 980, 499, 69, 825);
    },
    () => {
      rule(t, 3.05, 0.54, 983, 659, 798, red);
      label('总编李朝华说，过去低估了', 982, 773, 54, red);
      label('观众对复杂故事的兴趣。', 982, 873, 58, ink);
    },
  );
}
function proof(t) {
  kicker(
    t,
    11,
    '黎曼猜想，核到了哪一步？',
    '11 月 20 日　Alpöge 公布代码',
    'Lean 社区 21 日联合说明　／　同日 B 站旧评匿名转述　／　23 日谷歌介绍 Gemini 4 Neon',
  );
  const open = ease(t, 1.4, 3.55),
    pull = ease(t, 5.1, 7.11);
  fade(1 - ease(t, 4.92, 5.36), () => {
    for (let i = 0; i < 4; i++)
      place(291 + 147 * i * open, 624 - 20 * Math.sin(i) + 53 * pull, 0.92, -0.16 + i * 0.067, () => {
        const p = box(-130, -219, 259, 432, paper, 3, ink, 4);
        hatch(p, -126, -218, 81, 430, ochre, 9, 0.21, 1.5);
        for (let j = 0; j < 15; j++) {
          line(-94, -158 + j * 24, 99, -158 + j * 24, j % 4 ? ink : blue, 1.75);
          if (j % 4 === 0) label('theorem', -86, -165 + j * 24, 17, blue, roman);
        }
      });
    const y = 407 + 399 * open;
    strip(112, y, 796, 31, red);
    work(t, 1.38, 3.6, 815, y, blue);
  });
  relay(
    t,
    5.18,
    () => {
      print(t, 1.11, 'Alpöge 称和 Claude 找到了证明。', 976, 454, 55, ink, undefined, 813);
      print(t, 1.61, '约 1700 万行 Lean 代码', 975, 567, 64, red, undefined, 821);
      copy(t, 2.23, ['21 日，社区称命题陈述和', '已公开代码通过形式化检查。'], 980, 664, 52, 812);
    },
    () => {
      relay(
        t,
        7.13,
        () => {
          label('有人说，自己真是', 108, 482, 70, blue);
          label('大一数学新生。', 108, 582, 75, ink);
        },
        () => {
          label('也有人打趣，', 108, 767, 65, red);
          label('难怪纸上写不下。', 108, 882, 76, ink);
          rule(t, 7.16, 0.54, 109, 651, 754, red);
        },
      );
    },
  );
  print(t, 3.84, '数学界仍在核验。', 1782, 844, 59, blue, undefined, 492, 'right');
  fade(1 - ease(t, 4.91, 5.34), () => {
    fade(ease(t, 3.52, 3.78), () => place(508, 608, 1, -0.1, () => box(-211, -54, 422, 102, paper, 3)));
    stamp(508, 608, '形式化检查通过', t, 3.52, blue, 47);
  });
}
export function nov(t) {
  if (t < 10)
    return pan(
      t,
      5.9,
      [1, 0],
      () => readers(t),
      () => exam(t - 5.74, true),
    );
  pan(
    t,
    11.4,
    [0, 1],
    () => exam(t - 5.74, true),
    () => proof(t - 11.19),
  );
}
