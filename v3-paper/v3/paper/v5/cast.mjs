import { createCanvas, loadImage } from '@napi-rs/canvas';
import { readFileSync } from 'node:fs';
import { once } from 'node:events';

const [folder, data] = process.argv.slice(2);
const cue = JSON.parse(data);
const { actor, height, crop, frames, pose } = cue;
const [left, top, right, bottom] = crop;
const eyes = JSON.parse(readFileSync(folder + '/eyes.json'))[actor];
const original = await loadImage(folder + '/' + actor + '.png');
const paper = await loadImage('out/stock.png');
const sprite = createCanvas(original.width, original.height);
const s = sprite.getContext('2d');
const layer = createCanvas(512, 512);
const c = layer.getContext('2d');
const ease = (x) => {
  x = Math.max(0, Math.min(1, x));
  return x * x * (3 - 2 * x);
};
const tilt = Math.atan2(eyes[1][1] - eyes[0][1], eyes[1][0] - eyes[0][0]);

// Move both eyelids in the tilted face plane. Keep the tears and eyebrows outside the mask.
function eyelids(amount) {
  s.clearRect(0, 0, sprite.width, sprite.height);
  s.drawImage(original, 0, 0);
  if (!amount) return;
  for (const [x, y, rx, ry] of eyes) {
    s.save();
    s.translate(x, y);
    s.rotate(tilt);
    s.beginPath();
    s.ellipse(0, 0, rx * 1.19, ry * 1.06, 0, 0, 2 * Math.PI);
    s.clip();
    const flesh = s.createLinearGradient(0, -ry, 0, ry);
    flesh.addColorStop(0, '#f4ceba');
    flesh.addColorStop(0.65, '#ffefdf');
    flesh.addColorStop(1, '#fbdacc');
    s.fillStyle = flesh;
    s.fillRect(-2 * rx, -2 * ry, 4 * rx, 4 * ry);
    if (amount < 0.94) {
      s.save();
      s.scale(1, 1 - amount);
      s.rotate(-tilt);
      s.drawImage(original, -x, -y);
      s.restore();
    } else {
      s.beginPath();
      s.moveTo(-rx, 0);
      s.quadraticCurveTo(0, 0.45 * ry, rx, -0.08 * ry);
      s.lineWidth = ry * 0.27;
      s.strokeStyle = '#362232';
      s.lineCap = 'round';
      s.stroke();
    }
    s.restore();
  }
}
const blinkFrame = Math.round(frames * 0.67);
const jumping = pose === 'jump';
const scale = height / (bottom - top);
const width = (right - left) * scale;
function draw(f) {
  const time = (f - 17) / 20;
  const lift = jumping ? Math.max(0, 4 * time * (1 - time)) : 0;
  const squash = jumping
    ? ease((f - 11) / 5) - ease((f - 16) / 5) + 0.68 * (ease((f - 34) / 4) - ease((f - 38) / 5))
    : 0;
  const lean = Math.sin((f - 13) * 0.18) * Math.exp(-Math.max(0, f - 13) / 38);
  const show = ease(f / 12) * ease((frames - 1 - f) / 10);
  const blink = ease((4 - Math.abs(f - blinkFrame)) / 3);
  if (f === 0 || Math.abs(f - blinkFrame) <= 4) eyelids(blink);
  c.clearRect(0, 0, 512, 512);
  c.save();
  c.translate(256, 430);
  c.globalAlpha = show;
  if (jumping) {
    c.fillStyle = '#4a291b54';
    c.beginPath();
    c.ellipse(0, 1, width * (0.35 - 0.12 * lift), 7 - 3 * lift, 0, 0, 2 * Math.PI);
    c.fill();
    c.translate(-10 * lift, -height * 0.16 * lift);
    c.scale(1 + 0.06 * squash, 1 - 0.09 * squash);
    c.scale(0.77 + 0.23 * show, 0.77 + 0.23 * show);
  } else {
    c.fillStyle = '#392920';
    c.fillRect(-width * 0.53, 0, width * 1.06, 5);
    c.fillStyle = '#925728';
    c.fillRect(-width * 0.53, 9, width * 1.06, 2);
    c.beginPath();
    c.rect(-250, -429, 500, 430);
    c.clip();
    c.translate(
      -18 * (1 - show),
      (height + 10) * (1 - show) + (actor === 'rice' ? height * 0.085 : 8) + 5 * lean,
    );
  }
  c.rotate(lean * 0.047 + lift * 0.055);
  c.scale(scale, scale);
  c.translate(-(left + right) / 2, -bottom);
  c.imageSmoothingQuality = 'high';
  c.drawImage(sprite, 0, 0);
  c.restore();
  c.save();
  c.globalCompositeOperation = 'source-atop';
  c.globalAlpha = 0.09;
  c.drawImage(paper, 0, 0);
  c.restore();
}
for (let f = 0; f < frames; f++) {
  draw(f);
  if (!process.stdout.write(layer.data())) await once(process.stdout, 'drain');
}
