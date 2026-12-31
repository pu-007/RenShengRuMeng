import { once } from 'node:events';
import { writeFileSync } from 'node:fs';
import {
  c,
  sheet,
  finish,
  ink,
  red,
  blue,
  ivory,
  roman,
  sans,
  ease,
  mix,
  place,
  fade,
  label,
  line,
  box,
  within,
  oval,
  pointer,
  tau,
  setType,
  paper,
} from '../year/desk.mjs';
import { sep } from '../year/summer.mjs';

function element(f) {
  const open = ease(f, 7, 24);
  const fold = ease(f, 156, 181);
  const angle = -0.092 + 0.06 * open + Math.sin(f * 0.057) * 0.009 + 0.13 * fold;
  const x = mix(420, 830, fold),
    y = mix(613, 444, fold);
  const size = mix(0.81 + 0.19 * open, 0.083, fold);
  place(x, y + 48 * (1 - open), size, angle, () => {
    box(-238, -254, 504, 529, '#6d4d2f40');
    box(-253, -270, 504, 529, paper, 0, ink, 7);
    box(-234, -251, 466, 490, null, 0, red, 3);
    label('Ar', 0, 44, 275, blue, roman, 'center');
    line(-182, 77, 182, 77, red, 4);
    label('氩', 0, 201, 109, red, undefined, 'center');
    label('Argon', 0, -153, 73, ink, roman, 'center');
  });
}

function bulletin(f) {
  const hide = 1 - ease(f, 162, 181);
  fade(hide, () => {
    label('模型取名', 105, 131, 78, red);
    label('人间消息', 1802, 128, 58, ink, undefined, 'right');
    line(102, 171, 1818, 171, ink, 7);
    line(102, 183, 1818, 183, ink, 2);
    setType(f, 3, 16, '这个名字，在哪儿见过？', 566, 127, 80, ink);
    const enter = ease(f, 5, 18);
    fade(enter, () => {
      label('Gemini 4 Argon', 798, 355, 131, ink, roman);
      label('Gemini 4 系列首款模型', 803, 464, 79, blue, sans, 'left', 993);
    });
    const draw = ease(f, 21, 85);
    line(828, 548, 828, 548 + 281 * draw, blue, 5);
    for (const [i, [date, action]] of [
      ['9 月 30 日公布', '先向部分网络防御团队开放'],
      ['10 月 13 日', '付费 API 开放'],
    ].entries()) {
      const u = ease(f, 18 + i * 50, 30 + i * 50);
      const y = 579 + i * 206;
      fade(u, () => {
        oval(828, y - 22, 15, 15, ivory, red, 7);
        label(date, 880, y, 61, red, sans);
        label(action, 878 + (1 - u) * 52, y + 96, 76, ink, undefined, 'left', 956);
      });
    }
    line(104, 940, 1816, 940, ink, 3);
    label('据 Google 公告、Gemini 4 安全报告及 Gemini API 更新日志', 1808, 1009, 43, blue, sans, 'right');
  });
  element(f);
  // As the card contracts, move its symbol to the argon cell in the following table.
  for (let i = 0; i < 7; i++) {
    const a = (tau * i) / 7,
      u = ease(f, 163, 181);
    fade(u, () =>
      pointer(
        960 + (835 - 684 * u) * Math.cos(a),
        540 + (415 - 297 * u) * Math.sin(a),
        [ink, red, blue][i % 3],
        a - 0.68,
      ),
    );
  }
}

function paint(f) {
  c.save();
  c.lineJoin = c.lineCap = 'round';
  c.fillStyle = '#fff';
  c.fillRect(0, 0, 1920, 1080);
  const turn = ease(f, 0, 14);
  if (turn < 1)
    place(960, 540 - 1080 * turn, 1.036, 0, () => {
      c.translate(-960, -540);
      sep((958 + f) / 30);
    });
  place(0, 1080 * (1 - turn), 1, 0, () => {
    within(box(0, 0, 1920, 1080, '#fff'), () => bulletin(f));
    if (turn < 1) line(0, 0, 1920, 0, blue, 6);
  });
  finish();
  c.restore();
}
const [first, end, ...rest] = process.argv.slice(2);
if (first === 'sample') {
  for (const n of [end, ...rest]) {
    paint(Number(n));
    writeFileSync('out/v6/work/draft-' + n + '.jpg', sheet.toBuffer('image/jpeg', 94));
  }
} else
  for (let f = Number(first); f < Number(end); f++) {
    paint(f);
    if (!process.stdout.write(sheet.data())) await once(process.stdout, 'drain');
  }
