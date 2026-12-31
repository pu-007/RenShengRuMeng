import {
  ctx,
  ink,
  red,
  blue,
  paper,
  grid,
  gutter,
  mono,
  serif,
  design,
  tau,
  sin,
  cos,
  mix,
  rand,
  ease,
  group,
  line,
  rect,
  oval,
  path,
  text,
  pointer,
  pen,
} from './press.mjs';

const jobs = [];
function rule(x, y, u, v, width, color) {
  jobs.push({
    x,
    y,
    u,
    v,
    draw(p) {
      if (p) line(x, y, mix(x, u, p), mix(y, v, p), color, width);
    },
  });
}
for (const y of [86, 956]) {
  rule(gutter, y, 1812, y, 5, ink);
  rule(1812, y + 13, gutter, y + 13, 2, ink);
}
for (const x of [539, 1463]) rule(x, 97, x, 273, 1.7, blue);
for (let i = 0; i < 7; i++) rule(135, 440 + i * grid, 493, 440 + i * grid, 1, '#92634188');
function type(s, x, y, size, color = ink, font = serif) {
  const unit = size * (font === mono ? 0.6 : 1);
  jobs.push({
    x,
    y: y - size * 0.4,
    u: x + s.length * unit,
    v: y - size * 0.4,
    draw(p) {
      const n = Math.floor(p * s.length);
      text(s.slice(0, n), x, y, size, color, 'left', font);
      if (p > 0 && p < 1) line(x + unit * n, y - size, x + unit * n, y + 4, red, 3);
    },
  });
}
type('手上功夫', 138, 349, 73, ink);
// Flow progressively shorter lines around the curved bow.
const manuscript = '把绳子缠在木杆上。左手按紧石头，右手来回拉弓。木屑越积越多，冒出一缕烟。';
// The heading and its paragraph clear the descending sleeve before the bow arrives.
const startOfCopy = jobs.length;
for (let i = 0; i * 9 < manuscript.length; i++) {
  type(manuscript.slice(i * 9, i * 9 + 9), 142, 432 + grid * i, 34, ink);
}
const endOfCopy = jobs.length;
function reflow(t) {
  let first = 0;
  for (let row = 0; first < manuscript.length; row++) {
    const y = 432 + grid * row;
    const tip = 414 + Math.abs(560 - y) ** 2 / 142;
    const right = mix(142 + 9 * 34, tip - 61, ease(t, 5.85, 6.46));
    let n = Math.min(Math.floor((right - 142) / 34), manuscript.length - first);
    if ('，。'.includes(manuscript[first + n])) n++;
    text(manuscript.slice(first, first + n), 142, y, 34, ink);
    first += n;
  }
}
type('手 稿', 1547, 237, 52, red);
type('2026', 1618, 309, 48, blue, mono);
for (const [x, y] of [
  [136, 121],
  [1742, 121],
  [144, 904],
  [1750, 904],
]) {
  jobs.push({
    x,
    y,
    u: x + 40,
    v: y + 40,
    draw(p) {
      if (!p) return;
      line(x, y + 20, x + 40 * p, y + 20, red, 2.5);
      line(x + 20, y, x + 20, y + 40 * p, red, 2.5);
      oval(x + 20, y + 20, p * 13, p * 13, null, red, 2);
    },
  });
}
const startOfCompass = jobs.length;
for (let i = 0; i < 6; i++) {
  const angle = (i * tau) / 6;
  const point = (p) => [960 + 368 * cos(angle + (p * tau) / 6), 536 + 368 * sin(angle + (p * tau) / 6)];
  const [x, y] = point(0),
    [u, v] = point(1);
  jobs.push({
    x,
    y,
    u,
    v,
    point,
    draw(p) {
      ctx.beginPath();
      ctx.arc(960, 536, 368, angle, angle + (p * tau) / 6);
      ctx.strokeStyle = blue;
      ctx.lineWidth = 2;
      ctx.stroke();
      for (let j = 0; j < 30 * p; j++) {
        const [a, b] = point(j / 30),
          k = j % 5 ? 0.018 : 0.065;
        line(a, b, a + (960 - a) * k, b + (536 - b) * k, blue, j % 5 ? 1.4 : 3);
      }
    },
  });
}
const keys = [0.63, 0.71, 0.81, 0.93, 1.04, 1.12, 1.21, 1.32, 1.41, 1.54];
export function swarm(t) {
  if (t < 0.6) {
    const p = ease(t, 0.11, 0.6);
    pointer(mix(1740, 513, p), mix(857, 515, p), red, 59);
  }
  if (t >= 0.6 && t < 2.74) {
    const resolve = ease(t, 2.18, 2.68);
    const n = keys.filter((k) => k <= t).length;
    group(
      () => {
        const w = 78;
        line(-462, 91, 479, 91, '#947249', 2);
        text('›', -484, 40, 138, red, 'left', mono);
        text('just build'.slice(0, n), -353, 40, 130, ink, 'left', mono);
        rect(-353 + w * n, -59, 10, 119, red);
        if (t >= 1.68) path('M517 -31 V9 H459 M480 -11 L459 9 L480 29', null, blue, 10);
        if (t < 2.18)
          pointer(
            mix(-447, 459, ease(t, 0.6, 1.87)),
            mix(-25, 9, ease(t, 0.6, 1.87)) + 63 * sin(ease(t, 0.6, 1.87) * Math.PI),
            red,
            59,
            0,
            (t - 2) * 4,
          );
      },
      960,
      540,
      1 - resolve,
      0,
      1 - resolve,
    );
  }
  if (t < 2 || t >= 8.63) return;
  const retreat = ease(t, 6.6, 8.4);
  const pens = [];
  jobs.forEach((job, i) => {
    const launch = 2.01 + (i % 7) * 0.054;
    // The six compass hands land together at local f96.
    const snap = i >= startOfCompass ? 96 / 30 : 3.04 + rand(i) * 0.6;
    const start = snap + design.snapFrames / 30;
    const end = start + 0.78 + rand(i + 604) * 0.73;
    const amount = ease(t, start, end);
    function at(time) {
      const p = ease(time, launch, snap),
        q = ease(time, start, end);
      if (q > 0 && job.point) return job.point(q);
      const a = i * 2.4 + time * 2;
      const radius = sin(Math.PI * p) * (145 + rand(i) * 217);
      return [
        mix(1419, job.x, p) + radius * cos(a) + (job.u - job.x) * q,
        mix(549, job.y, p) + radius * sin(a) + (job.v - job.y) * q,
      ];
    }
    const side = job.x < 960 ? -1 : 1;
    const drift = i >= startOfCompass ? 0 : retreat * side * 552;
    const copy = i >= startOfCopy && i < endOfCopy;
    const heading = i === startOfCopy - 1;
    if (!copy || t < 5.85) {
      const lift = heading ? -17 * ease(t, 5.6, 6.03) : 0;
      const fade = heading ? 1 - ease(t, 5.58, 6.02) : 1 - retreat;
      group(() => job.draw(amount), drift, lift, 1, 0, (i >= startOfCompass ? 0.7 : 1) * fade);
    } else if (i === startOfCopy) {
      group(() => reflow(t), drift, 0, 1, 0, 1 - retreat);
    }
    if (t >= launch && t < end + 0.46)
      pens.push(() => {
        const color = [blue, red, ink, blue, ink][i % 5];
        const pulse = (t - snap) * 3.6;
        group(
          () => {
            if (pulse >= 0 && pulse <= 1) rect(job.x - 6, job.y - 6, 12, 12, paper, color, 2);
            pen(at, t, color, 46 + (i % 4) * 3, pulse);
          },
          0,
          0,
          1,
          0,
          1 - ease(t, end + 0.15, end + 0.45),
        );
      });
  });
  if (t >= 4.96 && t < 7.55) {
    group(
      () => {
        const select = ease(t, 4.96, 5.54);
        rect(139, 402, 34 * select * 8, 39, '#148fac55');
        const proof = ease(t, 5.53, 6.02);
        const point = (p) => [138 + p * 300, 440 + 6 * sin(p * 5)];
        if (proof) line(138, 440, ...point(proof), red, 3);
        pointer(...(proof ? point(proof) : [139 + select * 272, 417]), red, 49);
        if (t > 5.9)
          group(
            () => {
              rect(454, 388, 60, 60, null, red, 5, 8);
              path('M464 416 L480 432 L503 401', null, red, 6);
            },
            0,
            0,
            1,
            0,
            ease(t, 5.9, 6.04),
          );
      },
      -retreat * 552,
      0,
      1,
      0,
      1 - retreat,
    );
  }
  pens.forEach((draw) => draw());
}
