import {
  ctx,
  ink,
  red,
  blue,
  paper,
  light,
  tau,
  sin,
  cos,
  mix,
  rand,
  ease,
  ramp,
  group,
  line,
  rect,
  oval,
  path,
  gradient,
  hatch,
  trace,
} from './press.mjs';
import { drill } from './carving.mjs';

const metal = ['#292c2a', '#39707a', '#a8b9a0', '#4a7b7b', '#14252a'];
function embers(t, x, y, intensity, scale) {
  group(
    () => {
      const glow = ctx.createRadialGradient(0, -41, 1, 0, -41, 230);
      glow.addColorStop(0, '#ffcb46');
      glow.addColorStop(0.4, '#fc4d1488');
      glow.addColorStop(1, '#ed381300');
      oval(0, -41, 230, 230, glow);
      for (let i = 0; i < 14; i++) {
        const offset = (rand(i) - 0.5) * 165;
        const bend = 36 * sin(t * 8 + i);
        const height = 45 + 130 * rand(i + 12) + 30 * sin(i + t * 12);
        group(
          () => {
            const flame =
              'M-24 0 C-65 -54 ' +
              bend +
              ' -88 ' +
              -bend +
              ' ' +
              -height +
              ' Q42 -48 26 -6 Q14 15 -24 0Z';
            path(flame, gradient(0, 0, 0, -height, ['#ffdc6b', '#fa801c', red]), '#942615', 2);
            group(() => path(flame, '#fff6a2'), 0, 0, 0.55);
          },
          offset,
          -3,
          0.5 + rand(i + 73) * 0.57,
          0.13 * sin(i + t * 8),
        );
      }
      if (t < 15.1) return;
      for (let i = 0; i < 84; i++) {
        const age = (rand(i + 22) + t * (0.63 + rand(i))) % 1;
        const u = (rand(i + 10) - 0.5) * (87 + age * 322) + 22 * sin(age * 7 + i);
        const v = -age * (141 + rand(i + 2) * 255);
        line(
          u,
          v,
          u + 6 * sin(i + age * 6),
          v + 14 * (1 - age),
          i % 3 ? '#e63a12' : '#ffe847',
          4 * (1 - age) + 0.4,
        );
      }
    },
    x,
    y,
    scale,
    0,
    intensity,
  );
}
function vapor(t, x, y, amount, color) {
  group(
    () => {
      for (let i = 0; i < 25; i++) {
        const phase = t * 3 + i * 0.08;
        const drift = sin(phase) * 60;
        const end = 160 + sin(phase - 1) * 110;
        const d =
          'M' +
          i * 1.2 +
          ' 0 C' +
          drift +
          ' -140 ' +
          (-110 + drift) +
          ' -133 29 -253 S' +
          end +
          ' -402 95 -500 Q-55 -599 ' +
          end +
          ' -643';
        trace(d, ease(amount, 0, 0.55 + i * 0.018), color, i % 5 ? 2 : 5);
      }
    },
    x,
    y,
    1,
    0,
    amount,
  );
}
// The aperture opens around the moving ember. The grate is already behind it at landing.
function flight(t) {
  // The sustained reed dies away around 37.5 s. Land on the next vocal at 39.6 s.
  const p = ramp(t, 12.2, 14.3);
  return [963 + 291 * sin(p * Math.PI) - 68 * p, 500 - 329 * sin(p * Math.PI) + 171 * p];
}
function spark(t) {
  const [x, y] = flight(t);
  const approach = ease(t, 12.2, 13.9);
  const catchFire = ease(t, 14.27, 14.78);
  const size = (11 + 26 * approach + 40 * catchFire) * ease(t, 12.1, 12.26);
  if (!size || catchFire === 1) return;
  group(
    () => {
      const radius = size * (7 + 6 * catchFire);
      const glow = ctx.createRadialGradient(x, y, size, x, y, radius);
      glow.addColorStop(0, '#ffda6eff');
      glow.addColorStop(0.22, '#ff711bcf');
      glow.addColorStop(0.55, '#ec411566');
      glow.addColorStop(1, '#bc301000');
      oval(x, y, radius, radius, glow);
      for (let i = 18; i > 0; i--) {
        const at = t - i * 0.015;
        const width = ((19 - i) * size) / 26;
        line(...flight(at), ...flight(at + 0.015), i > 11 ? '#db441b' : '#ffac26', width);
      }
      group(
        () => {
          path('M-1 0 Q-.85 -.79 .34 -1.47 L.92 -.06 Q.63 1.28 -.51 .83Z', '#ffb233', '#c63e0c', 0.09);
          path('M-.61 .1 Q-.36 -.54 .23 -.93 Q.96 .94 -.47 .63Z', '#fffbd4');
        },
        x,
        y,
        size,
        1.11 - 2.73 * approach,
      );
    },
    0,
    0,
    1,
    0,
    1 - catchFire,
  );
}
function friction(t) {
  const zoom = ease(t, 9.94, 12.2);
  const chase = ease(t, 12.2, 13.87);
  const scale = 1 + zoom * 1.75 + chase * 0.9;
  group(
    () => {
      drill(t);
      vapor(t, 968, 753, ease(t, 10.2, 12.72), '#52473955');
      embers(t, 961, 765, ease(t, 11.2, 12.16), 0.03 + 0.53 * ease(t, 11.2, 12.54));
    },
    960 * (1 - scale) - 430 * chase,
    540 - scale * mix(540, 750, zoom) + 395 * chase,
    scale,
  );
}
export function power(t) {
  const iris = ease(t, 12.64, 14.15);
  if (iris < 1) friction(t);
  if (iris > 0 && iris < 1) {
    const [x, y] = flight(t);
    const radius = 1620 * iris;
    group(() => {
      // Three concentric edges read as a charring print under the spark.
      oval(x, y, radius + 11, radius + 11, '#bd3b15');
      oval(x, y, radius + 6, radius + 6, '#ffb638');
      ctx.clip(oval(x, y, radius, radius, '#2b1914'));
      machine(t);
    });
  } else if (iris === 1) machine(t);
  spark(t);
}
function bolt(x, y, r = 12) {
  oval(x, y, r, r, light, ink, 3);
  line(x - r * 0.5, y + r * 0.5, x + r * 0.5, y - r * 0.5, ink, Math.max(2, r * 0.26));
}
function wheel(t, x, y, r) {
  const a = t * 4.8;
  group(
    () => {
      for (let i = 0; i < 8; i++)
        group(
          () => {
            const spoke = path(
              'M-23 -37 L-15 -259 L-32 -285 H32 L15 -259 L23 -37Z',
              gradient(-24, 0, 24, 0, metal),
              ink,
              5,
            );
            hatch(spoke, [-33, -285, 64, 258], 8, 0.4, '#171e1dbb');
            line(-8, -60, -8, -260, light, 2);
          },
          0,
          0,
          1,
          (i * tau) / 8,
        );
      for (const [radius, width, c] of [
        [296, 61, ink],
        [296, 52, red],
        [314, 4, light],
        [278, 4, ink],
        [266, 3, ink],
      ])
        oval(0, 0, radius, radius, null, c, width);
      for (let i = 0; i < 96; i++) {
        const b = (i * tau) / 96;
        line(285 * cos(b), 285 * sin(b), 308 * cos(b), 308 * sin(b), ink, 1.5);
        if (i % 6 === 0) bolt(296 * cos(b), 296 * sin(b), 9);
      }
      oval(0, 0, 80, 80, '#9d572d', ink, 7);
      oval(0, 0, 65, 65, blue, light, 3);
      bolt(0, 0, 35);
    },
    x,
    y,
    r / 320,
    a,
  );
}
function boiler(t) {
  for (let i = 0; i < 105; i++) {
    const x = 67 + rand(i) * 1556,
      y = 928 + rand(i + 2) * 90;
    line(x, y, x + 170 * rand(i + 5), y - 15, ink, 1.7);
  }
  rect(151, 875, 1639, 74, gradient(0, 875, 0, 949, metal), ink, 8, 6);
  rect(176, 861, 1590, 29, paper, ink, 4);
  for (let i = 0; i < 25; i++) bolt(187 + i * 65, 911, 9);
  for (const x of [340, 668]) {
    rect(x, 122, 90, 329, gradient(x, 0, x + 90, 0, metal), ink, 6);
    for (const y of [115, 134, 246, 284]) rect(x - 13, y, 116, 18, blue, ink, 4);
  }
  const tank = rect(218, 274, 585, 607, gradient(218, 0, 803, 0, metal), ink, 8, 110);
  hatch(tank, [205, 265, 620, 620], 6, 0.14, '#1a313392', 1.6);
  for (const y of [361, 589, 819]) {
    rect(202, y, 614, 43, gradient(190, 0, 802, 0, metal), ink, 6, 10);
    for (let i = 0; i < 14; i++) bolt(236 + i * 42, y + 22, 7);
  }
  oval(502, 459, 104, 104, blue, ink, 6);
  oval(502, 459, 87, 87, light, ink, 5);
  for (let i = 0; i < 27; i++) {
    const a = 2.36 + i * 0.18;
    line(
      502 + 61 * cos(a),
      459 + 61 * sin(a),
      502 + 80 * cos(a),
      459 + 80 * sin(a),
      i > 21 ? red : ink,
      3,
    );
  }
  group(() => path('M-30 -7 L76 0 L-30 7Z', red, ink, 2), 502, 459, 1, -0.68 + 0.19 * sin(4.8 * t));
  bolt(502, 459);
  rect(302, 561, 395, 271, '#44281a', ink, 9, 90);
  const opening = rect(325, 577, 350, 226, '#201815', '#bf7745', 6, 77);
  group(() => {
    ctx.clip(opening);
    const heat = ease(t, 14.24, 14.94);
    // Fine charcoal, warm at the base, then a fan of fire growing from the impact.
    rect(325, 577, 350, 226, gradient(0, 580, 0, 800, ['#281913', '#4c2116', '#b03a17']));
    for (let i = 0; i < 54; i++) {
      const x = 323 + rand(i + 66) * 353,
        y = 714 + rand(i + 2) * 91;
      const size = 7 + rand(i) * 19;
      group(
        () => {
          const coal = path(
            'M-1 -.24 L-.4 -.9 L.79 -.68 L1 .18 L.59 .8 L-.6 1 Z',
            '#30201b',
            '#a64423',
            0.09,
          );
          hatch(coal, [-1, -1, 2, 2], 0.28, -0.65, ink, 0.055);
          path('M-.7 -.36 L-.26 -.71 L.62 -.49', null, heat > 0.4 ? '#ff992c' : '#7d3827', 0.1);
        },
        x,
        y,
        size,
        i * 0.93,
      );
    }
    embers(t, mix(487, 500, heat), mix(715, 787, heat), heat, 0.08 + heat * 1.54);
  });
  for (let i = 0; i < 8; i++) line(353 + i * 42, 740, 353 + i * 42, 797, ink, 13);
  const pipe = 'M740 308 V197 Q740 155 792 155 H1608 Q1664 155 1664 211 V419';
  for (const [color, w] of [
    [ink, 52],
    [blue, 41],
    [light, 6],
  ])
    path(pipe, null, color, w);
  for (let x = 831; x < 1600; x += 123) rect(x, 120, 24, 71, red, ink, 5);
  for (let x of [912, 1364, 1642]) rect(x, 598, 73, 262, gradient(x, 0, x + 73, 0, metal), ink, 6);
  rect(1327, 399, 448, 298, gradient(0, 395, 0, 691, metal), ink, 7, 28);
  for (let x of [1327, 1356, 1708, 1737])
    rect(x, 387, 29, 321, gradient(0, 395, 0, 691, metal), ink, 4, 5);
  const crankX = 960 + 202 * cos(t * 4.8),
    crankY = 540 + 202 * sin(t * 4.8);
  const pistonX = crankX + Math.sqrt(590 ** 2 - (crankY - 540) ** 2);
  rect(1340, 475, 420, 135, '#152e34', ink, 5);
  rect(1340, 518, pistonX - 1340, 44, paper, ink, 6);
  rect(pistonX - 28, 472, 57, 140, red, ink, 6, 6);
  wheel(t, 960, 540, 320);
  for (const [c, w] of [
    [ink, 52],
    ['#c89254', 42],
    [light, 6],
  ])
    line(crankX, crankY, pistonX, 540, c, w);
  bolt(crankX, crankY, 32);
  bolt(pistonX, 540, 21);
  vapor(t, 384, 108, 0.8, '#2a353879');
}
function machine(t) {
  const zoom = ease(t, 17.64, 20.2);
  const retreat = 1 - ease(t, 14.66, 16.51);
  const scale = 1 + 1.24 * zoom + 4.08 * retreat;
  group(
    () => {
      boiler(t);
      const vent = ease(t, 17.4, 19.68);
      group(
        () => {
          for (let i = 0; i < 35; i++) {
            const d =
              'M715 113 C728 ' +
              (52 + i * 2) +
              ' ' +
              (791 + i) +
              ' ' +
              (67 + i * 2) +
              ' 921 ' +
              (59 + i * 3) +
              ' S1260 ' +
              (117 + i * 3) +
              ' 1621 ' +
              (65 + i * 2);
            trace(d, vent, i % 5 ? '#40656799' : light, i % 5 ? 1.4 : 4);
          }
        },
        0,
        0,
        1,
        0,
        vent,
      );
    },
    960 - mix(960, 500, retreat) * scale,
    540 - (mix(540, 100, zoom) + 150 * retreat) * scale,
    scale,
  );
}
const shuttleX = (t) => 960 + 577 * sin(5.1 * (t - 20.3));
export function textile(t) {
  const spun = ease(t, 18.96, 20.27);
  group(
    () => {
      rect(-30, -30, 2000, 1160, '#fbeccc');
      for (let i = 0; i < 56; i++) {
        const x = 200 + 27 * i;
        const shift = (i % 2 ? 1 : -1) * sin((t - 20.3) * 5.1);
        line(x, 102, x + shift * 18, 525, ink, 3);
        line(x + shift * 18, 525, x, 956, blue, 3);
        line(x + 6, 99, x + shift * 18 + 6, 525, '#9e7547', 2);
      }
      for (const y of [149, 835]) {
        rect(
          56,
          y,
          1800,
          91,
          gradient(0, y, 0, y + 91, ['#4a2a13', '#efc181', '#965320', '#422613']),
          ink,
          8,
          25,
        );
        for (let x = 102; x < 1830; x += 65) bolt(x, y + 46, 10);
      }
      for (const x of [97, 1742]) {
        const post = rect(x, 58, 90, 943, gradient(x, 0, x + 90, 0, metal), ink, 6, 9);
        hatch(post, [x, 67, 94, 928], 7, 0.3, ink);
      }
      const rise = 731 - 99 * ease(t, 20.2, 22.25);
      for (let i = 0; i < 67; i++) {
        let y = rise + i * 6;
        if (y > 833) break;
        line(184, y, 1738, y, i % 8 < 2 ? light : blue, 6);
        for (let j = 0; j < 53; j++) {
          const x = 209 + j * 29;
          const d = Math.abs((j % 8) - 4) + Math.abs((i % 16) / 2 - 4);
          if (d < 3.6) line(x, y, x + 26, y, d < 1.4 ? red : paper, 6);
        }
      }
      const x = shuttleX(t);
      group(
        () => {
          const shuttle = path(
            'M-337 0 Q-208 -99 -149 -86 L167 -86 Q251 -72 337 0 Q211 94 165 85 L-147 85 Q-235 79 -337 0Z',
            gradient(0, -85, 0, 85, ['#7b3e19', '#ecb777', '#a25220']),
            ink,
            8,
          );
          hatch(shuttle, [-340, 36, 690, 57], 5, -0.51, ink, 2);
          rect(-205, -53, 410, 106, ink, ink, 4, 47);
          rect(-163, -42, 319, 85, red, ink, 3, 35);
          for (let i = 0; i < 62; i++)
            line(-137 + i * 4.5, -39, -144 + i * 4.5, 39, i % 4 ? light : red, 2.4);
          bolt(-251, 0);
          bolt(251, 0);
        },
        x,
        520,
      );
      for (let i = 0; i < 28; i++) {
        const u = 227 + i * 54;
        const shift = 18 * sin((t - 20.3) * 5.1);
        line(u, 233, u + shift, 522, '#fff4d9cc', 5);
        line(u + shift, 522, u, rise, '#d2a459ad', 4);
      }
    },
    0,
    0,
    1,
    0,
    spun * (1 - ease(t, 22.32, 23.7)),
  );
  const taut = ease(t, 21.76, 23.4);
  const limit = mix(shuttleX(t), 1940, taut);
  for (let i = -7; i < 8; i++) {
    const y = 540 + i * 6;
    const start = mix(750, -30, spun);
    const d =
      'M' +
      start +
      ' ' +
      y +
      ' C400 ' +
      (y - 102 * sin(t * 3) * (1 - taut)) +
      ' 678 ' +
      (y + 91 * (1 - taut)) +
      ' ' +
      limit +
      ' ' +
      y;
    trace(d, ramp(t, 18.9, 19.86), i === 0 ? red : blue, i === 0 ? 9 : 2.5);
  }
}
