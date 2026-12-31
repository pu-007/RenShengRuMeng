import { Path2D } from '@napi-rs/canvas';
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
  thread,
  hatch,
  strip,
  film,
  card,
  flash,
  dial,
  rollers,
  wheelLabel,
} from './page.mjs';
import { gate } from '../year/summer.mjs';
export function knob(f) {
  head(5, '5 月 28 日', 'Claude Opus 4.8', 'Anthropic　／　Opus 4.8 发布公告　·　旋钮为示意');
  const u = ease(f, 34, 93);
  place(467, 561, 1, 0, () => dial(0, 0, 280, u));
  title(f, '想多久，自己调', 852, 375, 96, 928);
  label('在 claude.ai 上，', 861, 560, 62, blue, sans);
  label('用户可以调节', 864, 670, 64);
  label('思考力度。', 862, 790, 83, red);
  if (f < 102)
    mouse(467 - 223 * Math.cos(u * 2.38 + 0.44), 561 - 223 * Math.sin(u * 2.38 + 0.44), 'background', f);
}
export function june(f) {
  head(6, '6 月 1 日、16 日', '新模型快讯', 'MiniMax、智谱　／　发布记录　·　上下文按厂商说明');
  const open = ease(f, 10, 59);
  line(930, 246, 930, 248 + 614 * open, ink, 5);
  flash(f, 0, 103, 341, 765, '1 日', 'MiniMax M3', '能在对话里调用工具。');
  flash(f, 34, 1010, 341, 792, '16 日', 'GLM-5.2', '上下文达百万 token。');
  for (let j = 0; j < 3; j++)
    place(442, 712, 0.86, j * 0.18 * open, () => {
      strip(-222, -86, 444, 174, paper);
      for (let i = 0; i < 3; i++) line(-172, i * 36 - 46, 128, i * 36 - 46, ink, 4);
    });
  for (let i = 6; i >= 0; i--) {
    const x = 1160 + 77 * i * open;
    place(x, 715, 1, i * 0.03, () => {
      box(-90, -93, 178, 210, paper, 4, ink, 4);
      for (let k = 0; k < 4; k++) line(-64, k * 36 - 54, 40, k * 36 - 54, blue, 4);
    });
  }
  drag(f, 45, 97, 627, 752, 1591, 666, 70);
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
  fade(ease(f, 39, 66), () => {
    label('10,080', 94, 519, 207, red, roman);
    label('次反应', 747, 500, 75);
  });
  const start = ease(f, 100, 129);
  fade(start, () => {
    label('项目平均产率', 1054, 366, 50, blue, sans);
    label('16.6% → 25.2%', 1045, 498, 95, blue, roman);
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
          for (let j = 0; j < 5; j++) oval(-29 + j * 14, -10 - ((f * 1.5 + 37 * j) % 105), 5, 5, ivory);
        });
        strip(-42, -259, 84, 27, ochre);
      });
    }
  });
  const grip = 1680 - 526 * pin;
  const jaw = 593 - 70 * raised;
  line(grip, 521, grip, jaw, ink, 9);
  strip(grip - 74, jaw - 20, 148, 26, blue);
  for (const s of [-1, 1]) strip(grip + s * 39 - 8, jaw, 16, 71, ink);
  if (f > 99 && f < 175) mouse(grip + 63, jaw, 'background', f);
  fade(ease(f, 170, 204), () => {
    box(340, 569, 641, 203, paper, 9, ink, 5);
    mid('实验人员挑出样本', 659, 649, 63);
    mid('再做复验', 659, 737, 74, red);
  });
}
export function kimi3(f) {
  head(7, '7 月 16 日', 'Kimi K3', '月之暗面　／　Kimi K3 技术博客　·　插画示意');
  title(f, '一张图，也能读', 104, 350, 112, 1200);
  const u = ease(f, 15, 73);
  place(454, 637, 0.88, -0.1 + 0.1 * u, () => {
    card(-320, -198, 640, 396);
    oval(157, -84, 58, 58, red);
    shape('M-290 160 L-118 -67 L24 72 L125 -17 L290 160Z', blue, ink, 5);
  });
  label('Kimi K3 发布', 830, 554, 81, red);
  label('支持原生视觉', 836, 699, 61, blue, sans);
  thread(f, 8, 63, 127, 481, 719, 817);
}
export function poll(f) {
  head(
    7,
    '7 月 24 日',
    '青年 AI 调查',
    '后浪研究所　／　1,008 名受访者，三道题分别统计　·　比例限本次样本',
  );
  const reveal = ease(f, 89, 121),
    anxiety = ease(f, 169, 207);
  mid('做得快，心里就有底吗？', 960, 315, 107);
  const x = 960 - 368 * reveal - 219 * anxiety;
  for (const [j, xx, delta, text, colour, metric, fact] of [
    [0, x, 1, '约九成', blue, 0.9, '认可 AI 提高效率'],
    [1, 1333 - 373 * anxiety, reveal, '13.5%', '#95621f', 0.135, '对未来更有把握'],
    [2, 1547, anxiety, '30.5%', red, 0.305, '焦虑自评四或五分'],
  ]) {
    const anim = ease(f, [12, 91, 170][j], [82, 155, 241][j]);
    fade(delta, () => {
      wheelLabel(xx, 589, 201, anim * metric, text, colour);
      mid(fact, xx, 869, 59, ink, undefined, 545);
      if (anim > 0 && anim < 1)
        mouse(
          xx + 149 * Math.sin(anim * metric * Math.PI * 2),
          589 - 149 * Math.cos(anim * metric * Math.PI * 2),
          'background',
          f,
          89,
        );
    });
  }
  fade(anxiety, () => mid('五分制', 1547, 697, 41, red, sans));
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
  fade(ease(f, 42, 63), () => {
    badge(1047, 346, 250, '31 日', red);
    label('MiniMax H3', 1336, 354, 75, ink, roman);
    label('新的视频模型上线', 1045, 487, 68, blue);
    within(box(1041, 532, 787, 347, null), () => film(f / 30, 1000, 619, 1465, 0.77));
  });
}
export function anonymous(f) {
  head(
    8,
    '8 月 3、12、20 日',
    '八月快讯',
    'MiniMax 开放说明　／　OpenRouter 匿名预览页　／　xAI 8 月 12 日公告',
  );
  flash(f, 0, 97, 310, 1124, '3 日', 'MiniMax H3', '开放部分权重与代码');
  line(100, 548, 1212, 548, ink, 4);
  fade(ease(f, 29, 50), () => {
    badge(104, 648, 224, '12 日', red);
    label('Grok 4.6 发布', 358, 655, 66, ink);
  });
  fade(ease(f, 67, 87), () => {
    badge(103, 809, 226, '20 日', red);
    label('Ox Alpha 匿名预览', 360, 823, 84);
    tag(f - 91, 1488, 647, '谁做的？');
  });
  drag(f, 104, 151, 1812, 436, 1623, 646);
}
export function drama(f) {
  head(8, '8 月 21 日', 'AI 短剧', '据新华网 11 月 11 日主创访谈　／　《持械入宋》首季上线日');
  gate(508, 724, 0.91, Math.min(2.5, f / 30));
  title(f, '《持械入宋》', 899, 390, 121, 890);
  label('首季在红果上线', 981, 542, 83, red);
  fade(ease(f, 42, 62), () => {
    label('五名现代队员带着装备，', 981, 690, 59);
    label('一头闯进了北宋。', 981, 797, 62);
  });
  drag(f, 48, 94, 519, 859, 502, 354);
}
export function ox(f) {
  head(
    8,
    '8 月 26 日',
    '匿名模型揭名',
    'OpenRouter 事后补注　／　智谱发布记录　·　8 月 26 日为厂商发布日',
  );
  mid('Ox Alpha 背后是谁？', 960, 343, 109);
  const turn = ease(f, 25, 58);
  place(953, 632, 1, 0, () => {
    c.scale(Math.max(0.02, Math.abs(1 - turn * 2)), 1);
    card(-661, -183, 1322, 366);
    if (turn < 0.5) {
      mid('Ox Alpha', 0, -10, 134, ink, roman);
      mid('stealth/ox-alpha', 0, 105, 66, red, roman);
    } else {
      mid('智谱　GLM-5.3-Flash', 0, -4, 104, red);
      mid('身份据平台后续补注', 0, 105, 61, blue, sans);
    }
  });
  drag(f, 18, 56, 1663, 646, 1303, 774);
}
export function astra(f) {
  head(
    9,
    '9 月 3 日',
    'GPT-6 Astra',
    'OpenAI 官网公告　／　ARC Prize 榜单模型日为 9 月 2 日，推理强度 max',
  );
  title(f, '谁先用上 GPT-6 Astra？', 94, 336, 104, 1382);
  label('先向部分机构开放，', 96, 517, 82);
  label('再逐步开放给付费用户。', 96, 638, 82);
  line(103, 702, 1236, 702, blue, 4);
  fade(ease(f, 59, 84), () => {
    label('ARC-AGI-2 半私有分组', 104, 839, 61, blue, sans);
    label('95.0%', 914, 840, 97, red, roman);
  });
}
export function fluid(f) {
  head(9, '9 月 8 日', '数学手稿', 'OpenAI 公告　／　水流为手绘示意　·　研究宣称尚待核验');
  title(f, '水流的方程，会有奇点吗？');
  label('OpenAI 称，光滑外力下的', 101, 490, 61);
  label('三维不可压缩 NS 方程，', 101, 600, 62);
  label('有解会在有限时间内爆破。', 99, 719, 63, red, undefined, 'left', 863);
  place(1041, 448, 1, 0, () => waves(f / 30));
  tag(f - 69, 1222, 686, '待核验');
  drag(f, 26, 64, 1777, 774, 1311, 570);
}
export function grok(f) {
  head(9, '9 月 21 日', 'Grok 4.7', 'xAI　／　Grok 4.6 与 4.7 公告，比较 API 起价');
  mid('Grok 4.7', 697, 523, 169, ink, roman);
  mid('API 起价和 4.6 一样', 708, 719, 83, red);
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
