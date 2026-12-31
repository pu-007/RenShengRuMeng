import { createCanvas, Path2D } from '@napi-rs/canvas';
export const W = 1920,
  H = 1080,
  surface = () => createCanvas(W, H);
export const film = surface();
export let g = film.getContext('2d');
export const black = '#0a1422',
  ice = '#adf3ee';
export const rad = (a) => (a * Math.PI) / 180;
export function layer(draw) {
  const prev = g,
    image = surface();
  g = image.getContext('2d');
  draw();
  g = prev;
  return image;
}
export function local(x, y, angle, draw, sx = 1, sy = sx) {
  g.save();
  g.translate(x, y);
  g.rotate(rad(angle));
  g.scale(sx, sy);
  draw();
  g.restore();
}
export function opacity(a, draw) {
  g.save();
  g.globalAlpha *= Math.max(0, Math.min(1, a));
  draw();
  g.restore();
}
function paint(p, fill, stroke, w) {
  if (fill) {
    g.fillStyle = fill;
    g.fill(p);
  }
  if (stroke) {
    g.lineJoin = 'round';
    g.lineCap = 'round';
    g.lineWidth = w;
    g.strokeStyle = stroke;
    g.stroke(p);
  }
}
export const path = (d, fill, stroke, w = 2) => paint(new Path2D(d), fill, stroke, w);
export const line = (d, c, w = 2) => path(d, null, c, w);
export function oval(x, y, a, b, c, s, w = 2) {
  const p = new Path2D();
  p.ellipse(x, y, a, b, 0, 0, 2 * Math.PI);
  paint(p, c, s, w);
}
export function box(x, y, a, b, c) {
  g.fillStyle = c;
  g.fillRect(x, y, a, b);
}
export function text(str, x, y, size, c, font = 'Noto Serif CJK SC', align = 'center', weight = 700) {
  g.font = weight + ' ' + size + 'px "' + font + '"';
  g.fillStyle = c;
  g.textAlign = align;
  g.fillText(str, x, y);
}
function stops(grad, colors) {
  colors.forEach((c, i) => grad.addColorStop(i / (colors.length - 1), c));
  return grad;
}
export const shade = (x, y, u, v, ...colors) => stops(g.createLinearGradient(x, y, u, v), colors);
export const light = (x, y, r, c) =>
  stops(g.createRadialGradient(x, y, 0, x, y, r), [c, c.slice(0, 7) + '00']);
export const clamp = (t) => Math.max(0, Math.min(1, t));
export function ease(t, a = 0, b = 1) {
  const u = clamp((t - a) / (b - a));
  return u * u * (3 - 2 * u);
}
export function seed(n) {
  return () => {
    n = (Math.imul(n, 1664525) + 1013904223) >>> 0;
    return n / 4294967296;
  };
}
export function grain(warm = false) {
  const rand = seed(248);
  return layer(() => {
    const img = g.createImageData(W, H),
      p = img.data;
    for (let i = 0; i < p.length; i += 4) {
      const v = rand() > 0.5 ? 240 : 0;
      p[i] = v;
      p[i + 1] = v;
      p[i + 2] = v;
      p[i + 3] = rand() * (warm ? 30 : 14);
    }
    g.putImageData(img, 0, 0);
    for (let i = 0; i < (warm ? 16000 : 2700); i++) {
      const x = rand() * W,
        y = rand() * H;
      line(
        'M' + x + ' ' + y + 'q' + rand() * 6 + ' -2 ' + (rand() * 16 - 4) + ' ' + (rand() * 9 - 4),
        rand() < 0.55 ? '#0a15211a' : '#fff8d617',
        rand() + 0.25,
      );
    }
  });
}
