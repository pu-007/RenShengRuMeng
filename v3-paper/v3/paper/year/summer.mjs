import { Path2D } from '@napi-rs/canvas';
import {
  val,
  pval,
  relay,
  within,
  rule,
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
  dial,
  strip,
  note,
  pan,
  film,
  projector,
  setType,
} from './desk.mjs';

import { ticket } from './spring.mjs';

// The folded ridge and blocks are an original newspaper illustration.
export function gate(x, y, k, t) {
  place(x, y, k, 0, () => {
    for (let j = 0; j < 3; j++) {
      const v = ease(t, 0.48 + j * 0.36, 2.22 + j * 0.36);
      place(0, -j * 103 + 240 * (1 - v), 1, 0, () =>
        fade(v, () => {
          const w = 284 - j * 57;
          strip(-w, -97, 2 * w, 103, ivory);
          for (let i = -3; i <= 3; i++) strip(i * w * 0.27 - 10, -94, 20, 98, red);
          const roof = shape(
            'M' +
              (-w - 121) +
              ' -158 Q' +
              -w +
              ' -88 -73 -197 H73 Q' +
              w +
              ' -88 ' +
              (w + 121) +
              ' -158 L' +
              (w + 59) +
              ' -99 H' +
              (-w - 59) +
              'Z',
            blue,
            ink,
            6,
          );
          hatch(roof, -w - 142, -208, 2 * w + 284, 127, ivory, 10, 0.55, 1.5);
          for (const q of [-1, 1]) line(q * 78, -201, q * 102, -217, ink, 6);
        }),
      );
    }
    const rise = ease(t, 0.07, 1.51);
    place(0, 177 * (1 - rise), 1, 0, () =>
      fade(rise, () => {
        strip(-419, 0, 838, 153, ochre);
        for (let i = 0; i < 12; i++) strip(-419 + i * 72, -34, 46, 45, ivory);
        for (let j = 0; j < 4; j++)
          for (let i = 0; i < 12; i++) box(-417 + i * 69, 17 + j * 33, 68, 32, ivory, 0, ink, 1.2);
        shape('M-86 152V84 A86 76 0 0 1 86 84V152Z', ink, ink, 6);
        line(-85, 150, 85, 150, red, 5);
      }),
    );
    const a = ease(t, 2.65, 4.68);
    line(0, -390, 0, -390 - 90 * a, ink, 6);
    if (a > 0)
      place(0, -390 - 90 * a, a, 0, () => {
        shape('M0 0 Q51 -26 138 0 L119 26 L138 55 Q51 38 0 52Z', red, ink, 3);
        work(t, 2.65, 4.68, 132, 5, blue);
      });
  });
}
function serial(t) {
  kicker(
    t,
    8,
    '《持械入宋》上了红果',
    '8 月 21 日　AI 短剧首季上线',
    '据 11 月 10 日《中国证券报》、11 月 11 日新华网主创采访　／　城楼为原创示意',
  );
  gate(1397, 778, 0.85, t);
  relay(
    t,
    2.97,
    () => {
      copy(t, 1.13, ['五名现代队员带着装备，', '一头闯进了北宋。'], 113, 474, 63, 838);
    },
    () => {
      rule(t, 2.98, 0.45, 114, 649, 857, blue);
      label('六位主创分散在各地，', 114, 753, 60, red);
      label('共用一套人物和场景图。', 114, 842, 58, ink);
    },
  );
  print(t, 3.17, '总策划  张汉生　导演  何秀山　总编  李朝华', 116, 942, 34, blue, sans, 851);
}
function weights(t) {
  kicker(
    t,
    8,
    '能带走哪部分？',
    '8 月 3 日　MiniMax H3',
    'MiniMax 公告　／　12 日 xAI 发布 Grok 4.6　／　26 日 OpenAI 发布七月评估事件复盘',
  );
  const u = ease(t, 1.38, 3.29);
  film(t, 1060, 583, 905, 0.76);
  ticket(1355, 612 - u * 157, '部分权重', -0.08);
  ticket(1410, 638 + u * 159, '部分代码', 0.08);
  copy(t, 1.15, ['H3 开放部分权重和代码。', '首批还拿不到完整的', '2K 视频生成流程。'], 119, 485, 66, 882);
}
function anonymous(t) {
  kicker(
    t,
    8,
    '这个模型，谁做的？',
    '8 月 20 日　Ox Alpha',
    t < 3.6 ? 'OpenRouter 模型页　／　匿名预览阶段' : 'OpenRouter 身份披露　／　Z.AI 8 月 26 日发布记录',
  );
  const reveal = ease(t, 3.35, 3.91);
  relay(
    t,
    3.35,
    () => {
      print(t, 1.13, 'OpenRouter 匿名预览', 110, 497, 70, blue, sans);
      print(t, 1.52, pval('paper-19'), 108, 601, 74, ink, roman);
    },
    () => {
      rule(t, 3.37, 0.57, 112, 668, 937, red);
      label('8 月 26 日　智谱发布', 111, 762, 66, red);
      label(pval('paper-20'), 107, 904, 102, ink, sans);
    },
  );
  place(1453, 653, 1, -0.05 + reveal * 0.07, () => {
    box(-308, -202, 616, 423, paper, 9, ink, 5);
    label('Ox Alpha', 0, -80, 92, ink, roman, 'center');
    line(-260, -36, 260, -36, blue, 4);
    fade(reveal, () => label('智谱  Z.AI', 0, 122, 84, red, sans, 'center'));
    const x = 854 * reveal;
    strip(-287 + x, -3, 574, 178, blue);
    label('开 发 方 ？', x, 119, 79, ivory, undefined, 'center');
    work(t, 3.35, 4.03, x - 195, 117, red, [-480, -132]);
  });
}
export function aug(t) {
  if (t < 8)
    return pan(
      t,
      5.17,
      [0, 1],
      () => weights(t),
      () => serial(t - 5.17),
    );
  if (t < 15)
    return pan(
      t,
      10.87,
      [1, 0],
      () => serial(t - 5.17),
      () => anonymous(t - 10.87),
    );
  pan(
    t,
    17.93,
    [-1, 0],
    () => anonymous(t - 10.87),
    () => track(t - 17.93),
  );
}
function track(s) {
  kicker(
    s,
    8,
    '任务跑到一半，能改方向了',
    '8 月 31 日　Hermes Agent',
    'Nous Research　' + val(90) + ' 版本说明　／　排版任务示意',
  );
  const u = ease(s, 1.5, 2.8),
    v = ease(s, 3.1, 4.86),
    angle = 0.34 * (1 - 2 * ease(s, 2.6, 3.17));
  for (const sign of [-1, 1]) {
    path('M800 665L1493 ' + (665 + sign * 175), 1, ink, 7);
    label(
      sign > 0 ? '继续排版' : '先校字',
      1664,
      687 + sign * 175,
      51,
      sign > 0 ? ink : blue,
      undefined,
      'center',
    );
  }
  line(125, 665, 827, 665, ink, 8);
  place(743, 665, 1, angle, () => strip(0, -16, 347, 32, red));
  screw(744, 665, 24);
  ticket(296 + 463 * u + 581 * v, 665 - 142 * v, '二月刊校样', -0.06 * v);
  work(s, 2.62, 3.23, 1078, 665 + 320 * angle, blue);
  fade(1 - 0.68 * ease(s, 2.9, 3.4), () => print(s, 1.23, '看进度，给子代理改派任务。', 111, 436, 57, ink));
  setType(s, 2.89, 0.54, '也能叫停，保留已有结果。', 120, 914, 63, red);
}
function waves(t) {
  for (let i = 0; i < 31; i++) {
    const d = new Path2D();
    for (let j = 0; j < 149; j++) {
      const x = j * 5,
        y = i * 13 + 66 * Math.sin(x / 109 + t + i * 0.1) + 23 * Math.sin(x / 68 - t * 1.7 + i * 0.1);
      if (j) d.lineTo(x, y);
      else d.moveTo(x, y);
    }
    shape(d, null, i % 7 === 0 ? red : blue, i % 7 === 0 ? 5 : 2);
  }
}
function port(t) {
  kicker(t, 9, '最后一个插头也拔了', '9 月 24 日　Sora', 'OpenAI 停服说明　／　xAI 版本公告');
  const u = ease(t, 1.1, 2.9);
  relay(
    t,
    3.68,
    () => {
      place(338, 647, 0.8, 0, () => projector(t));
      shape('M510 709 Q684 925 ' + (1011 - 217 * u) + ' ' + (669 + 184 * u), null, ink, 21);
      place(1011 - 217 * u, 669 + 184 * u, 1, 0.42 * u, () => {
        strip(-61, -51, 152, 102, red);
        strip(91, -18, 50, 36, ochre);
        label('API', 11, 19, 45, ivory, roman, 'center');
      });
      print(t, 1.3, '停服', 1086, 471, 66, red);
      copy(t, 1.43, ['4 月 26 日　网页和 App', '9 月 24 日　API'], 1084, 572, 61, 725);
    },
    () => {
      rule(t, 3.7, 0.48, 985, 719, 801, blue);
      label('9 月 21 日　Grok 4.7', 988, 806, 61, red);
      label('API 起价和 4.6 一样。', 988, 896, 59, ink);
    },
  );
}
function astra(t) {
  kicker(
    t,
    9,
    '先向部分机构开放',
    '9 月 3 日　GPT-6 Astra',
    'OpenAI 发布页　／　ARC Prize 模型日　／　15 日 TypeSafe 开放 Jev 早期访问',
  );
  const u = ease(t, 1, 3.36);
  dial(426, 646, 248, 0.95 * u, red, -Math.PI, Math.PI);
  print(t, 1.67, val(4) + '%', 427, 782, 79, blue, roman, 371, 'center');
  copy(t, 1.21, ['OpenAI 宣布分批推出，', '再逐步开放给付费用户。'], 817, 488, 60, 953);
  note(
    t,
    2.45,
    'ARC-AGI-2　半私有验证集',
    ['榜单所列模型日期为 9 月 2 日。', '推理强度为 max。'],
    817,
    668,
    961,
  );
}
export function sep(t) {
  if (t < 7)
    return pan(
      t,
      6,
      [1, 0],
      () => astra(t),
      () => flowPage(t - 6),
    );
  const s = t - 6;
  if (s > 18.55)
    return pan(
      s,
      19.51,
      [1, 0],
      () => tariff(s - 7.72),
      () => port(s - 19.48),
    );
  pan(
    s,
    8,
    [0, 1],
    () => flowPage(s),
    () => tariff(s - 7.72),
  );
}
function flowPage(t) {
  kicker(
    t,
    9,
    '水流的方程，会有奇点吗？',
    '9 月 8 日　数学手稿',
    '据 OpenAI 公告　／　原创水流示意　／　9 月 9 日 B 站旧评匿名转述',
  );
  place(1044, 493, 1, 0, () => waves(t));
  relay(
    t,
    4.32,
    () => {
      copy(
        t,
        1.26,
        ['OpenAI 称，光滑外力下的', '三维不可压缩 NS 方程，', '有解能在有限时间内爆破。'],
        109,
        463,
        55,
        878,
      );
      fade(ease(t, 3.44, 3.68), () => box(1229, 574, 335, 124, paper, 6));
      stamp(1396, 641, '尚待核验', t, 3.44, red, 59);
    },
    () => {
      rule(t, 4.33, 0.52, 114, 738, 850, blue);
      label('次日有人打趣', 116, 821, 53, blue);
      label('自己的《数学分析》明天才到。', 112, 921, 65, ink);
    },
  );
}
function tariff(t) {
  kicker(
    t,
    9,
    '等到傍晚六点，输出半价',
    '9 月 10 日　DeepSeek',
    'DeepSeek 9 月 10 日价表　／　梁文峰、梁文谷为网友玩笑　／　8 月 17 日 LINUX DO 留言匿名转述',
  );
  const turn = ease(t, 3.3, 4.35);
  const flip = ease(t, 4.18, 4.65);
  const [peak, idle] = pval('paper-08');
  dial(427, 579, 213, turn, red, Math.PI / 3, Math.PI / 6);
  label(
    turn < 1 ? '17:' + String(Math.floor(turn * 60)).padStart(2, '0') : '18:00',
    427,
    507,
    58,
    blue,
    sans,
    'center',
  );
  // Slide only the last piece of type as the hour hand crosses the tariff boundary.
  place(0, 93, 1, 0, () => {
    box(213, 706, 428, 138, paper, 8, ink, 4);
    label('梁文', 267, 811, 106, ink);
    within(box(480, 712, 132, 124, null), () => {
      label('峰', 481, 811 - 137 * flip, 106, blue);
      label('谷', 481, 948 - 137 * flip, 106, red);
    });
    work(t, 4.17, 4.66, 590, 822 - 104 * flip, red, [825, 830]);
  });
  print(t, 1.05, 'V4.1 Flash　每百万输出 token', 780, 449, 57, blue, sans, 1012);
  const next = ease(t, 5.94, 6.48);
  fade(1 - 0.58 * turn, () => print(t, 1.55, '高峰 ' + peak + ' 元', 778, 596, 96, ink));
  print(t, 4.02, '闲时 ' + idle + ' 元', 1321, 596, 96, red);
  if (turn) line(1215, 559, 1215 + 73 * turn, 559, red, 7);
  if (turn > 0.94) shape('M1289 559l-19 -16v32Z', red, red);
  fade(1 - next, () => {
    print(t, 1.83, '北京时间　工作日高峰', 785, 726, 55, blue, sans);
    print(t, 2.13, '9—12 时、14—18 时', 785, 824, 73, ink);
    print(t, 2.39, '其余时间都算闲时。', 786, 917, 55, ink);
  });
  fade(next, () =>
    place(0, 49 * (1 - next), 1, 0, () => {
      rule(t, 5.97, 0.53, 780, 657, 1014, blue);
      label('八月调价时，就有人担心', 785, 740, 52, blue, sans);
      label('会不会白天休息，', 779, 839, 79, ink);
      label('改到晚上上班？', 779, 937, 79, red);
    }),
  );
}
