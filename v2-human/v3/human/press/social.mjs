import {
  g,
  box,
  text,
  local,
  opacity,
  ease,
  line,
  oval,
  path,
} from "../coffee/out/fall/ink.mjs";
import { props, pointer } from "../coffee/scene.mjs";
import { bridge } from "../coffee/bridge.mjs";
import { ink, red, cream, blue, gold, receipt } from "./plates.mjs";
const label = (s, y, size = 48, col = cream) =>
  text(s, 0, y, size, col, "Noto Sans CJK SC");
function screen(t, a, b, c) {
  box(-310, -223, 620, 419, ink);
  box(-290, -204, 580, 380, blue);
  label(a, -111, 51);
  label(b, -1, 47, gold);
  box(-222, 61, 445 * ease(t, 0.1, 2.2), 5, cream);
  opacity(ease(t, 2, 2.5), () => label(c, 136, 50));
  path("M-309 196H309L380 263H-380Z", gold, ink, 5);
  line("M-250 222H250M-275 240H275", ink, 8);
  pointer(251, 125 - 83 * ease(t, 0.1, 2.3), 0.71);
}
function wheel(t) {
  for (const x of [-158, 158])
    local(x, 132, 74 * t, () => {
      oval(0, 0, 111, 111, cream, ink, 12);
      for (let i = 0; i < 12; i++)
        local(0, 0, 30 * i, () => box(-3, -107, 6, 107, ink));
      oval(0, 0, 22, 22, red, ink, 5);
    });
}
export const socialArt = {
  local: (t) => screen(t, "Qwen4", "量化包", "本机内存"),
  archive: (t) => receipt(t, ["Bartz", "集体和解", "法院批准"]),
  license: (t) => receipt(t, ["MITNC", "点名排除", "改按行为"]),
  editing: (t) => props.edit(t),
  graduate: (t) =>
    local(0, -63, 0, () => {
      path("M-191 1V163Q0 291 191 163V1Z", blue, ink, 6);
      path("M-345 4L0 -142L345 4L0 147Z", ink, ink, 4);
      line("M0 0L264 40V210", gold, 10);
      oval(264, 219, 17, 22, red);
      for (let i = 0; i < 6; i++)
        opacity(ease(t, i * 0.35, 1 + i * 0.35), () =>
          line("M-234 " + (10 - i * 24) + "q-84 -12 -101 -79", red, 6),
        );
    }),
  duck: (t) => {
    screen(t, "CS50 Duck", "编译报错", "检查头文件");
    local(-220, 152 - 36 * ease(t, 0.4, 2), 0, () => {
      oval(0, 0, 109, 63, gold, ink, 7);
      oval(45, -87, 57, 57, gold, ink, 6);
      oval(62, -103, 8, 8, ink);
      path("M90 -91L151 -76L91 -64Z", red, ink, 5);
    });
  },
  export: (t) => screen(t, "Sora", "网页　App", "导出数据"),
  crossing: (t) => {
    g.save();
    g.beginPath();
    g.rect(-411, -264, 822, 520);
    g.clip();
    local(-440, -548, 0, () => bridge(t * 1.55), 0.49, 0.81);
    g.restore();
    line("M-411 -264H411V256H-411Z", ink, 7);
  },
  parcel: (t) => {
    local(-42, 26, -8, () => {
      box(-248, -190, 482, 414, gold);
      line("M-248 -190H234V224H-248ZM-248 -48H234", ink, 7);
      box(-66, -184, 90, 402, cream);
      box(-193, 0, 195, 131, cream);
      for (let i = 0; i < 16; i++) box(-173 + i * 10, 14, 3 + (i % 5), 97, ink);
    });
    local(147, 148 - 196 * ease(t, 0, 2.4), 9, () => {
      box(-112, -217, 224, 435, ink);
      box(-96, -192, 192, 365, cream);
      oval(11, -35, 53, 36, "#784723");
      label("AI", 134, 54, red);
    });
  },
  poll: (t) => {
    for (const [i, word, v] of [
      [0, "认可提效", 0.9],
      [1, "焦虑自评 4–5 分", 0.305],
    ]) {
      local(0, i * 254 - 155, 0, () => {
        label(word, -40, 50, ink);
        box(-293, 0, 586, 102, "#d8b986");
        const u = ease(t, i * 1.5, 0.9 + i * 1.5);
        box(-293, 0, 586 * u * v, 102, i ? red : blue);
        opacity(u, () =>
          text(i ? "30.5%" : "约 90%", i ? 47 : 0, 73, 58, i ? ink : cream),
        );
      });
    }
  },
  coach: (t) => {
    wheel(t * 0.33);
    path("M-214 -180H112L198 -3H314V84H-261Z", red, ink, 7);
    path("M-177 -143H-43V-28H-177ZM-7 -143H94L148 -28H-7Z", cream, ink, 6);
    opacity(ease(t, 1, 2.2), () =>
      line("M-295 -198H139L212 -21H341V87H-320V-198", blue, 13),
    );
  },
  resume: (t) => receipt(t, ["前端", "裁员名单", "往哪儿转"]),
};
// The outlines are scanned row by row. Each character retains its position in the sentence as the wings spread.
export function dove(t, s) {
  const wing = ease(t, 0, 3.4);
  const lift = 43 * Math.sin(2 * t) * wing;
  const words = [...s.replaceAll("　", "")];
  let n = 0;
  for (let y = -245; y <= 250; y += 23) {
    for (let x = -370; x <= 370; x += 23) {
      const body = ((x - 48) / 217) ** 2 + ((y - 51 + x * 0.3) / 82) ** 2 < 1;
      const head = (x - 242) ** 2 + (y + 62) ** 2 < 60 ** 2;
      const beak = x > 275 && x < 359 && Math.abs(y + 59) < (359 - x) * 0.39;
      const tail =
        x < -97 &&
        x > -356 &&
        y > 55 - 0.27 * (x + 97) &&
        y < 104 - 0.55 * (x + 97);
      const feathers =
        x > -310 &&
        x < 132 &&
        y < 43 &&
        y > Math.max(-251, -213 + x * 0.64, -62 - (x + 251) * 1.35) &&
        y < x * 1.07 + 182;
      if (!(body || head || beak || tail || feathers)) continue;
      const px = -325 + (n % 28) * 24,
        py = -190 + Math.floor(n / 28) * 29;
      const k = ease(t, 0.1 + (n % 23) * 0.055, 2.7 + (n % 23) * 0.055);
      text(
        words[n % words.length],
        px + (x - px) * k,
        py +
          (y - py) * k +
          (feathers && !body ? (lift * Math.abs(y)) / 250 : 0),
        23,
        beak || n % 17 === 0 ? red : body || head ? ink : blue,
      );
      n++;
    }
  }
  opacity(wing, () => oval(254, -83, 8, 8, red));
}
