// All rays start at a projected point on the actual monitor, in its moving camera.
import { createCanvas, loadImage } from '@napi-rs/canvas';
import { film, g, grain, light, box, oval, local, opacity, seed, ease } from '../ink.mjs';
import { readFileSync, writeFileSync, renameSync, mkdirSync } from 'node:fs';
const motion = JSON.parse(readFileSync('out/motion.json'));
const texture = grain();
const vignette = g.createRadialGradient(988, 510, 362, 988, 510, 1155);
vignette.addColorStop(0, '#07091900');
vignette.addColorStop(0.65, '#08091c1a');
vignette.addColorStop(1, '#05081763');
const words = process.env.WORDS_DIR ?? '../../../../v3-words/v3/words/out/v7';
const incoming = await loadImage(words + '/last.png');
const labels = [
  '交回任务',
  'OpenClaw',
  '缓存命中',
  '千问免单',
  '预印本',
  'Codex',
  '手稿',
  'Seedance 2.0',
  '重试',
  'GPT-6 Astra',
  '导出',
  '形式化检查',
  '编译',
  'Skydive',
  '三维复原',
  '虹桥',
  '排队中',
  'Lean',
  '部署',
  '重新生成',
  '合并',
  'Agent',
  '取消订阅',
  '渲染中',
  '审阅',
  '切换模型',
  '抓取失败',
  '版权',
];
const palette = ['#ffe8bb', '#85dfeb', '#f9a664', '#d8f8fa'];
const sprites = new Map();
function type(label, color) {
  const key = label + color;
  if (sprites.has(key)) return sprites.get(key);
  const ctx = createCanvas(1, 1).getContext('2d');
  const font = "900 104px 'Noto Serif CJK SC'";
  ctx.font = font;
  const sprite = createCanvas(Math.ceil(ctx.measureText(label).width) + 32, 154);
  const p = sprite.getContext('2d');
  p.font = font;
  p.textAlign = 'center';
  p.lineJoin = 'round';
  p.lineWidth = 6;
  p.strokeStyle = '#0a1525ba';
  p.strokeText(label, sprite.width / 2, 118);
  p.fillStyle = '#341d20';
  p.fillText(label, sprite.width / 2 - 2, 122);
  p.fillStyle = color;
  p.fillText(label, sprite.width / 2, 118);
  sprites.set(key, sprite);
  return sprite;
}
function stamp(label, color, x, y, height, angle, alpha, skew = 0) {
  const sprite = type(label, color);
  opacity(alpha, () =>
    local(
      x,
      y,
      angle,
      () => {
        g.transform(1, 0, skew, 1, 0, 0);
        g.drawImage(sprite, -sprite.width / 2, -77);
      },
      height / 104,
      height / 104,
    ),
  );
}
function flights(first) {
  const rand = seed(137 + first);
  const rays = [];
  for (let i = 0; i < 150; i++) {
    const launch = first + (90 - first) * Math.pow(i / 150, 0.94);
    const upper = i % 2 === 0;
    // Near passes sail past the left edge, the shorter ones break above or below the desk.
    const x =
      i % 5 === 1 ? 2000 + rand() * 590 : i % 5 === 3 ? 380 + rand() * 1180 : -710 + rand() * 618;
    const y = upper ? -135 + rand() * 580 : 678 + rand() * 530;
    const reach = i % 5 === 1 ? 1.06 : 1.23;
    rays.push({
      launch,
      duration: 16 + rand() * 19,
      x,
      y,
      upper,
      reach,
      width: rand() * 135 - 65,
      offset: rand() * 132 - 66,
      twist: rand() * 15 - 7.5,
      size: rand() * 41 + 37,
      label: labels[(i * 9 + Math.floor(i / 17)) % labels.length],
      color: palette[(i * 7 + Math.floor(i / 6)) % 4],
    });
  }
  return rays;
}
const clouds = [flights(36), flights(12)];
function stream(i) {
  const { screen, eye, frame: f } = motion[i];
  const opening = i < 180,
    first = opening ? 36 : 12;
  if (f < first || f >= 103) return;
  const [sx, sy] = screen;
  const burst = 1 - ease(f, first, first + 8);
  const density = ease(f, first, first + 32);
  const pressure = ease(f, 75, 88) * (1 - ease(f, 88, 103));
  const fall = 1 - ease(f, 97, 103);
  if (sx < 2100) {
    opacity((0.33 + 0.64 * burst + 0.28 * pressure) * fall, () => {
      box(0, 0, 1920, 1080, light(sx, sy, 420 + 150 * burst, '#72e9ffb7'));
      box(0, 0, 1920, 1080, light(sx, sy, 128 + 105 * burst, '#ffde9ee8'));
      oval(sx, sy, 9 + 14 * burst, 9 + 14 * burst, '#fff9da');
    });
  }
  // At the cut to the blink the screen is out of shot. Keep the flying type
  // outside the lenses while it traverses the top and bottom of the frame.
  const close = opening && f >= 83 ? 1 - ease(f, 91, 98) : 0;
  const pending = [];
  for (const ray of clouds[opening ? 0 : 1]) {
    const age = (f - ray.launch) / ray.duration;
    if (age < 0 || age >= 1) continue;
    const u = age / (1.9 - 0.9 * age);
    const z = 0.27 + 1.46 * u;
    const x0 = Math.min(1900, sx) + ray.width;
    const y0 = close * (ray.upper ? 100 : 904) + (1 - close) * (Math.min(sy, 820) + ray.offset);
    const x = x0 + (ray.x - x0) * u * ray.reach;
    const y =
      y0 + (ray.y - y0) * u + (ray.upper ? -1 : 1) * Math.sin(u * Math.PI) * (124 - 106 * close);
    const size = ray.size * z * (0.88 + 0.53 * pressure);
    const dist = Math.hypot((x - eye[0]) / (334 + 416 * close), (y - eye[1]) / (215 + 245 * close));
    let alpha = (0.8 + 0.17 * density) * ease(age, 0, 0.095) * (1 - ease(age, 0.82, 1)) * fall;
    alpha *= 0.01 + 0.99 * ease(dist, 0.72, 1.24);
    alpha *= size < 23 ? 0.57 : 0.85;
    if (!opening && f >= 47 && x < 873) alpha *= ease(Math.abs(y - 500), 146, 290);
    pending.push({ x, y, size, alpha, angle: ray.twist + (ray.upper ? 8 : -8) * u, ray, age, x0, y0 });
  }
  for (const p of pending.sort((a, b) => a.size - b.size)) {
    const { x, y, size, alpha, angle, ray, age, x0, y0 } = p;
    if (x < -380 || x > 2260 || y < -90 || y > 1180 || alpha < 0.02) continue;
    const dx = x0 - x,
      dy = y0 - y;
    if (size > 25) {
      opacity(alpha * 0.28, () => {
        const filament = g.createLinearGradient(x, y, x + 0.2 * dx, y + 0.2 * dy);
        filament.addColorStop(0, ray.color);
        filament.addColorStop(1, ray.color + '00');
        g.strokeStyle = filament;
        g.lineWidth = 1.15;
        g.beginPath();
        g.moveTo(x, y);
        g.lineTo(x + 0.2 * dx, y + 0.2 * dy);
        g.stroke();
      });
    }
    if (size > 53)
      stamp(ray.label, ray.color, x + 0.011 * dx, y + 0.011 * dy, size * 0.98, angle, alpha * 0.21);
    stamp(ray.label, ray.color, x, y, size, angle, alpha, ray.twist * 0.01 * (1 - age));
  }
  // The fast stream breaks around a few larger, legible near passes.
  const accents = opening
    ? [
        [36, 57, '编译', 250, 290],
        [39, 62, '交回任务', 457, 805],
        [44, 69, 'OpenClaw', 365, 147],
        [50, 77, '重试', 408, 665],
        [59, 82, '取消订阅', 548, 185],
        [63, 83, 'GPT-6 Astra', 490, 887],
        [84, 102, '重新生成', 355, 898],
        [85, 102, '部署', 1444, 181],
      ]
    : [
        [12, 40, '缓存命中', 317, 246],
        [15, 46, 'Codex', 542, 847],
        [20, 54, '形式化检查', 495, 156],
        [33, 62, 'Lean', 266, 872],
        [57, 89, '手稿', 367, 142],
        [72, 102, '预印本', 453, 893],
      ];
  for (const [start, end, label, x, y] of accents) {
    if (f < start || f >= end) continue;
    const age = (f - start) / (end - start);
    const u = ease(age, 0, 0.74);
    const pass = ease(age, 0.68, 1);
    const cx = Math.min(sx, 1950) * (1 - u) + x * u - pass * 415;
    const cy =
      (y < 450 ? Math.min(sy, 650) : Math.max(423, Math.min(683, sy))) * (1 - u) +
      y * u +
      (y < 450 ? -1 : 1) * (258 * Math.sin(Math.PI * u) + pass * 104);
    const dist = Math.hypot((cx - eye[0]) / (357 + 373 * close), (cy - eye[1]) / (198 + 235 * close));
    stamp(
      label,
      y < 450 ? '#ffe1ab' : '#90ecff',
      cx,
      cy,
      25 + 62 * u + 57 * pass,
      (y < 450 ? -1 : 1) * (-8 + 16 * age),
      ease(age, 0, 0.12) * (1 - ease(age, 0.88, 1)) * ease(dist, 0.7, 1.14),
    );
  }
  if (!opening && f >= 47) {
    const u = ease(f, 47, 61),
      weight = ease(f, 61, 88);
    const x = sx * (1 - u) + (441 - 20 * weight) * u;
    const y = sy * (1 - u) + (465 + 35 * weight) * u - 286 * Math.sin(u * Math.PI);
    const factor = 0.25 + 0.66 * u + 0.21 * weight + 0.14 * ease(f, 89, 103);
    opacity(1 - ease(f, 99, 103), () =>
      local(
        x,
        y,
        -3 + 5 * weight,
        () => {
          box(-620, -330, 1240, 660, light(0, 12, 480, '#091424eb'));
          stamp('黎曼猜想', '#ff563c', 0, -23, 142, 0, 1);
          stamp('证明宣称仍待核验', '#fff0cc', 0, 101, 47, 0, 1);
        },
        factor,
        factor,
      ),
    );
  }
}
const preview = process.argv[4];
const dest = preview ?? 'graded';
mkdirSync('out/' + dest, { recursive: true });
for (let i = Number(process.argv[2]); i < Number(process.argv[3]); i++) {
  const name = 'f' + String(i).padStart(3, '0') + '.png';
  const plate = await loadImage('out/final/' + name);
  g.drawImage(plate, 0, 0);
  box(0, 0, 1920, 1080, vignette);
  opacity(0.25, () => g.drawImage(texture, 0, 0));
  stream(i);
  if (i >= 180 && i < 192) {
    const f = i - 180;
    const u = ease(f, 0, 12);
    const [x, y] = motion[i].screen;
    const cx = 1449 + (x - 1449) * u,
      cy = 318 + (y - 318) * u;
    opacity(1 - u, () =>
      local(cx, cy, 0, () => g.drawImage(incoming, -1449, -318), 1 + u * 1.1, 1 + u * 1.1),
    );
    opacity(Math.sin(Math.PI * u), () => box(0, 0, 1920, 1080, light(cx, cy, 328, '#ffe7a8de')));
  }
  const file = 'out/' + dest + '/' + name;
  writeFileSync(file + '.part', film.toBuffer('image/png'));
  renameSync(file + '.part', file);
}
