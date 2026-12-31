// V7 press.hpp pointer outline, with the group's common paper trim and ink.
import { readFileSync } from "node:fs";
import {
  loadImage,
  createCanvas,
} from "../../v3/human/coffee/out/fall/node_modules/@napi-rs/canvas/index.js";
import {
  g,
  local,
  opacity,
  ease,
  oval,
} from "../../v3/human/coffee/out/fall/ink.mjs";
const { themes } = JSON.parse(readFileSync("out/cursors/manifest.json"));
const leaders = [4, 3, 6];
const colors = ["#146373", "#be3523", "#201d1b"];
const arrows = colors.map((color) => {
  const image = createCanvas(72, 74),
    c = image.getContext("2d");
  c.translate(11, 12);
  c.beginPath();
  for (const [x, y] of [
    [0, 0],
    [10, 46],
    [20, 33],
    [33, 51],
    [41, 46],
    [28, 28],
    [45, 24],
  ])
    c.lineTo(x, y);
  c.closePath();
  c.lineWidth = 7;
  c.strokeStyle = "#f4e7cc";
  c.stroke();
  c.fillStyle = color;
  c.fill();
  return image;
});
for (const theme of leaders) {
  for (const state of ["pointer", "click", "reset"]) {
    const frame = themes[theme][state].frames[0];
    frame.image = await loadImage("out/cursors/" + frame.file);
  }
}
function pen(i, x, y, angle, alpha, age = -1) {
  const theme = leaders[i];
  const state = age < 0 || age >= 12 ? "pointer" : age < 6 ? "click" : "reset";
  const {
    image,
    hotspot: [hx, hy],
  } = themes[theme][state].frames[0];
  opacity(0.98 * alpha, () =>
    local(
      x,
      y,
      angle,
      () => g.drawImage(image, -hx, -hy),
      theme === 3 ? 0.79 : 0.69,
    ),
  );
}
function arrow(i, x, y, angle, alpha) {
  opacity(0.48 * alpha, () =>
    local(
      x,
      y,
      angle,
      () => g.drawImage(arrows[i % 3], -11, -12),
      0.6 + 0.07 * (i % 4),
    ),
  );
}

// A row follows each file, anchored to the diagram's 4 x 4 task slots.
export function divide(t) {
  if (t < 0 || t >= 94) return;
  const slots = [7, 1, 10];
  function position(i, lag) {
    const row = Math.floor(i / 4),
      col = i % 4;
    const u = ease(t, lag, lag + 26),
      run = ease(t, 52 + lag * 0.6, 82 + lag * 0.6);
    const x = 1192 + 71.42 * col;
    const y = 380 + 104.52 * row;
    const dx = (1493 - x) * run;
    return [
      x + dx - 75 * (1 - u),
      y + 22 - 87 * (1 - u) - 24 * Math.sin(run * Math.PI),
      ease(t, lag, lag + 7) * (1 - ease(t, 71 + lag * 0.7, 82 + lag * 0.7)),
    ];
  }
  for (let i = 0; i < 16; i++) {
    if (slots.includes(i)) continue;
    const [x, y, a] = position(i, 5 + ((i * 7) % 13));
    arrow(i, x, y, 8, a);
  }
  slots.forEach((i, k) => {
    const [x, y, a] = position(i, k * 4);
    const age = t - 45 - 4 * k;
    if (age >= 0 && age < 14)
      opacity(1 - age / 14, () =>
        oval(x, y, 9 + age * 3, 9 + age * 3, null, colors[k], 4),
      );
    pen(k, x, y - 6, 1, a, age);
  });
}

// The three teams trace the hand-picked outer contours of the supplied ASCII plate.
// No ink crosses the eyes, caption, or the token punchline.
const contours = [
  [
    [1467, 47],
    [1362, 85],
    [1259, 151],
    [1220, 251],
    [1184, 290],
    [1222, 363],
    [1220, 427],
    [1304, 474],
    [1322, 538],
    [1398, 601],
  ],
  [
    [1544, 55],
    [1632, 128],
    [1710, 190],
    [1770, 259],
    [1807, 335],
    [1784, 398],
    [1724, 433],
    [1678, 506],
    [1709, 566],
    [1807, 614],
  ],
  [
    [1407, 640],
    [1344, 701],
    [1240, 764],
    [1189, 819],
    [1170, 908],
    [1145, 964],
    [1128, 991],
  ],
];
function follow(points, t) {
  const p = t * (points.length - 1),
    i = Math.min(points.length - 2, Math.floor(p));
  return points[i].map((v, j) => v + (points[i + 1][j] - v) * (p - i));
}
export function outline(f) {
  if (f < 1 || f >= 81) return;
  for (const [k, points] of contours.entries()) {
    const start = [1, 3, 13][k],
      finish = [51, 53, 59][k];
    const side = k === 1 ? 1 : -1;
    const travel = ease(f, start, finish);
    const [x, y] = follow(points, travel);
    const release = ease(f, finish + 3, finish + 17);
    const count = k === 2 ? 10 : 16;
    for (let j = 0; j < count; j++) {
      const a = (j + 0.33) / count;
      const gather = ease(f, start + j * 1.37, start + 18 + j * 1.37);
      const [tx, ty] = follow(points, Math.min(a, travel) * gather);
      const leave = ease(f, finish - 8 + j * 0.56, finish + 10 + j * 0.56);
      const dx = side * (13 + Math.sin(j * 4.2) * 7 + leave * 88);
      const px = tx + dx - (1 - gather) * (344 + 66 * Math.sin(j * 3));
      const py =
        ty + (1 - gather) * (120 + 280 * Math.sin(j * 1.5)) + leave * 48;
      arrow(j + k, px, py, side < 0 ? 99 : -9, gather * (1 - leave));
    }
    const arrive = ease(f, start, start + 15);
    const px = x - (1 - arrive) * 395 + side * release * 94;
    const py = y + (1 - arrive) * 99 + release * (k === 2 ? 15 : 38);
    pen(
      k,
      px,
      py,
      side < 0 ? 85 : -8,
      ease(f, start, start + 5) * (1 - release),
      f - finish,
    );
  }
}
