import { readFileSync, writeFileSync } from 'node:fs';
import { once } from 'node:events';
import {
  c,
  sheet,
  finish,
  ink,
  red,
  blue,
  ivory,
  sans,
  roman,
  label,
  line,
  box,
  fade,
  ease,
  place,
  hatch,
  stamp,
  within,
} from '../year/desk.mjs';
import { dec } from '../year/december.mjs';
import { ashes } from '../year/ashes.mjs';

const { events, snapshot } = JSON.parse(readFileSync('math/events.json'));
const clock = snapshot.as_of.slice(5, 16).replace('-', '/').replace('T', ' ');
const lines = snapshot.value.lines.toLocaleString('en-US');

function bulletin(frame) {
  const index = events.findLastIndex((event) => frame >= event.at);
  const event = events[index];
  const late = index === events.length - 1;
  const elapsed = frame - event.at;
  const rise = ease(elapsed, 0, 7 - index);
  const color = late || index === 1 ? red : blue;
  label('数学快讯', 106, 110, 80, red);
  label('2026', 480, 106, 55, ink, roman);
  label('人间消息', 1810, 105, 60, ink, undefined, 'right');
  line(110, 139, 1810, 139, ink, 6);
  const top = 158 + index * 68;
  for (let i = 0; i < index; i++) {
    const old = events[i];
    const progress = i === index - 1 ? rise : 1;
    const y = 158 + i * 68;
    const height = 66 + (1 - progress) * (838 - i * 68);
    box(110, y, 1700, height, '#ebdfc9', 0, ink, 2);
    within(box(111, y, 1698, height, null), () => {
      label(old.date, 144, y + 48, 46, blue, roman);
      label(old.by, 378, y + 48, 42, ink, sans);
      label(old.strip, 1765, y + 48, 43, ink, sans, 'right');
      if (progress < 1) label(old.title, 145, y + 248 - 65 * progress, 98, ink);
      if (progress < 1) label(old.detail, 145, y + 392 - 65 * progress, 72, blue, sans);
    });
  }
  const shift = index ? (1060 - top) * (1 - rise) : -141 * (1 - rise);
  place(0, shift, 1, late ? -0.045 * (1 - rise) : 0, () => {
    box(110, top, 1700, 1002 - top, '#fffdf6', 0, ink, 4);
    const band = box(110, top, 1700, 116, color);
    hatch(band, 112, top, 1696, 116, '#ffefc721', 10, -0.42, 2);
    label(event.date, 154, top + 88, 86, ivory, roman);
    label(event.by, 520, top + 85, 70, ivory, sans);
    if (!late) label(event.edition, 1754, top + 82, 57, ivory, sans, 'right');
    else stamp(1545, top + 59, event.edition, elapsed, 4, ivory, 58, -0.055);
    const y = top + (late ? 242 : 280);
    const flash = ease(elapsed, 2, 5) - ease(elapsed, 6, 9);
    fade(flash, () => box(135, y - 105, 1645, 137, '#ffda87'));
    label(event.title, 154, y, late ? 106 : 110, ink, undefined, 'left', 1606);
    if (late) {
      const [prefix, rest] = event.detail.split('ₙ');
      label(prefix, 157, y + 100, 72, blue, sans);
      const x = 157 + c.measureText(prefix).width;
      label('n', x, y + 113, 49, blue, roman);
      label(rest, x + 32, y + 100, 72, blue, sans);
    } else label(event.detail, 157, y + 146, 80, blue, sans, 'left', 1590);
    if (late) {
      label(event.status, 158, y + 196, 62, red, sans);
      line(152, 828, 1760, 828, ink, 3);
      label('全库 Lean 源文件合计 ' + lines + ' 行', 155, 905, 55, ink, sans, 'left', 908);
      const { passed, running, capacity_no_verdict: large } = snapshot.value;
      label(
        '机检 ' + passed + ' 过 / ' + running + ' 在跑 / ' + large + ' 超限无结论',
        1757,
        905,
        51,
        red,
        sans,
        'right',
        666,
      );
      label(
        'constantterm/gln　·　据 A. V. Sutherland　·　北京时间 ' + clock,
        154,
        976,
        51,
        blue,
        sans,
        'left',
        1610,
      );
    } else {
      line(150, 809, 1760, 809, ink, 3);
      label(event.status, 153, 919, 65, red, sans, 'left', 1610);
    }
  });
}

function paint(frame) {
  const time = frame / 30;
  const turn = ease(time, 30.03, 30.97);
  c.save();
  c.fillStyle = '#fff';
  c.fillRect(0, 0, 1920, 1080);
  c.lineJoin = c.lineCap = 'round';
  if (frame < events[0].at) {
    // Lift just the incoming AA sheet to the top edge during its original pan.
    const source = time + 10.97;
    const offset = 1080 * (1 - ease(source, 10.32, 11.62));
    place(960, 540, 1 + 0.036 * ease(source, 0, 39), 0, () => {
      c.translate(-960, -540 - offset);
      within(box(0, offset, 1920, 1080, null), () => dec(source));
    });
  } else {
    place(0, -1080 * turn, 1, 0, () => bulletin(frame));
    if (turn > 0)
      place(0, 1080 * (1 - turn), 1, 0, () => {
        box(0, 0, 1920, 1080, '#fff');
        ashes(time);
      });
  }
  finish();
  c.restore();
}

if (process.argv[2] === 'stills') {
  for (const frame of process.argv.slice(3)) {
    paint(Number(frame));
    writeFileSync('out/math/test-' + frame + '.jpg', sheet.toBuffer('image/jpeg', 90));
  }
} else {
  for (let f = Number(process.argv[2]); f < Number(process.argv[3]); f++) {
    paint(f);
    if (!process.stdout.write(sheet.data())) await once(process.stdout, 'drain');
  }
}
