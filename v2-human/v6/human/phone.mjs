// Reverse angle from the desk edge. Keep the handset on the desk through the swipe.
import { once } from "node:events";
import { GlobalFonts } from "../../v3/human/coffee/out/fall/node_modules/@napi-rs/canvas/index.js";
import {
  film,
  g,
  local,
  box,
  line,
  oval,
  path,
  shade,
  light,
  ease,
} from "../../v3/human/coffee/out/fall/ink.mjs";
import { props, closeup } from "../../v3/human/coffee/scene.mjs";
const paper = process.env.PAPER || "../../../v3-paper/v3/paper/out";
for (const name of ["SerifCJK-Black", "SansCJK-Bold"])
  if (!GlobalFonts.registerFromPath(paper + "/" + name + ".otf"))
    throw Error(name);
function swipe(t) {
  const x = 400 - 438 * (1 - ease(t, 0.02, 0.61)) - 396 * ease(t, 1.4, 2.16);
  const y =
    774 +
    423 * (1 - ease(t, 0.04, 0.64)) -
    221 * ease(t, 0.77, 1.19) +
    536 * ease(t, 1.42, 2.14);
  local(x, y, 4, () => {
    path(
      "M-550 239L-215 83Q-174 49 -127 47L-38 -27Q-5 -55 16 -28Q36 -2 6 27L-62 94Q-7 151 -55 211L-176 304L-571 493Z",
      shade(-165, 250, 2, 0, "#b85333", "#ffc994"),
      "#391b17",
      6,
    );
    line("M-126 141Q-77 105 -85 78M-80 172Q-38 141 -61 110", "#8f432a", 4);
    path("M-278 55L-134 344L-559 523L-644 190Z", "#27435a", "#16202f", 9);
    line("M-297 68L-157 344", "#59778b", 15);
  });
}
function draw(f) {
  const t = f / 30;
  box(
    0,
    0,
    1920,
    1080,
    shade(0, 0, 1260, 740, "#092334", "#152635", "#73391a"),
  );
  box(0, 0, 1920, 1080, light(1771, 180, 850, "#f9b353b3"));
  path(
    "M0 387L1920 306V1080H0Z",
    shade(0, 250, 1488, 1050, "#6c3929", "#cc8048", "#783c25"),
  );
  for (let k = 0; k < 23; k++)
    line("M0 " + (432 + k * 37) + "l1920 -102", "#391f1b44", 4);
  // Reuse only the scrolling monitor, never the former coffee or hand layers.
  local(
    1251,
    422,
    -1,
    () => {
      path("M-72 245V394L-229 480H271L72 394V245Z", "#271c16", "#151112", 6);
      g.save();
      g.rotate((-2 * Math.PI) / 180);
      g.beginPath();
      g.rect(-411, -274, 822, 534);
      g.clip();
      g.rotate((2 * Math.PI) / 180);
      local(-1100, -344, 0, () => closeup(5.45 + t, "detail"));
      g.restore();
    },
    1.35,
  );
  const x = 482,
    y = 637;
  oval(x + 24, y + 25, 272, 396, "#39201570");
  local(x, y, 1, () => props.drama(5.45 + t), 1.31, 1.17);
  swipe(t);
}
for (let f = 0; f < 72; f++) {
  draw(f);
  if (!process.stdout.write(film.data())) await once(process.stdout, "drain");
}
