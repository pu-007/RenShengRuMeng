import {
  g,
  local,
  opacity,
  box,
  path,
  line,
  text,
  oval,
  seed,
  ease,
  shade,
} from "../../v3/human/coffee/out/fall/ink.mjs";
import {
  ink,
  blue,
  red,
  cream,
  gold,
  receipt,
  printPlate,
} from "../../v3/human/press/plates.mjs";
import { socialArt } from "../../v3/human/press/social.mjs";
import { social } from "../../v3/human/coffee/social.mjs";
const word = (s, x, y, n = 46, c = ink) =>
  text(s, x, y, n, c, "Noto Sans CJK SC");
function slip(w = 570, h = 488, col = cream) {
  box(12 - w / 2, 14 - h / 2, w, h, "#76432150");
  box(-w / 2, -h / 2, w, h, col);
  g.strokeStyle = ink;
  g.lineWidth = 5;
  g.strokeRect(-w / 2, -h / 2, w, h);
}
function panel(t, head, rows) {
  local(0, -8, -4 + 1.7 * ease(t, 0, 4), () => {
    slip(614, 532);
    box(-303, -263, 606, 103, blue);
    word(head, 0, -189, 51, cream);
    rows.forEach((s, i) => {
      const p = ease(t, i * 0.77, 0.65 + i * 0.77);
      opacity(p, () => {
        const y = -65 + i * 126;
        word(
          s,
          22 - 22 * p,
          y,
          Math.min(56, Math.floor(540 / s.length)),
          i === 2 ? red : ink,
        );
        box(-244, y + 35, 488 * ease(t, i * 0.77, 0.9 + i * 0.77), 3, gold);
      });
    });
  });
}
function check(x, y, u) {
  if (u > 0) line("M" + x + " " + y + "l23 26 58 -75", red, u * 15);
}
function metro(t) {
  local(-140, -17, -6, () => {
    slip(373, 604, ink);
    box(-164, -268, 328, 534, cream);
    word("天津地铁", 0, -154, 54);
    const p = ease(t, 0.74, 1.44);
    box(-143, -85, 286, 113, blue);
    word("爱心预约", 0, -12, 54, cream);
    for (let i = 0; i < 3; i++) box(-115, 84 + 36 * i, 143 + i * 32, 6, gold);
    local(100 - 92 * p, 200 - 210 * p, 0, () => {
      path("M0 0L2 110L26 87L49 130L75 117L52 74H85Z", cream, ink, 5);
      for (let j = 0; j < 3; j++) {
        const a = ease(t, 1.4 + j * 0.24, 2.45 + j * 0.24);
        opacity(Math.sin(a * Math.PI), () =>
          oval(0, 0, a * 118, a * 118, null, red, 6),
        );
      }
    });
  });
  local(205, -173, 0, () => {
    box(-8, 0, 16, 386, gold);
    box(-8, 0, 16, 386 * ease(t, 1.4, 5.3), red);
    ["预约", "来电", "接应"].forEach((s, i) => {
      const y = 192 * i;
      oval(0, y, 27, 27, cream, ink, 5);
      word(s, 99, y + 19, 49);
      opacity(ease(t, 1.5 + 1.52 * i, 1.8 + 1.52 * i), () =>
        oval(0, y, 18, 18, red),
      );
    });
  });
}
function yellow(t) {
  local(0, -16, -6 + 6 * ease(t, 0.1, 5), () => {
    slip(695, 508);
    box(-325, -229, 650, 424, "#a5c2b3");
    box(-35, -120, 360, 315, "#8e5534");
    box(-35, -120, 360, 91, red);
    word("超 市", 175, -51, 58, cream);
    for (let i = 0; i < 3; i++) box(-18 + 115 * i, -19, 101, 206, blue);
    line(
      "M-152 194q23 -167 -17 -283 M-145 105L-255 -38 M-145 85L-45 -115",
      "#4f362a",
      22,
    );
    const rng = seed(12);
    for (let j = 0; j < 75; j++) {
      const a = rng() * 6.28,
        b = 132 * Math.sqrt(rng());
      oval(
        -164 + b * Math.cos(a) + 5 * Math.sin(j + t * 1.9),
        -87 + 0.77 * b * Math.sin(a),
        30,
        23,
        [gold, "#eeb233", "#b95224", "#db8819"][j % 4],
      );
    }
    opacity(ease(t, 2.2, 3.4), () => {
      for (let i = 0; i < 3; i++)
        local(48 + i * 103, 32, 0, () =>
          path("M-21 -44H16L-42 118H-81Z", "#fff5c897"),
        );
    });
    local(
      226,
      55,
      45,
      () => {
        const a = Math.sin(ease(t, 3.1, 5.6) * Math.PI);
        if (a)
          path(
            "M0 -107Q10 -5 100 0Q8 8 0 105Q-9 7 -106 0Q-7 -5 0 -107",
            "#fffdf1",
          );
      },
      0.001 + Math.sin(ease(t, 3.1, 5.6) * Math.PI),
    );
    for (let j = 0; j < 48; j++) {
      const h = 6 + Math.abs(Math.sin(j * 1.51 + t * 6)) * 17;
      box(-284 + 12 * j, 221 - h, 7, 2 * h, blue);
    }
  });
}
function agents(t, split) {
  for (let j = 0; j < 16; j++) {
    const x = -308 + (j % 4) * 82,
      y = -195 + Math.floor(j / 4) * 120;
    const u = ease(t, 0.1 + j * 0.068, 2.2 + j * 0.12);
    const end = split ? y : -18;
    const d = "M" + x + " " + y + " C130 " + y + " 70 " + end + " 161 " + end;
    line(d, "#58411c36", 2);
    oval(x, y, 29, 29, cream, blue, 5);
    if (u < 1)
      oval(x + (161 - x) * u, y + (end - y) * u, 10, 10, j % 2 ? red : ink);
  }
  for (let i = 0; i < (split ? 4 : 1); i++) {
    const y = split ? -195 + i * 120 : -18;
    local(231, y, 0, () => {
      slip(229, 104, split ? blue : red);
      word(split ? "文件 " + (i + 1) : "同一处错", 0, 16, 44, cream);
    });
  }
  opacity(ease(t, 2.5, 3.25), () =>
    word(split ? "GCC 对照测试" : "重复修复", 0, 293, 51, blue),
  );
}
function outage(t) {
  slip(681, 468);
  word("流量高峰", 0, -143, 56);
  box(-290, 110, 580, 5, ink);
  for (let i = 0; i < 30; i++) {
    const h =
      (62 + 163 * Math.exp(-((i - 17) ** 2) / 33) + 18 * Math.sin(i)) *
      ease(t, 0.04 * i, 1.6 + 0.04 * i);
    box(-284 + i * 19, 108 - h, 15, h, h > 133 ? red : blue);
  }
  line("M-301 -25H297", red, 5);
  word("容量示意", 0, 183, 42, blue);
}
function plan(t) {
  local(0, 0, -4, () => {
    slip(660, 468, blue);
    for (let i = 0; i < 10; i++) box(-286 + i * 28, -115, 5, 210, cream);
    line(
      "M-288 -144V136H256V-144H-288M31 -144V-8H253M112 136V62Q185 62 185 136",
      cream,
      7,
    );
    word("楼梯", -143, -156, 44, cream);
    word("门窗", 129, -48, 43, cream);
    for (let i = 0; i < 2; i++) {
      const u = ease(t, 0.12 + i * 1.2, 1.39 + i * 1.2);
      box(i ? 53 : -304, 157, 223 * u, 6, gold);
    }
    check(126, 146, ease(t, 3.1, 3.7));
  });
}
function code(t, offline) {
  local(0, 0, -4, () => {
    slip(614, 482, offline ? blue : cream);
    const col = offline ? cream : ink;
    word(offline ? "断网小测" : "笔试示意", 0, -148, 50, offline ? gold : red);
    ["int x = 3;", "int y = x + 1", "return y;"].forEach((s, i) => {
      const y = -45 + 95 * i;
      const n = Math.floor(s.length * ease(t, i * 0.9, 1 + i * 0.9));
      text(s.slice(0, n), -252, y, 50, col, "DejaVu Sans Mono", "left", 500);
      if (i === 1 && offline)
        opacity(ease(t, 2.6, 3.1), () => word(";", 161, y, 50, gold));
    });
    if (!offline) {
      local(
        149 - 15 * Math.sin(t * 2),
        81 + 100 * (1 - ease(t, 0, 2.7)),
        38,
        () => {
          path("M-15 -284H15V-25L0 0L-15 -25Z", gold, ink, 4);
          line("M0 -17V0", ink, 8);
        },
      );
      opacity(ease(t, 2.5, 3), () => oval(143, 34, 44, 51, null, red, 6));
    }
  });
}
function pancake(t, stage) {
  const open = ease(t, 0.2, 2.6),
    rng = seed(32);
  if (stage === 3) {
    box(-366, -201, 13, 450, ink);
    box(353, -201, 13, 450, ink);
    for (let j = 0; j < 12; j++) {
      const x = -408 + j * 68;
      box(x, -285, 68, 93, j % 2 ? cream : red);
      oval(x + 34, -192, 34, 28, j % 2 ? cream : red);
    }
    box(-380, 172, 760, 86, blue);
    word("酱  香  饼", 0, 235, 57, cream);
  } else {
    local(0, -196 - 38 * open, 0, () => {
      slip(390, 110, blue);
      word(stage === 1 ? "大模型" : "大模型　？", 0, 19, 58, cream);
    });
  }
  local(
    0,
    stage === 3 ? 20 : 54,
    0,
    () => {
      oval(0, 10, 341, 147, ink);
      oval(0, 0, 312, 128, "#623628");
      oval(0, -18, 293, 127, "#e29c43", ink, 4);
      oval(0, -29, 292, 124, "#f9ce76", "#763618", 6);
      for (let j = 0; j < 206; j++) {
        const a = rng() * 6.28,
          r = Math.sqrt(rng());
        const x = 266 * r * Math.cos(a),
          y = -31 + 110 * r * Math.sin(a);
        oval(
          x,
          y,
          7 + rng() * 14,
          6 + rng() * 7,
          ["#a3391b", "#cc5220", "#da6a26", "#963926"][j % 4],
        );
        if (j % 3) oval(x, y, 5, 2.6, j % 2 ? "#fff4be" : "#375747");
      }
      for (let i = 0; i < 3; i++) {
        const x = 137 * (i - 1);
        line(
          "M" +
            x +
            " -143q-30 -33 0 -70t" +
            Math.round(39 * Math.sin(t * 2 + i)) +
            " -75",
          "#fff8e1d9",
          8,
        );
      }
      if (stage === 2) {
        local(296 - 180 * open, -145 + 60 * open, 34, () => {
          box(-15, -144, 30, 136, ink);
          path("M-14 -16L-64 43L-77 12M15 -16L64 43L77 12", null, ink, 13);
        });
      }
      if (stage === 3) {
        for (let i = -1; i <= 1; i++)
          box(-2 + 122 * i, -123, 5, 210 * open, ink);
        box(-285, -32, 565 * open, 6, ink);
      }
    },
    stage === 3 ? 0.89 : 1,
  );
}
function track(t, choose) {
  const rng = seed(37);
  if (!choose) {
    local(-105, -42, -7, () => {
      slip(410, 461);
      word("手写歌词", 0, -144, 54, red);
      for (let j = 0; j < 5; j++)
        box(
          -150,
          -103 + 60 * j,
          (193 + rng() * 102) * ease(t, 0.28 * j, 0.95 + 0.28 * j),
          6,
          blue,
        );
    });
    local(155, 90, 5, () => {
      slip(384, 274, blue);
      word("AI　编曲", 0, -40, 48, cream);
      word("演唱", 0, 60, 50, gold);
      for (let i = 0; i < 38; i++) {
        const h =
          2 + Math.abs(Math.sin(i * 1.8 + t * 8)) * 26 * ease(t, 1.4, 2.3);
        box(-160 + i * 8, 96 - h, 5, h, gold);
      }
    });
    return;
  }
  for (let i = 0; i < 10; i++) {
    const selected = i === 2 || i === 7;
    const u = selected ? ease(t, 2, 3.6) : 0;
    local(-153 + 369 * u, -242 + 53 * i, -3 * u, () => {
      slip(341, 48, selected && u > 0.1 ? red : blue);
      for (let k = 0; k < 37; k++) {
        const h = 2 + 13 * rng();
        box(-153 + k * 8, -h, 5, h * 2, cream);
      }
    });
  }
  opacity(ease(t, 3.2, 4), () => word("精 修", 207, 32, 61, blue));
}
function frame(t, kind) {
  const ride = kind === "ride";
  slip(700, 515);
  box(
    -323,
    -228,
    646,
    449,
    shade(0, -230, 0, 230, "#e69d54", "#f3d8a6", "#766145"),
  );
  oval(180, -87, 63, 63, cream);
  if (ride) {
    local(-89 + 134 * ease(t, 0, 6), 14, 0, () => {
      for (let i of [-1, 1])
        local(89 * i, 103, t * 75, () => {
          oval(0, 0, 68, 68, null, ink, 8);
          for (let k = 0; k < 8; k++)
            local(0, 0, k * 45, () => box(-1, 0, 3, 66, ink));
        });
      line(
        "M-89 103L-43 17H68L4 103H-89M4 103L-44 7M89 103L62 -17L35 -17",
        red,
        9,
      );
      oval(-18, -86, 32, 31, ink);
      path("M-42 -54Q-65 -29 -53 15L7 19L12 -42Z", blue);
      line("M-8 -34L35 -10M-29 11L20 30L8 71", ink, 15);
      oval(-153, -145, 40, 41, ink);
      path("M-182 -100L-127 -108L-100 31L-193 31Z", ink);
      const step = Math.sin(4 * t) * 26;
      line(
        "M-167 0l" +
          (-13 - step) +
          " 161M-144 0l" +
          (19 + step) +
          " 161M-142 -81L-114 -26L-54 11",
        ink,
        21,
      );
    });
    return;
  }
  if (kind === "camera") {
    const u = 2.3 * t;
    local(-59, 0, 0, () => {
      oval(1, -109, 42, 52, ink);
      line(
        "M-4 -60L-44 -15L-112 " +
          (-85 + 51 * Math.cos(u)) +
          " M10 -60L70 -99L111 " +
          (-144 + 31 * Math.sin(u)) +
          "M-18 58L-29 177M21 58L109 124",
        ink,
        14,
      );
      path(
        "M-22 -65L20 -71Q18 13 " +
          (159 + 83 * Math.sin(u)) +
          " 84Q-8 135 -159 55Q-11 -8 -22 -65",
        blue,
        ink,
        5,
      );
    });
    for (const i of [-1, 1])
      for (const j of [-1, 1])
        local(i * 260, j * 181, 0, () =>
          line("M" + -i * 57 + " 0H0V" + -j * 57, cream, 7),
        );
    oval(260, -135, 13, 13, red);
    return;
  }
  line("M-326 168Q-124 31 35 110Q77 42 322 17", red, 6);
  for (let j = 0; j < 2; j++)
    line("M" + (31 + j * 22) + " 105l-5 -118", blue, 8);
  local(22, 67 + 31 * ease(t, 1, 3), 7, () => {
    slip(424, 163, blue);
    word("先问 AI", 0, 22, 62, cream);
  });
}
function face(t, kind) {
  const scan = kind === "search",
    signed = kind === "releaseFace";
  const portrait = (x, y, color) =>
    local(x, y, -3, () => {
      slip(296, 364);
      box(-126, -160, 252, 320, gold);
      oval(-8, -46, 74, 92, color);
      path("M-60 -59L-100 -18L-65 -13L-44 88L29 82L41 -78Z", color);
      path("M-126 160L-96 89L27 43L90 84L125 160Z", color);
    });
  portrait(-153, -48, ink);
  if (scan || !signed) portrait(147, 14, blue);
  if (signed)
    local(121, 52, 6, () => {
      slip(367, 390);
      word("授权书", 0, -100, 59);
      word("指定项目", 0, -8, 47);
      box(-123, 39, 249, 3, ink);
      opacity(ease(t, 1, 2.1), () => {
        oval(32, 94, 76, 76, null, red, 6);
        word("限本剧", 33, 109, 39, red);
      });
    });
  else if (scan) {
    const y = -179 + 325 * ease(t, 0.3, 4);
    box(-340, y, 674, 11, red);
    opacity(ease(t, 3.45, 4.3), () => word("授权范围？", 0, 295, 62, blue));
  } else
    local(40, 223, -4, () => {
      slip(469, 124, red);
      word("10 月 10 日开庭", 0, 17, 48, cream);
    });
}
function movie(t, kind) {
  const many = kind === "flood";
  if (many) {
    for (let i = 0; i < 24; i++) {
      const u = ease(t, i * 0.09, i * 0.09 + 0.84);
      local(
        -283 + (i % 6) * 112,
        -178 + Math.floor(i / 6) * 132 + 280 * (1 - u),
        0,
        () =>
          opacity(u, () => {
            slip(95, 129, [blue, red, cream, gold][i % 4]);
            path("M-15 -25L25 0L-15 25Z", ink);
          }),
      );
    }
    return;
  }
  slip(669, 479);
  box(-305, -209, 610, 412, kind === "choice" ? gold : blue);
  if (kind === "choice") {
    oval(164, -97, 66, 66, cream);
    path("M-304 10Q-193 -47 40 13Q131 41 304 -6V203H-304Z", "#b2683e");
    path("M-304 89Q-137 165 304 34V203H-304Z", ink);
    for (const x of [-156, -71]) {
      oval(x, 37, 14, 16, ink);
      line("M" + x + " 54v76", ink, 24);
    }
    for (let i = 0; i < 29; i++) {
      const h =
        (8 + 25 * Math.cos(i * 0.4 + t * 4) ** 2) *
        (1 - 0.87 * Math.sin(t * 2.2));
      box(-266 + i * 12, -101 - h, 5, 2 * h, blue);
    }
    return;
  }
  word("原片", 0, -110, 55, cream);
  for (let i = 0; i < 3; i++)
    for (let j = 0; j < 5; j++)
      box(
        -267 + j * 110,
        -47 + 74 * i,
        89 + (i % 2) * 16,
        56,
        [gold, cream, red][i],
      );
  box(-265 + 514 * ease(t, 0, 5.4), -73, 7, 260, ink);
}
function github(t) {
  word("智能体起草占比", 0, -194, 59, blue);
  for (let i = 0; i < 2; i++) {
    const y = -117 + i * 174;
    word(i ? "9 月" : "3 月", -243, y + 52, 52);
    const u = ease(t, 0.24 + i, 0.8 + 2 * i);
    box(-154, y, (i ? 258 : 110) * u, 65, i ? red : blue);
    opacity(u, () => word(i ? "逾 40%" : "17%", 243, y + 57, 49));
  }
  word("当月拉取请求", 0, 246, 48);
}
const art = {
  booking: metro,
  yellow,
  desktop: (t) =>
    panel(t, "Claude Desktop", ["个人账户", "反欺诈测试", "已停用"]),
  invite: (t) => receipt(t, ["GPT-Ada", "提交意向", "仍须获邀"]),
  agents: (t) => agents(t, false),
  split: (t) => agents(t, true),
  github,
  outage,
  legacy: (t) => panel(t, "COBOL", ["大型主机", "UNIX", "业务规则"]),
  draft: plan,
  records: (t) => receipt(t, ["案例核对", "邻县旧闻", "重查案卷"]),
  pencil: (t) => code(t, false),
  offline: (t) => code(t, true),
  booklet: (t) => panel(t, "C 程序设计", ["谭浩强", "第六版", "2026 年 5 月"]),
  exam: social.math,
  lyrics: (t) => track(t, false),
  select: (t) => track(t, true),
  calendar: (t) => receipt(t, ["2027", "缩短工时", "公司公告"]),
  later: (t) => panel(t, "模型更新", ["今天", "先睡一觉", "明天呢？"]),
};
export function illustrate(kind, t) {
  if (kind.startsWith("pancake")) return pancake(t, Number(kind.at(-1)));
  if (["ride", "studio", "camera"].includes(kind)) return frame(t, kind);
  if (["search", "releaseFace", "dispute"].includes(kind)) return face(t, kind);
  if (["flood", "reel", "choice"].includes(kind)) return movie(t, kind);
  if (art[kind]) return art[kind](t);
  if (socialArt[kind]) return socialArt[kind](t);
  if (social[kind]) return social[kind](t);
  printPlate(kind, t);
}
