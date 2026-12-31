import {
  g,
  local,
  opacity,
  box,
  path,
  line,
  text,
  oval,
  ease,
} from "../../v3/human/coffee/out/fall/ink.mjs";
import { ink, cream, gold, blue, red } from "../../v3/human/press/plates.mjs";
// The bottle, hand and arm keep their positions from the two preceding Ada plates.
function vase() {
  path(
    "M-47 -12L-46 27C-41 78 -121 81 -110 156Q-102 206 -67 222H67Q102 206 110 156C121 81 41 78 46 27L47 -12Z",
    red,
    ink,
    7,
  );
  oval(0, -12, 48, 11, gold, ink, 6);
  line(
    "M-98 125Q0 149 98 125M-105 144Q0 168 105 144M-73 208Q0 219 73 208",
    cream,
    6,
  );
  line("M-19 47Q-22 70 -57 96", cream, 8);
  for (let j = 0; j < 7; j++) line("M" + (45 + j * 7) + " 164l-23 32", ink, 3);
}
function link(x, y, a, b) {
  const d = "M" + x + " " + y + "L" + a + " " + b;
  line(d, ink, 75);
  line(d, cream, 61);
  line(d, blue, 32);
  oval(x, y, 47, 47, cream, ink, 7);
  oval(x, y, 28, 28, blue, ink, 4);
  oval(x, y, 9, 9, gold);
}
function hand(reach, angle, lift, guide) {
  const x = 21 + 163 * (1 - reach),
    y = 9 - 101 * (1 - reach) - lift;
  const wristX = x + 122 * Math.sin((angle * Math.PI) / 180),
    wristY = y - 122 * Math.cos((angle * Math.PI) / 180);
  link(332, 171, 301, -101 - 68 * reach);
  link(301, -101 - 68 * reach, wristX, wristY);
  local(x, y, angle, () => {
    oval(0, -122, 46, 46, cream, ink, 6);
    oval(0, -122, 24, 24, blue, ink, 4);
    for (const side of [-1, 1])
      local(
        0,
        0,
        0,
        () => {
          const slit = 59 + 31 * (1 - reach);
          const finger = "M13 -93L" + slit + " -59V25";
          line(finger, ink, 29);
          line(finger, gold, 16);
          box(slit - 16, -4, 19, 40, ink);
        },
        side,
        1,
      );
  });
  if (guide > 0)
    opacity(guide, () =>
      local(wristX, wristY, -16, () => {
        path(
          "M-183 -102L-103 -101L-17 -69Q7 -64 3 -42Q0 -34 -13 -34L-49 -44L5 -13Q26 4 4 19L-9 26Q-7 39 -24 47Q-44 59 -76 46L-168 -13Z",
          gold,
          ink,
          6,
        );
        line("M-13 -34L-67 -58M-9 26L-59 -2M-24 47L-70 19", ink, 4);
        path("M-229 -128L-157 -115L-176 -2L-246 -15Z", blue, ink, 6);
      }),
    );
}
const { sin, cos, PI } = Math;
const label = (s, x, y, n, c = ink) => text(s, x, y, n, c, "Noto Sans CJK SC");
function booking(t) {
  local(-140, -17, -6, () => {
    box(-186, -302, 373, 604, ink);
    box(-164, -268, 328, 534, cream);
    label("天津地铁", 0, -154, 54);
    box(-143, -85, 286, 113, t < 1.5 ? blue : red);
    label("爱心预约", 0, -12, 54, cream);
    for (let i = 0; i < 3; i++) box(-115, 84 + 36 * i, 143 + i * 32, 6, gold);
  });
  const top = -318, step = 90;
  box(197, top, 16, 2 * step, gold);
  box(197, top, 16, 2 * step * ease(t, 1.5, 5.3), red);
  ["预约", "来电", "接应"].forEach((s, i) => {
    const y = top + i * step;
    oval(205, y, 25, 25, cream, ink, 5);
    label(s, 302, y + 18, 49);
    opacity(ease(t, 1.5 + 1.52 * i, 1.8 + 1.52 * i), () =>
      oval(205, y, 17, 17, red),
    );
  });
}
function teach(t) {
  const lift = 39 * ease(t, 1.7, 2.9),
    angle = 24 * (1 - ease(t, 1.9, 3.6));
  path("M-311 237H317L357 276H-355Z", gold, ink, 6);
  box(-355, 276, 712, 24, ink);
  for (let x = -301; x < 300; x += 36) line("M" + x + " 244l17 24", ink, 2);
  ["示范", "记录", "训练"].forEach((s, i) =>
    label(s, 225 * (i - 1), -263, 50, t * 0.6 >= i ? red : ink),
  );
  local(21, 9 - lift, angle, vase);
  hand(
    ease(t, 0, 1.7),
    angle,
    lift,
    ease(t, 0.1, 0.6) * (1 - ease(t, 3.5, 4.1)),
  );
  for (let i = 0; i < 2; i++)
    opacity(ease(t, 1.6 + i * 0.65, 2.3 + i * 0.65), () =>
      local(-271 + 18 * i, -88 + 80 * i, 0, () => {
        path("M-68 -66H68V66H-68Z", cream, ink, 4);
        local(0, -30, 24 - 12 * i, vase, 0.37);
      }),
    );
}
function record(f) {
  const u = ease(f, -45, 44),
    v = ease(f, 0, 40);
  opacity(ease(f, -63, -46) * (1 - ease(f, 33, 44)), () =>
    local(
      1255 - 64 * u + 200 * sin(u * PI),
      613 - 232 * u - 121 * sin(u * PI),
      -15 * sin(u * PI),
      () => {
        path("M-62 -61H62V61H-62Z", cream, ink, 4);
        opacity(1 - v, () => local(0, -32, 0, vase, 0.35));
        opacity(v, () => {
          for (let i = 0; i < 4; i++)
            box(-44 + 48 * (i % 2), -44 + 48 * Math.floor(i / 2), 39, 39, blue);
        });
      },
      1 - 0.62 * v,
    ),
  );
}
function tracks(f) {
  const join = ease(f, -45, 0),
    writing = ease(f, 0, 34);
  local(1460, 550, 0, () => {
    box(-306, -223, 612, 464, "#4b391729");
    box(-319, -236, 612, 464, ink);
    box(-314, -231, 602, 454, cream);
    if (f < 0)
      opacity(1 - join, () => {
        box(-301, -217, 576, 203, blue);
        oval(176, -146, 39, 39, gold);
        path("M-301 -49L-189 -153L-87 -46L51 -134L186 -14H-301Z", "#9ab69e");
        path("M-39 -184L48 -123L-39 -68Z", cream);
        const x = -270 + 528 * ease(f, -180, -32);
        line("M" + x + " 6v188", red, 5);
      });
    for (let i = 0; i < 3; i++) {
      const y = 33 + 59 * i - join * (85 - 24 * i);
      for (let j = 0; j < 5; j++)
        box(
          -271 + j * 102,
          y,
          96 + 6 * join,
          46 - 43 * join,
          [red, blue, gold][(i + j) % 3],
        );
    }
    if (f < 0) return;
    opacity(writing, () => label("笔试示意", 0, -141, 51, red));
    ["int x = 3;", "int y = x + 1", "return y;"].forEach((s, i) => {
      const u = ease(f, 9 + i * 26, 35 + i * 26);
      text(
        s.slice(0, Math.floor(s.length * u)),
        -253,
        -65 + 83 * i,
        47,
        ink,
        "DejaVu Sans Mono",
        "left",
      );
      if (u > 0 && u < 1)
        local(-253 + 28 * s.length * u, -60 + 83 * i, 33, () => {
          path("M-14 -186H14V-34L0 0L-14 -34Z", gold, ink, 4);
          line("M0 -14V0", ink, 6);
        });
    });
    opacity(ease(f, 70, 83), () => oval(133, 11, 31, 37, null, red, 5));
  });
}
function wrapper(f) {
  if (f < -45 || f >= 45) return;
  const u = ease(f, -45, 22),
    v = ease(f, -14, 14);
  opacity(ease(f, -45, -30) * (1 - ease(f, 19, 38)), () =>
    local(
      975 + 485 * u,
      803 - 236 * u - 100 * sin(u * PI),
      13 - 21 * u,
      () => {
        path("M-165 -190H165V190H-165Z", cream, ink, 5);
        opacity(1 - v, () => {
          path("M-165 190L165 -81V190Z", "#efc583", ink, 4);
          path("M-165 -81L165 190H-165Z", "#edcf96", ink, 4);
          oval(0, 76, 43, 43, null, red, 4);
          label("饼", 0, 95, 50, red);
        });
        opacity(v, () => {
          label("词", 0, -95, 57, red);
          box(-110, -50, 220 * ease(f, 0, 36), 6, blue);
        });
      },
      0.13 + 0.87 * Math.abs(cos(v * PI)),
      0.57 + 0.43 * u,
    ),
  );
}
function breath(f) {
  if (f < -45 || f >= 45) return;
  const u = ease(f, -40, 27);
  opacity(ease(f, -45, -29) * (1 - ease(f, 24, 34)), () =>
    local(1228 + 105 * u, 462 + 203 * u, 25 * u, () => {
      for (let j = 0; j < 2; j++) {
        const gap = (j * 2 - 1) * (45 - 34 * u);
        line("M0 " + gap + "h" + (291 + 88 * u), ink, 5 + 7 * u);
      }
    }),
  );
}
function footprints(f) {
  const arc = ease(f, -45, 39);
  for (let i = 0; i < 6; i++) {
    const slide = ease(f, -44 + 2 * i, 35 + i);
    const x = 1216 + 92 * i,
      y = 748 - 74 * i + 38 * (i % 2);
    const dx = 885 - 34 * i,
      dy = 490 - 37 * i;
    opacity(ease(f, -180 + i * 18, -168 + i * 18) * (1 - ease(f, 21, 44)), () =>
      local(
        x + (dx - x) * slide,
        y + (dy - y) * slide - 110 * sin(PI * slide),
        41 - 89 * slide,
        () => {
          oval(0, -25, 33 - 22 * arc, 61, i % 2 ? blue : red);
          opacity(1 - arc, () => oval(0, 53, 25, 20, ink));
        },
      ),
    );
  }
}
// Both sides of each cut use the same motion clock.
export function relay(k, f) {
  if (k === "teach" || k === "agents") record(f - 3600);
  if (k === "editing" || k === "pencil") tracks(f - 5940);
  if (k === "pancake3" || k === "lyrics") wrapper(f - 7380);
  if (k === "choice" || k === "lunch") breath(f - 10800);
  if (k === "steps" || k === "artwork") footprints(f - 12150);
}
export const plates = { booking, teach };
