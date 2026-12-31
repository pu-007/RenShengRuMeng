import { createCanvas } from '@napi-rs/canvas';
import { c, label, ease, clamp, ink, red, blue, body, line, mix, fade } from '../press.mjs';

// Times relative to the December sheet. Each strike sits on a local attack in the recording.
const runs = [
  ['Skill', 30.79, 327, ink],
  ['MCP', 32.82, 291, red],
  ['Prompt Engineer', 34.59, 180, ink],
  ['Loop Engineer', 36.41, 194, blue],
];
const notes = [
  '我在纸上记下今天刚学会的写法。翻到昨天那一页，旁边已经多了好几行批注。我把它们抄在一起，留出一块空白，等下次再改。',
  '我试着把手边的工具接起来。画一条线，再接一条。等我把线头理清楚，隔壁那张纸上又多了几条新线。',
  '我把问题换了个说法。少写两个字，答案会有什么不同？光标闪了几下。我又读了一遍，把刚删掉的两个字添了回去。',
  '再试一次。刚才那一步要从哪里重来？我在纸边画了一个圈。风从窗缝里吹进来，桌上的纸一张接着一张，翻了过去。',
];
const cache = new Map();
const gap = 495;
function hash(x, y) {
  let n = Math.imul(x, 374761393) ^ Math.imul(y, 668265263);
  n = Math.imul(n ^ (n >>> 13), 1274126177);
  return ((n ^ (n >>> 16)) >>> 0) / 4294967296;
}
function grain(x, y, cell) {
  const i = Math.floor(x / cell), j = Math.floor(y / cell);
  const u = x / cell - i, v = y / cell - j;
  return mix(mix(hash(i, j), hash(i + 1, j), u), mix(hash(i, j + 1), hash(i + 1, j + 1), u), v);
}

// Keep the ink, its distance to the nearest paper edge and its time of release together.
function cast(index) {
  const [text, start, size, color] = runs[index];
  const w = 1660, h = Math.ceil(size * 1.36);
  const plate = createCanvas(w, h);
  const ctx = plate.getContext('2d');
  ctx.font = 'bold ' + size + 'px "Liberation Serif"';
  ctx.textAlign = 'center';
  ctx.fillStyle = color;
  const measure = ctx.measureText(text);
  const base = Math.round((h + measure.actualBoundingBoxAscent - measure.actualBoundingBoxDescent) / 2);
  ctx.fillText(text, w / 2, base);
  const pixels = ctx.getImageData(0, 0, w, h);
  const alpha = new Uint8Array(w * h);
  const dist = new Uint16Array(w * h);
  const active = [];
  for (let k = 0; k < alpha.length; k++) {
    alpha[k] = pixels.data[4 * k + 3];
    if (alpha[k]) {
      active.push(k);
      dist[k] = Math.min(dist[k - 1], dist[k - w]) + 1;
    }
  }
  const burn = new Float32Array(w * h);
  const flakes = [];
  const width = measure.width;
  for (let i = active.length - 1; i >= 0; i--) {
    const k = active[i];
    const x = k % w, y = Math.floor(k / w);
    dist[k] = Math.min(dist[k], dist[k + 1] + 1, dist[k + w] + 1);
    const noise = 0.17 * grain(x, y, 17) + 0.19 * grain(x, y, 5) + 0.15 * hash(x, y);
    const across = (x - w / 2) / width + 0.5;
    burn[k] = 0.26 * across + 0.27 * Math.min(1, dist[k] / (0.078 * size)) + noise;
    if (hash(y + 81, x) < 0.012) flakes.push({ x, y, at: burn[k], seed: hash(y, x + 25) });
  }
  return { plate, ctx, w, h, width, active, pixels, alpha, dist, burn, flakes, start, color };
}

// Measure the surviving contour at each baseline. The two columns close in as holes open.
function marginalia(index, left, right, y, speed, visibility) {
  const copy = notes.slice(index).concat(notes.slice(0, index)).join('　').repeat(4);
  let offset = 0;
  fade(visibility, () => {
    for (let row = 0; row < left.length; row++) {
      const baseline = y + 36 * row + 26;
      const center = 960 + 38 * Math.sin(0.7 * row + speed);
      const bounds = [Math.min(left[row] - 27, center - 19), Math.max(right[row] + 27, center + 19)];
      for (let side = 0; side < 2; side++) {
        const width = side ? 1804 - bounds[1] : bounds[0] - 116;
        const count = Math.floor(width / 25);
        if (count < 3) continue;
        const part = copy.slice(offset, offset + count);
        label(part, bounds[side], baseline, 25, ink, body, side ? 'left' : 'right', width);
        offset += count;
      }
    }
  });
}
function imprint(index, t, centerY, visibility) {
  if (!cache.has(index)) cache.set(index, cast(index));
  const { plate, ctx, w, h, width, active, pixels, alpha, dist, burn, flakes, start, color } = cache.get(index);
  const last = index === runs.length - 1;
  const age = t - start;
  const onset = last ? 1.02 : 1.09;
  const duration = last ? 1.27 : 1.49;
  const erosion = (age - onset) / duration;
  const printed = ease(age, -0.23, 0.37);
  const limit = w / 2 + (printed - 0.5) * (width + 12);
  const x0 = 960 - w / 2, y0 = Math.round(centerY - h / 2);
  const left = Array(12).fill(1920), right = Array(12).fill(0);
  for (const k of active) {
    const x = k % w;
    const remaining = burn[k] - erosion;
    const intact = x <= limit && remaining > 0;
    // The only residue is a hairline along the original impression, then bare paper.
    let a = 0;
    if (intact) {
      a = alpha[k] * clamp(remaining * 44);
      const y = Math.floor(k / w) + 216 - h / 2;
      const row = Math.floor(y / 36);
      if (row >= 0 && row < 12) {
        left[row] = Math.min(left[row], x + x0);
        right[row] = Math.max(right[row], x + x0);
      }
    } else if (x <= limit && dist[k] < 4) a = alpha[k] * 0.21 * clamp(1 + remaining * 2.4) * (1 - ease(t, 38.6, 38.94));
    pixels.data[k * 4 + 3] = a;
  }
  ctx.putImageData(pixels, 0, 0);
  marginalia(index, left, right, centerY - 216, age, 0.54 * visibility);
  c.drawImage(plate, x0, y0);
  if (printed > 0 && printed < 1) line(x0 + limit, centerY - 124, x0 + limit, centerY + 119, red, 4);
  // These fragments all originate in inked pixels, on the same frame as their local rupture.
  c.save();
  c.fillStyle = color;
  for (const { x, y, at, seed } of flakes) {
    const dt = age - onset - at * duration;
    const flight = dt / (0.65 + 0.64 * seed);
    if (flight <= 0 || flight >= 1) continue;
    const phase = seed * 29 + 9 * dt;
    const px = x0 + x + 840 * dt ** 1.48 + 72 * dt * Math.sin(phase);
    const lift = y0 + y - 174 * dt + 154 * dt * Math.sin(phase * 0.55 + x / 220);
    const lane = 538 + (Math.floor(hash(x, y) * 3) - 1) * 273 * ease(px, 750, 1340);
    const py = last ? mix(lift, lane + 11 * Math.sin(phase), ease(t, 38.05, 38.77)) : lift;
    const length = (2 + 8 * seed) * (1 - flight ** 2);
    const breadth = (1 + 4 * seed) * (1 - flight) * Math.cos(phase);
    const slope = -0.44 + 0.8 * Math.sin(phase);
    c.globalAlpha = (0.68 + 0.31 * seed) * (1 - flight ** 3) * (1 - ease(t, 38.79, 38.96));
    c.beginPath();
    c.moveTo(px - length, py - length * slope);
    c.quadraticCurveTo(px, py + breadth * 2, px + length, py + length * slope);
    c.lineTo(px, py - breadth);
    c.closePath();
    c.fill();
  }
  c.restore();
}
export function ashes(t) {
  const scroll = runs.slice(1).reduce((p, [, start]) => p + ease(t, start - 0.66, start + 0.29), 0);
  const visible = 1 - ease(t, 37.77, 38.39);
  for (const [i, [, start]] of runs.entries()) {
    if (t < start - 2.94 || t > start + 5.1) continue;
    const y = 540 + gap * (i - scroll) - 14 * Math.sin((t - start) * 1.52);
    if (y < -245 || y > 1325) continue;
    fade(visible * 0.69, () => {
      line(113, y - 245, 1807, y - 245, ink, 2);
      line(113, y - 239, 1807, y - 239, ink, 1);
    });
    imprint(i, t, y, visible);
  }
}
