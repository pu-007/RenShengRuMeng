// Shared STMC atlas from the human chapter. © 2022 SAM TOKI STUDIO, CC BY-NC-SA 3.0.
import { createCanvas, loadImage, Path2D } from '@napi-rs/canvas';
import { readFileSync } from 'node:fs';
import { ctx, red, ink, blue, ease, group, line, pointer, mix, oval, rect } from './press.mjs';

const root = '../../../../v2-human/v8/human/out/cursors';
const atlas = JSON.parse(readFileSync(root + '/manifest.json'));
const leads = new Map();
// Measured alpha silhouettes are 88, 109 and 107 px in their 128 px source squares.
for (const [job, theme, height] of [
  [0, 3, 88],
  [13, 4, 109],
  [25, 6, 107],
]) {
  const { file, hotspot } = atlas.themes[theme].pointer.frames[0];
  const image = await loadImage(root + '/' + file);
  if (image.width !== 128 || image.height !== 128 || hotspot.some((v) => v !== 16)) throw Error(file);
  leads.set(job, { theme, image, hotspot, scale: 81 / height });
}
const arrow = new Path2D('M0 0 L10 46 L20 33 L33 51 L41 46 L28 28 L45 24 Z');
const muted = new Map([
  [red, '#75382c'],
  [blue, '#234952'],
  [ink, '#332e29'],
]);
const layer = createCanvas(1920, 1080);
const brush = layer.getContext('2d');
brush.lineJoin = 'round';
let frame;
const foreground = [];
const markers = [];
export function begin(f) {
  frame = f;
  foreground.length = 0;
  markers.length = 0;
  brush.clearRect(0, 0, 1920, 1080);
}
function worker(x, y, color, height, angle, alpha) {
  brush.save();
  brush.translate(x, y);
  brush.rotate(angle);
  brush.scale(height / 51, height / 51);
  brush.globalAlpha = alpha;
  brush.lineWidth = 7;
  brush.strokeStyle = '#f4e7cc';
  brush.stroke(arrow);
  brush.fillStyle = muted.get(color);
  brush.fill(arrow);
  brush.restore();
}
function lead(id, x, y, angle, alpha, job, press = 1) {
  if (alpha <= 0) return;
  const { theme, image, hotspot, scale } = leads.get(id);
  foreground.push(() =>
    group(
      () => {
        ctx.drawImage(image, -hotspot[0], -hotspot[1]);
      },
      x,
      y,
      scale * press,
      angle,
      0.98 * alpha,
    ),
  );
  markers.push({ theme, job, x, y, alpha: 0.98 * alpha });
}
export function finish() {
  // Flatten the whole arrow layer once, capping the opacity at dense overlaps.
  group(() => ctx.drawImage(layer, 0, 0), 0, 0, 1, 0, 0.48);
  for (const draw of foreground) draw();
  return [...markers];
}
export function flight(i, at, t, launch, snap, end) {
  const [x, y] = at(t);
  const isLead = leads.has(i);
  const color = [blue, red, ink, blue, ink][i % 5];
  const enter = ease(t, launch, launch + 0.17);
  const exit = 1 - ease(t, end + 0.15, end + 0.45);
  const a = enter * exit;
  const tilt = Math.atan((at(t - 0.03)[0] - x) * 0.004);
  const pulse = (t - snap) * 3.6;
  group(
    () => {
      for (let j = 9; j > 0; j--) {
        const weight = (10 - j) / 9;
        group(
          () => line(...at(t - j / 30), ...at(t - (j - 1) / 30), color, weight * (isLead ? 5 : 4.2)),
          0,
          0,
          1,
          0,
          weight * (isLead ? 0.75 : 0.44),
        );
      }
      if (pulse >= 0 && pulse < 1) {
        const [sx, sy] = at(snap);
        rect(sx - 6, sy - 6, 12, 12, '#eeddb9', color, 2);
        oval(sx, sy, 7 + 32 * pulse, 7 + 32 * pulse, null, color, 4 * (1 - pulse));
      }
    },
    0,
    0,
    1,
    0,
    a * (isLead ? 1 : 0.63),
  );
  if (!isLead) {
    worker(x, y, color, 30 + (i % 4) * 4, tilt, a);
    return;
  }
  // The initial red arrow changes into the gold pen before the two flanks open.
  if (i === 0 && enter < 1) group(() => pointer(x, y, red, 59), 0, 0, 1, 0, 1 - enter);
  const press = 1 - 0.1 * (ease(t, snap - 0.05, snap + 0.07) - ease(t, snap + 0.07, snap + 0.2));
  if (i === 0) lead(i, x, y, tilt * 0.45, a, 'rule', press);
  if (i === 13 && frame < 165) {
    const p = ease(frame, 158, 165);
    lead(
      i,
      mix(x, 139, p),
      mix(y, 417, p) + 32 * Math.sin(Math.PI * p),
      tilt * 0.45,
      enter,
      'title',
      press,
    );
  }
  if (i === 25) {
    // Carry the same tip from the completed compass arc to the bow's first point.
    const p = ease(frame, 159, 174);
    lead(
      i,
      mix(x, 412, p) - 87 * Math.sin(Math.PI * p),
      mix(y, 558, p),
      tilt * 0.45,
      enter,
      p ? 'transfer' : 'compass',
      press,
    );
  }
}
export function proofreader(x, y) {
  const blend = ease(frame, 189, 198);
  lead(13, x, y, 0, 1 - blend, 'proof');
  if (blend) group(() => pointer(x, y, red, 49), 0, 0, 1, 0, blend);
}
export function contour(x, y, color, bow) {
  if (frame >= 198) return pointer(x, y, color, 44);
  const blend = ease(frame, 190, 198);
  const transform = ctx.getTransform();
  const sx = transform.a * x + transform.c * y + transform.e;
  const sy = transform.b * x + transform.d * y + transform.f;
  if (bow) lead(25, sx, sy, 0, 1 - blend, 'bow');
  else worker(sx, sy, color, 36, 0, 1 - blend);
  if (blend) group(() => pointer(x, y, color, 44), 0, 0, 1, 0, blend);
}
