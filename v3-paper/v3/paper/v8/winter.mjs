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
  title,
  tag,
  fade,
  mouse,
  head,
  drag,
  within,
  shape,
  hatch,
  strip,
  card,
  screw,
  val,
  pval,
  finish,
  tau,
} from './page.mjs';
import { gate } from '../year/summer.mjs';
import { elementsPage } from '../v7/elements.mjs';
export function argon(f) {
  const fold = ease(f, 156, 181);
  fade(1 - fold, () => {
    head(
      9,
      '9 月 30 日',
      '模型取名',
      'Google　／　Gemini 4 安全报告第 6 页　·　9 月 30 日、10 月 13 日官方公告',
    );
    title(f, '这个名字，在哪儿见过？', 103, 318, 107);
    label('Gemini 4 Argon', 800, 443, 100, ink, roman);
    label('Gemini 4 系列首款模型', 807, 541, 67, blue, sans);
    label('9 月 30 日公布', 804, 652, 63, red);
    label('先给部分网络防御团队试用', 804, 739, 60, ink, undefined, 'left', 681);
    fade(ease(f, 74, 93), () => {
      label('10 月 13 日', 804, 861, 63, red);
      label('付费 API 开放', 1217, 861, 66, ink);
    });
  });
  place(
    mix(420, 842, fold),
    mix(624, 408, fold),
    (0.84 + 0.16 * ease(f, 0, 21)) * (1 - 0.916 * fold),
    -0.07 + 0.07 * fold,
    () => {
      card(-234, -254, 468, 508);
      mid('Argon', 0, -134, 73, ink, roman);
      mid('Ar', 0, 44, 246, blue, roman);
      line(-164, 79, 164, 79, red, 4);
      mid('氩', 0, 205, 102, red);
    },
  );
  drag(f, 132, 179, 312, 782, 844, 416, 24);
}
export function table(f) {
  finish();
  place(80, 0, 1760 / 1920, 0, () => {
    const u = ease(f, -2, 29);
    within(box(0, 0, 1920, 1080, null), () => {
      place(830, 444, 1 + 0.03 * (1 - u), 0, () => {
        c.translate(-830, -444);
        elementsPage(Math.max(32, f));
      });
    });
    if (f < 35) drag(f, 0, 23, 830, 445, 832, 363, 6);
  });
}
export function prototype(f) {
  head(
    10,
    '10 月 31 日',
    'DeepSeek 研究原型',
    'DeepSeek Harness Team　／　dsh-superagent 原型仓库首次公开提交',
  );
  title(f, '工单派出去，报告送回来');
  const a = ease(f, 24, 79),
    b = ease(f, 94, 151),
    u = a - b;
  for (const [i, x] of [336, 1140].entries()) {
    const slot = box(x - 205, 605, 410, 256, blue, 19, ink, 6);
    hatch(slot, x - 204, 610, 411, 246, '#fff3c62c', 13, 0.6, 2);
    strip(x - 168, 634, 336, 42, ink);
    mid(i ? '独立会话' : '主会话', x, 781, 67, ivory);
    screw(x - 165, 820, 11);
    screw(x + 165, 820, 11);
  }
  const x = 336 + 804 * u,
    y = 565 - 98 * Math.sin((tau * u) / 2);
  place(x, y, 1, 0.16 * Math.cos(Math.PI * u), () => {
    card(-142, -89, 284, 178);
    shape('M-135 -77 L0 6 L135 -77', null, ink, 4);
    mid(a < 1 ? '工单' : '报告', 0, 62, 53, a < 1 ? ink : red);
  });
  if (f > 85 && f < 152) mouse(x + 98, y + 68, a === 1 && b === 0 ? 'wait' : 'background', f, 89);
  fade(ease(f, 105, 124), () => {
    label('dsh-superagent', 1390, 512, 60, ink, roman, 'left', 421);
    tag(f - 117, 1595, 651, '研究原型');
  });
}
let orbit;
export async function loadOrbit() {
  orbit = await loadImage('out/v8/work/orbit.png');
}
export function octoberTurn(f) {
  const u = ease(f, 0, 15);
  c.drawImage(orbit, -1920 * u, 0);
  place(1920 * (1 - u), 0, 1, 0, () => {
    box(0, 0, 1920, 1080, '#fff');
    prototype(0);
    finish();
  });
}
export function history(f) {
  head(
    11,
    '11 月 11 日',
    '《持械入宋》',
    '新华网　11 月 11 日采访　／　前十季集数据 11 月 8 日《中国经营报》',
  );
  title(f, '看完短剧，有人做了宋史网站');
  const u = ease(f, 30, 91);
  gate(452, 771, 0.81, Math.min(f / 30 + 1.2, 3));
  place(1343, 604, 0.92, 0.04 - 0.04 * u, () => {
    card(-441, -203, 882, 472);
    strip(-426, -188, 852, 83, blue);
    for (let j = 0; j < 3; j++) oval(-378 + j * 44, -146, 11, 11, paper);
    mid('宋史', 0, -15, 70, red);
    for (let i = 0; i < 4; i++)
      line(-360, 43 + 46 * i, -360 + (700 - 44 * (i % 3)) * u, 43 + 46 * i, ink, 6);
  });
  drag(f, 20, 76, 687, 676, 1212, 614, 108);
  fade(ease(f, 82, 104), () => {
    box(105, 789, 681, 103, paper);
    mid('前十季约一千集', 445, 864, 68, blue);
  });
}
export function physics(f) {
  head(
    11,
    '11 月 12 日',
    'TheoPhysEval',
    '预印本作者修订稿　／　realistic 轨，允许上网查资料、运行脚本，按最终答案计分',
  );
  title(f, '五十道理论物理题，答对几道？', 103, 312, 90);
  card(111, 384, 817, 478);
  for (let j = 0; j < 50; j++) {
    const x = 176 + (j % 10) * 76,
      y = 456 + Math.floor(j / 10) * 84;
    oval(x, y, 22, 22, ivory, ink, 2.6);
    if (j < 49 && f > j + 19) shape('M' + (x - 15) + ' ' + y + 'l14 15 30 -42', null, red, 7);
  }
  label('GPT-6 Astra + Codex', 981, 446, 72, ink, roman);
  fade(ease(f, 55, 70), () => label(val(23), 989, 667, 169, red, roman));
  fade(ease(f, 75, 99), () => {
    label('作者估算，平均每题不到 3 美元。', 990, 828, 53, blue, sans, 'left', 822);
  });
}
export function jobs(f) {
  head(
    12,
    '12 月 1 日',
    'JetBrains',
    'JetBrains 博客　／　指针改编自 Sam Toki Mouse Cursors 3–7　© 2022 SAM TOKI STUDIO　CC BY-NC-SA 3.0',
  );
  title(f, '公司给了一个选择');
  const u = ease(f, 9, 38);
  place(724, 611 + 366 * (1 - u), 1, -0.044 * (1 - u), () => {
    card(-610, -171, 1220, 389);
    mid('自愿离职补偿方案', 0, -39, 98, red);
    line(-522, 4, 522, 4, blue, 3);
    mid('符合条件的员工自己决定是否接受。', 0, 131, 63, ink, undefined, 1110);
  });
  drag(f, 82, 120, 1346, 826, 1303, 484, 30);
}

export function index(f, late = false) {
  const col = late ? red : blue;
  head(
    12,
    late ? '12 月 29 日' : '2 月 18 日',
    'Artificial Analysis',
    late
      ? 'AA 公开榜　／　四款均用 Max，Opus 用 Default Fallback　／　分数取整'
      : 'AA 2 月 19 日文章首图　／　含预发布测试，除 Opus 外未细列推理强度',
  );
  label('Intelligence Index ' + (late ? 'v5.1.1' : 'v4.0'), 101, 313, 98, ink, roman);
  right(late ? '年末换题 · 九项' : '年初实测 · 十项', 1825, 308, 70, col);
  pval(late ? 'paper-22' : 'paper-21').forEach(([name, score], i) => {
    const y = 450 + i * 135;
    const u = ease(f, 2 + i * 7, 32 + i * 7);
    const x = 916 + Math.round(score) * 9.7 * u;
    label(name, 106, y, 64, ink, sans, 'left', 783);
    line(916, y + 14, 1616, y + 14, '#ab9274', 2);
    if (u) {
      const bar = box(916, y - 58, x - 916, 64, col, 2);
      hatch(bar, 916, y - 58, x - 916, 66, '#ffeaaa66', 10, -0.3, 2);
    }
    fade(u, () => right('' + Math.round(score), 1804, y, 97, col, roman));
  });
  if (late) mid('换过题，两版分数不能直接相减', 970, 365, 40, red, sans);
}
export function progress(f) {
  head(
    12,
    '12 月 29 日',
    'Progress Index v1',
    'Artificial Analysis　／　榜单高分档，Opus 5.6 用 Default Fallback　·　推理预算可能不同，分数取整',
  );
  mid('同一把尺，回估年初和年末', 960, 317, 98);
  for (const [i, [model, date, score]] of pval('paper-23').entries()) {
    const x = i % 2 ? 1068 : 100,
      y = i < 2 ? 453 : 728;
    const col = i % 2 ? red : blue;
    const u = ease(f, i % 2 ? 41 : 0, i % 2 ? 61 : 16);
    fade(u, () => {
      label(
        date.slice(5).replace('-', '.') + '　' + model.split(' (')[0],
        x,
        y,
        67,
        ink,
        sans,
        'left',
        753,
      );
      label(model.split('(')[1].split(/[,)]/)[0], x, y + 109, 61, col, sans);
      right('' + Math.round(score), x + 742, y + 110, 115, col, roman);
      line(x, y + 142, x + 745, y + 142, col, 4);
    });
    if (i % 2) {
      const a = ease(f, 19, 49);
      fade(a, () => {
        line(875, y + 42, 875 + 131 * a, y + 42, ink, 6);
        place(875 + 131 * a, y + 42, 1, 0, () => shape('M0 0l-30 -14v28Z', ink));
      });
    }
  }
  drag(f, 17, 47, 872, 495, 1002, 495, 0);
}
export function arc(f) {
  head(
    12,
    '12 月 11 日',
    'ARC-AGI-2',
    'ARC Prize　／　同一半私有验证分组，11 月 GPT-6.2 Astra 也得了 95.8%',
  );
  label('再看二月那套图形题', 99, 326, 103);
  const model = ['2.19　Gemini 3.1 Pro 预览版', '9.02　GPT-6 Astra', '12.11　GPT-6.3 Astra'];
  for (const [i, n] of [val(1), val(4), val(2)].entries()) {
    const u = ease(f, 3 + 10 * i, 47 + 10 * i),
      col = [blue, '#935821', red][i],
      r = 220 - 51 * i,
      y = 479 + i * 141;
    oval(410, 621, r, r, null, '#9a774c44', 26);
    c.beginPath();
    c.arc(410, 621, r, -Math.PI / 2, -Math.PI / 2 + (n / 100) * tau * u);
    c.lineWidth = 27;
    c.strokeStyle = col;
    c.stroke();
    fade(ease(f, 1 + i * 10, 17 + i * 10), () => {
      label(model[i], 741, y, 61, ink, sans, 'left', 752);
      right(Number(n).toFixed(1) + '%', 1826, y, 94, col, roman);
    });
  }
  label('二月未细列推理档，后两款用 max。', 738, 877, 50, blue, sans);
}
