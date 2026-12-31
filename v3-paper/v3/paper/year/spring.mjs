import {
  c,
  val,
  paper,
  ink,
  blue,
  red,
  ivory,
  ochre,
  body,
  sans,
  roman,
  place,
  line,
  label,
  shape,
  box,
  oval,
  fade,
  within,
  hatch,
  work,
  ease,
  kicker,
  relay,
  print,
  copy,
  stamp,
  screw,
  wheel,
  dial,
  strip,
  pan,
  rollers,
  film,
  projector,
  rule,
  setType,
  flow,
} from './desk.mjs';

function cart(t, x, y) {
  place(x, y, 1, 0, () => {
    const basket = shape('M-243 -114H231L193 68H-189Z', ivory, ink, 8);
    hatch(basket, -240, -111, 493, 180, blue, 24, -0.24, 6);
    hatch(basket, -240, -111, 493, 180, blue, 24, 0.24, 3);
    shape('M-326 -186H-263L-185 97H193', null, ink, 14);
    line(-338, -186, -269, -186, red, 28);
    for (const side of [-1, 1]) wheel(side * 144, 138, 39, 4 * t);
  });
}
export function jan(t) {
  if (t < 8.25)
    fade(1 - ease(t, 7.58, 8.25), () =>
      kicker(
        t,
        1,
        '买东西，先选哪家？',
        '1 月 20 日　千问',
        '1 月 20 日　苏星河牛通发布体验视频　／　两则留言据 B 站旧评匿名转述',
      ),
    );
  else
    kicker(
      t - 8.2,
      1,
      '公司开始考核 AI 代码',
      '1 月 25 日　Claude',
      'B 站旧评匿名转述　／　月之暗面 Kimi K2.5 技术博客',
    );
  const roll = ease(t, 0.52, 2.97),
    shift = ease(t, 7.5, 9.1);
  const x = 2250 - 812 * roll - 190 * shift;
  fade(1 - shift, () => {
    print(t, 2, '1 月 21 日  ·  一位读者的顾虑', 114, 462, 49, blue, sans);
    copy(t, 2.8, ['要是购物都交给千问，', '以后会不会只在淘宝买？'], 110, 600, 74, 1030);
    setType(t, 5.05, 0.9, '他想先挑用哪个应用。', 114, 884, 65, red);
  });
  place(x, 683 + 925 * shift, 1, -0.07 + 0.12 * shift, () => {
    const h = 120 + 284 * ease(t, 2, 4.1);
    const y = 60 - h;
    box(-189, y + 14, 401, h, '#714a3130', 6);
    const slip = box(-198, y, 393, h, paper, 3, ink, 5);
    within(slip, () => {
      label('购物小票', 0, y + 73, 55, ink, undefined, 'center');
      line(-158, y + 98, 158, y + 98, ink, 3);
      label('先选应用', 0, y + 173, 44, blue, sans, 'center');
      label('再选商品', 0, y + 243, 44, red, sans, 'center');
      for (let i = 0; i < 49; i++) line(-147 + i * 6, y + 279, -147 + i * 6, y + 341, ink, 1 + (i % 5));
    });
    work(t, 2, 4.1, -180, y, red, [0, -100]);
  });
  cart(t, x, 739 + 622 * shift);
  if (shift > 0)
    fade(shift, () => {
      place(1411 + 440 * (1 - shift), 665, 1, 0, () => {
        const clock = box(-312, -264, 624, 527, blue, 54, ink, 8);
        hatch(clock, -312, -264, 624, 527, ink, 11, 0.35);
        dial(0, -74, 166, ease(t, 8.45, 13.4), red, -Math.PI * 0.9, Math.PI * 1.66);
        strip(-236, 119, 472, 88, ivory);
        label('考  勤', 0, 182, 46, ink, undefined, 'center');
        const v = ease(t, 10.16, 11.92);
        box(-186, 202, 372, Math.max(1, v * 59), paper, 3, ink, 3);
      });
      relay(
        t,
        12.22,
        () => {
          print(t, 9.17, '1 月 25 日  ·  一名程序员留言', 115, 467, 48, blue, sans);
          copy(t, 9.47, ['公司考核 AI 代码覆盖率，', '他觉得未必是件好事。'], 112, 593, 64, 960);
        },
        () => {
          rule(t, 12.23, 0.44, 112, 747, 916, red);
          label('1 月 27 日　Kimi K2.5 发布', 110, 837, 64, red);
          label('能自己给多个代理分工。', 111, 925, 60, ink);
        },
      );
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
export function mar(t) {
  kicker(
    t,
    3,
    '“养虾”有多热？',
    '3 月 10 日　OpenClaw',
    '微信指数据《经济参考报》3 月 17 日回顾　／　洗车题据 B 站旧评匿名转述',
  );
  const shift = ease(t, 7.72, 9.06);
  const x = 2210 - 689 * ease(t, 0, 2.82) - 204 * shift;
  place(x, 666, 1 - 0.41 * shift, 0, () => lobster(t, 0, 0));
  fade(1 - 0.51 * ease(t, 10.02, 10.5), () => {
    print(t, 1.02, 'OpenClaw 关键词微信指数', 110, 415, 48, blue, sans);
    const [zero, jan, mar] = val(28);
    const scale = ease(t, 4.37, 6.56);
    // The axis opens multiplicatively. At every instant, y is linear in the index.
    const max = 3000000 * (200000000 / 3000000) ** scale;
    const baseline = 805;
    const y = (value) => baseline - (326 * value) / max;
    const tick = (value) => (value >= 1e8 ? value / 1e8 + ' 亿' : value / 1e4 + ' 万');
    const x1 = 361,
      x2 = 832 - 229 * scale,
      x3 = 1035;
    const show = ease(t, 0.67, 1.25);
    fade(show, () => {
      for (const part of [0, 0.25, 0.5, 0.75, 1]) {
        const index = part * max;
        const yy = y(index);
        line(260, yy, 1094, yy, part ? '#92795483' : ink, part ? 1.5 : 4);
        line(245, yy, 260, yy, ink, 3);
        label(
          part ? tick(Math.round(index / 10000) * 10000) : '0',
          230,
          yy + 11,
          31,
          ink,
          sans,
          'right',
          156,
        );
      }
      line(260, baseline, 260, y(max), ink, 4);
    });
    const u = ease(t, 1.44, 2.69),
      v = ease(t, 6.52, 7.66);
    const px = x1 + (x2 - x1) * u,
      py = y(jan * u);
    fade(ease(t, 0.98, 1.38), () => {
      line(x1, baseline, px, py, blue, 7);
      oval(x1, baseline, 11, 11, ink, paper, 3);
      label(String(zero), x1 - 12, 764, 58, ink, undefined, 'center');
      label('1 月 29 日', x1, 867, 36, ink, sans, 'center');
    });
    work(t, 1.44, 2.69, px, py, blue, [x1, baseline]);
    fade(ease(t, 2.42, 2.69), () => {
      label('1 月 30 日', x2, 867, 36, ink, sans, 'center');
      label(jan / 1e4 + ' 万', x2 - 72 * scale, y(jan) - 36, 65, blue, undefined, 'center');
      oval(x2, y(jan), 12, 12, blue, paper, 3);
    });
    work(t, 4.37, 6.56, 254, 490 + 286 * scale, ink, [x2, y(jan)]);
    if (v > 0) {
      c.save();
      c.setLineDash([14, 18]);
      line(x2 + 15, y(jan) - 9, x2 + 15 + (x3 - x2 - 15) * v, y(jan) - 9 + (y(mar) - y(jan) + 9) * v, red, 5);
      c.restore();
      work(t, 6.52, 7.66, x2 + (x3 - x2) * v, y(jan) + (y(mar) - y(jan)) * v, red, [x2, y(jan)]);
    }
    print(t, 6.21, '3 月 10 日', x3, 867, 36, ink, sans, 218, 'center');
    print(t, 6.01, '虚线仅连接两次观测', 819, 913, 29, blue, sans, 324);
    fade(ease(t, 7.49, 7.66), () => {
      oval(x3, y(mar), 15, 15, red, paper, 3);
      label(mar / 1e8 + ' 亿', x3 + 62, y(mar) - 46, 76, red, undefined, 'right');
    });
    print(t, 8.04, '3 月 10、12、13 日，接连有风险提示。', 111, 950, 35, ink, sans, 697);
  });
  fade(ease(t, 9.4, 9.89), () => {
    const margin = (y) => 1512 + Math.max(0, 33 - Math.abs(y - 566) * 0.5);
    label('3 月 14 日', 1518, 402, 52, red);
    flow('有人问手机助手，去洗车该走路还是开车？', margin, () => 1823, 488, 47, 71, 9, ease(t, 9.21, 10.79));
  });
}
export function apr(t) {
  pan(
    t,
    9,
    [0, 1],
    () => {
      kicker(
        t,
        4,
        '订阅费之外，还得付一笔',
        '4 月 4 日　Claude 计费',
        'TechCrunch　4 月 4 日、10 日　／　OpenClaw 4 月 6 日更新　／　月之暗面 4 月 20 日公告',
      );
      relay(
        t,
        4.6,
        () => {
          copy(t, 1.49, ['在 OpenClaw 等第三方工具里', '调用 Claude，得另外付费。'], 115, 475, 61, 945);
        },
        () => {
          rule(t, 4.6, 0.45, 114, 638, 927, blue);
          label('6 日　OpenClaw 精简接入设置', 115, 721, 53, ink);
          label('20 日　Kimi K2.6 开源', 112, 837, 71, red);
          label('支持长时间编程。', 112, 920, 54, ink);
        },
      );
      const split = ease(t, 2.25, 4.45);
      for (const side of [-1, 1])
        place(1426 + side * 82 * split, 633 + side * (90 + 44 * split), 1, side * 0.12 * split, () => {
          box(-270, -90, 540, 180, paper, 8, ink, 5);
          strip(-263, -82, 68, 164, side < 0 ? blue : red);
          label(side < 0 ? '订阅额度' : '单独付费', 26, 22, 65, side < 0 ? blue : red, undefined, 'center');
          for (let j = 0; j < 27; j++) oval(-262 + j * 20, -87 * side, 5, 5, ink);
          work(t, 2.25, 4.45, 251, -68, side < 0 ? blue : red, [0, 0]);
        });
      print(t, 5.31, '10 日报道　OpenClaw 创始人称账号恢复', 1083, 945, 32, blue, sans, 729);
    },
    () => {
      const s = t - 8.8;
      kicker(s, 4, '窗口关了，作品怎么带走？', '4 月 26 日　Sora', 'OpenAI 帮助页　／　数据导出与停服说明');
      const shut = ease(s, 2.02, 5.02);
      place(398, 646, 0.77, 0, () => projector(t));
      within(box(621, 407, 1179, 307, null), () => film(t, 638 - 605 * shut, 435, 2114, 0.92));
      within(box(604, 396, 1212, 346, null), () => {
        for (const side of [-1, 1]) {
          const x = 1211 + side * 599 * (1 - shut);
          strip(x - (side < 0 ? 609 : 0), 400, 609, 336, blue);
          screw(x + side * 32, 557, 17);
        }
      });
      fade(shut, () => label('放映结束', 1214, 592, 67, ivory, undefined, 'center'));
      relay(
        s,
        5.12,
        () => print(s, 1.82, '网页和 App 停服。', 107, 929, 64, ink),
        () => {
          rule(s, 5.13, 0.58, 837, 782, 945, red);
          label('OpenAI 帮助页列了导出步骤。', 833, 889, 64, red);
        },
      );
    },
  );
}
export function ticket(x, y, text, theta = 0) {
  place(x, y, 0.92, theta, () => {
    box(-171, -83, 361, 184, '#48331b45', 4);
    box(-181, -95, 362, 183, paper, 6, ink, 4);
    strip(-174, -88, 348, 31, red);
    label(text, 0, 23, 47, ink, undefined, 'center', 328);
    line(-145, 57, 145, 57, ink, 2);
    screw(0, -88, 14);
  });
}
function kanban(t) {
  kicker(
    t,
    5,
    '一张工单，谁接着做？',
    '5 月 7 日　Hermes Agent',
    'Nous Research　Hermes Agent ' + val(89) + ' 版本说明　／　以排报任务示意',
  );
  print(t, 1.68, '看板记着进度，换个代理也能接着做。', 114, 433, 61, ink, body, 1660);
  const u = ease(t, 2, 3.57) + ease(t, 3.85, 5.55) + ease(t, 5.85, 7.44);
  for (let j = 0; j < 2; j++) line(202, 554 + 21 * j, 1722, 554 + 21 * j, ink, 5);
  for (let i = 0; i < 4; i++) {
    const x = 264 + i * 467;
    wheel(x, 562, 56, u * 3.7);
    print(
      t,
      1.35 + i * 0.39,
      ['待领', '领任务', '交接', '关单'][i],
      x,
      879,
      56,
      blue,
      undefined,
      307,
      'center',
    );
    if (i > 0)
      print(t, 2 + i * 0.4, ['', '排版代理', '校对代理', '完成'][i], x, 937, 34, ink, sans, 310, 'center');
  }
  const x = 264 + 467 * u;
  line(x, 576, x, 620, ink, 9);
  ticket(x, 703, '二月刊校样', 0.13 * Math.sin(Math.PI * u));
  for (const [i, start] of [2, 3.85, 5.85].entries())
    work(t, start, start + 1.61, x - 114, 639, [red, blue, ink][i], [203 + i * 460, 406]);
  stamp(1734, 771, '已交', t, 7.45, red, 45);
}
export function may(t) {
  pan(
    t,
    8.87,
    [0, 1],
    () => kanban(t),
    () => {
      const s = t - 8.87;
      kicker(
        s,
        5,
        '这道题，要想多久？',
        '5 月 28 日　Claude Opus 4.8',
        'Anthropic 发布公告　／　旋钮为本报示意',
      );
      const turn = ease(s, 1.4, 3.5);
      dial(463, 649, 245, turn);
      work(s, 1.39, 3.5, 463 - 152 * Math.cos(turn * Math.PI), 559 - 79 * Math.sin(turn * Math.PI), red);
      print(s, 1.09, 'Opus 4.8 发布', 873, 531, 91, red);
      copy(s, 1.49, ['在 claude.ai 上，用户可以', '自己调节思考力度。'], 879, 679, 68, 927);
    },
  );
}
export function jun(t) {
  pan(
    t,
    6.73,
    [1, 0],
    () => {
      kicker(
        t,
        6,
        '会用工具，也能读长文',
        '6 月　国产模型',
        'MiniMax 与智谱发布记录　／　上下文长度按厂商说明',
      );
      relay(
        t,
        3.16,
        () => {
          print(t, 0.97, '6 月 1 日　MiniMax M3', 116, 485, 75, blue);
          print(t, 1.34, '能在对话里调用工具。', 114, 587, 61, ink);
        },
        () => {
          rule(t, 3.17, 0.55, 118, 651, 988, red);
          label('6 月 16 日　智谱 GLM-5.2', 114, 777, 75, red);
          label('上下文能装下百万 token。', 115, 886, 63, ink);
        },
      );
      const drop = ease(t, 3.12, 4.41);
      place(1462, 562 + 87 * drop, 1, 0, () => {
        for (let i = 4; i >= 0; i--)
          place(0, -31 * i * drop, 1, i * drop * 0.063, () => {
            box(-202, -136, 422, 346, paper, 5, ink, 5);
            for (let j = 0; j < 5; j++)
              line(-153, -62 + j * 53, 168 - 78 * (j % 2), -62 + j * 53, j ? ink : red, 6);
          });
      });
    },
    () => lab(t - 6.73),
  );
}
function lab(t) {
  kicker(
    t,
    6,
    '两轮筛选，多少次反应？',
    '6 月 17 日　自动化实验室',
    'OpenAI 与 Molecule.one 合作项目报告　／　Maria 实验室动作示意',
  );
  print(t, 1.87, 'Maria 自动化实验室', 110, 462, 51, blue, sans);
  print(t, 1.97, Number(val(27)).toLocaleString('en-US') + ' 次', 104, 633, 139, red, undefined);
  print(t, 3.42, '项目组报告的平均产率', 116, 759, 49, ink);
  print(t, 3.97, '16.6%   →   25.2%', 113, 904, 94, blue, undefined);
  rollers(t, 968, 814, 802);
  const progress = ease(t, 1.15, 5.61);
  const stop = ease(t, 5.19, 6.69);
  for (let i = 0; i < 4; i++) {
    const x = 1056 + 197 * i + 455 * (1 - progress);
    const raised = i === 2 ? stop * 96 : 0;
    place(x, 808 - raised, 1, 0, () => {
      const flask = shape('M-31 -290H31V-154L85 -23Q90 -2 63 0H-63Q-90 -2 -85 -23L-31 -154Z', paper, ink, 6);
      const level = ease(t, 2 + i, 4.6 + i) * 122;
      within(flask, () => {
        box(-95, -level, 194, level + 5, i === 2 ? red : blue);
        hatch(flask, -89, -76, 179, 83, ink, 9, 0.4);
        for (let j = 0; j < 6; j++)
          oval(-33 + j * 13, -12 - ((t * 53 + 37 * j) % Math.max(1, level)), 4, 4, ivory);
      });
      strip(-42, -298, 84, 32, ochre);
    });
  }
  const grip = 1449 + 451 * (1 - ease(t, 3.47, 5.14));
  const y = 475 - stop * 96;
  line(grip, 338, grip, y - 24, ink, 20);
  strip(grip - 82, y - 25, 164, 40, blue);
  for (const s of [-1, 1]) strip(grip + s * 55 - 9, y, 18, 85, ink);
  print(t, 5.06, '实验人员再挑出样本复验。', 1061, 952, 41, red, sans);
}

export function jul(t) {
  pan(
    t,
    12.4,
    [1, 0],
    () => {
      kicker(
        t,
        7,
        '快了以后，心里更有底吗？',
        '7 月 24 日　青年 AI 调查',
        '后浪研究所　1008 名受访者　／　两道不同的问题，比例限本次调查',
      );
      const d = ease(t, 1, 3.6);
      relay(
        t,
        7.15,
        () => {
          for (const [i, x] of [422, 1086].entries()) {
            const u = ease(t, 1.3 + i * 2.3, 4.03 + i * 2.3);
            const pct = i ? Number(val(41)) * 0.01 : 0.9;
            place(x, 633, 0.45 + 0.55 * d, 0, () => {
              dial(0, 0, 212, u * pct, i ? red : blue, -Math.PI, Math.PI);
              label(i ? val(41) + '%' : '约九成', 0, 116, 70, i ? red : blue, undefined, 'center');
              label('0', -151, 37, 26, ink, roman, 'center');
              label('100%', 146, 37, 26, ink, roman, 'center');
            });
            print(
              t,
              1.25 + i * 2.33,
              i ? '觉得未来更有把握' : '认可 AI 提高效率',
              x,
              931,
              56,
              i ? red : blue,
              undefined,
              610,
              'center',
            );
          }
        },
        () => {
          rule(t, 7.16, 0.63, 1378, 430, 419, red);
          print(t, 6.74, '另问焦虑程度', 1379, 537, 59, blue, sans);
          print(t, 7.68, val(63) + '%', 1385, 669, 96, red, roman);
          copy(t, 8.14, ['在五分制自评中，', '选了四分或五分。'], 1383, 778, 51, 411);
        },
      );
    },
    () => {
      const s = t - 12;
      kicker(
        s,
        7,
        '让软件接上外面的工具',
        '7 月 28 日　MCP 新规范',
        'MCP 社区、月之暗面、MiniMax 公告　／　15 日拟人化互动服务办法施行，21 日 OpenAI 和 Hugging Face 披露评估事件',
      );
      relay(
        s,
        3.79,
        () => {
          const u = ease(s, 1.63, 3.18);
          line(122, 547, 451 + 330 * u, 547, ink, 26);
          line(122, 547, 451 + 330 * u, 547, red, 14);
          strip(450 + 330 * u, 456, 238, 182, red);
          for (let i = 0; i < 2; i++) strip(684 + 330 * u, 488 + 89 * i, 92, 28, ochre);
          strip(1049, 413, 717, 273, blue);
          label('工具接口', 1395, 573, 85, ivory, undefined, 'center');
          work(s, 1.63, 3.18, 513 + 330 * u, 491, blue);
          label('MCP', 562 + 330 * u, 576, 65, ivory, roman, 'center');
        },
        () => {
          rule(s, 3.8, 0.51, 114, 740, 1640, blue);
          label('16 日　Kimi K3 发布，能看图。', 113, 831, 65, red);
          label('31 日　MiniMax 推出 H3 视频模型。', 113, 924, 64, ink);
        },
      );
    },
  );
}
