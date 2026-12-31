import { social } from "./social.mjs";
import {
  g,
  film,
  layer,
  local,
  opacity,
  oval,
  box,
  path,
  line,
  text,
  grain,
  seed,
  light,
  shade,
  ease,
} from "./out/fall/ink.mjs";
import { card } from "./brush.mjs";
import { bridge } from "./bridge.mjs";
import { night } from "./out/fall/night.mjs";
import { readFileSync, writeFileSync } from "node:fs";
import { once } from "node:events";
import { pathToFileURL } from "node:url";
const shots = readFileSync(new URL("score.txt", import.meta.url), "utf8")
  .split("\n")
  .filter((s) => s.startsWith("@"))
  .map((row) => {
    const [start, scene, source, title, note] = row
      .slice(1)
      .split("|")
      .map((s) => s.trim());
    return { start: Number(start), scene, source, title, note };
  });
const ink = "#28231d",
  red = "#b13c25",
  umber = "#69412c",
  paper = "#f3e4c6",
  tan = "#c2a173",
  white = "#fff6de";
const sin = Math.sin;
const circle = (x, y, r, c, w = 2) => oval(x, y, r, r, null, c, w);
const label = (s, x, y, n, c = ink) =>
  text(s, x, y, n, c, "Noto Sans CJK SC", "left", 600);
const wash = layer(() => {
  box(
    0,
    0,
    1920,
    1080,
    shade(0, 50, 1820, 1070, "#ebd1a3", "#fcf1d6", "#f2e4c4", "#ddc392"),
  );
  const random = seed(203);
  for (let i = 0; i < 140; i++) {
    let x = random() * 1920,
      y = random() * 1080,
      r = 60 + random() * 380;
    box(
      x - r,
      y - r,
      2 * r,
      2 * r,
      light(x, y, r, i % 2 ? "#7134130b" : "#fffad51a"),
    );
  }
  g.drawImage(grain(true), 0, 0);
});
function page(x, y, angle, sc, missing = false) {
  local(
    x,
    y,
    angle,
    () => {
      path("M-158 -217H106L163 -162V219H-158Z", paper, ink, 4);
      path("M106 -217V-162H163Z", tan, ink, 3);
      for (let j = 0; j < 14; j++) {
        if (j === 6 && missing) continue;
        const yy = -146 + j * 24;
        line(
          "M-121 " + yy + "h" + (j % 4 === 3 ? 145 : 236),
          j === 0 ? red : ink,
          j === 0 ? 12 : 3,
        );
      }
    },
    sc,
  );
}
function lens(t) {
  const x = 112 * sin(0.27 * t),
    y = 80 * Math.cos(0.35 * t);
  local(0, 0, -6, () => {
    path("M-390 -228H303V182H-390Z", umber, ink, 7);
    for (let j = 0; j < 10; j++)
      line(
        "M-350 " + (-178 + 32 * j) + "h" + (265 + 75 * sin(j * 4 + t * 0.5)),
        paper,
        4,
      );
    path("M-390 182L-484 263H408L303 182Z", tan, ink, 6);
    for (let j = 0; j < 4; j++)
      for (let i = 0; i < 18; i++)
        box(-370 + i * 41 - j * 10, 196 + j * 14, 34, 9, ink);
  });
  local(
    x,
    y,
    6 * sin(t),
    () => {
      line("M115 115L324 324", ink, 65);
      line("M128 128L318 318", red, 37);
      oval(0, 0, 192, 192, white, ink, 15);
      circle(0, 0, 170, tan, 4);
      for (let i = 0; i < 30; i++) {
        const d = 9 + i * 4;
        line(
          "M" +
            -d +
            " 40Q" +
            -d * 0.9 +
            " " +
            -d * 1.75 +
            " 0 " +
            -d +
            "Q" +
            d * 1.47 +
            " " +
            -d * 0.72 +
            " " +
            d +
            " 35",
          i % 4 ? umber : ink,
          2,
        );
      }
      for (let j = 0; j < 9; j++)
        line("M" + (-90 + j * 19) + " 48q-7 37 -16 57", umber, 4);
      line("M-129 " + 110 * sin(t) + "h258", red, 5);
    },
    0.98 - 0.27 * ease(t, 36, 39),
  );
}
function book(t) {
  const cut = ease(t, 53, 56),
    scan = ease(t, 56, 60);
  local(0, 0, -9 + sin(t * 0.5) * 3, () => {
    for (let i = 7; i >= 0; i--) page(i * 4 - 60, i * 4, -1, 1.36);
    box(-323 - 75 * cut, -299, 51, 630, red);
    for (let i = 0; i < 49; i++)
      box(-320 - 75 * cut, -286 + i * 12, 45, 1, paper);
    if (t < 59) {
      const y = -296 + 583 * ease(t, 52, 55);
      path("M-279 " + y + "l-120 -40 -13 -30 127 39Z", umber, ink, 3);
    }
    for (let i = 0; i < 4; i++) {
      const k = ease(t, 55 + i, 58 + i);
      page(
        -60 + 243 * k,
        -55 * k + 14 * sin(t + i) * k,
        k * (13 + i * 4),
        1.36 - 0.34 * k,
      );
    }
    if (scan > 0)
      line(
        "M-252 " + (-271 + 520 * (0.5 + 0.49 * sin(t * 1.4))) + "h510",
        red,
        7,
      );
  });
}
function waves(t, y = 200) {
  for (let i = 0; i < 18; i++) {
    let d = "M-550 " + (y + i * 11);
    for (let j = 0; j < 108; j++)
      d += "l10 " + sin(t * 1.8 + i * 0.2 + j * 0.26) * 1.65;
    line(d, i % 4 ? umber : ink, i % 4 ? 1 : 3);
  }
}
function ship(t) {
  local(45 * sin(t * 0.31), 20 * sin(t), 3 * sin(t * 0.67), () => {
    path("M-390 83H277L430 29L327 180H-296Z", umber, ink, 7);
    for (let i = 0; i < 3; i++)
      line("M-318 " + (119 + i * 14) + "h626", white, 2);
    for (let j = 0; j < 2; j++)
      for (let i = 0; i < 4; i++) {
        const x = -178 + i * 122,
          y = -93 + j * 86;
        box(x, y, 115, 81, (i + j) % 2 ? red : ink);
        for (let k = 1; k <= 10; k++) box(x + k * 10, y + 8, 1.3, 65, paper);
      }
    path("M-353 80V-130H-203V80Z", paper, ink, 5);
    for (let k = 0; k < 3; k++) box(-338 + k * 43, -100, 32, 26, ink);
    line("M-306 -130V-277M-370 -227H-239", ink, 7);
    path("M-305 -277l-104 20 104 29Z", red);
  });
  waves(t);
  for (let i = 0; i < 6; i++)
    line(
      "M" +
        (-320 + i * 93) +
        " " +
        (-270 + 28 * sin(i * 4 + t)) +
        "q15 -22 30 0 q13 -20 29 -1",
      umber,
      3,
    );
}
function gate(t) {
  const lift =
    75 * ease(t, 86, 91) - 67 * ease(t, 96, 101) + 64 * ease(t, 103, 109);
  circle(0, 0, 340, umber);
  circle(0, 0, 326, tan, 4);
  for (let i = 0; i < 5; i++)
    page(-182 + 86 * i, -70 + 10 * sin(t + i), i * 6 - 15, 0.66);
  local(-312, 138, -lift, () => {
    box(-20, -34, 636, 70, ink);
    for (let i = 0; i < 11; i++)
      path("M" + (-12 + 55 * i) + " -29h30l-18 58h-30Z", red);
  });
  oval(-312, 138, 41, 41, paper, ink, 9);
  circle(-312, 138, 16, red, 7);
}
function leaf(t) {
  const proof = t > 240;
  local(0, 0, -6 + 2 * sin(t * 0.46), () => {
    page(13, 22, 13, 1.31);
    page(-28, 16, -3, 1.4);
    page(0, 0, 0, 1.48, true);
    if (proof) {
      box(-166, -172, 330, 154, paper);
      text("约 851 吨", 0, -94, 53, ink);
      opacity(ease(t, 248, 250), () => text("货运量", 0, 12, 44, red));
    }
    const k = proof ? ease(t, 246, 249) : ease(t, 110, 116);
    if (!proof) opacity(1 - k, () => line("M-177 -4h339", ink, 5));
    line("M-160 21h" + 326 * k, red, 5);
    local(-160 + 325 * k, 19 + 7 * sin(t * 2), -37 + 4 * sin(t), () => {
      path("M0 0L46 -28H443V27H46Z", tan, ink, 4);
      path("M0 0L19 -11V9Z", ink);
      box(46, -25, 358, 50, red);
      box(49, -15, 349, 5, white);
    });
  });
}
function apple(x, y, r) {
  local(
    x,
    y,
    0,
    () => {
      path(
        "M0 -36C51 -60 60 19 23 39Q10 46 0 40C-43 58 -63 -39 -24 -41Q-10 -43 0 -36",
        shade(-36, -24, 31, 26, "#ff9259", "#c53323", "#7b1a11"),
        ink,
        2,
      );
      line("M-1 -27q1 -18 9 -26", ink, 4);
      path("M4 -43Q14 -63 38 -55Q26 -34 4 -43", "#74632c");
      oval(-23, -17, 7, 12, "#ffe8aeaa");
    },
    r / 45,
  );
}
function coffee(t) {
  oval(8, 145, 257, 76, "#4c220f55");
  oval(0, 125, 244, 72, white, umber, 5);
  oval(0, 120, 180, 48, tan, umber, 3);
  line("M138 -58C310 -99 249 83 135 88", ink, 46);
  line("M138 -58C310 -99 249 83 135 88", paper, 35);
  path(
    "M-159 -85L-123 106Q-102 170 105 128Q147 102 160 -85Z",
    shade(-155, 0, 150, 0, "#9b4627", "#ea9452", "#f3c594"),
    ink,
    6,
  );
  oval(0, -85, 160, 52, paper, ink, 6);
  oval(0, -80, 146, 42, "#482311", "#b5763b", 6);
  oval(0, -80, 131, 36, null, "#e8bd7c", 2);
  for (let k = 0; k < 3; k++)
    local(-70 + k * 65, -117, 0, () =>
      line("M0 0q" + 44 * sin(t + k) + " -40 0 -89t4 -87", "#fff4c987", 6),
    );
}
function monitor(t, mode) {
  box(-351, -239, 702, 478, "#191213");
  box(-335, -223, 670, 446, "#2f201b");
  label("Agent", -302, -160, 41, "#fff0c8");
  label(
    mode === "done" ? "已完成" : mode === "rest" ? "已暂停" : "正在编程…",
    45,
    -160,
    37,
    "#ffc786",
  );
  if (mode === "done" || mode === "rest") {
    label("导出短片", -302, -44, 45, white);
    line("M-298 -9h570", "#9f734a", 3);
    opacity(mode === "rest" ? 1 : ease(t, 1, 2), () => {
      label("下一个任务", -302, 69, 43, white);
      label(mode === "rest" ? "明天再说" : "排队中", 57, 69, 42, "#f8aa62");
      pointer(165, 126 - 44 * ease(t, 1, 3), 0.8);
    });
    return;
  }
  const lines = [
    "const clip = load(frame);",
    "const end = cuts.at(-1);",
    "render(scene, clock);",
    "for (const shot of shots) {",
    "  draw(shot);",
    "  writeFrame(canvas);",
    "}",
    "await exportVideo();",
    'test("duration", check);',
    "return file;",
  ];
  for (let i = 0; i < 8; i++) {
    const n = (Math.floor(t * 8) + i) % lines.length;
    text(
      lines[n],
      -296,
      -106 + i * 37 - ((t * 8) % 1) * 28,
      29,
      i % 3 ? "#f3d6ab" : "#fba272",
      "Noto Sans Mono CJK SC",
      "left",
      400,
    );
  }
  box(-299, 175, 598, 10, "#725448");
  box(-299, 175, 598 * (0.15 + 0.8 * ease(t, 0, 27)), 10, "#fcd580");
}
function pointer(x, y, scale) {
  local(
    x,
    y,
    0,
    () => path("M0 0L8 57 23 42 36 65 47 59 34 37 58 35Z", red, white, 3),
    scale,
  );
}
function phone(t) {
  path(
    "M-105 -235Q-127 -235 -127 -213V213Q-127 235 -105 235H105Q127 235 127 213V-213Q127 -235 105 -235Z",
    "#241713",
    ink,
    4,
  );
  const turn = Math.floor(t / 3.3) % 2;
  box(
    -114,
    -213,
    228,
    425,
    shade(0, -187, 0, 214, turn ? "#df8a48" : "#a53224", "#f5cda0", "#491c1b"),
  );
  text("红果短剧", 0, -154, 36, white, "Noto Sans CJK SC");
  const shift = 15 * sin(2 * t);
  for (const side of [-1, 1])
    local(
      side * 58 + shift,
      side * 12,
      side * 6,
      () => {
        oval(0, -32, 36, 47, side === 1 ? ink : umber);
        path("M-55 117V56Q-52 11 0 3Q52 11 56 56V117Z", side === 1 ? ink : red);
        oval(-side * 9, -23, 25, 27, "#edad71");
        line("M-11 -23h13", ink, 4);
        line("M-15 -10h" + (11 + 5 * sin(9 * t)), red, 3);
      },
      0.86,
    );
  box(-114, 121, 228, 91, "#351816");
  text(turn ? "车要开了！" : "你怎么来了？", 0, 166, 28, white);
  box(-88, 190, (176 * (t % 3.3)) / 3.3, 4, white);
}
function waiting(t, mode) {
  const zoom =
    mode === "rest"
      ? 1
      : 1 + 0.1 * ease(t, 2, 6) + (mode === "look" ? 0.17 : 0);
  local(
    0,
    0,
    0,
    () => {
      g.translate(-900 * (zoom - 1), -410 * (zoom - 1));
      night(
        mode === "rest"
          ? 555 + Math.min(300, t * 18)
          : t < 5.04
            ? 239 + t * 30
            : 390 + (((t - 5.04) * 30) % 120),
      );
      const fade = ease(t, 0, 2);
      opacity(fade, () => {
        g.globalCompositeOperation = "color";
        box(0, 0, 1920, 1080, "#97603b");
        g.globalCompositeOperation = "source-over";
        box(
          0,
          0,
          1920,
          1080,
          shade(0, 0, 1900, 780, "#321b1a42", "#ceb57912", "#ff9e5528"),
        );
        local(1544, 235, 6, () => monitor(t, mode), 0.375, 0.41);
        local(1743, 413, 0, () => coffee(t), 0.245);
      });
      if (mode !== "rest")
        opacity(ease(t, 4.4, 5.35), () => {
          local(909, 436, -13 + sin(t * 2), () => phone(t), 0.224);
          apple(973, 557, 24);
          oval(896, 464 + 4 * sin(t * 6), 11, 5, "#efb37e", ink, 1.6);
          oval(954, 566, 11, 6, "#efb37e", ink, 1.6);
        });
      if (mode === "rest")
        opacity(ease(t, 9, 12), () =>
          path("M1401 87L1681 146L1685 371L1403 352Z", "#1e1412"),
        );
    },
    zoom,
  );
}
function closeup(t, mode) {
  box(
    0,
    0,
    1920,
    1080,
    shade(0, 0, 1680, 930, "#2a1714", "#77462d", "#251416"),
  );
  box(0, 0, 1920, 1080, light(1600, 441, 962, "#ffb04f98"));
  path(
    "M0 506L1920 408V1080H0Z",
    shade(200, 550, 1360, 1050, "#be8051", "#805237", "#523221"),
  );
  for (let i = 0; i < 18; i++)
    line("M0 " + (538 + i * 41) + "l1920 -118", "#3d241835", 3);
  const cx = mode === "done" ? 823 : 1100;
  path(
    "M" + (cx - 40) + " 370v247l-159 49h390l-133 -49V370Z",
    "#38211b",
    ink,
    5,
  );
  local(cx, 344, -2, () => monitor(t, mode), 1.18);
  local(1610, 735, 0, () => coffee(t), 1.02);
  if (mode === "done") {
    local(
      355,
      784,
      -9,
      () => {
        box(-132, -196, 264, 392, ink);
        box(-118, -182, 236, 364, "#44261d");
      },
      0.83,
    );
    apple(643, 776, 67);
    return;
  }
  local(
    435,
    565,
    -8 + 2 * sin(t * 1.4),
    () => {
      path(
        "M-138 508Q-93 306 -178 121Q-234 -23 -101 -93L124 -59Q210 30 149 199L116 520Z",
        shade(-183, 22, 165, 1, "#a76042", "#ffc992", "#ce7554"),
        ink,
        6,
      );
      phone(t);
      for (let i = 0; i < 3; i++)
        oval(122, 7 + i * 46, 33, 22, "#eeae7a", ink, 4);
      local(-127, 73 - 91 * ease(t % 3.3, 2.78, 3.23), -36, () =>
        oval(13, 0, 81, 30, "#f0ae7e", ink, 5),
      );
    },
    1.41,
  );
  local(1071, 794 + 12 * sin(t), -5, () => {
    path(
      "M-84 0Q-133 -108 -38 -99L70 -65Q162 -94 213 13L486 441H12Z",
      "#d48154",
      ink,
      6,
    );
    apple(0, -49, 102);
    path(
      "M34 0Q72 -79 187 -45Q235 -23 289 95L476 441H178L21 109Q-58 38 34 0",
      "#f0ac75",
      ink,
      5,
    );
    line("M64 -9q-26 55 36 49", umber, 4);
  });
}
function meal(t) {
  const table = shade(0, 0, 1500, 890, "#aa5d32", "#d7955b", "#9e512b");
  box(0, 0, 1920, 1080, table);
  for (let i = 0; i < 23; i++)
    line("M0 " + i * 53 + "q808 -24 1920 11", "#52241142", 3);
  const bowl = (x, y, r, rice) =>
    local(
      x,
      y,
      0,
      () => {
        oval(25, 32, 180, 180, "#5e311c66");
        oval(0, 0, 180, 180, paper, ink, 6);
        circle(0, 0, 162, umber, 4);
        oval(0, 0, 141, 141, rice ? white : "#af4628", tan, 5);
        const rnd = seed(x);
        for (let j = 0; j < 75; j++) {
          const a = rnd() * 6.28,
            d = 123 * Math.sqrt(rnd());
          local(d * sin(a), d * Math.cos(a), j * 78, () =>
            oval(
              0,
              0,
              rice ? 11 : 27,
              rice ? 4 : 11,
              rice ? "#dec497" : j % 2 ? "#f5ab50" : "#697239",
              rice ? "#e6d4b3" : "#853c22",
              1,
            ),
          );
        }
      },
      r,
    );
  bowl(980, 530, 1.48, false);
  bowl(385, 745, 1.03, true);
  bowl(1512, 329, 1.07, true);
  bowl(553, 116, 0.81, true);
  for (const [x, y, d] of [
    [1654, 676, -28],
    [318, 420, 45],
    [628, 857, 13],
  ])
    local(x, y, d + 8 * ease(t, 7.6, 8.3), () => {
      for (let j = 0; j < 2; j++)
        line("M" + j * 28 + " -184v392", "#472516", 14);
    });
  for (let j = 0; j < 3; j++)
    line(
      "M" + (882 + j * 89) + " 481q" + 38 * sin(t + j) + " -69 0 -113t4 -99",
      "#ffefc361",
      8,
    );
}
function device(t, change) {
  local(0, 0, -5, () => {
    box(-327, -213, 654, 433, ink);
    box(-304, -189, 608, 379, umber);
    label(change ? "ADE   /   Agent" : "我的电脑", -256, -93, 49, white);
    label(change ? "选择模型     ▾" : "本机配置", -255, 0, 44, paper);
    label(
      change ? (t > 2 ? "模型 B    ✓" : "模型 A    ✓") : "订阅续费",
      -253,
      101,
      53,
      "#f7c585",
    );
    pointer(62, 19 + 67 * ease(t, 1, 2), 0.86);
    path("M-327 220h654l69 71h-792Z", tan, ink, 6);
    line("M-225 249H228", ink, 9);
  });
}
function pile(t) {
  for (let i = 4; i >= 0; i--)
    page(i * 25 - 67, 20 * i - 27, i * 9 - 14 + sin(t * 2 + i) * 3, 1.23);
}
const props = {
  ...social,
  drama: (t) => local(0, 0, -8, () => phone(t), 1.38),
  food: (t) => {
    social.lunch(t, true);
    local(-233, -218, -5, () => coffee(t), 0.52);
  },
  budget: (t) => device(t, false),
  switch: (t) => device(t, true),
  pile,
  book: (t) => book(51 + t),
  ship,
  gate: (t) => gate(85 + t),
  lens: (t) => lens(32 + t),
  leaf: (t) => leaf(109 + t),
};
const plate = layer(() => {});
function print(shot, age) {
  g.drawImage(wash, 0, 0);
  const prop = layer(
    () =>
      local(
        1350 + 19 * sin(age * 0.83),
        535,
        0,
        () => props[shot.scene](age),
        0.92,
      ),
    plate,
  );
  g.drawImage(prop, 0, 0);
  const heading = shot.title,
    n = Math.min(95, Math.floor(716 / heading.length));
  opacity(ease(age, 0, 0.28), () =>
    text(heading, 135, 350, n, ink, "Noto Serif CJK SC", "left", 900),
  );
  for (const [i, row] of shot.note.split("／").entries()) {
    const y = 512 + 80 * i;
    const data = plate.getContext("2d").getImageData(0, y - 58, 1920, 69).data;
    let edge = 1920;
    for (let k = 0; k < 69; k += 5)
      for (let x = 650; x < edge; x += 4)
        if (data[4 * (k * 1920 + x) + 3] > 60) {
          edge = x;
          break;
        }
    const size = Math.min(
      62,
      Math.floor(Math.min(815, edge - 198) / row.length),
    );
    opacity(ease(age, 0.22 + i * 0.16, 0.56 + i * 0.16), () =>
      label(
        row,
        135 + Math.min(98, (edge - 185 - row.length * size) * 0.5),
        y,
        size,
        umber,
      ),
    );
  }
  if (shot.source)
    opacity(ease(age, 0.36, 0.72), () => label(shot.source, 136, 812, 35, red));
}
function render(f) {
  const t = f / 30,
    i = shots.findLastIndex((x) => x.start <= t),
    shot = shots[i],
    age = t - shot.start,
    kind = shot.scene;
  if (kind === "brush" || kind === "black")
    return card(
      shot.title,
      age,
      shots[i + 1].start - shot.start,
      kind === "brush",
    );
  if (kind === "night" || kind === "look") return waiting(t, kind);
  if (kind === "rest") return waiting(age + 5.4, kind);
  if (kind === "done" || kind === "detail")
    return closeup(kind === "done" ? age : t, kind);
  if (kind === "bridge" || kind === "firstBridge") {
    g.drawImage(wash, 0, 0);
    bridge(age);
    if (kind === "bridge")
      opacity(ease(age, 8.2, 8.85) * (1 - ease(age, 11.54, 11.98)), () =>
        label("刘慈欣《三体Ⅱ·黑暗森林》节引", 133, 181, 43, umber),
      );
    return;
  }
  if (kind === "meal") return meal(age);
  print(shot, age);
}
export { props, waiting, closeup, meal, pointer };
if (
  process.argv[1] &&
  import.meta.url === pathToFileURL(process.argv[1]).href
) {
  const probes = process.argv.slice(2).map(Number);
  if (probes.length) {
    for (const f of probes) {
      render(f);
      writeFileSync("out/" + f + ".jpg", film.toBuffer("image/jpeg", 94));
    }
  } else {
    for (
      let f = Number(process.env.START_FRAME || 0);
      f < Number(process.env.END_FRAME || shots.at(-1).start * 30);
      f++
    ) {
      render(f);
      if (!process.stdout.write(film.data()))
        await once(process.stdout, "drain");
    }
  }
}
