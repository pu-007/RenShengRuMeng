// The screen catches the incoming white point. The type pulls past the lens
// over the first 16 frames. Further typography is geometry inside the shot.
import { loadImage } from '@napi-rs/canvas';
import { film, surface, g, box, light, grain, opacity, ease, oval } from '../ink.mjs';
import { writeFileSync, mkdirSync, renameSync } from 'node:fs';
const words = process.env.WORDS_DIR ?? '../../../../v3-words/v3/words/out';
const texture = grain();
const vignette = g.createRadialGradient(992, 498, 308, 992, 498, 1147);
vignette.addColorStop(0, '#08091600');
vignette.addColorStop(0.62, '#070c181a');
vignette.addColorStop(1, '#06091269');
// Extract only the vermilion and warm-paper glyphs from the V6 incoming plate.
// The cool city disappears first, leaving the strokes free of rectangular edges.
function carryType(plate) {
  const type = surface();
  const ctx = type.getContext('2d');
  ctx.drawImage(plate, 0, 0);
  const {data} = ctx.getImageData(0, 0, 1920, 1080);
  ctx.clearRect(0, 0, 1920, 1080);
  const mask = ctx.createImageData(750, 250);
  for (let y = 0; y < 250; y++) {
    for (let x = 0; x < 750; x++) {
      const src = 4 * ((450 + y) * 1920 + x);
      const dst = 4 * (y * 750 + x);
      mask.data[dst] = data[src];
      mask.data[dst + 1] = data[src + 1];
      mask.data[dst + 2] = data[src + 2];
      mask.data[dst + 3] = 255 * ease(data[src], 67, 195);
    }
  }
  ctx.putImageData(mask, 0, 450);
  return type;
}
const incoming = Number(process.argv[2]) < 16 ? await loadImage(words + '/v6/frame-1319.jpg') : null;
const type = incoming && carryType(incoming);
function through(f) {
  const u = ease(f, 0, 16),
    p = ease(f, 0, 11);

  // The white point follows the same plate transform down to a subpixel.
  const x = 406 - 1510 * u + (1449 - 406) * (1 + 2.35 * u),
    y = 548 + 307 * u + (318 - 548) * (1 + 2.35 * u);
  const slide = () => {
    g.translate(406 - 1510 * u, 548 + 307 * u);
    g.scale(1 + 2.35 * u, 1 + 2.35 * u);
    g.translate(-406, -548);
  };
  opacity(1 - p, () => {
    g.save();
    slide();
    g.drawImage(incoming, 0, 0);
    g.restore();
  });
  opacity(p * (1 - u), () => {
    g.save();
    slide();
    g.drawImage(type, 0, 0);
    g.restore();
  });
  opacity(p * (1 - u), () => {
    box(0, 0, 1920, 1080, light(x, y, 132 + 871 * u, '#ffb9576f'));
    oval(x, y, 14 + 34 * u, 14 + 34 * u, '#fffac8');
  });
}
mkdirSync('out/graded', { recursive: true });
for (let n = Number(process.argv[2]); n < Number(process.argv[3]); n++) {
  const name = 'f' + String(n).padStart(3, '0') + '.png';
  const plate = await loadImage('out/final/' + name);
  g.drawImage(plate, 0, 0);
  box(0, 0, 1920, 1080, vignette);
  // Chromatic warmth comes from the practicals. Minute shoulder glints stay visible.
  opacity(0.28, () => g.drawImage(texture, 0, 0));
  if (n < 16) through(n);
  if (n >= 240 && n < 251)
    opacity(1 - ease(n, 245, 251), () => box(0, 0, 1920, 1080, light(1030, 528, 675, '#ff502014')));
  const dest = 'out/graded/' + name;
  writeFileSync(dest + '.part', film.toBuffer('image/png'));
  renameSync(dest + '.part', dest);
}
