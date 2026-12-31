import { readFileSync } from 'node:fs';
import { Path2D } from '@napi-rs/canvas';
import {
  c,
  line,
  label,
  shape,
  place,
  fade,
  hatch,
  oval,
  box,
  within,
  rule,
  setType,
  ease,
  ink,
  blue,
  red,
  ivory,
  roman,
  body,
  sans,
  tau,
} from '../press.mjs';
export * from '../press.mjs';
export * from '../plates.mjs';
const claims = JSON.parse(readFileSync('../../../content/claims.json')).claims;
const paperClaims = JSON.parse(readFileSync('year/claims.json')).claims;
export const claim = (n) => claims.find((x) => x.id === 'c-' + ('00' + n).slice(-3));
export const val = (n) => claim(n).value;
const pclaim = (id) => paperClaims.find((x) => x.id === id);
export const pval = (id) => pclaim(id).value;
export const paper = '#fffbed';
export function print(t, start, str, x, y, size, col = ink, face = body, limit = 1750, align = 'left') {
  const u = ease(t, start, start + 0.45);
  fade(u, () => label(str, x, y + 17 * (1 - u), size, col, face, align, limit));
}
export function copy(t, start, rows, x, y, size = 50, width = 950, color = ink, lead = 1.48) {
  rows.forEach((s, i) => print(t, start + i * 0.31, s, x, y + i * size * lead, size, color, body, width));
}
// Hold a complete item, then carry the reader's eye down the next rule.
export function relay(t, at, first, second) {
  const u = ease(t, at, at + 0.5);
  fade(1 - 0.66 * u, first);
  fade(u, () => place(0, 52 * (1 - u), 1, 0, second));
}
function masthead(t, deck) {
  const [date, name] = deck.split('　');
  print(t, 0.08, date, 508, 124, 48, ink, sans, 300);
  const left = 834,
    width = 644;
  const u = ease(t, 0.11, 0.66);
  const lit = ease(t, 0.58, 0.78) - ease(t, 0.82, 1.15);
  fade(ease(t, 0, 0.22), () => {
    box(left - 19, 54, width + 38, 97, '#153f43', 9, ink, 3);
    c.save();
    const size = 64;
    label('', left, 125, size, ivory, sans);
    const scale = Math.min(1, width / c.measureText(name).width);
    c.translate(left, 125);
    c.scale(scale, 1);
    const text = name.slice(0, Math.floor(u * name.length));
    c.shadowColor = '#ffac48';
    c.shadowBlur = 19 * lit;
    label(text, 0, 0, size, '#ffda96', sans);
    if (lit) fade(lit, () => label(text, 0, 0, size, '#fff9dd', sans));
    if (u < 1) {
      const cursor = c.measureText(text).width + 4;
      line(cursor, -54, cursor, 4, ivory, 5);
    }
    c.restore();
  });
}
export function kicker(t, month, title, deck, source) {
  const m = '一 二 三 四 五 六 七 八 九 十 十一 十二'.split(' ')[month - 1];
  setType(t, 0.21, 0.52, m + '月', 105, 130, 86, red);
  print(t, 0.12, '2026', month > 10 ? 375 : 327, 125, 42, ink, roman);
  masthead(t, deck);
  print(t, 0.22, '人间消息', 1803, 132, 62, ink, undefined, 408, 'right');
  rule(t, 0.16, 0.96, 108, 173, 1694);
  setType(t, 0.97, 0.81, title, 106, 330, Math.min(121, Math.floor(1650 / title.length)));
  print(t, 1.03, source, 1805, 994, 35, blue, sans, 1670, 'right');
}
export function stamp(x, y, str, t, start, col = red, size = 45, angle = -0.1) {
  const u = ease(t, start, start + 0.22);
  fade(u, () =>
    place(x, y, 1 + 0.85 * (1 - u), angle, () => {
      const w = size * str.length + 49;
      box(-w / 2, -size * 0.89, w, size * 1.68, null, 8, col, 6);
      box(-w / 2 + 8, -size * 0.89 + 8, w - 16, size * 1.68 - 16, null, 5, col, 1.5);
      label(str, 0, size * 0.31, size, col, undefined, 'center', w - 20);
    }),
  );
}
export function path(d, progress, color = ink, width = 4) {
  if (progress <= 0) return;
  const p = new Path2D(d);
  if (progress < 1) p.trim(0, progress, false);
  shape(p, null, color, width);
}
export function screw(x, y, r = 13) {
  oval(x, y, r, r, ink);
  oval(x, y, 0.69 * r, 0.69 * r, ivory);
  line(x - r * 0.42, y + r * 0.24, x + r * 0.42, y - r * 0.24, ink, 3);
}
export function wheel(x, y, r, a, n = 8) {
  place(x, y, r / 65, a, () => {
    oval(0, 0, 65, 65, ink);
    oval(0, 0, 56, 56, ivory);
    oval(0, 0, 51, 51, blue);
    for (let i = 0; i < n; i++)
      place(0, 0, 1, (i * tau) / n, () => {
        oval(0, 35, 8, 13, ivory, ink, 2);
        line(14, 22, 21, 42, ink, 1.5);
      });
    screw(0, 0, 17);
  });
}
export function dial(x, y, r, progress, col = red, angleStart = -Math.PI * 0.81, span = Math.PI * 0.62) {
  place(x, y, 1, 0, () => {
    oval(0, 0, r, r, paper, ink, 7);
    oval(0, 0, r - 11, r - 11, null, blue, 2);
    for (let i = 0; i < 60; i++)
      place(0, 0, 1, (tau * i) / 60, () =>
        line(0, 15 - r, 0, (i % 5 === 0 ? 41 : 27) - r, ink, i % 5 === 0 ? 4 : 1.4),
      );
    place(0, 0, 1, angleStart + span * progress, () =>
      shape('M-39 -11L' + (r - 35) + ' 0L-39 11Z', col, ink, 2),
    );
    screw(0, 0, 19);
  });
}
export function strip(x, y, w, h, col) {
  const p = box(x, y, w, h, col, 6, ink, 4);
  hatch(p, x, y + h * 0.63, w, h * 0.37, ink, 7, 0.58, 1.5);
  return p;
}
export function note(t, start, title, rows, x, y, w) {
  rule(t, start, 0.7, x, y, w, blue);
  print(t, start + 0.27, title, x, y + 68, 42, red, sans, w);
  copy(t, start + 0.55, rows, x, y + 133, 39, w);
}
export function pan(t, at, dir, first, second) {
  const u = ease(t, at - 0.65, at + 0.65),
    dx = dir[0] * 1920,
    dy = dir[1] * 1080;
  for (const [fn, p] of [
    [first, -u],
    [second, 1 - u],
  ])
    if (Math.abs(p) < 1) place(dx * p, dy * p, 1, 0, () => within(box(0, 0, 1920, 1080, null), fn));
}
export function rollers(t, x, y, w) {
  strip(x, y, w, 68, blue);
  for (let j = 0; j < Math.floor(w / 72); j++) wheel(x + 41 + j * 72, y + 34, 30, t * 2.4, 6);
  line(x - 5, y - 6, x + w + 5, y - 6, ink, 8);
}
