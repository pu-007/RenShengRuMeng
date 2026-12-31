// Native canvas. Article text and cue clocks come from the approved carriage cut.
import { once } from "node:events";
import { readFileSync, writeFileSync } from "node:fs";
import {
  loadImage,
  GlobalFonts,
} from "../../v3/human/coffee/out/fall/node_modules/@napi-rs/canvas/index.js";
import {
  film,
  g,
  box,
  local,
  opacity,
  oval,
  text,
  ease,
} from "../../v3/human/coffee/out/fall/ink.mjs";
import { blue, ink, red } from "../../v3/human/press/plates.mjs";
import { loadCast, act } from "../../v8/human/actors.mjs";
import { illustrate as pie } from "../../v7/human/pie.mjs";
import { illustrate as story } from "../../v7/human/stories.mjs";
import { writeSheet, pause, recite, meal, footsteps } from "./beats.mjs";
import { draw as park } from "./park.mjs";
const src = "../../../v3-paper/v3/paper/out/";
for (const family of ["SerifCJK-Black", "SerifCJK-Regular", "SansCJK-Bold"]) {
  if (!GlobalFonts.registerFromPath(src + family + ".otf")) throw Error(family);
}
const stock = await loadImage(src + "stock.png");
const shots = JSON.parse(readFileSync("out/shots.json"));
const serif = "Noto Serif CJK SC",
  sans = "Noto Sans CJK SC";
function fit(
  s,
  x,
  y,
  n,
  max,
  color,
  font = serif,
  align = "left",
  weight = 900,
) {
  g.font = weight + " " + n + 'px "' + font + '"';
  const size = Math.min(n, Math.floor((n * max) / g.measureText(s).width));
  if (size < 35) throw Error(s);
  text(s, x, y, size, color, font, align, weight);
}
function page(s, f) {
  const t = (f - s.start) / 30;
  const lead = s.kind === "lyrics" || s.kind === "lunch";
  g.drawImage(stock, 0, 0);
  box(98, 157, 1724, 6, ink);
  box(98, 170, 1724, 2, ink);
  box(98, 157, 1724 * ease(t, 0, 0.58), 6, red);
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
  if (s.kind === "pancake3") {
    fit(s.title, 960, 352, 111, 1650, ink, serif, "center");
    local(960, 681, 0, () => pie(s.kind, t), 0.9);
    fit("作者的玩笑", 1820, 896, 39, 320, blue, sans, "right", 700);
    writeSheet(f - 7380);
    return;
  }
  fit(s.date, 100, 283, 51, 227, red, sans, "left", 700);
  fit(s.source, 370, 280, 42, 676, blue, sans, "left", 700);
  fit(s.title, 100, 445, 106, 946, ink);
  opacity(ease(t, 0.03, 0.4), () =>
    fit(s.copy, 100, 580, 59, 956, ink, serif, "left", 500),
  );
  box(100, 633, 935 * ease(t, 0.33, 0.94), 3, ink);
  const reveal = { flood: 2.45, choice: 1.68, lunch: 2.5 }[s.kind] ?? 0.85;
  opacity(ease(t, reveal, reveal + 0.45), () => {
    box(100, 687, 9, 63, red);
    fit(s.answer, 131, 739, 56, 924, blue, sans, "left", 700);
  });
  if (s.kind === "lyrics") return writeSheet(f - 7380);
  if (s.kind === "flood") return pause(f - 10620);
  if (s.kind === "choice") return recite(f - 10620);
  if (s.kind === "lunch") return meal(f - 10800);
  const pos = ease(t, 0, 0.55);
  local(
    1460 + 46 * (1 - pos) - 12 * ease(t, 4.8, 5.95),
    550,
    0,
    () => {
      for (let i = 0; i < 3; i++)
        oval(0, 316 + i * 8, 167 - 30 * i, 3, "#70401c44");
      if (s.kind === "reel") story(s.kind, t + 1.75 * ease(t, 4, 4.96));
      else if (s.kind !== "steps") story(s.kind, t);
    },
    0.849 + 0.022 * pos,
  );
}
const [mode, ...args] = process.argv.slice(2);
const indices =
  mode === "proof"
    ? args.map(Number)
    : Array.from(
        { length: Number(args[1]) - Number(args[0]) },
        (_, i) => Number(args[0]) + i,
      );
const getShot = (f) => shots.findLast((s) => s.start <= f);
for (const shot of new Set(indices.map(getShot))) await loadCast(shot);
for (const f of indices) {
  const s = getShot(f);
  if (s.q === 6) park(f, stock, s.question);
  else page(s, f);
  if (s.kind === "steps" || s.kind === "artwork") footsteps(f - 12150);
  act(s, f);
  if (mode === "proof")
    writeFileSync("out/proof-" + f + ".jpg", film.toBuffer("image/jpeg", 93));
  else if (!process.stdout.write(film.data()))
    await once(process.stdout, "drain");
}
