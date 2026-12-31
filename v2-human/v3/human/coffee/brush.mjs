import {
  GlobalFonts,
  createCanvas,
} from "./out/fall/node_modules/@napi-rs/canvas/index.js";
import { g, box, text, opacity, ease, seed } from "./out/fall/ink.mjs";
if (
  !GlobalFonts.registerFromPath(
    process.env.BRUSH || "/mnt/c/Windows/Fonts/STXINGKA.TTF",
    "Brush",
  )
)
  throw Error("Set BRUSH to STXINGKA.TTF");
// Hand-marked centre lines on a 240 px em grid. Keep joined strokes together.
const strokes = [
  [
    [77, 58, 88, 71, 48, 107, 77, 110, 53, 142, 72, 150, 60, 192, 87, 133],
    [128, 53, 135, 61, 102, 118, 78, 143],
    [122, 86, 138, 87, 185, 128, 214, 139],
    [104, 130, 143, 121],
    [94, 151, 109, 192],
    [103, 163, 148, 149, 154, 157, 141, 187],
    [109, 191, 153, 188],
  ],
  [
    [321, 65, 322, 102],
    [351, 42, 369, 54, 362, 88],
    [340, 75, 349, 89, 403, 79],
    [397, 51, 410, 68, 388, 96],
    [352, 101, 359, 114, 331, 147],
    [353, 117, 386, 112, 396, 122, 365, 163, 339, 195, 311, 214, 288, 220],
    [337, 143, 375, 170],
  ],
  [
    [566, 56, 579, 70, 574, 144, 563, 183, 550, 201],
    [590, 60, 619, 47, 635, 55, 629, 118, 632, 202, 593, 166],
    [578, 100, 606, 87, 600, 122, 601, 132],
    [595, 134, 612, 132, 594, 160, 585, 163],
  ],
  [
    [774, 115, 780, 151, 799, 120, 809, 116, 821, 119, 823, 144, 844, 87],
    [
      847, 78, 861, 61, 880, 69, 866, 128, 871, 138, 893, 140, 902, 154, 847,
      171,
    ],
  ],
  [
    [1054, 48, 1074, 70, 1049, 108],
    [1047, 111, 1108, 80],
    [1089, 103, 1087, 139, 1073, 163, 1042, 176, 1010, 171, 998, 162],
    [1002, 140, 1020, 128, 1053, 135, 1107, 161, 1149, 185, 1158, 202],
  ],
  [
    [1253, 86, 1263, 100, 1262, 143, 1269, 161],
    [1266, 83, 1284, 73, 1305, 82, 1295, 160],
    [1260, 112, 1286, 111, 1271, 144],
    [1266, 158, 1295, 144],
    [1314, 84, 1327, 65, 1338, 77, 1330, 139, 1318, 184, 1305, 203],
    [1344, 66, 1370, 60, 1383, 68, 1373, 132, 1374, 203, 1336, 167],
    [1331, 111, 1352, 94, 1358, 100, 1346, 125],
    [1348, 126, 1360, 142, 1352, 151, 1329, 164],
  ],
];
const phrase = "给岁月以文明";
// Local seconds. Allow a lift after 月 and a still hold after 明.
const beats = [0.32, 1.29, 2.07, 3.28, 4.01, 4.87, 6.03];
function trace(index) {
  const canvas = createCanvas(240, 240),
    ctx = canvas.getContext("2d");
  ctx.font = "200px Brush";
  ctx.textAlign = "center";
  ctx.fillStyle = "#fff2d8";
  ctx.fillText(phrase[index], 120, 186);
  const image = ctx.getImageData(0, 0, 240, 240),
    dots = [],
    random = seed(538 + index);
  let time = 0;
  for (const stroke of strokes[index]) {
    for (let k = 2; k < stroke.length; k += 2) {
      const x = stroke[k - 2],
        y = stroke[k - 1],
        dx = stroke[k] - x,
        dy = stroke[k + 1] - y,
        len = Math.hypot(dx, dy);
      for (let j = 0; j < len; j += 2) {
        const u = j / len;
        dots.push({
          x: x + dx * u - 240 * index,
          y: y + dy * u,
          dx: dx / len,
          dy: dy / len,
          time,
        });
        time += 0.78 + 0.5 * Math.cos(u * 6.28);
      }
    }
    time += 8;
  }
  const pixels = [];
  for (let y = 0; y < 240; y++)
    for (let x = 0; x < 240; x++) {
      const at = 4 * (y * 240 + x);
      if (!image.data[at + 3]) continue;
      let best = Infinity,
        tip;
      for (const dot of dots) {
        const d = (x - dot.x) ** 2 + (y - dot.y) ** 2;
        if (d < best) {
          best = d;
          tip = dot;
        }
      }
      const across = (x - tip.x) * tip.dy - (y - tip.y) * tip.dx;
      const dry =
        Math.abs(Math.sin(across * 2.4 + 0.025 * tip.time)) > 0.97 &&
        Math.abs(across) > 4;
      const ink =
        (dry ? 0.41 : 0.95) +
        0.045 * Math.sin(tip.time * 0.06) -
        random() * 0.042;
      pixels.push([
        at + 3,
        image.data[at + 3] * ink,
        (tip.time + Math.sqrt(best) * 0.57 + across * 0.3) / time,
      ]);
    }
  return (progress) => {
    for (const [at, alpha, arrival] of pixels)
      image.data[at] = alpha * ease(progress, arrival - 0.028, arrival + 0.025);
    ctx.putImageData(image, 0, 0);
    return canvas;
  };
}
const glyphs = strokes.map((_, i) => trace(i));
export function card(title, age, length, brush) {
  box(0, 0, 1920, 1080, "#000000");
  const out = 1 - ease(age, length - (brush ? 0.6 : 0.27), length - 0.07);
  if (brush) {
    opacity(out, () =>
      glyphs.forEach((draw, i) => {
        if (age > beats[i])
          g.drawImage(
            draw((1.12 * (age - beats[i])) / (beats[i + 1] - beats[i])),
            240 + 240 * i,
            420,
          );
      }),
    );
    return;
  }
  const size = Math.min(188, Math.floor(1630 / title.length));
  opacity(ease(age, 0.17, 0.4) * out, () =>
    text(
      title,
      960,
      540 + 0.34 * size,
      size,
      "#ffefd7",
      "Brush",
      "center",
      400,
    ),
  );
}
