import {
  g,
  box,
  line,
  text,
  oval,
  local,
  opacity,
  ease,
  path,
} from "../coffee/out/fall/ink.mjs";
import { props, pointer } from "../coffee/scene.mjs";
export const ink = "#241d16",
  blue = "#10545b",
  red = "#ac3018",
  cream = "#faedce",
  gold = "#e0ad64";
const label = (s, y, n = 44, c = ink, x = 0) =>
  text(s, x, y, n, c, "Noto Sans CJK SC");
function slip(x, y, a, w, h, col = cream) {
  local(x, y, a, () => {
    box(-w / 2 + 11, -h / 2 + 14, w, h, "#68341b47");
    box(-w / 2, -h / 2, w, h, col);
    line(
      "M" + -w / 2 + " " + -h / 2 + "h" + w + "v" + h + "h-" + w + "Z",
      ink,
      5,
    );
    for (let i = 0; i < 8; i++)
      box(-w / 2 + 12 + i * 7, -h / 2 + 15, 3, i % 2 ? 21 : 30, ink);
  });
}
function blueprint(t, second) {
  const u = ease(t, 0, 2.4),
    v = ease(t, 1.6, 4.3);
  local(-47, -36, -6, () => {
    slip(0, 0, 0, 580, 433, blue);
    for (let i = 0; i < 15; i++) box(-266 + i * 38, -172, 1, 351, "#eae8cd66");
    for (let i = 0; i < 10; i++) box(-266, -172 + i * 39, 532, 1, "#eae8cd66");
    g.save();
    g.beginPath();
    g.rect(-270, -170, 540 * (second ? 1 : u), 350);
    g.clip();
    line(
      "M-225 -129H219V133H-225ZM-24 -129V-16H219M-225 25H-24V133M99 -16V133",
      cream,
      10,
    );
    line("M-147 23v-63q64 0 64 63M102 64h70q0-67-70-67", gold, 4);
    g.restore();
  });
  local(112, 175 - 90 * v, 6, () => {
    slip(0, 0, 0, 393, 276);
    label(second ? "修改清单" : "图纸退回", -52, 46, red);
    for (let j = 0; j < 3; j++) {
      const y = -4 + j * 53;
      box(-101, y, 238 - j * 29, 5, ink);
      if (second)
        line(
          "M-149 " + y + "l13 12 29 -33",
          blue,
          7 * ease(t, j * 0.65, j * 0.65 + 1.2) + 0.1,
        );
    }
  });
  if (second) {
    g.save();
    g.setLineDash([608]);
    g.lineDashOffset = 608 * (1 - v);
    oval(-178, -95, 100, 87, null, red, 11);
    g.restore();
  }
}
function circuit(t, second) {
  const u = ease(t, 0.5, 3),
    v = ease(t, 2.1, 4.8);
  local(
    0,
    second ? -86 : 0,
    -5,
    () => {
      ["目标", "要求", "执行"].forEach((s, i) => {
        local(
          (i - 1) * 216 * (1 - ease(t, i * 0.4, i * 0.4 + 1.5)),
          -145 + i * 125,
          0,
          () => {
            path(
              "M-161 -57h85v24h64v-24h173v114h-173v24h-64v-24h-85Z",
              [red, blue, ink][i],
              ink,
              5,
            );
            label(s, 22, 57, cream);
          },
        );
      });
    },
    second ? 0.53 : 1,
  );
  if (second) {
    line("M0 12V119", ink, 13);
    line("M0 12v" + 110 * u, red, 7);
    local(0, 176, 0, () => {
      slip(0, 0, 0, 485, 170, blue);
      for (let j = 0; j < 15; j++)
        for (const y of [-68, 68]) oval(j * 29 - 203, y, 8, 8, gold, ink, 2);
      box(-155, -42, 138, 84, ink);
      for (let j = 0; j < 6; j++)
        line(
          "M-17 " + (-30 + j * 12) + "h46l27 " + (j - 3) * 8 + "h81",
          gold,
          2,
        );
      oval(143, 0, 33, 33, v > 0.5 ? "#ffcf53" : red, ink, 4);
      for (let j = 0; j < 10; j++)
        local(143, 0, 36 * j, () => box(-2, -46, 4, -50 * v, gold));
    });
  } else pointer(216 - 124 * u, 231 - 114 * v, 0.93);
}
function stage(t, road) {
  const u = ease(t, 0, 2.6),
    v = ease(t, 1.9, 4.2);
  if (road) {
    local(0, 0, -6, () => {
      slip(0, 0, 0, 580, 460);
      for (let i = 0; i < 9; i++)
        line("M-262 " + (i * 43 - 178) + "q123 -82 254 0t255 -4", "#b58853", 2);
      const d = "M-272 170C-50 170 -250 -135 -11 -63S135 56 255 -192";
      line(d, ink, 51);
      g.save();
      g.setLineDash([29, 16]);
      line(d, cream, 4);
      g.setLineDash([900]);
      g.lineDashOffset = 900 * (1 - v);
      line(d, red, 12);
      g.restore();
      oval(-264, 170, 17, 17, red);
      oval(255, -192, 17, 17, red);
    });
    return;
  }
  slip(0, -88, 0, 632, 354, blue);
  label("Code with", -127, 72, cream);
  label("Claude", -27, 93, gold);
  box(-259, 38, 518 * u, 8, red);
  for (let j = 0; j < 2; j++)
    for (let i = -2; i < 3; i++)
      local(i * 145 + j * 53, 161 + 99 * j, 0, () => {
        oval(0, -22, 29, 33, ink);
        path("M-61 98V45Q-51 -10 0 3Q55 0 61 46V98Z", i === 1 ? red : ink);
        if (i === 0) line("M34 32l48 " + (-20 - 99 * v), ink, 22);
      });
}
const tickets = {
  model: ["Claude.ai", "免费账户", "Sonnet 4.6"],
  ticket: ["订阅额度", "OpenClaw", "另行付费"],
  account: ["个人账号", "一度停用", "随后恢复"],
  review: ["公司采购", "Claude", "覆盖率考核"],
  worry: ["程序员", "提效以后", "会裁员吗"],
  lab: ["内部研究", "预训练", "不受此限"],
  renew: ["DeClaude", "我的订阅", "取消续费"],
  erase: ["设备检查", "测试结束", "删除数据中"],
};
export function receipt(t, rows) {
  local(0, 0, -5, () => {
    slip(-4, 8, 11, 454, 508, gold);
    slip(0, 0, 0, 470, 524);
    label(rows[0], -148, 47, blue);
    line("M-198 -112H198M-198 -103H198", ink, 3);
    const u = ease(t, 0.1, 1.6);
    opacity(u, () => label(rows[1], -15 + 24 * (1 - u), 52));
    for (let i = 0; i < 32; i++) box(i * 12 - 192, 33, 6, 3, ink);
    const v = ease(t, 1.6, 2.1);
    opacity(v, () =>
      local(
        0,
        138,
        7,
        () => {
          line("M-190 -59H190V59H-190Z", red, 6);
          label(rows[2], 18, 50, red);
        },
        1.38 - 0.38 * v,
      ),
    );
    if (t > 2.6) box(-151, 222, 302 * ease(t, 2.6, 4.5), 6, red);
  });
}
function desk(t, kind) {
  const [a, b, c] = tickets[kind];
  local(0, 0, kind === "model" ? 4 : -4, () => {
    path("M-323 -235H323V168H-323Z", ink, ink, 8);
    box(-297, -210, 594, 350, blue);
    path("M-323 168H323L380 238H-380Z", gold, ink, 8);
    for (let i = -7; i <= 7; i++)
      for (let j = 0; j < 3; j++) box(i * 42 - 17, 183 + 15 * j, 35, 9, ink);
    label(a, -120, 54, cream);
    line("M-250 -89H250", gold, 3);
    const tag = t < 2.05 ? b : c;
    label(tag, -2, 52, gold);
    const u = ease(t, 0.3, 2.05),
      v = ease(t, 2.12, 4.8);
    box(-189, 46, 378 * v, 8, cream);
    pointer(260 - 97 * u, 119 - 126 * u + 119 * v, 0.9);
  });
}
export function printPlate(kind, t) {
  if (["model", "review", "lab", "erase"].includes(kind)) return desk(t, kind);
  if (kind === "permit" || kind === "plan")
    return blueprint(t, kind === "plan");
  if (kind === "blocks" || kind === "board")
    return circuit(t, kind === "board");
  if (kind === "stage" || kind === "road") return stage(t, kind === "road");
  if (tickets[kind]) return receipt(t, tickets[kind]);
  if (kind === "gate") return props.gate(10 + t * 1.3);
  props[kind](t);
}
