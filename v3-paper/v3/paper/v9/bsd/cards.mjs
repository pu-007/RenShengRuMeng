import { readFileSync, writeFileSync } from 'node:fs';
import { once } from 'node:events';
import {
  c,
  sheet,
  ink,
  blue,
  red,
  ivory,
  roman,
  sans,
  label,
  box,
  line,
  place,
  within,
  fade,
  ease,
  hatch,
  finish,
} from '../../year/desk.mjs';
import { ashes } from '../../year/ashes.mjs';
import { mathPage } from '../../v7/math.mjs';

const { strong, anonymous, lift, turn, end } = JSON.parse(readFileSync('v9/bsd/cuts.json'));
const { events } = JSON.parse(readFileSync('math/events.json'));
const [, , manuscript, repository] = events;
const stack = [
  ['12.19', 'OpenAI', 'BSD 秩猜想　解法提案'],
  ['12.23', '克雷数学研究所', '回应 19 日提案，仍需深入理解'],
  [manuscript.date, manuscript.by, '强 BSD　12.25 版手稿待核'],
];
function topMatter(count) {
  label('数学快讯', 106, 110, 80, red);
  label('2026', 480, 106, 55, ink, roman);
  label('人间消息', 1810, 105, 60, ink, undefined, 'right');
  line(110, 139, 1810, 139, ink, 6);
  for (const [i, [date, name, caption]] of stack.slice(0, count).entries()) {
    const y = 158 + 68 * i;
    box(110, y, 1700, 66, '#ebdfc9', 0, ink, 2);
    label(date, 144, y + 48, 46, blue, roman);
    label(name, 378, y + 48, 42, ink, sans);
    label(caption, 1765, y + 48, 43, ink, sans, 'right');
  }
}
function plate(y, color, date, source, action) {
  box(110, y, 1700, 1002 - y, '#fffdf6', 0, ink, 4);
  const header = box(110, y, 1700, 124, color);
  hatch(header, 112, y, 1696, 124, '#ffefc721', 10, -0.42, 2);
  label(date, 155, y + 93, 90, ivory, roman);
  label(source, 518, y + 91, 77, ivory, sans, 'left', 788);
  label(action, 1754, y + 90, 72, ivory, sans, 'right', 418);
}
function pending(text, y) {
  box(1268, y - 93, 488, 120, null, 5, red, 5);
  label(text, 1512, y, 86, red, sans, 'center', 443);
}
function strongCard(f) {
  plate(294, blue, manuscript.date, manuscript.by, '手稿入库');
  strongBody(f);
}
function strongBody(f) {
  label(strong.title, 154, 588, 139);
  pending(strong.status, 570);
  label(strong.scope, 157, 722, 91, blue, sans);
  line(155, 782, 1755, 782, ink, 3);
  label(strong.claim, 153, 927, 101, ink, undefined, 'left', 1604);
  // The previous late insert's two mechanical hits now set the version
  // underline and its full stop. Text and baselines are locked throughout.
  const mark = ease(f, 7504, 7509);
  if (mark) line(157, 954, 157 + 353 * mark, 954, red, 8);
  fade(ease(f, 7511, 7515), () => box(526, 946, 16, 16, red, 2));
}
function archiveCard() {
  plate(362, red, repository.date, 'constantterm/gln', repository.edition);
  label(anonymous.title, 149, 629, 110, ink, undefined, 'left', 1617);
  const [prefix] = anonymous.scope.split('ₙ');
  label(prefix, 155, 780, 96, blue, sans);
  label('n', 155 + c.measureText(prefix).width, 801, 68, blue, roman);
  pending(anonymous.status, 775);
  line(154, 836, 1756, 836, ink, 3);
  label(anonymous.authorship, 154, 954, 86, red, sans, 'left', 1606);
}
function bulletin(f) {
  const late = f >= anonymous.at;
  const start = late ? anonymous.at : strong.at;
  const progress = ease(f, start - 1, start + lift);
  topMatter(late ? 3 : 2);
  const top = late ? 362 : 294;
  const offset = (1002 - top) * (1 - progress);
  if (progress < 1) {
    within(box(109, top, 1702, offset, null), () => {
      if (late) {
        box(110, top, 1700, 640, '#ebdfc9', 0, ink, 2);
        place(0, -51, 1, 0, () => strongBody(f));
      } else {
        box(110, top, 1700, 708, '#ebdfc9', 0, ink, 2);
        label('还得读懂证明的每一步', 145, 498, 98);
        label('研究所回应 BSD 提案', 145, 642, 72, blue, sans);
      }
    });
  }
  within(box(104, top - 3, 1712, 1010 - top, null), () =>
    place(0, offset, 1, 0, () => {
      if (late) archiveCard();
      else strongCard(f);
    }),
  );
}
function frame(f) {
  c.save();
  c.lineJoin = c.lineCap = 'round';
  box(0, 0, 1920, 1080, '#fff');
  const time = (f - 6728) / 30;
  if (f < strong.at) mathPage(f - 6728);
  else {
    const scroll = ease(f, turn - 1, end - 1);
    if (scroll < 1) place(0, -1080 * scroll, 1, 0, () => bulletin(f));
    if (scroll > 0)
      place(0, 1080 * (1 - scroll), 1, 0, () => {
        box(0, 0, 1920, 1080, '#fff');
        ashes(time);
      });
    finish();
  }
  c.restore();
}
const [mode, ...args] = process.argv.slice(2);
if (mode === 'proof') {
  for (const f of args.map(Number)) {
    frame(f);
    writeFileSync('out/v9/bsd/work/' + f + '.png', sheet.toBuffer('image/png'));
  }
} else {
  for (let f = Number(mode); f < Number(args[0]); f++) {
    frame(f);
    if (!process.stdout.write(sheet.data())) await once(process.stdout, 'drain');
  }
}
