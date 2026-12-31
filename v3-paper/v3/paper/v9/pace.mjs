import {
  box,
  line,
  oval,
  ink,
  paper,
  ivory,
  red,
  blue,
  ochre,
  roman,
  sans,
  place,
  ease,
  label,
  mid,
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
  strip,
  film,
  card,
  wheel,
  rollers,
  wheelLabel,
} from '../v8/page.mjs';
function proof(x, y, a, angle) {
  place(x, y, 1, angle, () => {
    card(-193, -88, 386, 176);
    mid('二月刊校样', 0, 21, 59);
    for (let i = 0; i < 7; i++) oval(-137 + 46 * i, -55, 5, 5, ink);
    if (a > 0) tag(a, 126, -63, '已交', -0.17);
  });
}
export function assignment(f) {
  head(
    5,
    '5 月 7 日',
    'Hermes Agent',
    'Nous Research　／　Hermes Agent v0.13.0 版本说明　·　排报任务示意',
  );
  title(f, '一份校样，谁接着做？');
  const y = 596;
  for (const dy of [-24, 24]) line(189, y + dy, 1736, y + dy, ink, 6);
  const slide = ease(f, 40, 111) + ease(f, 122, 194) + ease(f, 210, 264);
  for (let j = 0; j < 4; j++) {
    const x = 268 + j * 448;
    wheel(x, y, 63, slide * 4, 9);
    mid(['待领', '排版', '校对', '关单'][j], x, 482, 67, slide >= j ? red : blue);
  }
  const x = 268 + 448 * slide;
  line(x, y, x, 738, ink, 7);
  proof(x, 761, f - 264, 0.09 * Math.sin(slide * Math.PI * 2));
  fade(ease(f, 31, 51) * (1 - ease(f, 116, 132)), () =>
    mid('工单记着上一步的进度。', 1382, 784, 66, blue, undefined, 814),
  );
  drag(f, 118, 195, 705, 598, 1202, 598, 52);
  fade(ease(f, 191, 205), () => label('换个助手，也能接着干。', 127, 794, 75, blue));
}
export function lab(f) {
  head(
    6,
    '6 月 17 日',
    'Maria 自动化实验室',
    'OpenAI 与 Molecule.one　／　项目报告　·　两轮筛选，液面为示意',
  );
  const raised = ease(f, 169, 205),
    travel = ease(f, 12, 140),
    pin = ease(f, 105, 167);
  title(f, '机器筛完，谁来复验？', 91, 312, 94, 1190);
  fade(ease(f, 35, 51), () => {
    label('10,080', 94, 519, 207, red, roman);
    label('次反应', 747, 500, 75);
  });
  const start = ease(f, 99, 114);
  fade(start, () => {
    label('项目平均产率', 1054, 350, 50, blue, sans);
    label('16.6% → 25.2%', 1045, 465, 95, blue, roman);
  });
  rollers(f / 52, 103, 842, 1692);
  within(box(85, 526, 1730, 319, null), () => {
    for (let i = 0; i < 7; i++) {
      const x = 198 + i * 239 - 710 * (1 - travel),
        rise = i === 4 ? 70 * raised : 0;
      place(x, 827 - rise, 0.79, 0, () => {
        const bottle = shape(
          'M-31 -249H31V-154L85 -23Q90 -2 63 0H-63Q-90 -2-85 -23L-31 -154Z',
          paper,
          ink,
          6,
        );
        within(bottle, () => {
          box(-89, -126, 179, 134, i === 4 ? red : blue);
          hatch(bottle, -90, -120, 180, 120, ivory, 9, 0.3, 1);
          for (let j = 0; j < 5; j++)
            oval(-29 + j * 14, -10 - ((f * 1.5 + 37 * j) % 105), 5, 5, ivory);
        });
        strip(-42, -259, 84, 27, ochre);
      });
    }
  });
  const grip = 1680 - 526 * pin;
  const jaw = 593 - 70 * raised;
  line(grip, 506, grip, jaw, ink, 9);
  strip(grip - 74, jaw - 20, 148, 26, blue);
  for (const s of [-1, 1]) strip(grip + s * 39 - 8, jaw, 16, 71, ink);
  if (f > 99 && f < 175) mouse(grip + 63, jaw, 'background', f);
  fade(ease(f, 143, 163), () => {
    box(340, 569, 641, 203, paper, 9, ink, 5);
    mid('实验人员挑出样本', 659, 649, 63);
    mid('再做复验', 659, 737, 74, red);
  });
}

// The drum hits still land at 3442, 3515, 3601. Ink settles before
// the needle so the viewer can read the numbers in their final columns.
export function poll(f) {
  head(
    7,
    '7 月 24 日',
    '青年 AI 调查',
    '后浪研究所　／　1,008 名受访者，三道题分别统计　·　比例限本次样本',
  );
  mid('做得快，心里就有底吗？', 960, 315, 107);
  const dials = [
    [373, 12, 82, '约九成', blue, 0.9, '认可 AI 提高效率'],
    [960, 91, 155, '13.5%', '#95621f', 0.135, '对未来更有把握'],
    [1547, 170, 241, '30.5%', red, 0.305, '焦虑自评四或五分'],
  ];
  for (const [x, start, end, text, color, metric, fact] of dials) {
    const u = ease(f, start, end);
    const theta = u * metric * 2 * Math.PI;
    fade(ease(f, start - 12, start + 3), () => {
      wheelLabel(x, 589, 201, u * metric, text, color);
      fade(ease(f, start, start + 17), () => mid(fact, x, 869, 59, ink, undefined, 545));
      if (u > 0 && u < 1)
        mouse(x + 149 * Math.sin(theta), 589 - 149 * Math.cos(theta), 'background', f, 82);
    });
  }
  for (const [x, start] of [
    [598, 73],
    [1185, 147],
  ]) {
    const u = ease(f, start, start + 28);
    if (u) line(x, 589, x + 136 * u, 589, ink, 3);
  }
  fade(ease(f, 198, 217), () => mid('五分制', 1547, 698, 43, red, sans));
}
export function julyWire(f) {
  head(7, '7 月 28 日、31 日', '月底快讯', 'MCP 社区新版规范　／　MiniMax 模型发布记录');
  badge(104, 346, 263, '28 日');
  label('MCP 更新规范', 410, 358, 77, ink, undefined, 'left', 515);
  label('让软件接上外面的工具', 111, 487, 67, blue);
  const u = ease(f, 10, 62);
  line(123, 710, 449 + 180 * u, 710, ink, 18);
  strip(360 + 236 * u, 641, 182, 139, red);
  mid('MCP', 451 + 236 * u, 732, 51, ivory, roman);
  strip(542 + 236 * u, 670, 74, 21, ink);
  strip(542 + 236 * u, 731, 74, 21, ink);
  strip(778, 616, 141, 188, blue);
  drag(f, 13, 62, 436, 651, 670, 649, 8);
  line(981, 242, 981, 860, ink, 4);
  fade(ease(f, 22, 38), () => {
    badge(1047, 346, 250, '31 日', red);
    label('MiniMax H3', 1336, 354, 75, ink, roman);
    label('新的视频模型上线', 1045, 487, 68, blue);
    const opening = ease(f, 63, 94);
    if (opening > 0 && f < 135)
      within(box(1041, 532, 787 * opening, 347, null), () => film(f / 30, 1000, 619, 1465, 0.77));
  });
}
