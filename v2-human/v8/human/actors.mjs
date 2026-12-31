import { readFileSync } from "node:fs";
import { loadImage } from "../../v3/human/coffee/out/fall/node_modules/@napi-rs/canvas/index.js";
import {
  g,
  local,
  opacity,
  line,
  oval,
  ease,
} from "../../v3/human/coffee/out/fall/ink.mjs";
import { red, blue } from "../../v3/human/press/plates.mjs";
const dir = "../../../v3-words/v3/words/out/cast/";
const eyes = JSON.parse(readFileSync(dir + "eyes.json"));
const bounds = {
  claude: [465, 1227, 1136],
  gemini: [357, 1058, 968],
  chatgpt: [388, 1060, 1008],
  grok: [334, 1061, 979],
  rice: [455, 874, 689],
  box: [640, 1248, 1226],
};
const atlas = JSON.parse(readFileSync("out/cursors/manifest.json"));
const states = [
  [57, "pointer"],
  [51, "reset"],
  [45, "click"],
  [31, "wait"],
  [14, "background"],
  [0, "pointer"],
];
const { sin, PI } = Math;
export async function loadCast(shot) {
  const a = shot.action;
  if (!a) return;
  if (a.actor) a.image = await loadImage(dir + a.actor + ".png");
  for (const state of Object.values(atlas.themes[shot.theme])) {
    for (const frame of state.frames)
      frame.image ??= await loadImage("out/cursors/" + frame.file);
  }
}
function hop(a, t) {
  const who = a.actor,
    [cx, base, height] = bounds[who];
  const lean = ease(t, 9, 30) - ease(t, 68, 84);
  const jump =
    Math.max(0, 1 - ((t - 56) / 6) ** 2) +
    0.66 * Math.max(0, 1 - ((t - 68) / 6) ** 2);
  const bend =
    Math.max(0, 1 - ((t - 47) / 4) ** 2) + Math.max(0, 1 - ((t - 62) / 2) ** 2);
  const x = 1833 - 98 * lean,
    y = who === "chatgpt" ? 923 : 888;
  const size = (who === "rice" ? 197 : 276) / height;
  opacity(ease(t, 5, 19) * (1 - ease(t, 75, 86)), () => {
    oval(x, y, 74 - 24 * jump, 10, "#49381455");
    local(
      x,
      y - 61 * jump,
      5 * lean - 6 * jump,
      () => {
        const pic = a.image,
          edge = Math.round(eyes[who][0][1] - 95);
        g.translate(-cx, -base);
        // The tips lag the rising body, while the eye patches stay on the lower layer.
        g.save();
        g.translate(0, edge);
        g.transform(1, 0, 0.066 * sin(t * 0.36) * jump, 1, 0, 0);
        g.drawImage(pic, 0, 0, pic.width, edge, 0, -edge, pic.width, edge);
        g.restore();
        g.drawImage(
          pic,
          0,
          edge - 1,
          pic.width,
          pic.height - edge + 1,
          0,
          edge - 1,
          pic.width,
          pic.height - edge + 1,
        );
        if (t >= 60 && t <= 63)
          for (const [ex, ey, w, h] of eyes[who])
            local(ex, ey, 0, () => {
              oval(0, 0, 1.22 * w, 1.18 * h, "#fee3d3");
              line(
                "M" + -w + " 0q" + w + " " + h + " " + 2 * w + " 0",
                "#342135",
                0.24 * h,
              );
            });
      },
      size * (1 + 0.06 * bend),
      size * (1 - 0.105 * bend + 0.03 * jump),
    );
  });
}
export function act(s, f) {
  const a = s.action;
  if (!a) return;
  const t = f - s.start - a.start;
  if (a.actor && t >= 0 && t < 86) hop(a, t);
  for (let i = 0; i < a.count; i++) {
    const rel = t - i * 5;
    if (rel < 0 || rel >= 84) continue;
    const [start, state] = states.find(([u]) => rel >= u);
    const frames = atlas.themes[s.theme][state].frames;
    const {
      image,
      hotspot: [hx, hy],
    } = frames[(rel - start) % frames.length];
    const landing = ease(rel, 0, 27),
      release = ease(rel, 52, 68);
    const x =
      a.x -
      i * 150 +
      (165 - i * 80) * (1 - landing) +
      release * (a.actor ? 1617 - a.x : 99);
    const y =
      a.y +
      (s.kind === "split" ? i * 91 : 0) +
      103 * (1 - landing) -
      85 * sin(PI * landing) +
      release * (a.actor ? 724 - a.y : -75);
    opacity(ease(rel, 0, 6) * (1 - ease(rel, 72, 84)), () => {
      if (rel >= 45 && rel < 60) {
        const u = (rel - 45) / 15;
        opacity(1 - u, () =>
          oval(x, y, 12 + 57 * u, 12 + 57 * u, null, i ? blue : red, 6),
        );
      }
      local(x, y, 0, () => g.drawImage(image, -hx, -hy), i ? 0.78 : 1);
    });
  }
}
