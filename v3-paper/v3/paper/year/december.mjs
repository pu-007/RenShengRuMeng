import { Path2D } from '@napi-rs/canvas';
import {
  val,
  pval,
  relay,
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
  pointer,
  ease,
  mix,
  tau,
  kicker,
  print,
  copy,
  screw,
  strip,
  pan,
  rule,
} from './desk.mjs';

function laptop(t, desktop) {
  const u = desktop ? 1 : ease(t, 0.2, 2.35),
    h = 36 + 373 * u;
  const lid = box(-386, -h, 772, h, blue, 26, ink, 8);
  hatch(lid, -386, -h, 772, h, ink, 9, 0.27);
  box(-355, -h + 21, 710, h - 32, paper, 9, ink, 4);
  if (desktop) {
    const p = ease(t, 0, 1.36),
      stop = ease(t, 1.31, 1.89);
    label('工作文稿', -293, -293, 46, blue);
    line(-293, -260, 297, -260, ink, 3);
    for (let j = 0; j < 3; j++)
      line(
        -289,
        -196 + 50 * j,
        -258 + 470 * ease(t, 0.01 + 0.42 * j, 0.5 + 0.42 * j),
        -196 + 50 * j,
        blue,
        6,
      );
    box(110, -145, 191, 86, stop > 0.84 ? blue : red, 13, ink, 4);
    label(stop > 0.84 ? '已接管' : '停止', 204, -86, 41, ivory, sans, 'center');
    pointer(-339 + 387 * p + 88 * stop, -295 + 110 * p + 74 * stop, red, 0, 1.24);
  } else
    fade(ease(u, 0.68, 0.94), () => {
      const y = -h * 0.5;
      label('Qwen4', 0, y - 34, 74, ink, roman, 'center');
      label('35B-A3B', 0, y + 41, 53, red, roman, 'center');
      const p = ease(t, 1.97, 3.44);
      box(-235, y + 84, 470, 22, ivory, 7, ink, 3);
      box(-232, y + 87, 464 * p, 16, blue, 6);
      work(t, 1.97, 3.44, -232 + 464 * p, y + 90, red);
    });
  shape('M-394 0H394 L461 102 H-461Z', ivory, ink, 6);
  for (let i = 0; i < 3; i++)
    for (let j = 0; j < 14; j++) box(-341 + j * 49 - i * 6, 13 + i * 21, 39 + i * 2, 14, ink, 3);
  strip(-459, 102, 919, 22, blue);
  line(-70, 88, 70, 88, ink, 5);
}
function local(t) {
  kicker(
    t,
    12,
    '电脑上，又多了个帮手',
    '4 日、14 日　Strata 与 Skydive',
    'Strata 更新、OpenAI 公告　／　Skydive 首发限部分地区、套餐，18 日支持 Windows　／　1 日 JetBrains 公布自愿离职方案',
  );
  const swap = ease(t, 2.9, 3.25);
  place(1353, 792, 0.94, 0, () => {
    fade(1 - swap, () => laptop(t, false));
    fade(swap, () => laptop(t - 2.99, true));
  });
  relay(
    t,
    2.78,
    () => {
      print(t, 1.08, '4 日　Strata 支持本地运行', 112, 458, 57, blue);
      print(t, 1.37, 'Qwen4-35B-A3B 量化版', 110, 565, 65, ink, sans, 793);
    },
    () => {
      rule(t, 2.8, 0.54, 114, 641, 768, red);
      label('14 日　Skydive', 111, 744, 73, red);
      label('能在 Mac 上点按、打字，', 110, 837, 61, ink);
      label('人可以随时叫停。', 110, 920, 61, ink);
    },
  );
}
function block(t) {
  kicker(
    t,
    12,
    '哪些请求会被拦下来？',
    '12 月 18 日　Anthropic',
    'Anthropic 公告　／　22 日 Newsweek 报道有用户呼吁抵制　／　澎湃新闻转述腾讯公告，24 日 QClaw 停运',
  );
  relay(
    t,
    2.93,
    () => {
      const shut = ease(t, 1.28, 2.48);
      for (let j = 0; j < 3; j++) {
        const x = 109 + ((t * 140 + j * 232) % 689) * (1 - 0.54 * shut);
        place(x + 49, 591 + j * 45, 0.74, 0, () => {
          box(-63, -41, 126, 82, paper, 4, ink, 4);
          shape('M-63 -41 L0 3 L63 -41', null, ink, 3);
        });
      }
      strip(694, 510, 139, 264, blue);
      screw(764, 558, 28);
      place(762, 552, 1, -1.1 + 1.1 * shut, () => {
        strip(-294, -24, 305, 48, red);
        for (let j = 0; j < 6; j++) line(-271 + 45 * j, -18, -247 + 45 * j, 18, ivory, 10);
      });
      print(t, 1.1, '从下一版 Opus 起', 946, 471, 68, blue);
      copy(t, 1.38, ['出于安全考虑，默认拦截', '部分预训练研究任务。'], 950, 573, 60, 850);
    },
    () => {
      rule(t, 2.93, 0.56, 935, 728, 831, red);
      label('21 日　Anthropic 发布', 942, 822, 61, red);
      label('Opus 5.6 和 Sonnet 5.6', 938, 923, 68, ink, sans, 848);
    },
  );
}
function intelligence(t, late) {
  const rows = pval(late ? 'paper-22' : 'paper-21');
  const color = late ? red : blue;
  const version = late ? 'v5.1.1' : 'v4.0';
  kicker(
    t,
    12,
    'Intelligence Index  ' + version,
    (late ? '12 月 29 日' : '2 月 18 日') + '　Artificial Analysis',
    late
      ? 'Artificial Analysis 公开榜选录　／　全为 Max，Opus 采用 Default Fallback　／　分数取整'
      : 'Artificial Analysis 2 月 19 日文章首图选录　／　含预发布测试　／　除 Opus 外，原图未细列推理力度',
  );
  print(t, 1.02, late ? '年末换题 · 九项' : '年初实测 · 十项', 1798, 318, 57, color, sans, 585, 'right');
  rows.forEach(([name, score], i) => {
    const start = 0.8 + 0.16 * i;
    const y = 453 + i * 142;
    const length = (690 * Math.round(score)) / 80;
    const u = ease(t, start, start + 0.63);
    print(t, start, name, 112, y, 61, ink, sans, 795);
    fade(u, () => {
      line(953, y + 8, 1639, y + 8, '#b39568', 2);
      const bar = box(953, y - 57, Math.max(1, length * u), 62, color, 3);
      hatch(bar, 951, y - 56, length * u + 5, 66, '#ffebbd55', 10, -0.48, 2);
    });
    work(t, start, start + 0.63, 953 + length * u, y - 4, color, [890, y + 60]);
    print(t, start + 0.15, String(Math.round(score)), 1790, y, 90, color, roman, 138, 'right');
  });
  if (late) print(t, 1.31, '换过题，分数不能直接相减。', 1795, 946, 45, ink, sans, 805, 'right');
}
function progress(t) {
  kicker(
    t,
    12,
    '同一把尺，再量一次',
    '12 月 29 日　Artificial Analysis',
    'AA 模型日期　／　各取榜上最高分档，Opus 5.6 用 Default Fallback　／　Progress Index v1 同尺度估计，分数取整',
  );
  print(t, 0.98, 'Progress Index v1', 1798, 321, 58, red, sans, 600, 'right');
  const rows = pval('paper-23');
  for (const [i, [name, date, score]] of rows.entries()) {
    const later = i % 2;
    const x = later ? 1100 : 112;
    const y = i < 2 ? 501 : 788;
    const col = later ? red : blue;
    const at = later ? 1.93 : 1.07;
    print(t, at, date.slice(5).replace('-', '.') + '   ' + name.split(' (')[0], x, y, 62, ink, sans, 680);
    const setting = name.split('(')[1].split(/[,)]/)[0];
    print(t, at, setting, x, y + 101, 53, col, sans);
    print(t, at, String(Math.round(score)), x + 674, y + 108, 109, col, roman, 206, 'right');
    rule(t, at, 0.52, x, y + 138, 677, col);
    if (later) {
      const u = ease(t, 1.46, 1.94);
      fade(u, () => {
        line(862, y + 47, 862 + 161 * u, y + 47, ink, 7);
        shape('M' + (862 + 161 * u) + ' ' + (y + 47) + ' l-33 -15 v30Z', ink);
      });
    }
  }
  print(t, 0.98, '年初型号 · 同版回估', 114, 397, 43, blue, sans);
  print(t, 1.75, '年末型号 · 同版回估', 1101, 397, 43, red, sans);
}
function comparison(t) {
  const exit = ease(t, 4.63, 5.52);
  fade(1 - exit, () =>
    kicker(
      t,
      12,
      '再看二月那套图形题',
      '12 月 11 日　ARC-AGI-2',
      'ARC Prize 同一半私有验证分组　／　十一月 GPT-6.2 Astra 同为 95.8%',
    ),
  );
  const values = [val(1), val(4), val(2)];
  const colors = [blue, ochre, red];
  const rows = ['2 月 19 日　Gemini 3.1 Pro 预览版', '9 月 2 日　GPT-6 Astra', '12 月 11 日　GPT-6.3 Astra'];
  const x = 496 - 56 * exit,
    y = 668 - 139 * exit;
  place(x, y, 1, 0, () => {
    for (let i = 0; i < 3; i++) {
      const start = 0.98 + 0.34 * i,
        r = 239 - i * 42 + (100 + i * 42) * exit;
      const u = ease(t, start, start + 0.89);
      const angle = tau * (mix(values[i] / 100, 1, exit) * u) - Math.PI * 0.5;
      fade(1 - (i === 0 ? 0.82 : 1) * exit, () => {
        oval(0, 0, r, r, null, '#957e5e65', 18);
        const p = new Path2D();
        p.arc(0, 0, r, -Math.PI * 0.5, angle);
        shape(p, null, colors[i], 19);
        work(t, start, start + 0.89, r * Math.cos(angle), r * Math.sin(angle), colors[i], [350, 50]);
      });
      fade(1 - exit, () => {
        print(t, start, rows[i], 876 - x, 473 + i * 159 - y, 49, ink, undefined, 679);
        print(
          t,
          start + 0.27,
          values[i] + '%',
          1800 - x,
          473 + i * 159 - y,
          70,
          colors[i],
          roman,
          244,
          'right',
        );
        rule(t, start, 0.97, 881 - x, 517 + i * 159 - y, 914, colors[i]);
      });
    }
    fade(1 - exit, () => {
      print(t, 1.3, '距满分', 0, -25, 47, ink, sans, 244, 'center');
      print(
        t,
        1.76,
        (100 - values[0]).toFixed(1) + ' → ' + (100 - values[2]).toFixed(1),
        0,
        36,
        41,
        ink,
        sans,
        244,
        'center',
      );
      print(t, 1.81, '个百分点', 0, 87, 35, ink, sans, 216, 'center');
    });
    fade(exit, () => {
      oval(0, 0, 341, 341, null, ink, 3);
      for (let i = 0; i < 120; i++)
        place(0, 0, 1, (tau * i) / 120, () => line(0, -351, 0, -361 - (i % 5 === 0 ? 11 : 0), ink, 1));
      pointer(320, 0, ink);
      pointer(170, 52, blue);
    });
  });
  fade(1 - exit, () => print(t, 1.8, '二月未细列推理强度，后两次均为 max。', 884, 932, 42, blue, sans, 904));
}
export function dec(t) {
  const pages = [
    local,
    block,
    (s) => intelligence(s, false),
    (s) => intelligence(s, true),
    progress,
    comparison,
  ];
  const starts = [0, 5.47, 10.97, 15.67, 20.37, 25.42];
  const next = starts.findIndex((at, i) => i > 0 && t < at + 0.65);
  if (next < 0) return comparison(t - starts.at(-1));
  pan(
    t,
    starts[next],
    next % 2 ? [1, 0] : [0, 1],
    () => pages[next - 1](t - starts[next - 1]),
    () => pages[next](t - starts[next]),
  );
}
