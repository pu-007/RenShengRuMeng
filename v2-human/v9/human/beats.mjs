import {
  g,
  box,
  path,
  line,
  oval,
  text,
  local,
  ease,
  opacity,
  seed,
} from "../../v3/human/coffee/out/fall/ink.mjs";
import { ink, red, blue, gold, cream } from "../../v3/human/press/plates.mjs";
import { illustrate } from "../../v7/human/stories.mjs";
const { cos, sin, PI } = Math;
const label = (s, x, y, n, c) => text(s, x, y, n, c, "Noto Sans CJK SC");

// A single sheet follows the food wrapper, then the lines ink in under the pencil.
export function writeSheet(f) {
  if (f < -45) return;
  if (f >= 65)
    return local(1460, 550, 0, () => illustrate("lyrics", f / 30), 0.871);
  if (f >= 0) {
    const appear = ease(f, 0, 21);
    opacity(appear, () => oval(1460, 557, 246 * appear, 247 * appear, blue));
  }
  const lift = ease(f, -45, 13),
    turn = ease(f, -19, 5);
  const x = 1027 + 433 * lift,
    y = 804 - 237 * lift - 127 * sin(lift * PI);
  const size = 0.57 + 0.301 * lift;
  opacity(ease(f, -45, -33), () =>
    local(
      x,
      y,
      12 - 20 * lift,
      () => {
        box(-173, -198, 373, 433, "#54261145");
        box(-186, -216, 373, 433, ink);
        box(-181, -211, 363, 423, cream);
        if (turn < 0.5) {
          path("M-181 212L181 -67V212Z", "#e8b26a", ink, 4);
          path("M-181 -67L181 212H-181Z", "#f2d59c", ink, 4);
          oval(0, 68, 43, 43, cream, red, 5);
          label("饼", 0, 87, 51, red);
          return;
        }
        for (let j = 0; j < 6; j++)
          box(-163 + j * 10, -195, 5, 21 + (j % 2) * 13, ink);
        label("词", 0, -109, 65, red);
        for (let j = 0; j < 5; j++) {
          const start = 6 + 11 * j;
          const u = ease(f, start, start + 10);
          const w = (252 - (j % 3) * 31) * u;
          const row = -55 + j * 48;
          box(-130, row, w, 8, blue);
          if (j < 3 && f >= start && f <= start + 10)
            local(-130 + w, row, 32, () => {
              path("M-13 -163H13V-33L0 1L-13 -33Z", gold, ink, 4);
              line("M0 -14V0", ink, 6);
            });
        }
      },
      size * (0.15 + 0.85 * Math.abs(cos(turn * PI))),
      size,
    ),
  );
}
function bars() {
  local(1460, 550, 0, () => {
    for (const side of [-1, 1]) line("M" + side * 23 + " -57v114", red, 17);
  });
}
// Neutral pause mark between two separate accounts. Do not put the poem in a short-drama tile.
export function pause(f) {
  const u = f + 180;
  for (let i = 0; i < 24; i++) {
    const col = i % 6,
      row = Math.floor(i / 6);
    const appear = ease(u, i * 2.8, i * 2.8 + 22);
    const retract = ease(
      f,
      -66 + row * 6 + Math.abs(col - 2.5) * 4,
      -24 + row * 4,
    );
    const x = 1460 + (col - 2.5) * 105 * (1 - retract);
    const y = 550 + (row - 1.5) * 124 * (1 - retract) + 120 * (1 - appear);
    opacity(appear * (1 - retract), () =>
      local(
        x,
        y,
        0,
        () => {
          box(-44, -55, 88, 110, [blue, red, cream, gold][i % 4]);
          line("M-44 -55H44V55H-44Z", ink, 4);
          path("M-12 -21L23 0L-12 21Z", i % 4 < 2 ? cream : ink);
        },
        1 - 0.78 * retract,
      ),
    );
  }
  opacity(ease(f, -32, -14), bars);
}
export function recite(f) {
  const open = ease(f, 1, 26);
  opacity(1 - open, bars);
  opacity(open, () =>
    local(
      1460,
      550,
      0,
      () => {
        box(-297, -213, 594, 426, ink);
        box(-292, -208, 584, 416, cream);
        box(-274, -188, 548, 376, gold);
        oval(166, -90, 56, 56, cream);
        path("M-274 8Q-171 -51 39 16Q125 45 274 -6V188H-274Z", "#b2683e");
        path("M-274 80Q-139 141 274 33V188H-274Z", ink);
        const inhale = ease(f, 57, 75) - ease(f, 77, 98);
        for (const x of [-138, -59])
          local(x, 120, 0, () => {
            oval(0, -86 - 9 * inhale, 14, 16, ink);
            line("M0 -74V-1", ink, 22);
            line("M0 -68l15 25l17 -12", ink, 8);
            path("M19 -59L43 -63L40 -42H22Z", cream, ink, 2);
          });
        const volume =
          ease(f, 17, 36) -
          ease(f, 49, 62) +
          ease(f, 79, 95) -
          ease(f, 128, 151);
        for (let j = 0; j < 32; j++) {
          const h =
            2 +
            volume *
              (9 + 35 * sin(j * 0.28) ** 2) *
              (0.48 + 0.52 * cos(f * 0.14 - j * 0.7) ** 2);
          box(-237 + j * 10, -89 - h, 6, 2 * h, blue);
        }
      },
      0.78 + 0.22 * open,
    ),
  );
  if (f >= 142) chopsticks(f - 180);
}
// Both sides use the same pivot; the pair comes to rest before the tap at f10920.
function chopsticks(f) {
  const lower = ease(f, -7, 28),
    set = ease(f, 58, 99);
  const x = 1224 + 100 * lower - 47 * set;
  const y = 461 + 165 * lower + 40 * set;
  const angle = 26 * lower - 18 * set;
  opacity(ease(f, -38, -16), () =>
    local(x, y, angle, () => {
      for (const side of [-1, 1]) {
        const off = side * (25 - 14 * lower);
        line("M0 " + off + "h" + (316 + 67 * lower), ink, 5 + 7 * lower);
        line("M295 " + off + "h" + (18 + 65 * lower), red, 4 + 4 * lower);
      }
    }),
  );
}
export function meal(f) {
  const sent = f >= 120;
  opacity(ease(f, 5, 23), () =>
    local(1547, 464, 7, () => {
      box(-242, -167, 482, 334, ink);
      box(-222, -147, 438, 288, "#71452e");
      label("给 AI 发指令", 0, -48, 44, cream);
      box(-107, 9, 214, 75, sent ? blue : "#503227");
      label(sent ? "已发送" : "发送", 0, 64, 46, "#ffdb95");
      line("M-250 188H250", ink, 19);
    }),
  );
  opacity(ease(f, 0, 14), () =>
    local(1333, 681, -7, () => {
      oval(0, 8, 191, 112, ink);
      oval(0, 0, 186, 110, cream);
      oval(0, -6, 154, 84, "#ce9259");
      const rand = seed(161);
      for (let j = 0; j < 44; j++) {
        const a = rand() * 2 * PI,
          b = 123 * Math.sqrt(rand());
        oval(b * sin(a), b * 0.5 * cos(a), 15, 7, j % 3 ? red : "#827436");
      }
    }),
  );
  chopsticks(f);
}
export function footsteps(f) {
  if (f >= 45) return;
  for (let i = 0; i < 6; i++) {
    const slide = ease(f, -39 + 2 * i, 29 + i);
    const sx = 1216 + 92 * i,
      sy = 748 - 74 * i + 38 * (i % 2);
    // Walk parallel to the type. Only arc across the column after the page turns.
    const arc = ease(f, 0, 34 + i);
    const x = sx - 66 * slide + (885 - 34 * i - sx + 66) * arc;
    const y = sy + (490 - 37 * i - sy) * slide - 103 * sin(PI * slide);
    opacity(ease(f, -180 + i * 18, -168 + i * 18) * (1 - ease(f, 16, 40)), () =>
      local(x, y, 41 - 89 * slide, () => {
        oval(0, -25, 33 - 22 * slide, 61, i % 2 ? blue : red);
        opacity(1 - slide, () => oval(0, 53, 25, 20, ink));
      }),
    );
  }
}
