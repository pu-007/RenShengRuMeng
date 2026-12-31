// Press geometry from words V7 (f8540fd); STMC 3/4/6 artwork from the shared atlas.
import { createCanvas, loadImage, Path2D } from '@napi-rs/canvas';
import { readFileSync } from 'node:fs';
import { c, ease, mix, fade, place, line, ink, blue, red } from '../v8/page.mjs';
const root = process.env.PAPER_CURSORS || '../../../v2-human/v8/human/out/cursors';
const { themes } = JSON.parse(readFileSync(root + '/manifest.json'));
const leaders = new Map();
for (const [id, theme, height] of [
  [0, 3, 88],
  [13, 4, 109],
  [26, 6, 107],
]) {
  const { file, hotspot } = themes[theme].pointer.frames[0];
  leaders.set(id, { image: await loadImage(root + '/' + file), hotspot, scale: 81 / height });
}
const silhouette = new Path2D('M0 0 L10 46 L20 33 L33 51 L41 46 L28 28 L45 24 Z');
const layer = createCanvas(1920, 1080),
  ctx = layer.getContext('2d');
const muted = ['#332e29', '#234952', '#75382c'];
const guide = [ink, blue, red];
const rowColor = (i) => (i < 6 ? ink : '#784c2c88');
function arrow(i, x, y, alpha, angle) {
  ctx.save();
  ctx.globalAlpha = alpha;
  ctx.translate(x, y);
  ctx.rotate(angle);
  const k = (30 + 4 * (i % 4)) / 51;
  ctx.scale(k, k);
  ctx.lineWidth = 7;
  ctx.lineJoin = 'round';
  ctx.strokeStyle = '#f4e7cc';
  ctx.stroke(silhouette);
  ctx.fillStyle = muted[i % 3];
  ctx.fill(silhouette);
  ctx.restore();
}
// Cut an actual print path into adjacent tasks; draw only the covered portion.
function section(i, count, x, y, ex, ey) {
  return (u) => [mix(x, ex, (i + u) / count), mix(y, ey, (i + u) / count)];
}
function route(job, i) {
  const col = i % 6,
    row = Math.floor(i / 6);
  if (job === 'press') {
    if (i < 12) return section(i, 12, 95, 686, 1825, 686);
    if (i < 21) return section(i - 12, 9, 821, 650, 94, 650);
    return section(i - 21, 9, 922, 650, 1820, 650);
  }
  if (job === 'graph') return section(col, 6, 275, 809 - row * 97.25, 1360, 809 - row * 97.25);
  if (job === 'rollers') {
    const x = 268 + 448 * (i % 4),
      k = Math.floor(i / 4);
    const count = i % 4 < 2 ? 8 : 7;
    return (u) => {
      const theta = ((k + u) * 2 * Math.PI) / count;
      return [x + 63 * Math.cos(theta), 596 + 63 * Math.sin(theta)];
    };
  }
  if (job === 'gate') {
    const y = 644 + row * 42;
    return section(col, 6, 1011, y, 1655 - 40 * (row % 3), y);
  }
  throw Error(job);
}
// Seven staggered launches, a three-frame lock on each anchor, then a
// second team can pick the pen up at the next node. Render leads last.
export function swarm(job, f, from, to) {
  if (f < 0 || f >= 80) return;
  // Gate, graph and registration lines live under the growing pen paths.
  if (job === 'graph' && f < 60) {
    for (let j = 0; j < 5; j++) {
      const y = 809 - 97.25 * j;
      fade(1 - ease(f, 49, 60), () => line(281, y, 1359, y, '#fff', j === 0 ? 7 : 4));
    }
  }
  if (job === 'press')
    fade(ease(f, 0, 16) * (1 - ease(f, 65, 79)), () => line(95, 686, 1825, 686, '#fff', 6));
  ctx.clearRect(0, 0, 1920, 1080);
  const front = [];
  for (let i = 0; i < 30; i++) {
    const pen = route(job, i);
    const launch = (i % 7) * 1.09;
    const snap = launch + 17 + ((i * 11) % 6);
    const start = snap + 3.4,
      end = start + 17 + ((i * 5) % 12);
    const u = ease(f, start, end);
    const lift = job === 'press' || job === 'rollers' ? 12 + ((i * 7) % 22) : 93 + ((i * 67) % 128);
    function at(t) {
      const a = ease(t, launch, snap),
        b = ease(t, end + 2, end + 17);
      const [x, y] = pen(ease(t, start, end));
      return [
        mix(mix(from[0], x, a), to[0], b) + 36 * Math.sin(Math.PI * a + i) * Math.sin(Math.PI * a),
        mix(mix(from[1], y, a), to[1], b) -
          lift * Math.sin(Math.PI * a) +
          (job === 'press' ? -13 : 79) * Math.sin(Math.PI * b),
      ];
    }
    const opacity =
      ease(f, launch, launch + 5) * (1 - ease(f, end + 8, end + 17)) * (1 - ease(f, 71, 79));
    const color = job === 'graph' ? rowColor(i) : job === 'gate' ? ink : guide[i % 3];
    if (u > 0)
      fade(1 - ease(f, 65, 79), () => line(...pen(0), ...pen(u), color, job === 'graph' ? 2 : 4));
    if (opacity === 0) continue;
    const [x, y] = at(f);
    const tilt = job === 'graph' ? Math.PI * ease(y, 690, 780) : 0.34 * Math.sin(i + f * 0.064);
    const roll =
      job === 'press' ? -0.68 : job === 'graph' ? tilt : job === 'rollers' ? -1.35 : tilt * 0.55;
    const lead = leaders.get(i);
    if (lead) {
      front.push(() =>
        fade(0.98 * opacity, () =>
          place(x, y, lead.scale, roll, () =>
            c.drawImage(lead.image, -lead.hotspot[0], -lead.hotspot[1]),
          ),
        ),
      );
    } else {
      const [px, py] = at(f - 5);
      ctx.strokeStyle = muted[i % 3];
      ctx.lineWidth = 2;
      ctx.globalAlpha = 0.31 * opacity;
      ctx.beginPath();
      ctx.moveTo(px, py);
      ctx.lineTo(x, y);
      ctx.stroke();
      arrow(i, x, y, opacity, tilt);
    }
  }
  fade(0.48, () => c.drawImage(layer, 0, 0));
  front.forEach((draw) => draw());
}
