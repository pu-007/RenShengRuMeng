import {
  c,
  ink,
  paper,
  red,
  blue,
  roman,
  sans,
  ivory,
  place,
  fade,
  box,
  label,
  line,
  oval,
  hatch,
  ease,
  tau,
} from '../year/desk.mjs';
import { drag, mouse, click } from './players.mjs';
export * from '../year/desk.mjs';
export { drag, mouse, click };
export const months = '一 二 三 四 五 六 七 八 九 十 十一 十二'.split(' ');
export function type(f, at, span, str, x, y, size, col = ink, width = 1690, face) {
  const u = ease(f, at, at + span),
    n = Math.floor(str.length * u);
  const letters = str.slice(0, n);
  label(letters, x, y, size, col, face, 'left', width);
  if (n > 0 && n < str.length) {
    const dx = x + Math.min(c.measureText(letters).width, width);
    line(dx + 6, y - size * 0.8, dx + 6, y + 4, red, 5);
  }
}
export function mid(text, x, y, size, col = ink, face, w = 1650) {
  label(text, x, y, size, col, face, 'center', w);
}
export function right(text, x, y, size, col = ink, face, w = 1680) {
  label(text, x, y, size, col, face, 'right', w);
}
export function head(month, date, section, credit) {
  label(months[month - 1] + '月', 94, 137, 99, red);
  const start = month >= 11 ? 442 : 345;
  line(start - 28, 48, start - 28, 137, ink, 3);
  label('2026', start, 90, 50, ink, roman);
  label('人间消息', start, 138, 34, blue, sans);
  mid(section, 975, 127, 73, ink, undefined, 665);
  right(date, 1828, 127, 56, blue, sans, 482);
  line(92, 171, 1828, 171, ink, 7);
  line(92, 181, 1828, 181, ink, 2);
  source(credit);
}
export function source(credit) {
  line(92, 907, 1828, 907, ink, 3);
  label(credit, 96, 958, 42, blue, sans, 'left', 1730);
}
export function card(x, y, w, h, fill = paper, edge = ink) {
  box(x + 11, y + 15, w, h, '#432c1c38');
  box(x, y, w, h, fill, 3, edge, 5);
  box(x + 11, y + 11, w - 22, h - 22, null, 0, edge, 1.8);
}
export function badge(x, y, w, text, colour = blue) {
  const band = box(x, y - 67, w, 91, colour, 3, ink, 3);
  hatch(band, x, y - 67, w, 91, '#fff7eb21', 8, 0.6, 1);
  mid(text, x + w / 2, y, 57, ivory, sans, w - 22);
}
export function flash(f, at, x, y, w, date, topic, detail) {
  const u = ease(f, at, at + 17);
  fade(u, () =>
    place(x + 80 * (1 - u), y, 1, 0, () => {
      badge(0, 0, 198, date, red);
      label(topic, 224, 7, 75, ink, undefined, 'left', w - 234);
      line(0, 56, w, 56, ink, 3);
      label(detail, 0, 168, 64, blue, sans, 'left', w);
    }),
  );
}
export function title(f, str, x = 97, y = 333, size = 104, w = 1690) {
  type(f, 1, 24, str, x, y, size, ink, w);
}
export function tag(f, x, y, text, angle = -0.06, col = red) {
  const u = ease(f, 0, 8);
  fade(u, () =>
    place(x, y, 1 + 0.34 * (1 - u), angle, () => {
      const w = text.length * 67 + 48;
      box(-w / 2, -67, w, 124, paper, 8, col, 6);
      box(-w / 2 + 9, -58, w - 18, 106, null, 4, col, 2);
      mid(text, 0, 18, 66, col, undefined, w - 44);
    }),
  );
}
export function thread(f, start, end, x, y, x2, y2, col = blue) {
  const a = ease(f, start, end),
    xx = x + (x2 - x) * a,
    yy = y + (y2 - y) * a;
  if (a > 0) line(x, y, xx, yy, col, 6);
  drag(f, start, end, x, y, x2, y2, 0);
}
export function wheelLabel(x, y, r, amount, labelText, col) {
  oval(x, y, r, r, paper, ink, 6);
  for (let i = 0; i < 60; i++)
    place(x, y, 1, (i * tau) / 60, () => line(0, 12 - r, 0, (i % 5 ? 23 : 33) - r, ink, i % 5 ? 2 : 4));
  c.beginPath();
  c.arc(x, y, r - 52, -Math.PI / 2, tau * amount - Math.PI / 2);
  c.strokeStyle = col;
  c.lineWidth = 27;
  c.stroke();
  const han = /[一-龥]/.test(labelText);
  mid(labelText, x, y + 27, han ? 69 : 89, col, han ? sans : roman, 2 * r - 133);
}
export function turn(f, end, dir = 1) {
  const v = ease(f, end - 15, end);
  if (!v) return;
  const edge = dir === 1 ? 1920 * (1 - v) : 1920 * v;
  box(dir === 1 ? edge : 0, 0, 1920 * v, 1080, '#fff');
  const grad = c.createLinearGradient(edge - 63 * dir, 0, edge + 14 * dir, 0);
  grad.addColorStop(0, '#42261000');
  grad.addColorStop(0.68, '#4226104a');
  grad.addColorStop(0.74, '#ac875d');
  grad.addColorStop(0.9, '#fff2c5');
  grad.addColorStop(1, '#fff');
  box(edge - (dir === 1 ? 63 : 14), 0, 77, 1080, grad);
  mouse(edge, 502 + 66 * Math.sin(Math.PI * v), 'background', f, 112);
}
