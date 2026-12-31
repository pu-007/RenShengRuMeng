import { once } from "node:events";
import { readFileSync, writeFileSync } from "node:fs";
import {
  loadImage,
  GlobalFonts,
} from "../../v3/human/coffee/out/fall/node_modules/@napi-rs/canvas/index.js";
import {
  film,
  g,
  local,
  box,
  oval,
  opacity,
  text,
  ease,
} from "../../v3/human/coffee/out/fall/ink.mjs";
import { ink, blue, red } from "../../v3/human/press/plates.mjs";
import { pointers } from "./cursors.mjs";
const shots = JSON.parse(readFileSync("out/shots.json"));
const paper = process.env.PAPER || "../../../v3-paper/v3/paper/out";
for (const name of ["SerifCJK-Black", "SerifCJK-Regular", "SansCJK-Bold"])
  if (!GlobalFonts.registerFromPath(paper + "/" + name + ".otf"))
    throw Error(name);
const stock = await loadImage(paper + "/stock.png");
const serif = "Noto Serif CJK SC",
  sans = "Noto Sans CJK SC";
function fit(s, x, y, n, max, col, font = serif, align = "left", weight = 900) {
  g.font = weight + " " + n + 'px "' + font + '"';
  const size = Math.min(n, Math.floor((n * max) / g.measureText(s).width));
  if (size < 35) throw Error(s + " size " + size);
  text(s, x, y, size, col, font, align, weight);
}
function page(s, t, index) {
  const lead = index === 0 || shots[index - 1].q !== s.q;
  const reverse =
    [
      1, 4, 6, 9, 11, 14, 18, 20, 21, 23, 26, 29, 32, 34, 38, 42, 44, 46, 48,
      50, 53, 56,
    ].includes(index) &&
    ![
      "lyrics",
      "zibo",
      "suno",
      "flash",
      "magi",
      "license",
      "ride",
      "tint",
      "dsh",
      "sale",
      "refusal",
      "shutdown",
      "mini",
      "engine",
      "laptop",
      "pack",
      "omni",
      "stream",
    ].includes(s.kind);
  const fig = reverse ? 460 : 1460,
    x = reverse ? 883 : 100;
  g.drawImage(stock, 0, 0);
  const rule = ease(t, 0, 0.58);
  box(98, 157, 1724, 6, ink);
  box(98, 170, 1724, 2, ink);
  box(98, 157, 1724 * rule, 6, red);
  fit("2026", 98, 120, 62, 228, red);
  fit(
    s.question,
    960,
    122,
    lead ? 79 : 66,
    1160,
    lead ? ink : blue,
    serif,
    "center",
  );
  fit("人间消息", 1822, 120, 54, 310, ink, serif, "right", 500);
  if (s.key === "joke") {
    fit(s.title, 960, 352, 111, 1650, ink, serif, "center");
    local(960, 681, 0, () => illustrate(s.kind, t), 0.9);
    fit("作者的玩笑", 1820, 896, 39, 320, blue, sans, "right", 700);
    return;
  }
  const position = ease(t, 0, 0.55);
  fit(s.date, x, 283, 51, 227, red, sans, "left", 700);
  fit(s.source, x + 270, 280, 42, 676, blue, sans, "left", 700);
  fit(s.title, x, 445, 106, 946, ink);
  opacity(ease(t, 0.03, 0.4), () =>
    fit(s.copy, x, 580, 59, 956, ink, serif, "left", 500),
  );
  box(x, 633, 935 * ease(t, 0.33, 0.94), 3, ink);
  if (s.answer)
    opacity(ease(t, 0.85, 1.3), () => {
      box(x, 687, 9, 63, red);
      fit(s.answer, x + 31, 739, 56, 924, blue, sans, "left", 700);
    });
  const tail = ease(t, 4.8, 5.95);
  local(
    fig + (reverse ? -1 : 1) * (46 * (1 - position) - 12 * tail),
    550,
    0,
    () => {
      for (let i = 0; i < 3; i++)
        oval(0, 316 + i * 8, 167 - 30 * i, 3, "#70401c44");
      illustrate(s.kind, t);
    },
    0.849 + 0.022 * position,
  );
  if (s.pointer !== null)
    pointers(s.q, Math.round(t * 30) - s.pointer, fig, 765);
}
const [mode, ...args] = process.argv.slice(2);
const modules = {};
let illustrate;
for (const x of mode === "proof" ? args : [args[0]]) {
  const key = shots.findLast((s) => s.start <= Number(x)).module;
  modules[key] ??= await import("./" + key + ".mjs");
}
function render(f) {
  const i = shots.findLastIndex((s) => s.start <= f),
    s = shots[i];
  if (s.reuse) throw Error("Use original plate " + s.kind);
  if (s.q === 6) {
    modules.park.draw(f, stock, s.question);
    if (s.pointer !== null) pointers(6, f - s.start - s.pointer, 1235, 735);
    return;
  }
  illustrate = modules[s.module].illustrate;
  page(s, (f - s.start) / 30, i);
}
if (mode === "proof") {
  for (const x of args) {
    render(Number(x));
    writeFileSync("out/look-" + x + ".jpg", film.toBuffer("image/jpeg", 91));
  }
} else if (mode === "frames") {
  for (let f = Number(args[0]); f < Number(args[1]); f++) {
    render(f);
    if (!process.stdout.write(film.data())) await once(process.stdout, "drain");
  }
} else throw Error("proof or frames required");
