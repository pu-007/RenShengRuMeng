import { readFileSync } from 'node:fs';
import { createCanvas, loadImage } from '@napi-rs/canvas';
import { c, ease, place, fade, oval, line, red, ink, tau } from '../press.mjs';
const root = process.env.PAPER_CURSORS || '../../../v2-human/v8/human/out/cursors';
const cast = process.env.PAPER_CAST || '../../../v3-words/v3/words/out/cast';
const data = JSON.parse(readFileSync('v8/cues.json'));
const themes = JSON.parse(readFileSync(root + '/manifest.json')).themes;
const eyes = JSON.parse(readFileSync(cast + '/eyes.json'));
const images = {},
  actors = {};
let current;
export async function prepare(a, b) {
  for (const row of data) {
    if (row.at > b || (data[data.indexOf(row) + 1]?.at ?? 7898) <= a) continue;
    if (!actors[row.cast]) actors[row.cast] = await loadImage(cast + '/' + row.cast + '.png');
    if (!images[row.theme]) {
      images[row.theme] = {};
      for (const [state, val] of Object.entries(themes[row.theme]))
        images[row.theme][state] = await Promise.all(
          val.frames.map(async (x) => ({ ...x, img: await loadImage(root + '/' + x.file) })),
        );
    }
  }
}
export function begin(f) {
  current = data.findLast((r) => r.at <= f);
}
export function mouse(x, y, state = 'pointer', age = 0, size = 105, angle = 0) {
  const seq = images[current.theme][state] || images[current.theme].pointer;
  const q = seq[Math.floor(age) % seq.length];
  place(x, y, size / 128, angle, () => c.drawImage(q.img, -q.hotspot[0], -q.hotspot[1]));
}
export function click(x, y, t) {
  const a = ease(t, 0, 13);
  fade(1 - a, () => {
    oval(x, y, 9 + 50 * a, 9 + 50 * a, null, red, 5 - 3 * a);
    for (let i = 0; i < 7; i++)
      place(x, y, 1, (tau * i) / 7, () => line(0, 24 + 43 * a, 0, 36 + 49 * a, ink, 3));
  });
  if (t < 12) mouse(x, y, t < 6 ? 'click' : 'reset', t % 6);
}
export function drag(f, start, stop, x, y, ex, ey, arc = 44) {
  const u = ease(f, start, stop),
    dx = x + (ex - x) * u,
    dy = y + (ey - y) * u - arc * Math.sin(Math.PI * u);
  if (f >= start && f < stop + 12)
    fade(ease(f, start, start + 6) * (1 - ease(f, stop + 6, stop + 12)), () =>
      f < stop ? mouse(dx, dy, u < 0.34 ? 'pointer' : 'background', f - start) : click(ex, ey, f - stop),
    );
  return [dx, dy, u];
}

const crops = Object.fromEntries(
  JSON.parse(readFileSync('out/v5/manifest.json'))
    .cues.filter((r) => r.actor)
    .map((r) => [r.actor, r.crop]),
);
const layer = createCanvas(500, 500),
  s = layer.getContext('2d');
function face(name, amount, look) {
  const [l, t, r, b] = crops[name];
  const original = actors[name],
    k = 488 / Math.max(b - t, r - l);
  s.clearRect(0, 0, 500, 500);
  s.save();
  s.translate(250, 494);
  s.scale(k, k);
  s.translate(-(r + l) / 2, -b);
  s.drawImage(original, 0, 0);
  const pair = eyes[name],
    tilt = Math.atan2(pair[1][1] - pair[0][1], pair[1][0] - pair[0][0]);
  for (const [x, y, rx, ry] of pair) {
    s.save();
    s.translate(x, y);
    s.rotate(tilt);
    s.beginPath();
    s.ellipse(0, 0, rx * 1.12, ry * 1.06, 0, 0, tau);
    s.clip();
    s.fillStyle = '#ffead6';
    s.fillRect(-2 * rx, -2 * ry, 4 * rx, 4 * ry);
    if (amount < 0.94) {
      s.translate(look * rx * 0.12, 0);
      s.scale(1, 1 - amount);
      s.rotate(-tilt);
      s.drawImage(original, -x, -y);
    } else {
      s.beginPath();
      s.moveTo(-rx, 0);
      s.quadraticCurveTo(0, ry * 0.5, rx, 0);
      s.strokeStyle = '#322233';
      s.lineWidth = ry * 0.25;
      s.stroke();
    }
    s.restore();
  }
  s.restore();
  return (r - l) * k;
}
// Catch, shorter recovery step, look back at the print. A single cycle per entrance.
export function player(f) {
  const { x, y, cast: name, size, grab } = current;
  const t = f - grab;
  if (t < -10 || t >= 69) return;
  const enter = ease(t, -10, 3),
    settle = ease(t, 44, 67),
    show = enter * (1 - settle);
  const sign = ['claude', 'gemini', 'rice'].includes(name) ? -1 : 1;
  const phase = ease(t, 2, 21),
    returning = ease(t, 22, 36);
  const lift = Math.sin(phase * Math.PI) + 0.42 * Math.sin(returning * Math.PI);
  const squash = ease(t, -1, 3) - ease(t, 3, 8) + 0.7 * (ease(t, 17, 21) - ease(t, 21, 25));
  const x1 = x + sign * (26 * phase - 16 * returning) + 55 * settle;
  const y1 = y + 36 * (1 - enter) - size * 0.16 * lift;
  const width = face(name, ease(4 - Math.abs(t - 38), 0, 3), 1 - 2 * ease(t, 11, 25));
  const scale = size / 488;
  fade(show, () => {
    oval(x1, y, width * scale * (0.35 - 0.08 * lift), 9 - 4 * lift, '#40241242');
    place(x1, y1, scale, 0.06 * sign * (lift - 0.55 * squash), () => {
      c.scale(1 + 0.08 * squash, 1 - 0.1 * squash);
      // Move only the loose outer hair while the central facial features stay together.
      for (let u = 0; u < 500; u += 5) {
        const fringe = Math.max(0, (Math.abs(u - 250) - 94) / 156);
        const dy = fringe * fringe * (11 * Math.sin((t - u * 0.025) * 0.21) + 10 * lift);
        c.drawImage(layer, u, 0, 5, 500, u - 250, -494 + dy, 5.35, 500);
      }
    });
  });
  const grabX = x1 + sign * width * scale * 0.36,
    grabY = y1 - size * 0.55;
  const reach = ease(t, -10, 9),
    release = ease(t, 15, 37);
  const mx = (x - 344 + (grabX - x + 344) * reach) * (1 - release) + (x - 245) * release;
  const my =
    (y - 64 + (grabY - y + 64) * reach) * (1 - release) +
    (y - 14) * release -
    Math.sin(Math.PI * release) * 90;
  fade(show * (1 - ease(t, 43, 50)), () => {
    if (t >= 9 && t < 21) click(mx, my, t - 9);
    else mouse(mx, my, t < 9 ? 'background' : t < 37 ? 'pointer' : 'wait', t + 10, 105);
  });
}
