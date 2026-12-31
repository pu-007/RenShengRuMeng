import {
  g,
  local,
  ease,
  seed,
  box,
  oval,
  opacity,
  line,
  text,
} from "../../v3/human/coffee/out/fall/ink.mjs";
import { cream } from "../../v3/human/press/plates.mjs";
import {
  opening,
  heron,
  leaf,
  passenger,
  cast,
  poses,
  eyes,
  background,
} from "./out/woodcut.mjs";
import { whaleBody } from "./whale.mjs";
const { sin, cos, PI } = Math;
const waveX = 1376,
  waveY = 774,
  impact = 13157;
const windowed = (t, a, b, c, d) => ease(t, a, b) - ease(t, c, d);
const walkers = [
  ["grok", 160, 901, 0.409, false, 56, 243],
  ["gemini", 492, 868, 0.41, true, 23, 222],
  ["chatgpt", 308, 1011, 0.469, false, 37, 232],
  ["claude", 743, 1024, 0.46, true, 2, 207],
];
function walk([name, end, y, size, flip, delay, stop], j, f) {
  const time = f - 12660;
  const u = ease(time, delay, stop);
  const brake = windowed(time, stop - 34, stop - 4, stop - 4, stop + 17);
  const notice = windowed(
    time,
    211 + j * 5,
    224 + j * 5,
    244 + j * 5,
    268 + j * 5,
  );
  const startle = windowed(
    f,
    impact + 2 * (3 - j),
    impact + 6 + 2 * (3 - j),
    impact + 6 + 2 * (3 - j),
    impact + 21 + 2 * (3 - j),
  );
  const follow = windowed(
    f,
    13043 + 5 * (3 - j),
    13108 + 4 * (3 - j),
    13123,
    13154,
  );
  const settle = windowed(f, 13165 + 2 * j, 13180 + 2 * j, 13187, 13222);
  const x = end - (end + 226) * (1 - u) + 12 * brake - 12 * startle;
  if (x < -230) return;
  const weight = windowed(time, delay, delay + 43, stop - 44, stop);
  const phase = 0.04 * (x - end) + j * 1.7;
  const stride = sin(phase) * weight;
  const bounce = cos(phase) ** 2 * weight;
  const [cx, base, split] = poses[name];
  const blink = (time + 53 * j) % 137 < 4 || startle > 0.91;
  const pic = cast[name][Number(blink)];
  const lean =
    2.7 * stride +
    4 * brake +
    3 * notice +
    3.5 * follow -
    6 * startle +
    6 * settle +
    0.65 * sin(time * 0.037 + j);
  const squash = 0.04 * brake + 0.035 * settle - 0.025 * startle;
  const scaleY = size * (1 - squash + 0.006 * sin(time * 0.075 + j));
  oval(x, y + 2, 71 - 9 * bounce, 9, "#3218074c");
  local(
    x,
    y - bounce * 5,
    lean,
    () => {
      const hair = Math.round(eyes[name][0][1] - 103),
        feet = Math.floor(base * 0.82);
      g.translate(-cx, -base);
      // Shear the hair above the face, leaving the contact edge fixed.
      g.save();
      g.translate(0, hair);
      g.transform(
        1,
        0,
        0.033 * cos(phase - 0.6) * weight + 0.048 * startle - 0.024 * brake,
        1,
        0,
        0,
      );
      g.drawImage(pic, 0, 0, pic.width, hair, 0, -hair, pic.width, hair);
      g.restore();
      g.drawImage(
        pic,
        0,
        hair - 1,
        pic.width,
        feet - hair + 1,
        0,
        hair - 1,
        pic.width,
        feet - hair + 1,
      );
      for (const side of [-1, 1]) {
        const left = side < 0 ? 0 : split,
          w = side < 0 ? split : pic.width - split;
        const swing = Math.max(0, cos(phase) * side);
        g.save();
        g.translate(left, feet);
        g.transform(
          1,
          0,
          side * stride * 0.28,
          1 - 0.16 * swing * weight,
          0,
          0,
        );
        g.drawImage(
          pic,
          left,
          feet - 1,
          w,
          pic.height - feet + 1,
          0,
          -1,
          w,
          pic.height - feet + 1,
        );
        g.restore();
      }
    },
    (flip ? -1 : 1) * size * (1 + 0.3 * squash),
    scaleY,
  );
}
function eddy(age) {
  const fade = windowed(age, -59, -7, 42, 87);
  const spin = ease(age, -36, 73);
  opacity(fade, () =>
    local(
      waveX,
      waveY,
      0,
      () => {
        for (let j = 0; j < 5; j++)
          local(0, 0, j * 72 - 540 * spin, () => {
            line(
              "M8 0Q105 -157 262 -80Q330 -48 356 0",
              j % 2 ? cream : "#193f54",
              7,
            );
            line("M85 -63Q274 -181 408 -3", "#fff3c584", 4);
          });
      },
      0.42 + 0.6 * fade,
      0.126 + 0.18 * fade,
    ),
  );
}
function jump(f) {
  const age = f - impact;
  const approach = ease(age, -128, -63);
  const crouch = windowed(age, -74, -56, -56, -39);
  const rise = windowed(age, -56, -32, -32, 0);
  const slip = ease(age, -34, 0),
    sink = ease(age, 0, 33);
  const bodyX = 2220 - 945 * approach + 82 * ease(age, -63, 0);
  const bodyY =
    671 + 39 * crouch - 147 * rise + 13 * sin(age * 0.14) * (1 - rise);
  const angle = 3 * crouch + 14 * rise - 26 * slip;
  eddy(age);
  // A wake stays on the surface through the leap, under both the whale and the box.
  opacity(approach * (1 - sink) * 0.58, () =>
    oval(bodyX, 784, 241 - 75 * rise, 24 - 12 * rise, "#143846"),
  );
  if (sink < 1) {
    g.save();
    g.beginPath();
    g.moveTo(0, 0);
    g.lineTo(1920, 0);
    g.lineTo(1920, 761);
    g.quadraticCurveTo(bodyX, 862, bodyX - 361, 773);
    g.lineTo(0, 773);
    g.closePath();
    g.clip();
    local(
      bodyX - 78 * sink,
      bodyY + 242 * sink,
      angle - 38 * sink,
      () => whaleBody(21 * sin(age * 0.18 - 0.7) - 17 * rise + 29 * sink),
      1 - 0.24 * sink,
      1 - 0.09 * crouch,
    );
    g.restore();
    opacity(approach * (1 - rise) * (1 - sink), () => {
      for (let j = 0; j < 3; j++)
        line(
          "M" +
            (bodyX - 265 + j * 41) +
            " " +
            (791 + 10 * j) +
            "q99 21 256 5t149 -7",
          j === 1 ? "#286269" : cream,
          4 - j,
        );
    });
  }
  const drain = ease(age, 5, 70);
  if (drain < 1) {
    const spin = -drain * 2 * PI;
    const x =
      (bodyX - 26) * (1 - slip) +
      slip * (waveX + 164 * cos(spin) * (1 - drain));
    const y =
      (bodyY - 91) * (1 - slip) +
      slip * (waveY + 47 * sin(spin) * (1 - drain)) -
      108 * sin(PI * slip);
    const tilt = angle * (1 - slip) - 9 * crouch + 18 * slip - 382 * drain;
    const scale = 1 - drain;
    // Pivot around the seat until impact, then around the parcel centre in the vortex.
    const pivot = 182 * ease(age, 0, 13);
    local(
      x,
      y - pivot * scale,
      tilt,
      () => g.drawImage(passenger, -205, -407 + pivot, 410, 410),
      scale,
      scale * (1 - 0.13 * crouch - 0.12 * windowed(age, -1, 4, 4, 12)),
    );
  }
  if (age >= 0 && age < 36) {
    const u = (age + 1) / 37;
    opacity(1 - ease(u, 0.56, 1), () => {
      for (let i = 0; i < 37; i++) {
        const dx = (i % 2 ? 1 : -1) * (56 + 21 * (i % 13));
        const h = 4 * u * (1 - u) * (163 + 79 * sin(i) + 2.3 * i);
        oval(
          waveX + 64 + dx * u,
          waveY - h,
          5 + (i % 8),
          8 + (i % 10),
          i % 4 ? cream : "#27405f",
        );
      }
    });
  }
}
// The splash fronts are ellipses with the same vertical foreshortening as the final river rings.
function printByWave(f, typed) {
  const age = f - impact;
  if (age < 0) return;
  if (age >= 151) {
    g.drawImage(typed, 0, 0);
    return;
  }
  const radius = 2780 * ease(age, 0, 151);
  for (let i = 0; i < 4; i++) {
    const r = radius - 38 * i;
    if (r <= 0) continue;
    g.save();
    g.beginPath();
    g.ellipse(waveX, waveY, r, 0.3 * r, 0, 0, 2 * PI);
    g.clip();
    g.globalAlpha *= 1 / (4 - i);
    g.drawImage(typed, 0, 0);
    g.restore();
  }
  opacity(windowed(age, 0, 14, 75, 132), () => {
    for (let i = 0; i < 3; i++) {
      const r = radius - 32 * i;
      if (r > 0) oval(waveX, waveY, r, 0.3 * r, null, cream, 4 - i);
    }
  });
}
let scenery;
function lakeside(f, stock) {
  scenery ??= background(stock);
  const [art, typed] = scenery;
  const t = (f - 12150) / 30;
  // Start the push on the leap. Ease back into the V8 camera curve before the shared cut.
  const blend = ease(t, 38, 41);
  const zoom = ease(t, 32, 42) * (1 - blend) + ease(t, 34, 42) * blend;
  const wind = t - 6 * ease(t, 35, 40);
  const rand = seed(6234);
  g.drawImage(stock, 0, 0);
  opacity(ease(f, 12659, 12684), () =>
    local(
      960,
      670,
      0,
      () => {
        g.translate(-960, -670);
        g.drawImage(art, 0, 0);
        printByWave(f, typed);
        const change = ease(f, 13185, 13274);
        for (let i = 0; i < 81; i++) {
          const x = 633 + rand() * 1116 + 22 * sin(wind * 1.15 + i),
            y = 589 + rand() * 397 + 3 * sin(i + wind * 3);
          opacity(change, () => text("~", x, y, 17, "#214448", "monospace"));
          opacity(1 - change, () =>
            box(x, y, 15 + 13 * sin(i + wind * 2), 3, "#fff3bfbe"),
          );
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
            i % 2 ? "#d48427" : "#87371f",
          );
        }
        // The printed wave crosses the figures at its own speed, avoiding four simultaneous fades.
        if (f < 13294) {
          g.save();
          const r = 2780 * ease(f - impact, 0, 151);
          if (r > 0) {
            g.beginPath();
            g.rect(0, 0, 1920, 1080);
            g.ellipse(waveX, waveY, r, 0.3 * r, 0, 0, 2 * PI);
            g.clip("evenodd");
          }
          walkers.forEach((a, j) => walk(a, j, f));
          g.restore();
        }
        for (const offset of [0, 6]) {
          const age = f - 12870 - offset;
          if (age > 0 && age < 48)
            opacity(1 - age / 48, () =>
              oval(1130, 702, age * 3.84, age * 1.152, null, cream, 3),
            );
        }
        if (f >= 13029 && f < 13245) jump(f);
      },
      1 + 0.48 * zoom,
    ),
  );
  // Re-enter the original leaf orbit at the same scale, wind phase and centre.
  if (t > 33) {
    const u = ease(t, 33, 42),
      drift = (1 - u) * (535 + 296 * sin((t - 6) * 1.31));
    leaf(
      960 + drift,
      670 - 742 * (1 - u) + 25 * sin((t - 6) * 3) * (1 - u),
      1.22 + 0.39 * u,
      18 + 95 * (1 - u) * sin((t - 6) * 3),
      "#ec7023",
    );
  }
}
export function draw(f, stock, question) {
  if (f < 12660) return opening((f - 12150) / 30, stock, question);
  lakeside(f, stock);
}
