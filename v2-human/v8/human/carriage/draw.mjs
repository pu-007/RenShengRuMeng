// Run in v8/human so the same stock, fonts and STMC atlas are used throughout Q3.
import { once } from "node:events";
import { readFileSync, writeFileSync } from "node:fs";
import {
  loadImage,
  GlobalFonts,
} from "../../../v3/human/coffee/out/fall/node_modules/@napi-rs/canvas/index.js";
import {
  film,
  g,
  local,
  opacity,
  box,
  line,
  path,
  oval,
  text,
  ease,
} from "../../../v3/human/coffee/out/fall/ink.mjs";
import {
  ink,
  blue,
  red,
  gold,
  cream,
} from "../../../v3/human/press/plates.mjs";
import { act, loadCast } from "../actors.mjs";
const paper = "../../../v3-paper/v3/paper/out/";
const stock = await loadImage(paper + "stock.png");
for (const font of ["SerifCJK-Black", "SerifCJK-Regular", "SansCJK-Bold"]) {
  if (!GlobalFonts.registerFromPath(paper + font + ".otf")) throw Error(font);
}
const out = "carriage/out/";
const shot = JSON.parse(readFileSync(out + "shots.json")).find(
  (s) => s.kind === "carriage",
);
await loadCast(shot);
const serif = "Noto Serif CJK SC",
  sans = "Noto Sans CJK SC";
const { sin, cos, PI } = Math;
function heading(s, x, y, n, c, face = serif, align = "left", weight = 900) {
  g.font = weight + " " + n + 'px "' + face + '"';
  if (x < 1080 && align === "left" && g.measureText(s).width + x > 1084)
    throw Error(s);
  text(s, x, y, n, c, face, align, weight);
}
function graduates(f) {
  for (let i = -2; i <= 2; i++) {
    const turn = ease(f, 40 + (i + 2) * 7, 57 + (i + 2) * 7);
    const cap = i === 1 ? red : blue;
    local(
      i * 102,
      Math.abs(i) * 8 + 6 * sin(i) - 12 * (ease(f, 0, 12) - ease(f, 21, 29)),
      0,
      () => {
        path("M-52 85L-45 30Q-38 12 -14 14H14Q40 15 44 31L53 85Z", cap, ink, 4);
        path("M-22 15L0 60L22 15Z", cream, ink, 3);
        line("M-27 18L0 68L28 18", gold, 5);
        local(0, -11, turn * (i < 0 ? 9 : -9), () => {
          oval(0, 0, 31, 36, cream, ink, 4);
          path("M-32 0Q-43 -38 0 -37Q35 -36 33 -1L16 -18Q-7 -7 -25 -9Z", ink);
          for (const end of [-1, 1])
            oval(end * 12 + turn * 6, 5 + 6 * turn, 2.6, 3.5, ink);
          line(
            "M-7 20q7 " + (8 - (i === 1 ? 11 : 6) * turn) + " 14 0",
            ink,
            2.7,
          );
          path("M-26 -34V-49H26V-34Z", cap, ink, 3);
          path("M-48 -51L0 -67L48 -51L0 -37Z", ink, ink, 3);
          line("M0 -53L36 -46V-22", gold, 3.5);
          oval(36, -20, 3, 6, red);
        });
      },
      0.94,
    );
  }
}
function photograph(f) {
  const arrival = ease(f, 0, 16),
    leave = ease(f, 156, 180);
  local(
    1458 + 38 * (1 - arrival),
    422 + 10 * leave,
    -4 + 3 * arrival + 4 * leave,
    () => {
      box(-300, -167, 622, 354, "#54341950");
      box(-311, -180, 622, 354, cream);
      line("M-311 -180h622v354h-622Z", ink, 5);
      box(-292, -161, 584, 254, "#ecc98a");
      oval(194, -89, 51, 51, "#fff3d4");
      for (const x of [-257, -168, 166, 253]) {
        box(x - 7, -49, 14, 120, blue);
        oval(x, -57, 33, 64, "#a3ab80");
      }
      path("M-274 83V-38L0 -148L274 -38V83Z", "#f6e6c4", ink, 3);
      line("M-274 -38H274M-259 -30H259", ink, 5);
      for (let j = -3; j <= 3; j++) box(76 * j - 8, -30, 16, 108, gold);
      local(0, -6, 0, () => graduates(f));
      box(-292, 78, 584, 15, blue);
      text("马车制造专业　毕业留影", 0, 151, 45, ink, sans);
      opacity(0.69 * Math.max(0, 1 - Math.abs(f - 31) / 4), () =>
        box(-291, -160, 582, 252, "#fff7e4"),
      );
    },
  );
}
function wheel(x, y, r, rot, tyre) {
  local(x, y, rot, () => {
    oval(0, 0, r, r, cream, ink, 6 + 7 * tyre);
    for (let i = 0; i < 6; i++)
      local(0, 0, 30 * i, () => line("M0 " + (-r + 3) + "V" + (r - 3), ink, 3));
    oval(0, 0, 8, 8, gold, ink, 4);
  });
}
function vehicle(f) {
  const change = ease(f, 33, 63),
    move = ease(f, 40, 178);
  local(1435 + 80 * move, 776, 0, () => {
    line("M-347 60H305", ink, 4);
    for (let i = 0; i < 8; i++)
      box(-274 + i * 69 - 32 * move, 71 + 6 * (i % 2), 33, 3, "#61340c77");
    opacity(1 - change, () => {
      // Curved roof and traces connect the coach to a horse at left.
      path(
        "M-87 -68V-135Q-49 -174 85 -148L131 -124V-56L176 -48L166 -2H-89Z",
        blue,
        ink,
        6,
      );
      path("M-69 -119H10V-65H-69ZM24 -119H112V-65H24Z", cream, ink, 4);
      line("M-196 -43L-67 -10M-187 -78Q-129 -48 -57 -59", ink, 5);
      local(-222, -50, -3 * sin(f * 0.29), () => {
        for (let j = 0; j < 4; j++)
          local(
            j % 2 ? 31 : -27,
            11,
            (j < 2 ? 1 : -1) * 13 * cos(f * 0.3),
            () => line("M0 0L-5 42L2 89h-14", ink, 10),
          );
        path(
          "M-47 17L-62 -42L-96 -23L-110 -43L-78 -82L-79 -104L-61 -88Q-29 -89 -16 -35Q-3 -23 31 -28Q65 -27 52 15Q22 29 -47 17Z",
          gold,
          ink,
          5,
        );
        path("M-61 -87Q-45 -101 -13 -47L-24 -33L-31 -54L-43 -47Z", ink);
        line("M51 -15Q75 -17 76 18L86 30", ink, 9);
        oval(-74, -61, 4, 4, ink);
      });
    });
    opacity(change, () => {
      path(
        "M-206 -13V-74L-113 -84L-76 -147H88L137 -76L200 -63V-8Z",
        red,
        ink,
        6,
      );
      path("M-96 -80L-65 -132H-4V-80ZM11 -132H79L116 -80H11Z", cream, ink, 5);
      line("M7 -72V-22M25 -57h19M-184 -54h33M-184 -43h33", ink, 4);
      line("M-222 -12H212", ink, 13);
      oval(196, -51, 13, 15, gold, ink, 4);
      for (let i = 0; i < 3; i++) {
        const u = ((f + 21 * i) % 63) / 63;
        opacity(sin(u * PI), () =>
          oval(
            -220 - 96 * u,
            -10 - u * 42,
            8 + 14 * u,
            5 + 10 * u,
            null,
            blue,
            4,
          ),
        );
      }
    });
    wheel(-56 - 73 * change, 8, 43 + 2 * change, f * 2 + move * 68, change);
    wheel(122 + 8 * change, 4, 51 - 3 * change, f * 2 + move * 68, change);
  });
}
function render(f) {
  g.drawImage(stock, 0, 0);
  box(98, 157, 1724, 6, ink);
  box(98, 170, 1724, 2, ink);
  box(98, 157, 1724 * ease(f, 0, 17), 6, red);
  heading("2026", 98, 120, 62, red);
  heading(shot.question, 960, 122, 66, blue, serif, "center");
  heading("人间消息", 1822, 120, 54, ink, serif, "right", 500);
  heading(shot.date, 100, 283, 46, red, sans, "left", 700);
  heading(shot.source, 392, 280, 42, blue, sans, "left", 700);
  heading(shot.title, 100, 445, 91, ink);
  opacity(ease(f, 26, 36), () =>
    heading(shot.copy, 100, 580, 68, ink, serif, "left", 500),
  );
  box(100, 633, 935 * ease(f, 34, 64), 3, ink);
  opacity(ease(f, 61, 72), () => {
    box(100, 687, 9, 63, red);
    heading(shot.answer, 131, 739, 60, blue, sans, "left", 700);
  });
  heading(shot.byline, 100, 846, 37, ink, sans, "left", 700);
  photograph(f);
  vehicle(f);
  // The original dry accent is 30 frames into this shot. Shorten only the approach.
  act(shot, shot.start + Math.min(Math.floor(1.5 * f), f + 15));
}
if (process.argv[2] === "proof") {
  for (const f of [0, 24, 36, 65, 72, 116, 170]) {
    render(f);
    writeFileSync(out + "proof-" + f + ".jpg", film.toBuffer("image/jpeg", 93));
  }
} else {
  for (let f = 0; f < shot.stop - shot.start; f++) {
    render(f);
    if (!process.stdout.write(film.data())) await once(process.stdout, "drain");
  }
}
