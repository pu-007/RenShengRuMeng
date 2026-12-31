import { createCanvas, GlobalFonts, loadImage, Path2D } from '@napi-rs/canvas';

for (const face of ['SerifCJK-Black', 'SerifCJK-Regular', 'SansCJK-Bold']) {
  GlobalFonts.registerFromPath('out/' + face + '.otf');
}
GlobalFonts.registerFromPath('/usr/share/fonts/liberation/LiberationSerif-Bold.ttf');
const stock = await loadImage('out/stock.png');
export const ink = '#241f19',
  blue = '#155861',
  red = '#b7301d',
  ivory = '#f7e9c9',
  ochre = '#bf8545';
export const bold = '900',
  body = '400',
  sans = 'sans',
  roman = 'roman',
  tau = Math.PI * 2;
export const clamp = (x) => Math.min(1, Math.max(0, x));
export function ease(t, start, end) {
  const x = clamp((t - start) / (end - start));
  return x * x * (3 - 2 * x);
}
export const mix = (a, b, u) => a + (b - a) * u;
export const sheet = createCanvas(1920, 1080);
export const c = sheet.getContext('2d');
export function place(x, y, scale, angle, draw) {
  c.save();
  c.translate(x, y);
  c.rotate(angle);
  c.scale(scale, scale);
  draw();
  c.restore();
}
export function fade(alpha, draw) {
  if (alpha <= 0) return;
  c.save();
  c.globalAlpha *= clamp(alpha);
  draw();
  c.restore();
}
export function shape(p, fill, stroke = ink, w = 4) {
  if (typeof p === 'string') p = new Path2D(p);
  if (fill) {
    c.fillStyle = fill;
    c.fill(p);
  }
  if (stroke) {
    c.strokeStyle = stroke;
    c.lineWidth = w;
    c.stroke(p);
  }
  return p;
}
export function box(x, y, w, h, fill, r = 0, stroke = null, sw = 3) {
  const p = new Path2D();
  p.roundRect(x, y, w, h, r);
  return shape(p, fill, stroke, sw);
}
export function oval(x, y, rx, ry, fill, stroke = null, w = 3) {
  const p = new Path2D();
  p.ellipse(x, y, rx, ry, 0, 0, tau);
  return shape(p, fill, stroke, w);
}
export function line(x, y, a, b, color = ink, w = 3) {
  c.beginPath();
  c.moveTo(x, y);
  c.lineTo(a, b);
  c.strokeStyle = color;
  c.lineWidth = w;
  c.stroke();
}
export function within(p, draw) {
  c.save();
  c.clip(p);
  draw();
  c.restore();
}
export function hatch(p, x, y, w, h, color = ink, gap = 7, slope = -0.4, weight = 1.7) {
  within(p, () => {
    const skew = h * slope;
    c.beginPath();
    for (let u = x - Math.abs(skew); u < x + w + Math.abs(skew); u += gap) {
      c.moveTo(u, y);
      c.lineTo(u + skew, y + h);
    }
    c.lineWidth = weight;
    c.strokeStyle = color;
    c.stroke();
  });
}
function font(size, face) {
  if (face === roman) c.font = 'bold ' + size + 'px "Liberation Serif"';
  else if (face === sans) c.font = 'bold ' + size + 'px "Noto Sans CJK SC"';
  else c.font = face + ' ' + size + 'px "Noto Serif CJK SC"';
}
export function label(str, x, y, size, color = ink, face = bold, align = 'left', limit = 1900) {
  font(size, face);
  c.fillStyle = color;
  c.textAlign = align;
  c.fillText(str, x, y, limit);
}
// The margin comes from the moving silhouette at each baseline. Keep punctuation with its word.
export function flow(str, left, right, y, size, leading, maxLines, progress = 1) {
  font(size, body);
  let start = 0;
  for (let row = 0; row < maxLines && start < str.length; row++) {
    const x = left(y),
      width = right(y) - x;
    let stop = start;
    while (stop < str.length && c.measureText(str.slice(start, stop + 1)).width <= width) stop++;
    if ('，。？、」。'.includes(str[stop])) stop--;
    const visible = str.slice(start, Math.min(stop, Math.floor(progress * str.length)));
    label(visible, x, y, size, ink, body);
    start = stop;
    y += leading;
  }
  if (start < str.length) throw Error('Overflow: ' + str.slice(start));
}
export function pointer(x, y, color, rotation = 0, scale = 1) {
  place(x, y, scale, rotation, () => {
    shape('M3 5L18 67L28 47L45 71L56 64L39 40L64 39Z', '#37271255', null);
    shape('M0 0L15 61L25 41L42 65L53 58L36 34L61 33Z', color, ivory, 3);
    oval(1, 1, 4, 4, ivory, color, 2);
  });
}
export function work(t, start, end, x, y, color, from = [960, 530], rot = 0) {
  const fly = ease(t, start - 0.6, start);
  const leave = ease(t, end, end + 0.48);
  fade(fly * (1 - leave), () => {
    const a = mix(from[0], x, fly) + leave * 175,
      b = mix(from[1], y, fly) - 145 * Math.sin(fly * Math.PI) + leave * 74;
    pointer(a, b, color, rot + 0.3 * (1 - fly), 0.93 - 0.28 * leave);
  });
}
export function setType(t, start, duration, str, x, y, size, color = ink, face = bold, from) {
  const u = ease(t, start, start + duration);
  const cut = Math.floor(u * str.length);
  label(str.slice(0, cut), x, y, size, color, face);
  const edge = x + c.measureText(str.slice(0, cut)).width;
  const next = c.measureText(str.slice(cut, cut + 1)).width;
  if (u > 0 && u < 1) line(edge, y - size * 0.82, edge, y + 8, red, 5);
  work(
    t,
    start,
    start + duration,
    edge + next * (u * str.length - cut),
    y + 10,
    color === ink ? red : blue,
    from,
  );
}
export function rule(t, start, duration, x, y, w, col = ink) {
  const u = ease(t, start, start + duration);
  if (u) {
    line(x, y, x + u * w, y, col, 7);
    line(x, y + 11, x + u * w, y + 11, col, 2);
  }
  work(t, start, start + duration, x + u * w, y, col, [x + 300, y - 120]);
}
export function burst(x, y, min, max, n, color) {
  place(x, y, 1, 0, () => {
    const rays = new Path2D();
    for (let i = 0; i < n; i++) {
      let a = (tau * i) / n;
      const r = max * (0.84 + 0.16 * Math.sin(i * 37));
      rays.moveTo(min * Math.cos(a), min * Math.sin(a));
      rays.lineTo(r * Math.cos(a - 0.004), r * Math.sin(a - 0.004));
      rays.lineTo(r * Math.cos(a + 0.004), r * Math.sin(a + 0.004));
      rays.closePath();
    }
    shape(rays, color, null);
  });
}
export function finish() {
  c.save();
  c.globalCompositeOperation = 'multiply';
  c.drawImage(stock, 0, 0);
  c.restore();
}
