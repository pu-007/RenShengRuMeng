// The supplied JPEG provides luminance only. The screen is made of moving glyphs.
import { once } from "node:events";
import { writeFileSync, mkdirSync } from "node:fs";
import {
  createCanvas,
  loadImage,
  GlobalFonts,
} from "../../v3/human/coffee/out/fall/node_modules/@napi-rs/canvas/index.js";
import {
  film,
  g,
  box,
  text,
  opacity,
  ease,
  layer,
  seed,
  shade,
} from "../../v3/human/coffee/out/fall/ink.mjs";
const paper = process.env.PAPER || "../../../v3-paper/v3/paper/out";
for (const font of ["SerifCJK-Black", "SansCJK-Bold"])
  if (!GlobalFonts.registerFromPath(paper + "/" + font + ".otf"))
    throw Error(font);
const stock = await loadImage(paper + "/stock.png");
const source = await loadImage(process.env.MEME);
const out = "out/meme-token";
mkdirSync(out, { recursive: true });
const rand = seed(261230);
const rows = 108,
  cols = 118;
const grid = createCanvas(cols, rows),
  ctx = grid.getContext("2d");
ctx.imageSmoothingQuality = "high";
ctx.drawImage(source, 490, 0, 590, 770, 0, 0, cols, rows);
const data = ctx.getImageData(0, 0, cols, rows).data;
const ramp = [
  ".,:",
  "{}()",
  "[]!?",
  "=>+-",
  "0c12",
  "F4JS",
  "85RX",
  "N6AB",
  "M8W#",
  "@MW#",
];
const snippets = [
  "if (next) { return next; }",
  "let token = input.next();",
  "fn compile(src: &str) {",
  "  match token.kind {",
  "    Number(n) => emit(n),",
  "    _ => parse(token),",
  "  }",
  "}",
  "for task in jobs.iter() {",
  "  let result = task.run();",
  "  queue.push(result);",
  "}",
];
const cells = [];
for (let row = 0; row < rows; row++)
  for (let col = 0; col < cols; col++) {
    const i = (row * cols + col) * 4;
    const x = 490 + (col + 0.5) * 5,
      y = ((row + 0.5) * 770) / rows;
    // Exclude the letters from the original left-side caption.
    if (x < 640 && y > 423 && y < 521) continue;
    const level = data[i] * 0.3 + data[i + 1] * 0.6 + data[i + 2] * 0.1;
    if (level < 32) continue;
    const value = Math.min(1, (level - 21) / 202) ** 0.8;
    const marks = ramp[Math.floor(9 * value)];
    const index = Math.floor(rand() * marks.length);
    cells.push({
      x: 1060 + col * 7.1,
      y: row * 10 + 9,
      mark: marks[index],
      next: marks[(index + 1) % marks.length],
      color: value > 0.54 ? "#fff3d9" : value > 0.25 ? "#fac790" : "#bfa479",
      alpha: Math.min(1, 0.19 + value * 1.26),
      lag: rand() * 9 + row * 0.085,
      ox: rand() * 863,
      oy: rand() * 865,
      phase: rand() * 32,
    });
  }
const ground = layer(() => {
  box(
    0,
    0,
    1920,
    1080,
    shade(0, 0, 1890, 980, "#081519", "#101819", "#031015"),
  );
  opacity(0.044, () => g.drawImage(stock, 0, 0));
});
function portrait(f) {
  g.save();
  g.font = 'bold 13px "DejaVu Sans Mono"';
  g.textAlign = "left";
  for (const c of cells) {
    const form =
      ease(f, c.lag, 26 + c.lag) *
      (1 - ease(f, 156 + c.lag * 0.41, 174 + c.lag * 0.25));
    if (form === 0) continue;
    g.fillStyle = c.color;
    g.globalAlpha = c.alpha * form;
    const x = c.x + (c.ox - 927) * (1 - form),
      y = c.y + (c.oy - c.y) * (1 - form);
    g.fillText((c.phase + f * 0.21) % 32 < 2 ? c.next : c.mark, x, y);
  }
  g.restore();
}
function program(f) {
  const side = 1 - ease(f, 0, 35) + ease(f, 151, 178);
  for (let i = 0; i < 5; i++)
    for (let j = 0; j < 46; j++) {
      const x = 13 + i * 407,
        y = j * 26 - 58 + (f % 26);
      const str =
        snippets[((j + 12 - Math.floor(f / 26)) * 7 + i) % snippets.length];
      opacity(
        (0.035 + side * 0.46) *
          (0.58 + 0.42 * Math.sin(i * 17 + j * 0.72 + f * 0.12)),
        () =>
          text(
            str,
            x,
            y,
            22,
            j % 3 ? "#efdcaf" : "#72c5c2",
            "DejaVu Sans Mono",
            "left",
            500,
          ),
      );
    }
}
const serif = "Noto Serif CJK SC";
function caption(f, str, y, size, beat, colour) {
  const t = ease(f, beat - 4, beat + 1);
  opacity(t * (1 - ease(f, 157, 170)), () =>
    text(str, 123 + (1 - t) * -48, y, size, colour, serif, "left", 900),
  );
}
function draw(f) {
  g.drawImage(ground, 0, 0);
  program(f);
  portrait(f);
  opacity(ease(f, 2, 10) * (1 - ease(f, 154, 172)), () => {
    box(128, 132, 62, 6, "#f3bc61");
    text("网络梗图", 217, 150, 48, "#f3bc61", "Noto Sans CJK SC", "left", 700);
  });
  caption(f, "天才就是", 373, 144, 18, "#fff4df");
  caption(f, "1%的灵感", 585, 149, 45, "#fff4df");
  caption(f, "加99%的token", 818, 133, 81, "#ffbd56");
  const underline = ease(f, 81, 101) * (1 - ease(f, 148, 164));
  box(125, 871, 878 * underline, 6, "#dd6743");
}
if (process.argv.length > 2) {
  for (const frame of process.argv.slice(2)) {
    draw(Number(frame));
    writeFileSync(
      out + "/look-" + frame + ".jpg",
      film.toBuffer("image/jpeg", 94),
    );
  }
} else {
  for (let frame = 0; frame < 180; frame++) {
    draw(frame);
    if (!process.stdout.write(film.data())) await once(process.stdout, "drain");
  }
}
