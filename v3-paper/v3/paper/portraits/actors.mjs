import { readFileSync, writeFileSync } from 'node:fs';
import { once } from 'node:events';
import { createCanvas, Path2D, loadImage } from '@napi-rs/canvas';

const { palette, cues } = JSON.parse(readFileSync('portraits/cues.json'));
const canvas = createCanvas(512, 512);
const c = canvas.getContext('2d');
const stock = await loadImage('out/stock.png');
const paper = '#fff4d7',
  skin = '#ffdfbf',
  rose = '#d57a64',
  brass = '#d7a257';
const ease = (x) => {
  x = Math.min(1, Math.max(0, x));
  return x * x * (3 - 2 * x);
};
function place(x, y, angle, scale, draw) {
  c.save();
  c.translate(x, y);
  c.rotate(angle);
  c.scale(scale, scale);
  draw();
  c.restore();
}
function paint(p, fill, stroke, width) {
  if (fill) {
    c.fillStyle = fill;
    c.fill(p);
  }
  if (stroke) {
    c.lineWidth = width;
    c.strokeStyle = stroke;
    c.stroke(p);
  }
}
function sketch(model, small, blink, swing, wave) {
  const [hair, trim, dark, light] = palette[model];
  const pen = model === 'gpt' ? '#433948' : dark;
  const path = (s, fill, stroke = pen, w = 4.8) => paint(new Path2D(s), fill, stroke, w);
  const oval = (x, y, rx, ry, color, stroke = null, w = 4) => {
    const p = new Path2D();
    p.ellipse(x, y, rx, ry, 0, 0, Math.PI * 2);
    paint(p, color, stroke, w);
  };
  const seam = (s, col = pen, w = 3) => path(s, null, col, w);
  function star(x, y, size, color) {
    place(x, y, 0, size, () =>
      path('M0 -19 Q3 -3 16 0 Q3 3 0 19 Q-3 3 -16 0 Q-3 -3 0 -19Z', color, pen, 2.6),
    );
  }
  function bow(x, y, angle, size, fill) {
    place(x, y, angle, size, () => {
      path(
        'M0 0 Q-42 -43 -38 -11 Q-48 24 -3 6 L-23 42 L-5 33 L1 14 L13 43 L25 31 L7 6 Q45 25 40 -10 Q45 -42 0 0Z',
        fill,
        pen,
        4,
      );
      seam('M-27 -6 L-5 1 L-27 5 M26 -8 L7 1 L26 5', pen, 2.6);
      oval(0, 2, 9, 9, brass, pen, 3);
    });
  }
  // Different collars, fastenings and sleeve silhouettes share the same cut-paper outline.
  function coat() {
    if (small) {
      for (const side of [-1, 1])
        place(side * 31, -7, -side * wave * 0.27, 1, () => {
          path('M-13 -49 H14 L12 -13 Q35 -11 24 2 H-15Z', dark);
          seam('M-9 -26H10', trim, 5);
        });
      path('M-37 -132 L-77 -35 Q0 -8 77 -35 L42 -132Z', hair);
      seam('M-70 -42 Q0 -19 70 -42', trim, 8);
    }
    place(0, small ? -95 : -63, 0, small ? 0.55 : 1, () => {
      path(
        'M-33 -61 Q-71 -55 -116 -32 Q-143 -16 -149 61 Q-8 82 143 61 Q139 -13 99 -35 L31 -60Z',
        model === 'claude' ? dark : hair,
      );
      path('M-48 -63 L-1 47 L45 -60Z', paper);
      path(
        'M-55 -60 L-94 -35 L-69 -18 L-78 -4 L-6 53Z M50 -59 L94 -34 L68 -17 L74 -4 L4 54Z',
        trim,
        pen,
        4,
      );
      seam('M-95 14 Q-97 35 -105 61 M98 8 L108 63 M-90 34 L-87 61 M89 34 L98 61', pen, 3);
      for (let i = 0; i < 6; i++) seam('M' + (-128 + i * 5) + ' 30l-6 16', trim, 1.7);
      path('M-25 -95 L-26 -55 Q-5 -17 23 -54 L26 -97Z', skin);
      if (model === 'claude' || model === 'minimax') bow(0, -19, 0, 0.85, hair);
      else if (model === 'deepseek') {
        path('M-70 -64 Q0 -16 67 -63 L53 -17 L-8 9 L-59 -19 Z', dark);
        seam('M-59 -43L-8 -6L56 -42', trim, 5);
        star(-8, -2, 0.94, brass);
      } else {
        path('M-41 -66L0 -34L42 -66L32 -39L1 -5L-38 -37Z', dark);
        star(0, -9, 1.1, brass);
        oval(0, 32, 6, 6, brass, pen, 2);
      }
    });
    if (small)
      for (const side of [-1, 1])
        place(side * 44, -105, -side * (0.35 + 0.8 * wave), 0.84, () => {
          oval(0, 57, 14, 17, skin, pen, 4);
          path('M-19 -3 Q-26 12 -19 45 H20 Q27 12 12 -6Z', hair);
          seam('M-18 36H18', trim, 7);
        });
  }
  function hairBack() {
    // Locks are layered behind the cheeks. Hair tips ease out after landing.
    if (model === 'deepseek' || model === 'gpt' || model === 'gemini') {
      place(0, 0, swing * 0.052, 1, () => {
        path(
          'M-88 -27 Q-130 20 -114 88 Q-105 130 -165 139 Q-118 168 -85 146 L-91 169 Q-38 148 -24 45 H29 Q50 157 144 139 Q101 118 113 77 Q124 10 77 -49Z',
          hair,
        );
        seam('M-97 35 Q-112 125 -130 135 M90 42 Q76 120 116 129', dark, 3);
      });
    }
    if (model === 'claude' || model === 'minimax') {
      for (const side of [-1, 1])
        place(side * 82, -27, swing * 0.08, 0.95, () => {
          oval(side * 3, -31, 46, 48, hair, pen, 5);
          seam('M-16 -57 Q19 -68 29 -18 M-34 -27 Q-43 -49 -22 -61', light, 5);
        });
    }
    path(
      'M-95 45 Q-131 -101 -12 -107 Q102 -122 102 12 L99 101 L74 78 L73 99 L42 72 L-46 81 L-89 100 L-84 75 L-108 85Z',
      hair,
    );
  }
  function face() {
    oval(-82, 28, 16, 22, skin, pen);
    oval(82, 28, 16, 22, skin, pen);
    path('M-80 -25 Q-89 45 -57 67 Q-9 102 23 82 Q84 59 77 17 L72 -55 L-25 -77Z', skin);
    path(
      'M-80 -18 Q-77 19 -67 29 L-62 -8 Q-3 0 41 -39 Q57 -12 75 2 L72 38 L90 -17 L53 -78 L-50 -73Z',
      '#efae8d',
      null,
    );
    for (const side of [-1, 1]) {
      const x = side * 39;
      oval(x + side * 11, 46, 17, 7, '#ef9b83');
      for (let i = 0; i < 3; i++) seam('M' + (x + side * 11 - 8 + i * 8) + ' 42l-4 7', rose, 2);
      seam('M' + (x - 16) + ' -7q17 -9 30 -2', pen, 4);
      if (blink > 0.62) seam('M' + (x - 17) + ' 26q16 -13 32 1', pen, 5);
      else
        place(x - 4, 24, 0, 1, () => {
          c.scale(1, 1 - 0.75 * blink);
          oval(0, 0, small ? 15 : 13, small ? 21 : 18, paper, pen, 3);
          oval(-2, 1, small ? 13 : 11, small ? 20 : 17, dark);
          oval(-2, 8, 8, 8, model === 'claude' ? brass : hair);
          oval(-2, 0, 6, 11, pen);
          oval(-6, -8, 5.1, 5.7, '#fff');
          oval(4, 6, 2.9, 2.9, paper);
          seam('M-17 -12 Q-4 -24 15 -13 L20 -18', pen, 5);
        });
    }
    if (!small) seam('M-6 34l-4 5 5 1', rose, 2.3);
    path('M-14 55 Q-2 59 11 53 Q4 73 -8 64Z', rose, pen, 3);
    if (model === 'glm') {
      for (const side of [-1, 1]) oval(side * 39, 23, 30, 24, null, pen, 4);
      seam('M-9 22Q0 16 9 22');
    }
    path(
      'M-92 42 Q-117 -38 -76 -80 Q-35 -119 26 -104 Q93 -93 100 -21 L84 42 Q77 7 58 -11 L39 -42 Q22 -10 -21 -4 L-8 -24 Q-45 3 -72 2 L-68 -17Z',
      hair,
    );
    seam('M-71 -51 Q-56 -76 -18 -80 M-76 -39 L-62 -51 M44 -77 Q72 -63 78 -37', light, 8);
    seam('M-39 -20Q-14 -33 3 -59 M11 -30 Q21 -37 31 -63 M47 -52 Q59 -29 75 -20', dark, 2.8);
    if (model === 'claude') {
      place(0, 0, swing * 0.045, 1, () => {
        path(
          'M-78 -13 Q-130 41 -84 75 Q-66 101 -110 105 Q-78 129 -58 101 Q-48 84 -70 56 Q-90 38 -78 -13Z',
          hair,
        );
        seam('M-90 21 Q-98 47 -77 69', light, 5);
      });
      bow(78, -65, 0.54, 1.06, trim);
      oval(85, 58, 8, 11, brass, pen, 3);
    } else if (model === 'deepseek') {
      path('M-80 -67 Q-19 -116 79 -59 L103 -89 Q84 -119 39 -117 L-55 -128 L-100 -104Z', dark);
      seam('M-88 -94Q-18 -119 91 -82', trim, 7);
      path('M69 -75 Q74 -117 123 -122 Q122 -91 97 -80 Q125 -82 135 -54 Q96 -39 69 -75Z', trim);
      star(70, -69, 1, brass);
    } else if (model === 'gpt') {
      for (const side of [-1, 1])
        place(side * 79, -60, side * 0.39, 1, () => {
          path('M-16 13 Q-31 -23 1 -67 Q1 -28 22 1Z', trim);
          seam('M-13 -16L9 -25 M-8 -34L4 -39', pen, 2.8);
        });
      star(70, -32, 1.3, brass);
      star(91, -9, 0.7, trim);
    } else if (model === 'kimi') {
      path('M-112 -60 Q-93 -121 -3 -114 Q91 -125 114 -60 Q40 -80 -28 -61Z', dark);
      seam('M-90 -69 Q4 -98 90 -71', trim, 7);
      star(-68, -81, 1.25, paper);
    } else if (model === 'minimax') bow(-77, -70, -0.52, 1.15, trim);
    else if (model === 'gemini') {
      star(-74, -44, 1.7, trim);
      star(-100, -7, 0.9, paper);
    } else if (model === 'qwen') {
      path('M-88 -60L-96 -124L-47 -92 M49 -92L97 -120L89 -57', trim);
      star(-71, -59, 1, paper);
    } else if (model === 'seedance') {
      path('M-90 -18Q-34 -166 85 -38L77 -25Q-20 -130 -82 -6Z', trim);
      for (const side of [-1, 1]) oval(88 * side, 3, 19, 31, trim, pen, 5);
    } else if (model === 'grok') {
      bow(-64, -75, -0.47, 0.93, trim);
      star(-87, -36, 0.87, brass);
    } else {
      seam('M58 -47l34 28 M58 -20l29 -27', trim, 7);
    }
  }
  const headY = small ? -192 : -203;
  place(0, headY, -0.06 + swing * 0.035, small ? 0.85 : 1, hairBack);
  coat();
  place(0, headY, -0.06 + swing * 0.035, small ? 0.85 : 1, face);
  if (!small) {
    // Two fingertips hook over the printed rule at the edge of the column.
    seam('M-159 0H157', pen, 6);
    for (const side of [-1, 1])
      place(side * 99, -6, side * 0.04, 1, () => {
        path(
          'M-30 2Q-30 -26 -14 -22Q0 -35 15 -20Q33 -21 30 6Q29 18 13 12Q0 22 -12 13Q-30 18 -30 2Z',
          skin,
          pen,
          4,
        );
        seam('M-11 9V-7 M11 9V-8', pen, 3);
      });
  }
}
function frame(cue, f) {
  const n = cue.out - cue.in;
  const small = cue.pose === 'jump';
  const show = ease(f / 12) * ease((n - 1 - f) / 11);
  const phase = Math.min(1, Math.max(0, (f - 18) / 21));
  const flight = 4 * phase * (1 - phase);
  const squash =
    ease((f - 11) / 5) - ease((f - 16) / 5) + 0.7 * (ease((f - 36) / 4) - ease((f - 40) / 5));
  const swing = Math.sin((f - 14) * 0.19) * Math.exp(-Math.max(0, f - 14) / 39);
  const blink = Math.max(0, 1 - Math.abs(f - Math.round(n * 0.65)) / 3);
  c.clearRect(0, 0, 512, 512);
  c.save();
  c.lineCap = 'round';
  c.lineJoin = 'round';
  c.translate(256, 442);
  c.scale(cue.scale, cue.scale);
  if (small) {
    c.globalAlpha = show * 0.35;
    const shadow = new Path2D();
    shadow.ellipse(0, 3, 68 - flight * 23, 9, 0, 0, Math.PI * 2);
    paint(shadow, '#534533');
    c.globalAlpha = show;
    c.translate(-14 * flight, -47 * flight);
    c.scale(1 + 0.085 * squash, 1 - 0.125 * squash);
  } else {
    c.beginPath();
    c.rect(-218, -410, 436, 430);
    c.clip();
    c.translate(36 * (1 - show), 378 * (1 - show) - 6 * swing);
    c.globalAlpha = Math.min(1, show * 3);
  }
  sketch(cue.model, small, blink, swing, flight);
  c.restore();
  c.save();
  c.globalCompositeOperation = 'source-atop';
  c.globalAlpha = 0.14;
  c.drawImage(stock, 0, 0);
  c.restore();
}
const [index, mode] = process.argv.slice(2);
const cue = cues[Number(index)];
if (mode === 'sample') {
  frame(cue, 28);
  writeFileSync('out/portraits/actor-' + cue.in + '.png', canvas.toBuffer('image/png'));
} else
  for (let f = 0; f < cue.out - cue.in; f++) {
    frame(cue, f);
    if (!process.stdout.write(canvas.toBuffer('image/png'))) await once(process.stdout, 'drain');
  }
