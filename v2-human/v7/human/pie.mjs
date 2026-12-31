import {
  g,
  local,
  opacity,
  line,
  path,
  box,
  text,
  oval,
  seed,
  ease,
  shade,
  light,
} from "../../v3/human/coffee/out/fall/ink.mjs";
import { ink, red, blue, cream, gold } from "../../v3/human/press/plates.mjs";
const { sin, cos, PI } = Math;
const label = (s, y, n = 45, c = ink, x = 0) =>
  text(s, x, y, n, c, "Noto Sans CJK SC");
// Each wedge has a separate toasted surface and alternating sheets of dough and sauce.
import { Path2D } from "../../v3/human/coffee/out/fall/node_modules/@napi-rs/canvas/index.js";
const outline = "M-158 -41Q-135 -72 -90 -79L117 -89L169 25Q108 75 -113 79Z";
function piece(t, index) {
  const rand = seed(544 + index);
  for (let j = 8; j >= 0; j--) {
    local(0, 7.1 * j, 0, () => {
      path(outline, j % 2 ? "#a94412" : "#ffbe55", "#8b380e", 2);
      line("M-101 77q105 -1 146 -10t113 -34", j % 2 ? "#ffcb54" : "#fff29d", 3);
      for (let h = 0; h < 20; h++) {
        const x = rand() * 218 - 100;
        oval(
          x,
          75 - 0.00049 * (x + 87) ** 2,
          4 + rand() * 13,
          rand() * 2.8 + 1,
          j % 2 ? "#743012" : "#ffd883",
        );
      }
    });
  }
  path(
    outline,
    shade(-70, -88, 0, 87, "#ffcb52", "#cf510e", "#ff9824"),
    "#742b0a",
    4,
  );
  g.save();
  g.clip(new Path2D(outline));
  for (let i = 0; i < 185; i++) {
    const x = rand() * 340 - 170,
      y = rand() * 175 - 90;
    const radius = rand() * 21 + 3;
    oval(
      x,
      y,
      radius,
      3 + radius * 0.37,
      ["#aa2c0d", "#8d2609", "#c23807", "#d16012", "#f77e13"][i % 5],
    );
    if (i % 3 === 0) oval(x - 4, y - 3, radius * 0.52, 2.6, "#ffcd5b");
  }
  for (let i = 0; i < 116; i++) {
    const x = rand() * 320 - 160,
      y = rand() * 170 - 88;
    local(x, y, rand() * 157, () => {
      if (i % 5 === 0) {
        box(-9, -5, 18, 11, "#53620e");
        box(-7, -4, 12, 4, "#add23b");
      } else oval(0, 0, 6, 2.7, i % 3 ? "#fff2ad" : "#421707");
    });
  }
  for (let i = 0; i < 7; i++)
    oval(
      rand() * 221 - 115,
      rand() * 120 - 61,
      16 + 3 * sin(t * 6 + i),
      2.4,
      "#fff9b5da",
    );
  g.restore();
}
export function illustrate(kind, t) {
  const stage = Number(kind.at(-1));
  const lift = ease(t, 0.4, 2.26);
  if (stage === 3) {
    for (let x of [-506, 506]) box(x, -211, 17, 442, ink);
    for (let i = 0; i < 14; i++) {
      const x = -560 + 80 * i;
      box(x, -275, 81, 56, i % 2 ? cream : red);
      oval(x + 40, -219, 40, 22, i % 2 ? cream : red);
    }
  }
  oval(0, 130, 496, 163, ink);
  oval(0, 117, 489, 155, blue);
  oval(0, 106, 453, 129, cream);
  oval(0, 103, 424, 113, "#693016");
  for (let j = 0; j < 4; j++) {
    const x = [-220, 80, 232, -79][j];
    const y = [-2, -22, 88, 98][j];
    local(x, y + 5 * sin(t + j), [6, 3, -12, 4][j], () => piece(t, j), 1.05);
  }
  if (stage === 2) {
    local(220, -104 + 68 * lift, 0, () => {
      box(-18, -162, 36, 132, ink);
      for (const d of [-1, 1])
        local(0, -30, 0, () => line("M0 0L85 55L66 102", blue, 16), d, 1);
    });
  }
  local(
    -101,
    stage === 2 ? -36 : 6 - 102 * lift,
    -7 + 8 * sin(t),
    () => piece(t, 5),
    1.17,
  );
  if (stage !== 2)
    line(
      "M-727 -167L-153 " +
        (6 - 102 * lift) +
        "M-722 -219L-104 " +
        (-38 - 102 * lift),
      "#562612",
      13,
    );
  for (let i = 0; i < 7; i++) {
    const a = (t * 0.71 + i * 0.29) % 1;
    opacity(0.8 * sin(a * PI), () =>
      local(
        -319 + 97 * i + 14 * sin(t * 4 + i),
        -70 - 115 * a,
        6 * sin(i + t),
        () => line("M0 0Q-29 -33 0 -57T0 -121", "#fffdee", 11),
      ),
    );
  }
  if (stage === 3) {
    box(-378, 206, 756, 102, blue);
    label("酱  香  饼", 280, 63, cream);
  }
}
