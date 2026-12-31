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
import { illustrate as original } from "../../v6/human/plates.mjs";
function paper(w = 538, h = 510) {
  box(-w / 2 + 13, -h / 2 + 18, w, h, "#54261145");
  box(-w / 2, -h / 2, w, h, ink);
  box(-w / 2 + 5, -h / 2 + 5, w - 10, h - 10, cream);
  for (let j = 0; j < 6; j++)
    box(-w / 2 + 23 + j * 10, -h / 2 + 21, 5, 21 + (j % 2) * 13, ink);
}
function platform(kind, t) {
  paper(688, 483);
  box(-329, -189, 658, 343, blue);
  for (let i = 0; i < 4; i++) {
    const x = -320 + i * 173;
    box(x, 109 - (i % 2) * 52, 137, 45 + (i % 2) * 52, gold);
    oval(
      x + 78,
      -19 - (i % 2) * 52 + 8 * cos(5 * t + i),
      13,
      15,
      gold,
      cream,
      3,
    );
  }
  const x = -253 + 512 * ease(t, 0.32, 5.6);
  local(x, 63 - 96 * Math.abs(sin(t * 2.04)), 7 * sin(t * 5), () => {
    box(-37, -44, 74, 80, cream);
    box(-22, -58, 44, 30, cream);
    box(9, -26, 10, 13, ink);
    box(16, 1, 33, 7, ink);
    box(-32, 32, 16, 19, red);
    box(19, 32, 16, 19, red);
  });
  if (kind === "student") {
    box(-228, 185, 454, 14, gold);
    oval(-156 + 206 * ease(t, 1, 3), 191, 21, 21, red);
  } else if (kind === "xqc") {
    for (let i = -1; i < 2; i++)
      opacity(ease(t, 1.1 + i * 0.54, 1.6 + i * 0.54), () =>
        label("</>", 215, 42, ink, i * 179),
      );
  } else {
    local(
      -192,
      -155,
      -9,
      () => {
        paper(234, 184);
        oval(48, -22, 34, 34, red);
        path("M-104 72L-22 -20L12 13L40 0L107 72Z", blue);
      },
      1 - 0.45 * ease(t, 1, 3),
    );
    label("玩法先试", 214, 44);
  }
}
function study(kind, t) {
  local(-24, 6, -6, () => paper(499, 553));
  local(21, 0, 3, () => {
    paper(497, 547);
    if (kind === "credits") {
      label("OpenAI", -151, 51, blue);
      label("2,500,000", -20, 72, red);
      label("credits", 55, 55);
      box(-184, 109, 368 * ease(t, 0, 2), 3, ink);
      label("xQc 自述", 204, 44, blue);
      return;
    }
    if (kind === "course") {
      label("作业", -159, 54);
      label("int i = 0;", -45, 57, blue);
      label("i ++;", 44, 57, blue);
      line("M-157 87H157", red, 4);
      opacity(ease(t, 1.61, 2.5), () => label("问 AI ？", 184, 49, red));
      return;
    }
    label("数学一", -157, 56);
    label("考生回忆版", -83, 43, blue);
    if (kind === "exam") {
      for (let j = 0; j < 5; j++)
        box(
          -179,
          -21 + j * 41,
          (j % 2 ? 262 : 348) * ease(t, j * 0.43, 0.8 + j * 0.43),
          9,
          ink,
        );
      label("断网", 224, 43, red);
    } else {
      label("自计   25 秒", 31, 47);
      opacity(ease(t, 0.83, 1.63), () =>
        local(2, 142, -7, () => {
          oval(0, 0, 182, 74, null, red, 6);
          label("150/150", 21, 61, red);
        }),
      );
    }
  });
}
function compose(kind, t) {
  const order = ["lyrics", "zibo", "suno", "flash", "magi", "license"].indexOf(
    kind,
  );
  const u = ease(t, 0.12, 2.7);
  if (order === 5) {
    paper();
    label("MAGI-2", -155, 57, blue);
    label("社区许可", -59, 49);
    box(-192, -6, 384, 3, ink);
    opacity(u, () => {
      label("商用", 79, 56, red);
      label("另取书面授权", 172, 48, red);
    });
    return;
  }
  if (order === 1 || order === 4) {
    paper(684, 445);
    box(
      -324,
      -165,
      648,
      364,
      shade(0, -165, 0, 213, "#efb263", cream, "#84a38a"),
    );
    oval(155, -61, 60, 60, red);
    path(
      "M-325 76L-215 -50L-122 -9L-21 -91L133 59L248 0L324 47V198H-325Z",
      blue,
    );
    for (let j = 0; j < 5; j++)
      local(-260 + 116 * j + 27 * u, 104 + 26 * sin(j * 4), 0, () => {
        box(-43, -38, 86, 74, cream);
        path("M-53 -31L-21 -77H42L58 -31Z", ink);
        box(-21, -14, 24, 50, red);
      });
    if (order === 4) {
      box(-322, 162, 644 * ease(t, 0.2, 4.2), 18, gold);
      label("4 s", -176, 42, ink, 235);
      return;
    }
  } else if (order >= 2) {
    paper(668, 437);
    box(-313, -143, 626, 320, blue);
    label(order === 2 ? "Suno" : "ACE Music V1 Flash", -161, 43, ink, 34);
    if (order === 3) path("M-334 221H334L397 269H-396Z", ink);
    for (let j = 0; j < 28; j++) {
      const h = 16 + Math.abs(sin(j * 0.73 + t * 4) * cos(j * 0.28 + t)) * 132;
      box(1 + j * 10, 18 - h / 2, 6, h, cream);
    }
  } else oval(0, 8, 283, 284, blue);
  const time = order + t / 6;
  const x = -139 * ease(time, 0.55, 1.13) - 23 * ease(time, 1.7, 2.4);
  const y = 20 + 97 * sin(PI * ease(time, 0.4, 2.04));
  local(
    x,
    y,
    -8 + 10 * ease(time, 1.3, 2.15),
    () => {
      paper(373, 433);
      label("词", -109, 65, red);
      for (let j = 0; j < 5; j++)
        box(
          -130,
          -55 + j * 48,
          (252 - (j % 3) * 31) * ease(time, j * 0.07, 0.2 + j * 0.07),
          8,
          blue,
        );
    },
    1 - 0.45 * ease(time, 0.4, 1.9),
  );
}
function village(kind, t) {
  const help = kind === "clinic";
  if (kind === "correct") {
    paper();
    label("每周复盘", -149, 53);
    ["答错", "漏答"].forEach((s, i) => {
      label(s, i * 116 - 9, 54, blue, -53);
      opacity(ease(t, i + 1, i + 1.6), () =>
        line("M56 " + (i * 116 - 36) + "l20 24 62 -76", red, 10),
      );
    });
    return;
  }
  local(0, 0, -4 + 4 * ease(t, 0.2, 1.4), () => {
    paper(391, 617);
    box(-151, -242, 302, 476, blue);
    if (help) {
      label("村务助理", -159, 50, cream);
      box(-117, -87, 234, 94, cream);
      label("医保？", -23, 47, ink);
      for (let j = 0; j < 3; j++)
        box(
          -105,
          71 + 36 * j,
          (194 - 18 * j) * ease(t, 1 + j * 0.34, 2 + j * 0.35),
          10,
          gold,
        );
    } else {
      label("雀说语训", -155, 49, cream);
      for (let j = -10; j < 11; j++) {
        const h = 20 + 91 * Math.abs(sin(j * 0.4 + t * 3));
        box(j * 12, -h / 2, 7, h, gold);
      }
      opacity(ease(t, 1, 2), () => label("再读一遍", 160, 46, cream));
    }
    oval(0, 266, 19, 19, null, ink, 4);
  });
}
function reactions(t) {
  local(0, 15, 0, () => original("reel", t), 0.88);
  label("弹幕示意", -275, 43, red);
  const lines = [
    "这也是 AI？",
    "那只手再看一遍",
    "锅里真有火吗",
    "想看看原片",
    "剪辑工程呢？",
  ];
  lines.forEach((s, i) => {
    const h = t - 0.68 * i,
      u = ease(h, 0, 1.12);
    const x = (i % 2 ? 74 : -67) + 103 * (1 - u) - 64 * ease(h, 1, 4);
    opacity(ease(h, 0, 0.36) * (1 - ease(h, 2.72, 3.37)), () =>
      local(x, -164 + 102 * i, i % 2 ? 2 : -3, () => {
        box(-219, -52, 438, 79, [ink, blue, red][i % 3]);
        label(s, 6, i % 2 ? 41 : 50, cream);
      }),
    );
  });
}
export function illustrate(kind, t) {
  if (["xqc", "lauren", "student"].includes(kind)) return platform(kind, t);
  if (["credits", "course", "exam", "marks"].includes(kind))
    return study(kind, t);
  if (["lyrics", "zibo", "suno", "flash", "magi", "license"].includes(kind))
    return compose(kind, t);
  if (["clinic", "correct", "speech"].includes(kind)) return village(kind, t);
  if (kind === "reel") return reactions(t);
  if (kind === "tint") {
    original("ride", 6 - t * 0.31);
    opacity(0.18 + 0.15 * cos(t * 4.18), () =>
      box(-323, -228, 646, 449, "#ff8c2c"),
    );
    return;
  }
  original(kind, t);
}
