import {
  c,
  shape,
  place,
  line,
  box,
  oval,
  hatch,
  fade,
  within,
  burst,
  ease,
  mix,
  tau,
  ink,
  red,
  blue,
  ochre,
  ivory,
} from './press.mjs';

function blossom(x, y, r, col) {
  place(x, y, r / 40, 0, () => {
    for (let j = 0; j < 5; j++)
      place(0, 0, 1, (tau * j) / 5, () => {
        oval(0, -24, 14, 20, col);
        line(0, -9, 0, -27, red, 2);
      });
    oval(0, 0, 8, 8, ochre, ink, 2);
  });
}
export function cup(t) {
  const tea = ease(t, 1.12, 2.75);
  shape('M-32 -148L37 -397L71 -388L-1 -132Z', red, ink, 6);
  line(42, -392, -18, -160, ivory, 5);
  oval(54, -391, 17, 5, ink);
  const glass = shape('M-172 -145Q0 -188 172 -145L130 225Q0 284 -130 225Z', '#fff9ea', ink, 7);
  within(glass, () => {
    const level = 248 - 347 * tea;
    shape('M-185 ' + level + 'q80 -26 175 0t200 0V260H-185Z', '#dfa76c', ink, 3);
    for (let i = 0; i < 34; i++) {
      const x = ((i * 91) % 219) - 110,
        y = 218 - 30 * Math.floor(i / 8) - x * x * 0.001;
      const drop = ease(t, 1.12 + i * 0.026, 1.55 + i * 0.026);
      oval(x, mix(-230, y, drop), 15, 15, ink);
      oval(x - 4, mix(-230, y, drop) - 5, 5, 3, ivory);
    }
    shape('M-180 -72Q0 -18 180 -72L160 62Q0 120 -160 62Z', red, ink, 4);
    shape('M-170 45Q-15 -8 136 58M-80 21L-29 -30M38 28L93 -31', null, ink, 7);
    for (const [x, y, r] of [
      [-80, 18, 25],
      [-29, -22, 29],
      [11, 30, 28],
      [85, -12, 31],
      [133, 43, 18],
    ])
      blossom(x, y, r, ivory);
    hatch(glass, 113, -160, 69, 420, ink, 5, -0.12, 2.4);
    hatch(glass, -170, -150, 30, 380, blue, 5, 0.1, 1.4);
    line(-117, -129, -87, 199, '#fff8dfb0', 15);
    line(-99, -126, -69, 203, ivory, 3);
  });
  const lid = box(-185, -178, 370, 50, '#fff7df', 22, ink, 6);
  hatch(lid, -185, -160, 370, 32, ink, 6, -0.45, 2);
  oval(0, -170, 178, 31, ivory, ink, 5);
  oval(0, -171, 151, 21, '#e8cd97', ink);
  oval(0, -170, 42, 10, ink);
  shape('M-20 -169L34 -369L66 -363L12 -169Z', red, null);
  line(43, -375, -10, -170, ivory, 5);
  for (let i = 0; i < 6; i++) {
    const jump = ease(t, 2.27 + i * 0.05, 3.54 + i * 0.05);
    const x = (i % 2 ? 1 : -1) * (164 + 105 * jump),
      y = -146 - (140 + i * 16) * Math.sin(jump * Math.PI);
    fade(Math.sin(jump * Math.PI), () => oval(x, y, 9, 15, i % 2 ? red : blue, ink));
  }
}
function reel(x, y, r, angle) {
  place(x, y, r / 100, angle, () => {
    oval(0, 0, 100, 100, ink);
    oval(0, 0, 94, 94, ivory);
    oval(0, 0, 88, 88, blue);
    oval(0, 0, 80, 80, '#dfca9d', ink);
    for (let j = 0; j < 6; j++)
      place(0, 0, 1, (j * tau) / 6, () => {
        oval(0, 51, 20, 20, ink);
        oval(-2, 51, 15, 15, ivory);
        line(19, 19, 42, 65, ink, 2);
        line(14, 20, 37, 67, ink, 2);
      });
    oval(0, 0, 22, 22, red, ink);
    oval(0, 0, 9, 9, ink);
  });
}
export function projector(t) {
  shape('M-98 172L-162 260H-120L-53 175H24L76 260H126L68 172Z', ink);
  const machine = box(-188, -75, 320, 266, blue, 26, ink, 9);
  hatch(machine, -182, -66, 317, 252, ink, 8, 0.65, 2);
  box(-156, -43, 226, 199, '#35757b', 13, ivory);
  for (let j = 0; j < 9; j++) line(-127, j * 13 - 12, -36, j * 13 - 12, ink, 6);
  oval(23, 32, 27, 27, red, ink, 6);
  oval(15, 27, 8, 8, ivory);
  box(92, 15, 110, 100, ink, 8);
  for (let i = 0; i < 6; i++) line(110 + 13 * i, 16, 110 + 13 * i, 110, ivory, 4);
  shape('M169 24L240 -10V139L169 106Z', ink, ink);
  oval(236, 64, 18, 77, red, ink, 6);
  oval(240, 64, 11, 63, ivory);
  line(-119, -152, -61, -58, ink, 31);
  line(66, -145, 10, -48, ink, 29);
  reel(-140, -166, 115, t * 1.5);
  reel(78, -149, 97, -t * 2.05);
  line(-144, -280, 60, -246, ink, 4);
}
// A paper swallow, split at the shoulder so that the near wing can beat independently.
export function swallow(x, y, scale, phase, color = blue) {
  place(x, y, scale, -0.21, () => {
    const wing = Math.cos(phase);
    for (const side of [-1, 1]) {
      c.save();
      c.scale(1, side * (0.61 + 0.35 * wing));
      const feather = shape('M-42 4Q-132 -70 -186 -168Q-33 -122 38 0Z', side === 1 ? ink : color);
      hatch(feather, -172, -142, 196, 142, ivory, 9, 0.9, 1.3);
      c.restore();
    }
    shape(
      'M-201 -44L-78 -16Q-3 -40 49 -22Q82 -49 105 -8L141 0L103 6Q73 26 33 24L-74 12L-201 47L-104 0Z',
      ink,
    );
    shape('M-66 5Q50 -12 86 8Q39 37 -66 5', '#fff0cf', null);
    oval(84, -14, 5, 5, ivory);
    oval(67, 9, 17, 10, red);
  });
}
export function film(t, x, y, w, scale) {
  place(x, y, scale, -0.075, () => {
    const strip = box(0, 0, w, 282, ink);
    within(strip, () => {
      const travel = t * 170;
      for (let j = -1; j < w / 33 + 1; j++) {
        const dx = j * 33 - (travel % 33);
        box(dx, 8, 17, 13, ivory, 2);
        box(dx, 261, 17, 13, ivory, 2);
      }
      for (let j = -1; j < w / 320 + 1; j++) {
        const dx = j * 320 - (travel % 320);
        const tile = box(dx + 4, 31, 306, 219, '#fff1cd', 6);
        within(tile, () => {
          oval(dx + 214, 112, 55, 55, red);
          swallow(dx + 166, 142, 0.68, t * 5 + 1.32 * (j + Math.floor(travel / 320)));
        });
      }
    });
  });
}
function joint(x, y, r) {
  oval(x, y, r, r, ink);
  oval(x, y, r * 0.81, r * 0.81, ivory);
  oval(x, y, r * 0.63, r * 0.63, blue);
  oval(x, y, r * 0.36, r * 0.36, ink);
  line(x - r * 0.21, y - r * 0.12, x + r * 0.21, y + r * 0.12, ivory, 4);
}
function shaft(x, y, ex, ey, r) {
  const length = Math.hypot(ex - x, ey - y);
  place(x, y, 1, Math.atan2(ey - y, ex - x), () => {
    const arm = box(0, -r, length, 2 * r, '#fff2d1', 14, ink, 6);
    hatch(arm, 0, 4, length, r, ink, 7, -0.4, 2);
    line(12, -r * 0.53, length - 10, -r * 0.53, blue, 6);
    for (let i = 0; i < 4; i++) line(length - 39 - i * 8, -r, length - 39 - i * 8, r, ink, 3);
  });
}
export function folding(t) {
  const reach = ease(t, 21.85, 23.73),
    fold = ease(t, 24.37, 26.21),
    release = ease(t, 26.3, 27.36);
  // Negative horizontal scale turns the sleeve over the crease.
  const flap = 1 - 1.92 * fold;
  const headAngle = 0.1 * reach - 0.18 * fold;
  burst(0, -205, 179, 315, 154, '#ac783e');
  box(-54, -164, 108, 117, blue, 7, ink, 5);
  for (let i = 0; i < 5; i++) line(-50, -155 + i * 14, 50, -155 + i * 14, ink, 6);
  const torso = shape(
    'M-194 176L-239 -39Q-230 -85 -90 -103Q0 -55 90 -103Q230 -85 239 -39L194 176Z',
    '#fff4db',
    ink,
    7,
  );
  hatch(torso, -224, -108, 90, 299, ink, 7, 0.36);
  hatch(torso, 141, -94, 97, 272, ink, 6, -0.4);
  shape('M-112 -59Q0 -4 112 -59L58 30H-58Z', blue);
  joint(0, -9, 20);
  place(0, -246 + 14 * reach - 11 * release, 1, headAngle, () => {
    box(-184, -26, 368, 95, blue, 25, ink, 6);
    const skull = box(-156, -102, 312, 217, '#fff3d6', 71, ink, 9);
    hatch(skull, -160, -95, 320, 55, ink, 6, 0.44, 1.8);
    hatch(skull, -150, 60, 293, 55, blue, 6, 0.6, 1.5);
    box(-140, -46, 280, 125, ink, 52);
    for (const side of [-1, 1]) {
      const eye = side * 64 + 24 * (1 - 2 * fold);
      oval(eye, 20, 26, 32, blue, ivory, 3);
      oval(eye + 1, 25, 14, 21, ivory);
      oval(eye + 7, 28, 9, 12, ink);
    }
    line(-41, -72, 41, -72, red, 8);
  });
  line(-457, 215, 469, 215, ink, 6);
  for (let i = 0; i < 9; i++) line(-453 + i * 8, 221 + i * 5, 442 - i * 7, 221 + i * 5, ochre, 1.5);
  const shirt = shape('M-220 62L-93 62Q-71 111 -14 62H115L115 214H-208Z', red, ink, 6);
  hatch(shirt, -210, 161, 334, 54, ink, 7, 0.65, 2);
  line(-210, 198, 114, 198, ivory, 4);
  blossom(-97, 135, 35, ivory);
  const tipX = 115 + 194 * flap,
    tipY = 116 - 138 * Math.sin(Math.PI * fold);
  c.save();
  c.translate(115, 62);
  c.transform(flap, (-138 * Math.sin(Math.PI * fold)) / 194, 0, 1, 0, 0);
  const sleeve = shape('M0 0L85 0L194 54L158 127L82 98L82 152H0', red, ink, 5);
  hatch(sleeve, 66, 26, 125, 132, ink, 8, -0.6);
  line(175, 51, 141, 117, ivory, 7);
  c.restore();
  for (const side of [-1, 1]) {
    const x = side < 0 ? -203 : mix(310, tipX, 1 - release),
      y = side < 0 ? 74 : tipY;
    const wx = x,
      wy = y - 97 * (1 - reach) - 100 * release - 48;
    const elbow = side * 313 + Math.min(0, x) * 0.38,
      bend = -15 - 105 * (1 - reach) - 90 * release;
    shaft(side * 196, -44, elbow, bend, 40);
    shaft(elbow, bend, wx, wy, 33);
    joint(side * 196, -44, 62);
    joint(elbow, bend, 49);
    for (const dir of [-1, 1]) {
      const gap = dir * (17 + 27 * (1 - reach + release));
      shaft(wx, wy, wx + gap, wy + 34, 10);
      shaft(wx + gap, wy + 34, wx + gap * 0.5, wy + 55, 9);
    }
    joint(wx, wy, 28);
  }
}
