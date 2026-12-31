// From a sketch on a film frame to an afternoon at the lakeside.
import {
  loadImage,
  createCanvas,
} from "../../v3/human/coffee/out/fall/node_modules/@napi-rs/canvas/index.js";
import {
  g,
  layer,
  local,
  opacity,
  box,
  path,
  line,
  text,
  oval,
  seed,
  ease,
  shade,
  light,
} from "../../v3/human/coffee/out/fall/ink.mjs";
import { Path2D } from "../../v3/human/coffee/out/fall/node_modules/@napi-rs/canvas/index.js";
import { ink, cream, gold, blue, red } from "../../v3/human/press/plates.mjs";
import { readFileSync } from "node:fs";
const { sin, cos, PI } = Math;
const home = process.env.CAST || "../../../v3-words/v3/words/out/cast";
const eyes = JSON.parse(readFileSync(home + "/eyes.json"));
const cast = {};
const passenger = await loadImage(home + "/box.png");
function hatch(d, x, y, w, h, c) {
  g.save();
  g.clip(new Path2D(d));
  for (let j = -h; j < w + h; j += 8)
    line("M" + (x + j) + " " + y + "l" + -h * 0.61 + " " + h, c, 1.65);
  g.restore();
}
// Keep each paper character pivoted on the ground; the lower strips shift
// in opposite directions to separate the stride of the two shoes.
const poses = {
  claude: [450, 1227, 403],
  chatgpt: [362, 1060, 337],
  gemini: [368, 1058, 354],
  grok: [326, 1061, 284],
};
for (const name of Object.keys(poses)) {
  const image = await loadImage(home + "/" + name + ".png");
  const wink = createCanvas(image.width, image.height),
    ctx = wink.getContext("2d");
  ctx.drawImage(image, 0, 0);
  const [[x0, y0], [x1, y1]] = eyes[name];
  for (const [x, y, w, h] of eyes[name]) {
    ctx.save();
    ctx.translate(x, y);
    ctx.rotate(Math.atan2(y1 - y0, x1 - x0));
    ctx.fillStyle = "#fee3d3";
    ctx.beginPath();
    ctx.ellipse(0, 0, 1.19 * w, 1.15 * h, 0, 0, PI * 2);
    ctx.fill();
    ctx.beginPath();
    ctx.moveTo(-1.1 * w, -0.1 * h);
    ctx.quadraticCurveTo(0, 0.6 * h, 1.1 * w, -0.12 * h);
    ctx.lineWidth = h * 0.23;
    ctx.strokeStyle = "#342135";
    ctx.stroke();
    ctx.restore();
  }
  cast[name] = [image, wink];
}
function character(name, x, y, size, age, walk = 1, flip = false, bend = 0) {
  const [cx, base, split] = poses[name],
    cycle = age * 6.12;
  const stride = walk * sin(cycle),
    hop = walk * Math.abs(cos(cycle));
  const pic = cast[name][Number((age + 10) % 3.7 < 0.123)];
  oval(x, y + 3, 151 * size, 21 * size, "#3a170a4b");
  local(
    x,
    y - 7 * size * hop,
    3.4 * stride + 1.4 * sin(age * 1.7) + bend,
    () => {
      const top = Math.floor(base * 0.819);
      g.drawImage(pic, 0, 0, pic.width, top, -cx, -base, pic.width, top);
      for (let i = 0; i < 2; i++) {
        const left = i ? split : 0,
          w = i ? pic.width - split : split;
        const length = pic.height - top;
        const dx = (i ? 1 : -1) * stride;
        g.save();
        g.translate(left - cx, top - base);
        g.transform(1, 0, dx * 0.21, 1 - 0.12 * Math.max(0, dx), 0, 0);
        g.drawImage(pic, left, top - 1, w, length + 1, 0, -1, w, length + 1);
        g.restore();
      }
    },
    (flip ? -size : size) * (1 + 0.007 * sin(cycle)),
    size * (1 + 0.009 * sin(age * 3) + 0.017 * hop - 0.006 * Math.abs(bend)),
  );
}
const rust = "#87371f",
  pool = "#276665",
  leafGold = "#d48427",
  pine = "#214448";
function leaf(x, y, scale, a, col) {
  local(
    x,
    y,
    a,
    () => {
      path("M-34 0Q-10 -38 35 -15Q19 23 -34 0Z", col);
      line("M-45 8Q-11 -7 19 -10", rust, 1.7);
      line("M-8 -4L3 -17M1 -6L14 0", rust, 1);
    },
    scale,
  );
}
function tree(x, y, size, color) {
  const rand = seed(Math.floor(x + 3000));
  local(
    x,
    y,
    0,
    () => {
      path(
        "M-60 6Q-17 -51 -33 -340L-99 -533L-35 -403L-11 -777L7 -574L59 -706L15 -497L13 -255L104 -424L16 -170Q29 -32 62 6Z",
        pine,
      );
      for (let i = 0; i < 17; i++) {
        const vx = rand() * 580 - 290,
          vy = -500 - rand() * 329;
        const sx = Math.sign(vx);
        line(
          "M0 -" +
            Math.floor(140 + rand() * 302) +
            "Q" +
            vx * 0.69 +
            " " +
            (vy + 170) +
            " " +
            vx +
            " " +
            vy,
          pine,
          6 + rand() * 9,
        );
        for (let j = 0; j < 4; j++)
          line(
            "M" + vx + " " + vy + "l" + sx * rand() * 124 + " " + -rand() * 155,
            pine,
            4,
          );
        for (let j = 0; j < 23; j++) {
          const dx = vx + (rand() - 0.5) * 252,
            dy = vy + (rand() - 0.5) * 194;
          oval(
            dx,
            dy,
            rand() * 49 + 13,
            rand() * 32 + 9,
            [color, color, "#a74828", leafGold, "#e9ae4c", "#b84e20"][
              Math.floor(rand() * 6)
            ],
          );
        }
      }
      for (let j = 0; j < 160; j++) {
        const vx = rand() * 836 - 418,
          vy = -369 - rand() * 611;
        leaf(
          vx,
          vy,
          rand() * 0.42 + 0.13,
          rand() * 230,
          rand() > 0.45 ? gold : rust,
        );
      }
    },
    size,
  );
}
function heron(t, silhouette = false) {
  const lift = sin(t * 5.5),
    col = silhouette ? pine : cream;
  line("M-15 0L-180 21M-27 3L-192 8", ink, 5);
  path(
    "M-65 11Q-138 -36 " +
      (-168 + 62 * lift) +
      " " +
      (-105 - 52 * lift) +
      "Q-76 -113 -16 -13Z",
    silhouette ? pine : "#98b1a1",
    ink,
    4,
  );
  path(
    "M-111 2Q-43 -26 5 -20C68 -9 46 -76 95 -70Q112 -69 124 -54Q103 -49 89 -45C55 -21 90 47 -111 2Z",
    col,
    ink,
    4,
  );
  path("M110 -61L180 -54L111 -50Z", gold, ink, 3);
  oval(99, -60, 5, 5, ink);
  local(-28, -7, 47 * lift, () => {
    path(
      "M-25 1Q-86 -89 -209 -140L-170 -93L-180 -93L-142 -57L-157 -57L-106 -28Q-75 0 -25 1Z",
      col,
      ink,
      4,
    );
    for (let j = 0; j < 5; j++)
      line("M" + (-201 + 13 * j) + " " + (-128 + 13 * j) + "l67 38", pine, 3);
  });
}
function cyclist(t) {
  for (const i of [-1, 1])
    local(i * 97, 0, t * 160, () => {
      oval(0, 0, 71, 71, null, ink, 9);
      for (let j = 0; j < 10; j++)
        local(0, 0, j * 36, () => box(-1, 0, 2, 70, ink));
    });
  line("M-97 0L-38 -116H57L-2 3H-97M0 1L-41 -113M97 0L51 -141H16", red, 11);
  for (let side of [-1, 1]) {
    oval(side * 97, 0, 78, 78, null, ink, 3);
    oval(side * 97, 0, 12, 12, gold, ink, 4);
  }
  const r = t * 6;
  line("M-38 -118L29 -78L" + 33 * sin(r) + " " + 29 * cos(r), ink, 23);
  oval(10, -263, 36, 38, ink);
  path("M-22 -227L14 -230L-2 -117L-83 -111Z", blue, ink, 5);
  hatch(
    "M-22 -227L14 -230L-2 -117L-83 -111Z",
    -90,
    -227,
    120,
    121,
    "#fff7bc9b",
  );
  line("M-5 -220L54 -156L22 -138", ink, 18);
}
function city() {
  const rand = seed(3);
  for (let j = 0; j < 29; j++) {
    const x = j * 93 - 330,
      y = 428 - 211 * rand(),
      w = rand() * 102 + 71;
    box(x, y, w, 760 - y, j % 3 === 0 ? "#988465" : "#a29274");
    hatch(
      "M" + x + " " + y + "h" + w + "V760H" + x + "Z",
      x,
      y,
      w,
      760 - y,
      "#59352466",
    );
    box(x + 15, y - 9, w - 32, 9, pine);
    for (let i = 0; i < 4; i++)
      for (let k = 0; k < 10; k++)
        box(
          x + 9 + (i * w) / 4,
          y + 12 + k * 36,
          11,
          22,
          k % 3 ? "#efd4a1" : "#836e55",
        );
  }
  for (let j = 0; j < 7; j++) {
    const x = j * 365 - 258,
      y = 526 - rand() * 146;
    box(x, y, 361, 776 - y, j % 2 ? "#b6693f" : "#e2b468");
    box(x - 3, y - 11, 368, 18, ink);
    for (let k = 0; k < 4; k++) {
      box(x + 20 + 85 * k, y + 21, 65, 86, blue);
      box(x + 53 + 85 * k, y + 21, 3, 86, cream);
    }
    box(x + 19, 619, 318, 151, pine);
    for (let k = 0; k < 8; k++) {
      box(x + 22 + k * 39, 620, 4, 147, gold);
      box(x + 18 + k * 40, 587, 40, 62, k % 2 ? cream : red);
    }
  }
  box(-420, 770, 2680, 320, "#bf8e59");
  for (let i = 0; i < 8; i++) box(-320 + 348 * i, 1008, 188, 11, cream);
}
function town(t) {
  const camera = ease(t, 5.5, 11.9);
  local(
    960,
    540,
    0,
    () => {
      g.translate(-960, -570);
      city();
      for (let j = 0; j < 19; j++) {
        const x = -104 + 119 * j + (j % 2 ? 1 : -1) * t * 14,
          y = 818 + (j % 4) * 17;
        local(
          x,
          y,
          0,
          () => {
            oval(0, -135, 18, 19, ink);
            path("M-11 -119L12 -112L23 -39H-21Z", j % 2 ? ink : red);
            const step = 15 * sin(t * 6 + j);
            line(
              "M-8 -40l" + (-6 - step) + " 40M5 -40l" + (8 + step) + " 40",
              ink,
              7,
            );
          },
          0.81 + (j % 4) * 0.09,
        );
      }
      local(-190 + (t - 5.5) * 384, 947, 0, () => cyclist(t), 0.74);
    },
    1.72 - 0.72 * camera,
  );
}
let parkArt, chars;
function opening(t, stock, question) {
  g.drawImage(stock, 0, 0);
  if (t >= 5.5) {
    opacity(ease(t, 5.5, 6.2) * (1 - ease(t, 11.21, 12)), () => town(t));
  }
  if (t < 6) {
    const u = ease(t, 0, 3),
      v = ease(t, 2.8, 4.38);
    local(
      961,
      501,
      -4 + 4 * u,
      () => {
        opacity(1 - v, () => {
          box(-561, -372, 1122, 744, ink);
          box(-554, -284, 1108, 568, cream);
          for (let j = -8; j <= 8; j++)
            for (const y of [-350, 302]) box(j * 62 - 18, y, 36, 47, cream);
          for (let j = 0; j < 83; j++)
            local(234, -92, (360 * j) / 83, () =>
              line("M106 0h" + (25 + (j % 5) * 7), rust, 1.7),
            );
          oval(234, -92, 93, 93, "#d77431");
          for (let j = 0; j < 4; j++) {
            const ridge =
              "M-553 49Q-382 -135 -279 13Q-112 -163 53 52Q261 -46 553 34V116H-553Z";
            local(0, j * 28, 0, () => {
              path(ridge, j % 2 ? blue : "#a4a17a", ink, 2);
              hatch(ridge, -553, -111, 1110, 230, "#ecd39a91");
            });
          }
          box(-553, 130, 1106, 148, cream);
          for (let j = 0; j < 22; j++)
            box(
              -439 + 32 * sin(j),
              139 + j * 6,
              843 + 55 * cos(j),
              2,
              j % 3 ? blue : rust,
            );
        });
      },
      0.84 + 0.29 * u,
    );
    opacity(ease(t, 2.56, 3.3) * (1 - ease(t, 5, 5.71)), () => {
      const e = ease(t, 2.6, 5.8);
      g.save();
      g.setLineDash([1860]);
      g.lineDashOffset = 1860 * (1 - e);
      line("M200 769Q423 806 649 626T1531 338", red, 9);
      g.restore();
      local(205 + 1326 * e, 769 - 425 * e + 41 * sin(e * 6.28), 34, () => {
        path("M-18 -315H18V-47L0 0L-18 -47Z", gold, ink, 5);
        line("M0 0V-23", ink, 10);
      });
    });
  }
  const flight = ease(t, 3, 9.7);
  if (t < 10)
    local(
      924 + 1268 * flight,
      541 - 475 * flight,
      6 - 11 * flight,
      () => heron(t),
      1.44 - 1.07 * flight,
    );
  if (t >= 11.25)
    opacity(ease(t, 12, 12.7) * (1 - ease(t, 16.1, 17)), () => {
      text(question, 960, 584, 154, ink, "Noto Serif CJK SC", "center", 900);
      const v = ease(t, 12.3, 13.51);
      box(945 - 408 * v, 681, 816 * v, 4, red);
    });
}

function lake(stock) {
  g.drawImage(stock, 0, 0);
  box(0, 0, 1920, 710, shade(0, 0, 0, 700, "#de9d5444", "#ffefbf8c"));
  box(0, 0, 1920, 1080, light(1238, 297, 425, "#ffdf8dbb"));
  oval(1238, 297, 104, 104, "#dc6534");
  path(
    "M0 390Q250 138 558 362Q682 284 864 387Q1094 192 1394 385Q1644 162 1920 334V618H0Z",
    "#7684719a",
  );
  path(
    "M0 329Q229 382 549 509Q844 370 1061 457Q1439 509 1920 319V619H0Z",
    "#57817b",
  );
  const rand = seed(346);
  for (let i = 0; i < 235; i++) {
    const x = rand() * 1920,
      y = 587 - rand() * 54 - 142 * Math.pow((x - 960) / 960, 2);
    oval(x, y, rand() * 66, rand() * 63, i % 4 ? pool : pine);
  }
  for (let j = 0; j < 3; j++)
    local(
      1450,
      345 + j * 58,
      0,
      () => {
        box(-60, 2, 120, 73, pine);
        for (let k = -2; k < 3; k++) box(k * 22 - 6, 11, 13, 38, "#fbb453");
        path(
          "M-115 -13Q-58 0 0 -48Q58 0 115 -13Q82 27 0 12Q-82 27 -115 -13Z",
          pine,
        );
      },
      0.75 + 0.21 * j,
    );
  box(
    0,
    565,
    1920,
    515,
    shade(0, 565, 0, 1080, "#83aba0", "#417779", "#124452"),
  );
  for (let j = 0; j < 576; j++) {
    const y = 565 + rand() * 510,
      x = rand() * 1920;
    box(
      x,
      y,
      rand() * 141 + 10,
      rand() * 4 + 1,
      j % 3 ? "#123e4437" : "#ffe6a665",
    );
    if (j % 3 === 0)
      box(1238 - 141 * rand(), y, 212 * rand(), rand() * 5 + 1, "#ffd37fbc");
  }
  path("M0 661Q312 716 591 799L1116 1080H0Z", "#95542c");
  path("M0 665Q513 787 942 1080H0Z", "#edbd6e");
  for (let j = 0; j < 110; j++)
    leaf(
      rand() * 898,
      819 + rand() * 280,
      0.25 + rand() * 0.38,
      360 * rand(),
      j % 2 ? rust : leafGold,
    );
  tree(132, 763, 1.18, "#bc5821");
  tree(1869, 667, 1.13, "#da6b27");
  for (let j = 0; j < 31; j++)
    line(
      "M" +
        (1624 + j * 14) +
        " 1081q-12 -110 " +
        (rand() * 121 - 67) +
        " " +
        (-rand() * 200 - 22),
      pine,
      8,
    );
}
function printLake(stock) {
  const data = parkArt.getContext("2d").getImageData(0, 0, 1920, 1080).data;
  const marks = "@M%#W8o+x=~:-. ";
  g.drawImage(stock, 0, 0);
  g.font = "bold 20px monospace";
  for (let y = 0; y < 1080; y += 19) {
    for (let x = 0; x < 1920; x += 12) {
      const i = (y * 1920 + x) * 4;
      const v = (data[i] * 2 + data[i + 1] * 3 + data[i + 2]) / 6;
      g.fillStyle = data[i] > data[i + 1] ? rust : pine;
      g.fillText(marks[Math.floor((v * marks.length) / 256)], x, y + 13);
    }
  }
}
function stroll(t, stock) {
  if (!parkArt) parkArt = layer(() => lake(stock));
  const change = ease(t, 34, 39),
    zoom = ease(t, 34, 42);
  local(
    960,
    670,
    0,
    () => {
      g.translate(-960, -670);
      g.drawImage(parkArt, 0, 0);
      if (change) {
        if (!chars) chars = layer(() => printLake(stock));
        opacity(change, () => g.drawImage(chars, 0, 0));
      }
      // Resume the V6 water and wind phase before cutting to the original ring.
      const wind = t - 6 * ease(t, 35, 40);
      const rand = seed(6234);
      for (let i = 0; i < 81; i++) {
        const x = 633 + rand() * 1116 + 22 * sin(wind * 1.15 + i),
          y = 589 + rand() * 397 + 3 * sin(i + wind * 3);
        if (change > 0.6) text("~", x, y, 17, pine, "monospace");
        else box(x, y, 15 + 13 * sin(i + wind * 2), 3, "#fff3bfbe");
      }
      for (let i = 0; i < 3; i++)
        local(
          (t - 17) * 160 - 100 - i * 155,
          305 + 53 * i + 41 * sin(t * 0.7 + i),
          -6,
          () => heron(t + i * 0.65, i === 2),
          0.39 - i * 0.08,
        );
      for (let i = 0; i < 14; i++) {
        const dx = rand() * 1920,
          dy = (wind * 79 + rand() * 890) % 905;
        leaf(
          dx + 135 * cos(dy * 0.008 + i),
          dy,
          0.34 + rand() * 0.29,
          wind * 78 + i * 72,
          i % 2 ? leafGold : rust,
        );
      }
      const group = [
        ["grok", 148, 904, 0.42, false],
        ["gemini", 497, 860, 0.41, true],
        ["chatgpt", 305, 1001, 0.48, false],
        ["claude", 751, 1025, 0.468, true],
      ];
      opacity(1 - ease(t, 34, 36), () => {
        group.forEach(([name, end, y, size, flip], j) => {
          const time = t - (3 - j) * 0.19;
          const start = ease(time, 17.21, 17.88),
            brake = ease(time, 22.85, 24.13);
          const reach = 1 - (1 - brake) * (1 - ease(time, 17.38, 24.6));
          const x =
            end -
            703 * (1 - reach) -
            20 * (ease(time, 17, 17.34) - start) +
            18 * (ease(time, 23, 23.7) - ease(time, 23.7, 24.44));
          const bend =
            -5 * (ease(time, 17, 17.37) - start) +
            5 * (ease(time, 23.4, 24.7) - ease(time, 24.7, 25.87)) +
            8 * (ease(time, 31.8, 32.8) - ease(time, 33.1, 34.3));
          character(
            name,
            x,
            y,
            size,
            time + 0.39 * j,
            start * (1 - brake),
            flip,
            bend,
          );
        });
      });
      if (t > 29.4 && t < 36.8) whale(t - 30);
      for (const offset of [0, 0.208]) {
        const age = t - 24 - offset;
        if (age > 0 && age < 1.6)
          opacity(1 - age / 1.6, () =>
            oval(1130, 702, age * 115, age * 34, null, cream, 3),
          );
      }
    },
    1 + 0.48 * zoom,
  );
}
// The box from the phone finds a ride. The splash dissolves into the printed lake.
function whale(t) {
  const enter = ease(t, -0.6, 1.28),
    dip = ease(t, 1.22, 1.88) - ease(t, 1.88, 2.45);
  const jump = ease(t, 1.78, 2.55) - ease(t, 2.55, 3.47),
    slip = ease(t, 2.56, 3.59);
  const drain = ease(t, 3.53, 5.69),
    angle = drain * PI * 3;
  const x = 2240 - 1057 * enter + 42 * t - 84 * drain;
  const y = 679 + 22 * cos(t * 5) + 46 * dip - 166 * jump;
  const cx = 1350,
    cy = 774;
  opacity(enter * (1 - ease(t, 5.5, 6.73)), () => {
    local(
      cx,
      cy,
      0,
      () => {
        for (let j = 0; j < 6; j++)
          local(0, 0, j * 60 - 140 * t, () => {
            line(
              "M8 0Q102 -152 255 -82Q333 -43 364 -1",
              j % 2 ? cream : "#1c4d59",
              9 - 5 * drain,
            );
            line("M88 -57Q261 -171 399 4", "#fff3b570", 4);
          });
      },
      0.27 + 0.74 * ease(t, 1, 3.47) - 0.61 * drain,
      0.09 + 0.23 * ease(t, 1, 3.47) - 0.18 * drain,
    );
  });
  const sink = ease(t, 3.55, 4.61);
  if (sink < 1)
    local(
      x - 73 * sink,
      y + 117 * sink,
      -6 - 13 * jump + 31 * slip + 120 * sink,
      () => {
        local(208, -25, 15 * sin(6 * t), () =>
          path(
            "M-64 -4Q-3 -41 17 -107Q88 -182 134 -131Q88 -69 36 -73Q120 -62 136 21Q36 25 5 -38L-35 54Z",
            "#6372a5",
            ink,
            6,
          ),
        );
        path(
          "M-272 4C-268 -170 -84 -171 36 -87Q138 -11 227 -58Q191 116 -18 139Q-252 154 -272 4Z",
          "#6372a5",
          "#292744",
          8,
        );
        path(
          "M-268 10Q-221 45 -64 40Q43 44 160 9Q82 171 -145 126Q-246 109 -268 10Z",
          "#f4edce",
          "#292744",
          5,
        );
        g.save();
        g.clip(
          new Path2D(
            "M-268 10Q-221 45 -64 40Q43 44 160 9Q82 171 -145 126Q-246 109 -268 10Z",
          ),
        );
        for (let j = 0; j < 9; j++)
          line("M" + (-217 + j * 36) + " 43q11 42 57 73", "#937e6a", 3);
        g.restore();
        path("M-33 1Q39 59 143 41Q50 -25 24 -40", "#383d75", "#292744", 5);
        oval(-173, -38, 17, 19, ink);
        oval(-178, -44, 6, 6, cream);
        for (let k = 0; k < 4; k++)
          oval(-175 + 44 * k, -97 - 16 * sin(k), 17, 7, "#a6d3dd");
      },
      1 - sink,
    );
  if (drain < 1) {
    const riderX =
      (1 - slip) * (x - 26) + slip * (cx + 188 * cos(angle) * (1 - drain));
    const riderY =
      (1 - slip) * (y - 78 + 31 * dip) +
      slip * (cy + 61 * sin(angle) * (1 - drain)) -
      78 * sin(PI * slip);
    local(
      riderX,
      riderY - 195 * slip * (1 - drain),
      6 * sin(t * 5) - 13 * dip + 24 * slip + 825 * drain,
      () => g.drawImage(passenger, -205, -407 + 195 * slip, 410, 410),
      1 - drain,
      (1 - drain) * (1 - 0.1 * dip),
    );
  }
  const splash = ease(t, 3.44, 4.7);
  if (splash > 0 && splash < 1)
    opacity(1 - ease(splash, 0.32, 1), () => {
      for (let i = 0; i < 39; i++) {
        const dx = (i % 2 ? 1 : -1) * (36 + 17 * (i % 15));
        oval(
          cx + dx * splash,
          cy - 4 * splash * (1 - splash) * (88 + 74 * cos(i) + i * 4),
          6 + (i % 7),
          10 + (i % 11),
          i % 3 ? cream : "#284a6c",
        );
      }
    });
}
export function draw(f, stock, question) {
  const t = (f - 12150) / 30;
  if (t < 12) return opening(t, stock, question);
  stroll(t, stock);
  if (t > 33) {
    const u = ease(t, 33, 42);
    const drift = (1 - u) * (535 + 296 * sin((t - 6) * 1.31));
    leaf(
      960 + drift,
      670 - 742 * (1 - u) + 25 * sin((t - 6) * 3) * (1 - u),
      1.22 + 0.39 * u,
      18 + 95 * (1 - u) * sin((t - 6) * 3),
      "#ec7023",
    );
  }
}
