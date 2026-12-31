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
  projector,
  folding,
  swallow,
} from '../v8/page.mjs';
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
  reel(stop, -80, 466, 0.81, 2600, 0.064);
  fade(a, () => {
    box(759, 418, 338, 247, paper, 7, red, 8);
    oval(992, 517, 50, 50, red);
    swallow(
      919 + 834 * ease(f, 180, 280),
      561 - 142 * ease(f, 180, 280) - 30 * Math.sin(ease(f, 180, 280) * Math.PI),
      0.57,
      f * 0.28,
    );
  });
  drag(f, 81, 138, 1733, 595, 1088, 641, 22);
  fade(1 - ease(f, 138, 159), () => {
    label('文字、图片、音频、视频都能作输入。', 112, 764, 68, ink);
    label('2 月 11 日快讯　Codex 能在独立工作区跑测试。', 112, 867, 52, blue, sans);
  });
  fade(ease(f, 159, 174), () => {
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
}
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
    const x = 578 + 431 * u;
    shape('M532 554 L1809 375 V814 L532 617 Z', '#edc36f45', null);
    within(box(x, 380, 1800 - x, 444, null), () => reel(f, x, 608 - 52 * u, 0.74, 1840, 0.123));
    place(1580, 745 - 23 * u, 1, -0.044, () => {
      box(-205, -62, 410, 126, '#d5a75e', 8, ink, 6);
      box(-216, -83, 223, 47, '#d5a75e', 6, ink, 5);
      box(-219, -49, 441, 150, ivory, 6, ink, 5);
      mid('导出作品', 0, 51, 65, ink);
    });
    fade(loaded, () => {
      label('网页和 App 停服', 634, 484, 77, red);
    });
    drag(f, 88, 169, 650, 575, 1388, 683, 53);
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
    // The ribbon retracts along the lens axis as the plug leaves its socket.
    const shut = ease(f, 22, 68);
    within(box(575, 488, 745 * (1 - shut), 196, null), () => reel(f, 572, 551, 0.485, 1660, 0.08));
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

// A steady backwards advance of the perforations in the old edition fought
// the birds. Feed the strip from the left, sharing each bird's wing phase
// across a full-frame translation, so a visible cell never resets in place.
function reel(f, x, y, scale, width, slope) {
  place(x, y, scale, -slope, () => {
    const strip = box(0, 0, width, 282, ink);
    within(strip, () => {
      const travel = 7.3 * f;
      for (let j = -1; j < width / 33 + 1; j++) {
        const dx = j * 33 + (travel % 33);
        for (const row of [8, 261]) box(dx, row, 17, 13, ivory, 2);
      }
      for (let j = -1; j < width / 320 + 1; j++) {
        const dx = j * 320 + (travel % 320);
        const index = j - Math.floor(travel / 320);
        const phase = f * 0.2 + 1.32 * index;
        const tile = box(dx + 4, 31, 306, 219, '#fff1cd', 6);
        within(tile, () => {
          oval(dx + 214, 112, 55, 55, red);
          swallow(dx + 168 + 11 * Math.sin(phase * 0.45), 143 - 8 * Math.sin(phase * 0.45), 0.68, phase);
        });
      }
    });
  });
}
