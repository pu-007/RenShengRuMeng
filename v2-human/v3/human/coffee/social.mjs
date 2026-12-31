import {
  g,
  local,
  box,
  path,
  line,
  shade,
  text,
  oval,
  opacity,
  ease,
  seed,
} from "./out/fall/ink.mjs";
const paper = "#fff2d7",
  ink = "#312117",
  red = "#af3822",
  tan = "#ce9259",
  brown = "#71452e";
function word(s, x, y, size = 47, c = ink) {
  text(s, x, y, size, c, "Noto Sans CJK SC", "center", 600);
}
function document(lines, t) {
  local(0, 0, -5 + Math.sin(t * 0.53), () => {
    box(-287, -290, 595, 651, "#79452155");
    box(-295, -309, 590, 651, paper);
    line("M-295 -309H295V342H-295Z", ink, 4);
    box(-252, -270, 17, 58, red);
    lines.forEach((row, i) =>
      opacity(ease(t, i * 0.42, 0.45 + i * 0.42), () => {
        word(row, 4, -220 + i * 105, i === 0 ? 52 : 42, i === 0 ? red : ink);
        line("M-243 " + (-195 + i * 105) + "h486", tan, 2);
      }),
    );
  });
}
function jobs(t) {
  const p = ease(t, 3, 5);
  box(-393, -190, 786, 383, "#e1bb84");
  for (let i = 0; i < 2; i++) {
    box(-373 + i * 390, -171, 358, 341, paper);
    word(i ? "后端" : "前端", -193 + 390 * i, -64, 55);
  }
  local(-191 + 390 * p, 54 - 120 * Math.sin(p * 3.14), 4 - 9 * p, () => {
    box(-133, -58, 266, 116, red);
    word("页面任务", 0, 16, 49, paper);
  });
}
function math(t, cover) {
  document(
    [
      "自拟练习",
      "求 ∫ 2x dx",
      "令 u = x²",
      "du = 2x dx",
      "∫ du = u + C",
      "= x² + C",
    ],
    t,
  );
  if (cover)
    local(-6, 564 - 488 * ease(t, 1.3, 3.1), 5, () => {
      box(-333, -152, 666, 452, "#c39a6e");
      line("M-330 -150h660", ink, 4);
      word("下一步呢？", 0, 40, 58);
    });
}
function clock(t) {
  const k = ease(t, 1, 3.8);
  oval(0, -39, 282, 282, ink);
  oval(0, -39, 264, 264, paper, red, 5);
  for (let i = 0; i < 60; i++)
    local(0, -39, i * 6, () =>
      box(-2, -248, i % 5 ? 3 : 6, i % 5 ? 12 : 27, ink),
    );
  local(0, -39, 330 + 30 * k, () => line("M0 0V-128", ink, 13));
  local(0, -39, k * 360, () => line("M0 0V-206", red, 7));
  oval(0, -39, 13, 13, tan);
  word(
    k === 1 ? "12:00" : "11:" + String(Math.floor(k * 60)).padStart(2, "0"),
    0,
    91,
    57,
    red,
  );
  word(k < 1 ? "高峰" : "闲时", 0, 339, 74, red);
}
function lunch(t, original = false) {
  local(108, -99, 7, () => {
    box(-279, -192, 553, 385, ink);
    box(-254, -168, 503, 331, brown);
    word(original ? "未调色原片" : "给 AI 发指令", 0, -51, 49, paper);
    word(original ? "回放" : t > 4 ? "已发送" : "发送", 0, 65, 51, "#f6c45f");
    line("M-295 215h582", brown, 30);
  });
  local(-139, 152, -7, () => {
    oval(0, 8, 218, 129, ink);
    oval(0, 0, 211, 127, paper);
    oval(0, -6, 176, 97, tan);
    const r = seed(161);
    for (let j = 0; j < 44; j++) {
      const a = r() * 6.28,
        b = 141 * Math.sqrt(r());
      oval(
        b * Math.sin(a),
        b * 0.5 * Math.cos(a),
        17,
        8,
        j % 3 ? red : "#827436",
      );
    }
    for (let i = 0; i < 2; i++)
      local(8, -32, 32 - 17 * ease(t, 2.1, 4.6), () =>
        line("M-19 " + i * 26 + "h435", ink, 14),
      );
  });
}
function bottle(t) {
  local(-80, -20, 5 * Math.sin(t), () => {
    path(
      "M-72 -242L-146 -159V277Q-142 321 -94 321H94Q146 321 146 277V-159L72 -242V-286H-72Z",
      paper,
      ink,
      6,
    );
    box(-133, -97, 266, 360, "#e3be89");
    box(-90, -320, 180, 63, red);
    word("白水", 0, 107, 72);
    line("M-118 -53q65 16 232 0", paper, 7);
  });
  local(197, 148, -7, () => {
    path("M-80 -97H80L61 151H-61Z", "#a5673a", ink, 6);
    line("M-82 -100H82M12 -113L44 -228", ink, 12);
    word("甜饮", 0, 42, 42, paper);
  });
}
function eggs(t) {
  oval(0, 77, 379, 213, ink);
  oval(0, 68, 374, 211, paper);
  oval(0, 68, 316, 169, "#e4c09a");
  for (let i = 0; i < 2; i++)
    local(
      i * 267 - 138,
      20 + (i ? 25 : -36),
      i * 78 - 33 + Math.sin(t) * 3,
      () => {
        oval(0, 0, 123, 158, paper, ink, 5);
        oval(0, 12, 77, 78, "#ec9c1e", "#be5e18", 3);
        oval(-19, -11, 23, 10, "#ffda67");
      },
    );
}
function sleep(t) {
  oval(0, -17, 268, 268, brown);
  oval(0, -40, 185, 185, paper);
  oval(68, -93, 178, 169, brown);
  for (let j = 0; j < 5; j++)
    oval(49 + 113 * Math.sin(j * 2), -102 + 72 * Math.cos(j * 2), 5, 5, paper);
  local(0, 186 + Math.sin(t * 2) * 6, 6, () => {
    path(
      "M-317 -92Q-301 -132 -222 -101Q0 -121 218 -96Q301 -141 311 -100L291 -48Q309 8 289 71L321 105Q298 135 244 105Q0 133 -233 99Q-328 145 -324 96L-293 39Q-305 -24 -294 -67Z",
      paper,
      ink,
      5,
    );
    line("M-261 9q321 60 508 0", tan, 5);
  });
}
function steps(t) {
  for (let i = 0; i < 6; i++)
    opacity(ease(t, 0.6 * i, 0.6 * i + 0.4), () =>
      local(-280 + 106 * i, 227 - 85 * i + 43 * (i % 2), 41, () => {
        oval(0, -36, 38, 70, i % 2 ? brown : red);
        oval(0, 61, 29, 23, ink);
      }),
    );
}
function chat(t) {
  local(0, 0, -6, () => {
    box(-196, -338, 392, 676, ink);
    box(-175, -305, 350, 608, paper);
    word("聊天记录", 0, -215, 47);
    for (let i = 0; i < 4; i++)
      opacity(1 - 0.48 * ease(t, i + 2, i + 2.7), () => {
        const x = i % 2 ? -24 : 23;
        if (t > i + 2) word("✓", -154, -109 + i * 88, 24, red);
        box(x - 126, -160 + i * 88, 252, 65, i % 2 ? tan : brown);
        for (let k = -1; k < 2; k++)
          oval(x + 23 * k, -128 + i * 88, 6, 6, paper);
      });
    word("导出", 0, 256, 46, red);
  });
}
export const social = {
  jobs,
  resume: (t) => document(["简 历", "项目经历", "", "布置任务", "检查结果"], t),
  course: (t) =>
    document(
      ["程序设计", "C 语言", "int a[3];", "int *p = a;", "p[0] = 1;"],
      t,
    ),
  math: (t) => math(t, false),
  cover: (t) => math(t, true),
  clock,
  lunch,
  bottle,
  eggs,
  sleep,
  steps,
  chat,
};
function court(t) {
  line("M-190 270H190M0 251V-275", ink, 23);
  oval(0, -280, 23, 23, red);
  local(0, -160, 6 * Math.sin(t), () => {
    line("M-334 0H334", ink, 12);
    for (const x of [-225, 225]) {
      line("M" + x + " 0l-141 253h282Z", brown, 6);
      path("M" + (x - 144) + " 253q144 211 288 0Z", tan, ink, 7);
    }
  });
}
function edit(t) {
  box(-385, -251, 765, 505, ink);
  word("素材检索", -198, -158, 53, paper);
  for (let i = 0; i < 4; i++)
    for (let j = 0; j < 6; j++)
      box(j * 111 - 336, i * 71 - 87, 104, 59, [tan, red, brown][(i + j) % 3]);
  line("M" + (-324 + 640 * ease(t, 0, 5)) + " -110v337", paper, 7);
}
function shoes(t) {
  for (let i = 0; i < 2; i++)
    local(
      -87 + i * 164,
      101 - i * 159,
      -10 + i * 12 + 3 * Math.sin(t + i),
      () => {
        path(
          "M-244 -105Q-157 -22 -90 -139L136 7Q274 27 275 89L256 125H-246Z",
          red,
          ink,
          8,
        );
        path("M-247 62H275V118H-249Z", paper, ink, 6);
        for (let j = 0; j < 4; j++)
          line(
            "M" + (-78 + 42 * j) + " " + (-94 + 27 * j) + "l-51 42",
            paper,
            10,
          );
      },
    );
}
Object.assign(social, { court, reply: (t) => chat(t * 0.26), edit, shoes });
function chair(t, speech) {
  local(-102, 22, 0, () => {
    path("M-177 -203H-115L-70 46H137L122 107H-133Z", brown, ink, 6);
    line("M-90 94L-121 304M89 105L126 304", ink, 23);
    if (!speech)
      local(50, 0, -8, () => {
        box(-121, -38, 226, 59, paper);
        line("M-96 -16H82", red, 8);
        box(-100, -104, 201, 65, tan);
        line("M-79 -77H87", ink, 5);
      });
  });
  if (speech) {
    for (let i = 0; i < 25; i++) {
      const x = -76 + 16 * i;
      const h = 15 + (85 + 65 * Math.sin(t * 4 + i * 0.78)) * ease(t, 0, 2);
      box(x, -124 - h / 2, 9, h, red);
    }
    word("文字", 151, 116, 53, ink);
    opacity(ease(t, 3, 4), () => word("病前音色", 180, 214, 51, red));
  }
}
social.empty = (t) => chair(t, false);
social.speech = (t) => chair(t, true);
function photo(t) {
  local(0, 0, -6, () => {
    box(-351, -267, 702, 535, paper);
    box(-323, -238, 646, 424, "#daae73");
    box(-265, -115, 530, 300, brown);
    box(-287, -173, 574, 88, red);
    word("超 市", 0, -110, 58, paper);
    for (let i = 0; i < 4; i++) {
      box(-243 + 125 * i, -62, 109, 242, "#aa7c55");
      const dx = Math.sin(t) * 23;
      line("M" + (-165 + 125 * i + dx) + " -52l-58 120", "#ffdda0", 9);
    }
    for (let i = 0; i < 8; i++)
      local(
        -282 + 79 * i,
        ((t * 50 + 73 * i) % 378) - 216,
        t * 48 + i * 32,
        () => oval(0, 0, 14, 28, "#ffc445", brown, 2),
      );
  });
}
function door(t) {
  box(-351, -294, 406, 614, brown);
  box(-313, -260, 328, 580, paper);
  path("M-313 -260L-106 -196V255L-313 320Z", tan, ink, 4);
  oval(-145, 37, 12, 12, red);
  local(297 - 132 * ease(t, 0, 6), 210, 0, () => {
    box(-126, -137, 258, 140, red);
    box(-28, -233, 56, 156, ink);
    box(-77, -260, 154, 69, brown);
    oval(-49, -225, 18, 18, paper);
    for (const x of [-80, 80]) {
      oval(x, 5, 47, 47, ink);
      oval(x, 5, 22, 22, paper);
    }
    for (let i = 0; i < 3; i++)
      opacity(0.4 + 0.4 * Math.sin(i + t * 4), () =>
        line("M" + (-105 - i * 29) + " -265q-42 39 0 80", red, 8),
      );
  });
}
Object.assign(social, { photo, door });
