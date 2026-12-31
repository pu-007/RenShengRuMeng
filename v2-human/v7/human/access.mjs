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
import { loadImage } from "../../v3/human/coffee/out/fall/node_modules/@napi-rs/canvas/index.js";
const phone = await loadImage("../../../v3-words/v3/words/out/v7/phone.png");
const whale = await loadImage("../../../v3-words/v3/words/out/cast/box.png");
function terminal(t, kind) {
  const u = ease(t, 0.3, 2.3);
  path("M-311 -219Q-311 -242 -284 -242H284Q311 -242 311 -219V176H-311Z", ink);
  box(-292, -221, 584, 364, cream);
  path(
    "M-311 171H311L381 238Q383 256 345 256H-345Q-383 256 -381 238Z",
    gold,
    ink,
    7,
  );
  for (let row = 0; row < 3; row++)
    for (let i = -7; i < 8; i++)
      box(i * (38 + 2 * row) - 17, 181 + row * 16, 33, 11, ink);
  if (kind === "laptop") {
    label("Razer Blade 16", -134, 53, blue);
    label("Ryzen AI 9 365", -46, 49);
    label("Windows 11", 49, 43, red);
  } else if (kind === "engine") {
    label("Strata 0.1.77", -141, 51, blue);
    label("CUDA 13", -71, 41);
    label("编程测试", 17, 45);
    box(-216, 70, 432, 16, gold);
    box(-216, 70, 432 * ease(t, 1, 5), 16, red);
  } else {
    const mini = kind === "mini";
    label(mini ? "IQ4_XS" : "GSQ-RCO", -139, 52, blue);
    for (let i = 0; i < 16; i++)
      local(
        ((i % 8) - 3.5) * (61 - 19 * u),
        (i < 8 ? -70 : -6) + 25 * u,
        0,
        () => {
          box(-26 + 9 * u, -11, 52 - 18 * u, 43 - 13 * u, i % 4 ? gold : red);
          box(-23 + 9 * u, -8, 8, 5, cream);
        },
      );
    label(mini ? "GGUF   8.63 GB" : "GGUF   15.54 GB", 105, 47);
  }
}
function voice(t, kind) {
  oval(0, -45, 295, 235, blue, ink, 9);
  for (let j = -19; j <= 19; j++) {
    const h =
      16 + Math.pow(sin(j * 1.2 + t * 4), 2) * (1 - Math.abs(j) / 21) * 120;
    box(j * 13, -65 - h * 0.5, 7, h, j < 0 ? cream : gold);
  }
  label(kind === "omni" ? "原生全双工全模态" : "WebSocket", 95, 42, cream);
  local(-120 + 235 * ease(t, 1.7, 3.4), 208, 8 * sin(t), () => {
    box(-87, -65, 174, 123, ink);
    box(-79, -57, 158, 107, cream);
    oval(-32, -25, 18, 18, red);
    path("M-70 37L-10 -21L27 14L48 -7L70 37Z", blue);
  });
}
function centres(kind, t) {
  if (kind === "ascend") {
    for (let i = -1; i <= 1; i++) {
      box(i * 208 - 91, -258, 182, 300, ink);
      for (let j = 0; j < 6; j++) {
        box(i * 208 - 78, -239 + 45 * j, 156, 32, blue);
        oval(
          i * 208 + 57,
          45 * j - 222,
          7,
          7,
          sin(t * 5 + j + i) > 0 ? gold : cream,
        );
      }
    }
    label("12.14   V4.1 Flash", 137, 50, red);
    label("NVIDIA ＋ 昇腾 950DT", 220, 46);
    return;
  }
  for (const [j, region, share] of [
    [0, "美国  45 座", 93.97],
    [1, "中国    2 座", 2.02],
  ]) {
    const y = j * 226 - 147;
    label(region, y, 46, ink, -157);
    label(share + "%", y, 57, j ? red : blue, 181);
    box(-300, y + 39, 600, 53, "#b791633d");
    box(-300, y + 39, 6 * share * ease(t, 0.15, 1.5), 53, j ? red : blue);
  }
  label("仅限样本内", 265, 40, red);
}
function client(t) {
  const u = ease(t, 0.33, 1.54);
  for (let i = 0; i < 3; i++) {
    const phase = ease(t, 1.5 + i * 0.51, 3.7 + i * 0.45);
    opacity(Math.sin(phase * PI), () =>
      local(
        (i === 1 ? -1 : 1) * (345 - 150 * phase),
        i * 136 - 156 + 40 * phase,
        0,
        () => {
          oval(0, 0, 51, 51, blue, ink, 4);
          label(["文件", "代码", "测试"][i], 12, 35, cream);
        },
      ),
    );
  }
  opacity(1 - u, () =>
    local(
      0,
      20,
      6 * sin(t * 2),
      () => g.drawImage(whale, -300, -330, 600, 660),
      1 - 0.7 * u,
    ),
  );
  opacity(u, () =>
    local(
      0,
      0,
      5 * (1 - u),
      () => {
        g.drawImage(phone, -216, -367, 432, 734);
        opacity(ease(t, 3.5, 4.1), () =>
          line("M-128 206l10 12 22 -31", red, 10),
        );
      },
      0.55 + 0.45 * u,
    ),
  );
}
function mobile(t, kind) {
  path(
    "M-183 -322H183Q211 -322 211 -294V294Q211 322 183 322H-183Q-211 322 -211 294V-294Q-211 -322 -183 -322Z",
    cream,
    ink,
    15,
  );
  box(-59, -300, 118, 13, ink);
  if (kind === "sale") {
    label("淘宝闪购", -200, 51, red);
    line("M79 -76Q199 -85 92 12", ink, 12);
    path("M-102 -112H112L81 43H-72Z", gold, ink, 8);
    oval(4, -112, 105, 25, ink);
    for (let i = -1; i < 2; i++)
      line(
        "M" + i * 47 + " -151q" + sin(t * 4 + i) * 22 + " -15 0 -30",
        red,
        6,
      );
    label("代下单", 165, 50);
    opacity(ease(t, 1.4, 2.1), () =>
      line("M-104 97L99 190M97 97L-99 190", red, 12),
    );
  } else if (kind === "refusal") {
    label("155 款", -150, 66, red);
    ["微信", "淘宝", "美团"].forEach((name, i) => {
      label(name, -25 + 108 * i, 48, ink, -41);
      opacity(ease(t, i * 0.47, i * 0.47 + 0.45), () =>
        oval(100, -44 + 108 * i, 29, 29, red),
      );
      box(81, -48 + 108 * i, 38, 8, cream);
    });
  } else {
    label("豆包 App", -67, 53, blue);
    label("语音助手", 35, 53, blue);
    label("可用", 155, 44);
    const drop = ease(t, 1.15, 3.24);
    opacity(1 - drop, () => {
      for (let i = 0; i < 8; i++)
        local(
          (i % 2 ? 1 : -1) * drop * 196,
          drop * (211 + 51 * i),
          drop * (i - 3) * 27,
          () => {
            const a = (i * PI) / 4;
            path(
              "M0 0L" +
                260 * cos(a) +
                " " +
                400 * sin(a) +
                "L" +
                260 * cos(a + PI / 4) +
                " " +
                400 * sin(a + PI / 4) +
                "Z",
              blue,
              cream,
              3 + 8 * drop,
            );
          },
        );
      label("系统级", -39, 56, cream);
      label("智能体服务", 56, 51, cream);
    });
  }
  box(-70, 277, 140, 7, ink);
}
export function illustrate(kind, t) {
  if (["laptop", "pack", "engine", "mini"].includes(kind)) terminal(t, kind);
  else if (["omni", "stream"].includes(kind)) voice(t, kind);
  else if (["ascend", "compute"].includes(kind)) centres(kind, t);
  else if (kind === "dsh") client(t);
  else mobile(t, kind);
}
