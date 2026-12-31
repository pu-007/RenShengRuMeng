import { createCanvas, GlobalFonts, Path2D } from '@napi-rs/canvas';

export const design = {
  stock: '#fbeccc',
  paper: '#eeddb9',
  light: '#ffefcd',
  ink: '#261f19',
  red: '#b83722',
  blue: '#155566',
  grid: 46,
  gutter: 108,
  pointer: 48,
  trailFrames: 9,
  snapFrames: 5,
  serif: 'Noto Serif CJK SC',
  mono: 'Liberation Mono',
  roman: 'Liberation Serif',
};
export const { paper, light, ink, red, blue, grid, gutter, serif, roman, mono } = design;
for (const weight of ['Regular', 'Bold', 'Black']) {
  GlobalFonts.registerFromPath('/usr/share/fonts/noto-cjk/NotoSerifCJK-' + weight + '.ttc');
}
for (const font of ['Mono-Bold', 'Serif-Bold', 'Serif-Italic']) {
  GlobalFonts.registerFromPath('/usr/share/fonts/liberation/Liberation' + font + '.ttf');
}
export const stage = createCanvas(1920, 1080);
export const ctx = stage.getContext('2d');
export const tau = Math.PI * 2;
export const { sin, cos } = Math;
export const clamp = (x) => Math.max(0, Math.min(1, x));
export const mix = (a, b, p) => a + (b - a) * p;
export const ramp = (t, a, b) => clamp((t - a) / (b - a));
export function ease(t, a, b) {
  const p = ramp(t, a, b);
  return p * p * (3 - 2 * p);
}
export function rand(i) {
  const v = sin(i * 892.37 + 432.12) * 60765.9732;
  return v - Math.floor(v);
}
export function group(draw, x = 0, y = 0, scale = 1, angle = 0, alpha = 1) {
  if (alpha <= 0 || !scale) return;
  ctx.save();
  ctx.translate(x, y);
  ctx.scale(scale, scale);
  if (angle) ctx.rotate(angle);
  ctx.globalAlpha *= clamp(alpha);
  draw();
  ctx.restore();
}
export function paint(shape, fill, stroke, width = 2) {
  if (fill) {
    ctx.fillStyle = fill;
    ctx.fill(shape);
  }
  if (stroke && width) {
    ctx.strokeStyle = stroke;
    ctx.lineWidth = width;
    ctx.stroke(shape);
  }
}
export function path(d, fill, stroke, width) {
  const shape = typeof d === 'string' ? new Path2D(d) : d;
  paint(shape, fill, stroke, width);
  return shape;
}
export function rect(x, y, w, h, fill, stroke, width, radius = 0) {
  const shape = new Path2D();
  shape.roundRect(x, y, w, h, radius);
  paint(shape, fill, stroke, width);
  return shape;
}
export function oval(x, y, a, b, fill, stroke, width) {
  const shape = new Path2D();
  shape.ellipse(x, y, a, b, 0, 0, tau);
  paint(shape, fill, stroke, width);
  return shape;
}
export function line(x, y, u, v, color = ink, width = 2) {
  ctx.strokeStyle = color;
  ctx.lineWidth = width;
  ctx.beginPath();
  ctx.moveTo(x, y);
  ctx.lineTo(u, v);
  ctx.stroke();
}
export function text(s, x, y, size, color = ink, align = 'left', family = serif, weight = 'bold') {
  ctx.font = weight + ' ' + size + 'px "' + family + '"';
  ctx.textAlign = align;
  ctx.fillStyle = color;
  ctx.fillText(s, x, y);
  return ctx.measureText(s).width;
}
export function gradient(x, y, u, v, colors) {
  const g = ctx.createLinearGradient(x, y, u, v);
  colors.forEach((color, i) => g.addColorStop(i / (colors.length - 1), color));
  return g;
}
export function hatch(shape, bounds, gap = 6, slope = -0.55, color = ink, width = 1.4) {
  group(() => {
    ctx.clip(shape);
    const [x, y, w, h] = bounds;
    const offset = slope * h;
    for (let i = x - Math.abs(offset); i <= x + w + Math.abs(offset); i += gap) {
      line(i, y, i + offset, y + h, color, width * (0.65 + 0.55 * rand(i)));
    }
  });
}

// A stationary linen grain. Apply after the ink so that dark areas retain tooth.
function linen() {
  const sheet = createCanvas(1920, 1080);
  const brush = sheet.getContext('2d');
  const pixels = brush.createImageData(1920, 1080);
  const tones = new Float32Array(1920 * 1080);
  for (let i = 0; i < tones.length; i++) tones[i] = rand(i) * 28;
  for (const scale of [3, 14, 64, 245]) {
    const stride = Math.ceil(1920 / scale) + 1;
    const tile = Float32Array.from({ length: stride * (2 + Math.ceil(1080 / scale)) }, (_, i) =>
      rand(i * scale),
    );
    for (let y = 0; y < 1080; y++) {
      for (let x = 0; x < 1920; x++) {
        const i = Math.floor(y / scale) * stride + Math.floor(x / scale);
        const dx = (x % scale) / scale;
        tones[y * 1920 + x] +=
          14 *
          mix(
            mix(tile[i], tile[i + 1], dx),
            mix(tile[i + stride], tile[i + stride + 1], dx),
            (y % scale) / scale,
          );
      }
    }
  }
  tones.forEach((v, i) => {
    const falloff = (((i % 1920) - 900) / 1100) ** 2 + (Math.floor(i / 1920) / 730 - 0.58) ** 2;
    pixels.data.set([92, 59, 24, Math.max(0, v + 23 * falloff - 21)], 4 * i);
  });
  brush.putImageData(pixels, 0, 0);
  for (let i = 0; i < 33000; i++) {
    const x = rand(i) * 1920,
      y = rand(i + 9) * 1080;
    brush.strokeStyle = i % 2 ? '#fffbdf66' : '#693f2138';
    brush.lineWidth = 0.3 + rand(i + 3) * 1.2;
    brush.beginPath();
    brush.moveTo(x, y);
    brush.quadraticCurveTo(x + 6, y - 3, x + rand(i + 5) ** 5 * 26, y + rand(i + 7) * 10 - 5);
    brush.stroke();
  }
  return sheet;
}
const grain = linen();
export function print(draw) {
  ctx.lineJoin = ctx.lineCap = 'round';
  ctx.fillStyle = design.stock;
  ctx.fillRect(0, 0, 1920, 1080);
  draw();
  ctx.drawImage(grain, 0, 0);
}
export function pointer(x, y, color = ink, size = design.pointer, tilt = 0, pulse = -1) {
  group(
    () => {
      if (pulse >= 0 && pulse < 1) {
        oval(0, 0, 7 + 32 * pulse, 7 + 32 * pulse, null, color, 4 * (1 - pulse));
      }
      const d = 'M0 0 L9 47 L18 33 L30 52 L39 46 L26 28 L44 25 Z';
      group(() => path(d, '#352a2155'), 3, 4);
      path(d, color, light, 3);
    },
    x,
    y,
    size / 52,
    tilt,
  );
}
export function pen(at, t, color, size, pulse) {
  const [x, y] = at(t);
  group(() => {
    for (let i = design.trailFrames; i > 0; --i) {
      const a = at(t - i / 30),
        b = at(t - (i - 1) / 30);
      ctx.globalAlpha *= 0.65;
      line(...a, ...b, color, (10 - i) * 0.5);
      ctx.globalAlpha /= 0.65;
    }
  });
  pointer(x, y, color, size, (at(t - 0.03)[0] - x) * 0.004, pulse);
}
export function trace(d, amount, color, width, cursor = false) {
  if (amount <= 0) return;
  let segment = new Path2D(d);
  if (amount < 1) segment = segment.trim(0, amount);
  paint(segment, null, color, width);
  if (cursor && amount < 1) {
    const coords = segment.toSVGString().match(/-?[0-9.]+/g);
    if (coords?.length >= 2) pointer(+coords.at(-2), +coords.at(-1), cursor, 44);
  }
}
