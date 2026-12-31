import { once } from "node:events";
import { readFileSync, writeFileSync } from "node:fs";
import { film } from "../../v3/human/coffee/out/fall/ink.mjs";
import { page, stock } from "./out/page.mjs";
import { draw } from "./out/portrait.mjs";
import { divide, outline } from "./swarm.mjs";
import { wheel } from "./wheel.mjs";

const shots = JSON.parse(readFileSync("../../v9/human/out/shots.json"));
const items = shots.filter((s) => s.key === "habits");
const [mode, ...args] = process.argv.slice(2);
const [first, last] = args.map(Number);
const ids =
  mode === "proof"
    ? args.map(Number)
    : Array.from({ length: last - first }, (_, i) => first + i);
for (const f of ids) {
  const index = shots.findLastIndex((s) => s.start <= f),
    s = shots[index];
  if (s.kind === "meme-token") {
    draw(f - s.start);
    outline(f - s.start);
  } else if (s.key === "habits") {
    wheel(stock, items, f);
  } else {
    if (!["agents", "split", "later"].includes(s.kind)) throw Error(s.kind);
    page(s, (f - s.start) / 30, index);
    if (s.kind === "split") divide(f - 3808);
  }
  if (mode === "proof")
    writeFileSync("out/test-" + f + ".jpg", film.toBuffer("image/jpeg", 95));
  else if (!process.stdout.write(film.data()))
    await once(process.stdout, "drain");
}
