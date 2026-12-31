// STMC 5, SAM TOKI STUDIO, CC BY-NC-SA 3.0. Hand traced from the supplied reference.
// https://github.com/SamToki/Sam-Toki-Mouse-Cursors
import { mkdirSync, writeFileSync } from "node:fs";
import {
  createCanvas,
  Path2D,
} from "../../v3/human/coffee/out/fall/node_modules/@napi-rs/canvas/index.js";
import {
  g,
  local,
  ease,
  opacity,
  oval,
} from "../../v3/human/coffee/out/fall/ink.mjs";
const pink = "#ecaabb",
  gold = "#efd67d",
  blue = "#83c6dd",
  red = "#da5152",
  ink = "#100e11";
export const names = ["呆毛", "双向", "问号", "手指", "幽灵", "气球"];
function icon(q) {
  const plate = createCanvas(256, 256),
    p = plate.getContext("2d");
  p.scale(2, 2);
  p.lineJoin = "round";
  p.lineCap = "round";
  function shape(d, fill, stroke = ink, w = 5) {
    const a = new Path2D(d);
    if (fill) {
      p.fillStyle = fill;
      p.fill(a);
    }
    p.strokeStyle = stroke;
    p.lineWidth = w;
    p.stroke(a);
  }
  function disc(x, y, r, c) {
    p.beginPath();
    p.arc(x, y, r, 0, 2 * Math.PI);
    p.fillStyle = c;
    p.fill();
    p.strokeStyle = ink;
    p.lineWidth = 5;
    p.stroke();
  }
  if (q === 1) {
    shape("M11 12C43 -7 104 67 67 91Q56 42 11 12Z", pink);
    shape("M43 85L68 88L65 117L36 114L39 89Z", gold);
    shape("M69 89L96 73L113 99L84 116Z", blue);
  }
  if (q === 2) {
    shape("M9 64L44 49V79Z", gold);
    shape("M119 64L84 49V79Z", blue);
    disc(64, 64, 10, pink);
  }
  if (q === 3) {
    shape("M9 8L15 43L50 53Z", gold);
    disc(77, 78, 39, gold);
    shape("M68 58C89 49 101 73 82 78Q72 80 73 88", null, "#bd512c", 6);
    disc(74, 100, 1, "#bd512c");
  }
  if (q === 4)
    shape(
      "M43 72C23 44 18 19 31 14Q41 11 60 50C86 30 115 58 113 81Q105 119 67 114Q38 109 16 79Q4 57 43 72Z",
      "#fbe4d6",
    );
  if (q === 5) {
    shape("M10 35Q15 12 37 20L53 24L50 8L34 7L32 23Z", blue);
    shape("M22 34L31 23L42 26L36 42Z", gold);
    shape(
      "M7 102C26 73 18 17 64 14S106 70 121 102Q110 121 94 104Q81 122 66 104Q50 121 33 104Q19 121 7 102Z",
      pink,
    );
    shape("M43 41L58 50L43 60M87 41L72 50L87 60", null);
  }
  if (q === 6) {
    shape("M90 34Q103 20 108 34L118 102L109 98L101 105L98 57Z", red);
    disc(55, 63, 47, red);
    shape("M55 33C82 33 96 67 75 85", null, "#ffedab", 9);
  }
  return plate;
}
const atlas = names.map((_, i) => icon(i + 1));
if (process.argv[1]?.endsWith("/cursors.mjs")) {
  mkdirSync("out/cursors", { recursive: true });
  atlas.forEach((im, i) =>
    writeFileSync("out/cursors/" + (i + 1) + ".png", im.toBuffer("image/png")),
  );
}
export function pointers(q, f, x, y) {
  for (let j = 2; j >= 0; j--) {
    const t = f - j * 5;
    if (t < 0 || t >= 76) continue;
    const approach = ease(t, 0, 19),
      tap = ease(t, 29, 36) - ease(t, 36, 43),
      leave = ease(t, 56, 76);
    const px = x + (j - 1) * 101 + 150 * (1 - approach) + 93 * leave,
      py = y + j * 17 + 44 * (1 - approach) - 64 * leave;
    opacity(approach * (1 - leave), () =>
      local(px, py, 7 * Math.sin(t * 0.17 + j), () => {
        const size = (j === 1 ? 86 : 65) * (1 - 0.22 * tap);
        if (t > 18 && t < 29)
          local(0, 0, (t - 19) * 36, () => {
            for (let k = 0; k < 7; k++)
              oval(
                34 * Math.cos(k * 0.77),
                34 * Math.sin(k * 0.77),
                k + 1,
                k + 1,
                ink,
              );
          });
        if (t >= 36 && t < 49)
          opacity((49 - t) / 13, () =>
            oval(0, 0, (t - 35) * 4, (t - 35) * 4, null, red, 4),
          );
        const shape = t >= 30 && t < 42 ? (q === 4 ? 0 : 3) : q - 1;
        g.drawImage(atlas[shape], -size * 0.5, -size * 0.5, size, size);
      }),
    );
  }
}
