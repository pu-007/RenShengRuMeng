import {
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
  label,
  mid,
  badge,
  title,
  tag,
  fade,
  head,
  drag,
  within,
  shape,
  strip,
  film,
  card,
  wheel,
  screw,
  projector,
  pval,
} from './page.mjs';
// Running the same drawn film through the same machine makes the second shutdown legible.
export function sora(f, september = false) {
  const u = ease(f, september ? 25 : 88, september ? 81 : 169);
  head(
    september ? 9 : 4,
    september ? '9 月 24 日' : '4 月 26 日',
    'Sora　放映室',
    'OpenAI 帮助中心　／　Sora 停服与数据导出说明　·　放映机为手绘示意',
  );
  title(f, september ? '还记得四月那台放映机吗？' : '窗口关了，作品怎么带走？');
  const y = 644;
  if (!september) {
    const loaded = ease(f, 28, 85);
    const x = 592 + 390 * u;
    shape('M532 554 L1809 375 V814 L532 617 Z', '#edc36f45', null);
    within(box(x, 380, 1800 - x, 417, null), () => film(f / 30, x, 558, 1520, 0.77));
    place(1580, 745 - 23 * u, 1, -0.044, () => {
      box(-205, -62, 410, 126, '#d5a75e', 8, ink, 6);
      box(-216, -83, 223, 47, '#d5a75e', 6, ink, 5);
      box(-219, -49, 441, 150, ivory, 6, ink, 5);
      mid('导出作品', 0, 51, 65, ink);
    });
    fade(loaded, () => {
      label('网页和 App 停服', 634, 484, 77, red);
    });
    drag(f, 88, 169, 650, 575, 1479, 729, 77);
    fade(ease(f, 168, 190), () => {
      box(552, 517, 764, 316, paper);
      label('帮助页列出了', 588, 638, 72, ink);
      label('数据导出步骤。', 588, 754, 75, blue);
      tag(f - 203, 1571, 501, '收好', -0.08);
    });
  } else {
    const a = 1500 - 316 * u,
      b = 566 + 173 * u;
    box(172, 488, 1593, 360, '#bb8d4222', 9);
    strip(1570, 468, 150, 197, blue);
    strip(1574, 527, 54, 24, ink);
    strip(1574, 588, 54, 24, ink);
    shape('M373 711 Q837 949 ' + a + ' ' + b, null, ink, 19);
    place(a, b, 1, 0.46 * u, () => {
      strip(-187, -57, 199, 116, red);
      strip(12, -43, 76, 21, ink);
      strip(12, 22, 76, 21, ink);
      mid('API', -86, 22, 69, ivory, roman);
    });
    label('4 月 26 日　网页、App 停服', 656, 471, 62, ink);
    fade(ease(f, 57, 78), () => {
      badge(604, 599, 288, '9 月 24 日', red);
      label('API 停服', 924, 607, 86, ink);
    });
    drag(f, 25, 81, 1472, 568, 1158, 736, 0);
  }
  place(331, y, 0.93, 0, () => projector(Math.min(f, september ? 81 : 169) / 30));
  if (!september)
    fade(ease(f, 200, 225), () => {
      line(466, 808, 556, 843, ink, 8);
      badge(563, 859, 184, 'API');
      label('接口还在', 796, 874, 61, blue);
    });
}

function proof(x, y, a, angle) {
  place(x, y, 1, angle, () => {
    card(-193, -88, 386, 176);
    mid('二月刊校样', 0, 21, 59);
    for (let i = 0; i < 7; i++) oval(-137 + 46 * i, -55, 5, 5, ink);
    if (a > 0) tag(a, 126, -63, '已交', -0.17);
  });
}
export function assignment(f, again = false) {
  head(
    again ? 8 : 5,
    again ? '8 月 31 日' : '5 月 7 日',
    'Hermes Agent',
    'Nous Research　／　Hermes Agent ' + (again ? 'v0.21.0' : 'v0.13.0') + ' 版本说明　·　排报任务示意',
  );
  title(f, again ? '五月那份校样，还能改道吗？' : '一份校样，谁接着做？');
  const y = 596;
  if (!again) {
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
    fade(ease(f, 31, 51) * (1 - ease(f, 117, 144)), () =>
      mid('工单记着上一步的进度。', 1240, 784, 68, blue),
    );
    drag(f, 118, 195, 705, 598, 1202, 598, 52);
    fade(ease(f, 213, 238), () => label('换个助手，也能接着干。', 127, 794, 75, blue));
  } else {
    const a = ease(f, 31, 88),
      b = ease(f, 100, 157),
      v = ease(f, 83, 105);
    for (const side of [-1, 1]) {
      line(775, 629, 1545, 629 + side * 157, ink, 7);
      mid(side < 0 ? '重排标题' : '继续校对', 1647, 655 + side * 157, 58, side < 0 ? red : blue);
    }
    line(143, 629, 775, 629, ink, 7);
    place(775, 629, 1, 0.202 - 0.404 * v, () => strip(0, -17, 400, 34, red));
    screw(769, 629, 26);
    proof(302 + 473 * a + 500 * b, 629 - 102 * b, -1, -0.12 * b);
    drag(f, 83, 105, 1147, 695, 1147, 551, 0);
    fade(ease(f, 41, 60), () => label('能改派任务', 113, 462, 65, blue));
    fade(ease(f, 120, 140), () => label('中途叫停，也能留下已有结果。', 106, 860, 67, ink));
  }
}
export function clock(f) {
  head(
    9,
    '9 月 10 日',
    'DeepSeek V4.1 Flash',
    'DeepSeek 价表　／　“梁文谷”与作息担忧据 8 月 17 日 LINUX DO 留言，匿名转述',
  );
  const v = ease(f, 104, 152),
    change = ease(f, 146, 169),
    night = ease(f, 206, 233);
  const [peak, idle] = pval('paper-08');
  place(493, 537, 1, 0, () => {
    oval(0, 0, 329, 329, paper, ink, 8);
    oval(0, 0, 312, 312, null, blue, 3);
    for (let i = 0; i < 60; i++)
      place(0, 0, 1, (i * Math.PI) / 30, () => line(0, -304, 0, i % 5 ? -289 : -276, ink, i % 5 ? 2 : 6));
    for (let i = 1; i <= 12; i++)
      mid(
        '' + i,
        247 * Math.sin((Math.PI * i) / 6),
        23 - 247 * Math.cos((Math.PI * i) / 6),
        57,
        ink,
        roman,
      );
    place(0, 0, 1, ((5 + v) * Math.PI) / 6, () => shape('M-14 31 L0 -163 L14 31Z', red, ink, 3));
    place(0, 0, 1, v * 2 * Math.PI, () => line(0, 37, 0, -201, ink, 9));
    screw(0, 0, 18);
    box(-104, -155, 208, 72, paper, 5, ink, 2);
    mid(v === 1 ? '18:00' : '17:' + String(Math.floor(v * 60)).padStart(2, '0'), 0, -95, 57, blue, roman);
  });
  card(240, 741, 512, 154);
  label('梁文', 315, 851, 102);
  within(box(522, 758, 121, 118, null), () => {
    label('峰', 526, 852 - 148 * change, 102, blue);
    label('谷', 526, 1000 - 148 * change, 102, red);
  });
  drag(f, 140, 169, 633, 865, 633, 749, 0);
  label('等到六点，输出半价', 880, 324, 92, ink, undefined, 'left', 944);
  label('每百万输出 token', 887, 434, 60, blue, sans);
  label('高峰 ' + peak + ' 元', 888, 564, 83, ink);
  fade(change, () => label('闲时 ' + idle + ' 元', 1325, 564, 86, red));
  fade(1 - night, () => {
    label('工作日高峰　北京时间', 886, 701, 51, blue, sans, 'left', 526);
    label('9—12 时、14—18 时', 886, 809, 55, ink, undefined, 'left', 531);
  });
  fade(night, () => {
    line(888, 620, 1816, 620, red, 4);
    label('八月调价时，就有人担心', 885, 708, 61, blue);
    label('会不会改到夜里上班？', 882, 837, 84, red, undefined, 'left', 927);
  });
}
