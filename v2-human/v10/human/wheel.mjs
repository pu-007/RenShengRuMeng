import {
  g,
  local,
  opacity,
  text,
  line,
  oval,
  box,
  ease,
} from "../../v3/human/coffee/out/fall/ink.mjs";
import { social } from "../../v3/human/coffee/social.mjs";
import { ink, red, blue, cream } from "../../v3/human/press/plates.mjs";
import { act, loadCast } from "../../v8/human/actors.mjs";

const serif = "Noto Serif CJK SC",
  sans = "Noto Sans CJK SC";
const marks = [22, 84, 145];
const click = {
  start: 11700,
  theme: 7,
  action: { start: 0, count: 1, x: 1421, y: 363 },
};
await loadCast(click);
const { sin, cos, PI } = Math;
const pivot = [1410, 594];
function rim(angle, r = 1) {
  const a = (angle * PI) / 180;
  return [pivot[0] + r * 362 * cos(a), pivot[1] + r * 288 * sin(a)];
}
function join([x, y], [u, v], width, color) {
  line("M" + x + " " + y + "L" + u + " " + v, color, width);
}
function art(i, t) {
  if (i === 0) social.bottle(t);
  if (i === 1) social.eggs(t);
  if (i === 2) social.sleep(t);
}
export function wheel(stock, items, f) {
  const t = f - 11520;
  g.drawImage(stock, 0, 0);
  box(98, 157, 1724, 6, ink);
  box(98, 170, 1724, 2, ink);
  box(98, 157, 1724 * ease(t, 0, 17), 6, red);
  text("2026", 98, 120, 62, red, serif, "left", 900);
  text(items[0].question, 960, 122, 66, blue, serif, "center", 900);
  text("人间消息", 1822, 120, 54, ink, serif, "right", 500);
  text(items[0].date, 100, 283, 51, red, sans, "left", 700);
  text(items[0].source, 370, 280, 42, blue, sans, "left", 700);

  // The pictures turn with the clock, the three captions stay on the page.
  const turn = marks.reduce((u, beat) => u + ease(t, beat - 19, beat), 0);
  const bounce = marks.reduce((s, beat) => {
    const age = Math.max(0, t - beat);
    return s + sin(age * 0.34) * Math.exp(-age / 9) * (1 - ease(age, 17, 30));
  }, 0);
  const angle =
    (turn - 1) * 120 +
    bounce * 4 +
    1.7 * sin(t * 0.13) * (1 - ease(t, 120, 145));
  const lock = ease(t, 126, 145);
  const points = marks.map((_, i) => rim(-90 + angle - i * 120));
  const alpha = 0.45 - 0.29 * lock;
  opacity(alpha, () => {
    oval(...pivot, 362, 288, null, blue, 3);
    oval(...pivot, 336, 267, null, ink, 1.8);
    for (let i = 0; i < 90; i++)
      join(
        rim(4 * i + angle, 0.93),
        rim(4 * i + angle, i % 5 ? 0.96 : 1),
        i % 5 ? 1.5 : 3,
        ink,
      );
    for (const p of points) join(p, pivot, 3, blue);
    oval(...pivot, 13, 13, cream, red, 5);
  });
  const edge = (i, j, a) => {
    if (a <= 0) return;
    const p = points[i],
      q = points[j];
    const end = q.map((v, k) => p[k] + (v - p[k]) * a);
    join(p, end, 12, cream);
    join(p, end, 7, red);
  };
  edge(0, 1, ease(t, 70, 84));
  edge(0, 2, lock);
  edge(1, 2, lock);
  for (let i = 0; i < 3; i++) {
    const beat = marks[i],
      arrival = ease(t, beat - 19, beat);
    if (!arrival) continue;
    const y = 448 + i * 173,
      active = 1 - (i < 2 ? ease(t, marks[i + 1] - 12, marks[i + 1]) : 0);
    const reveal = ease(t, beat - 14, beat);
    opacity(reveal, () => {
      box(101, y - 75, 8, 84, active ? red : blue);
      text(items[i].title, 119, y, 81, ink, serif, "left", 900);
      text(items[i].copy, 462, y - 6, 58, blue, sans, "left", 700);
      box(102, y + 39, 811 * reveal, 2, ink);
    });
    const [x, yCenter] = points[i];
    const radius = 100 * (0.68 + 0.32 * arrival + 0.046 * bounce);
    opacity(arrival, () => {
      oval(x + 4, yCenter + 7, radius, radius, "#5a371a3c");
      oval(x, yCenter, radius, radius, cream, ink, 4);
      oval(x, yCenter, radius - 8, radius - 8, null, blue, 2);
      local(
        x,
        yCenter,
        0,
        () => art(i, Math.min(t, 168) / 30),
        radius * (i === 1 ? 0.0023 : 0.00262),
      );
    });
  }
  // The final tap falls on the pillow. This carries the joke into the next headline.
  act(click, f);
}
