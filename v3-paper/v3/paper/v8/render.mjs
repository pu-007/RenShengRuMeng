import { writeFileSync } from 'node:fs';
import { once } from 'node:events';
import { c, sheet, finish, box, turn } from './page.mjs';
import { sora, assignment, clock } from './feature.mjs';
import { player, prepare, begin } from './players.mjs';
import * as winter from './winter.mjs';
import * as spring from './spring.mjs';
import * as summer from './summer.mjs';
const pages = [
  [0, spring.shopping],
  [270, spring.january],
  [480, spring.tea],
  [720, spring.filmPage],
  [1008, spring.double],
  [1200, spring.queue],
  [1400, spring.graph],
  [1740, spring.bills],
  [1940, sora],
  [2280, assignment],
  [2600, summer.knob],
  [2760, summer.june],
  [2930, summer.lab],
  [3240, summer.kimi3],
  [3360, summer.poll],
  [3660, summer.julyWire],
  [3810, summer.anonymous],
  [3990, summer.drama],
  [4140, summer.ox],
  [4280, (t) => assignment(t, true)],
  [4500, summer.astra],
  [4650, summer.fluid],
  [4820, clock],
  [5180, summer.grok],
  [5260, (t) => sora(t, true)],
  [5406, winter.argon],
  [5588, winter.table],
  [6053, winter.octoberTurn],
  [6068, winter.prototype],
  [6248, winter.history],
  [6425, winter.physics],
  [6578, winter.jobs],
  [6728, winter.index],
  [6869, (t) => winter.index(t, true)],
  [7010, winter.progress],
  [7162, winter.arc],
];
function paint(f) {
  begin(f);
  c.save();
  c.lineJoin = c.lineCap = 'round';
  box(0, 0, 1920, 1080, '#fff');
  const [start, draw] = pages.findLast(([a]) => a <= f);
  draw(f - start);
  player(f);
  const end = pages.find(([a]) => a > f)?.[0];
  if (end && [270, 480, 720, 1200, 1740, 1940, 2280, 2600, 2760, 3240, 3810, 4500].includes(end))
    turn(f, end);
  if (f >= 5588 && f < 6068) {
    c.restore();
    return;
  }
  if (f >= 32) finish();
  else if (f > 0) {
    c.save();
    c.beginPath();
    c.rect(0, 1080 * (1 - f / 31), 1920, 1080);
    c.clip();
    finish();
    c.restore();
  }
  c.restore();
}
const [first, ...rest] = process.argv.slice(2);
if (first === 'proof' || (+first <= 6067 && +rest[0] > 6053)) await winter.loadOrbit();
if (first === 'proof') {
  const list = rest.map(Number);
  await prepare(Math.min(...list), Math.max(...list));
  for (const f of list) {
    paint(f);
    writeFileSync('out/v8/work/f' + f + '.jpg', sheet.toBuffer('image/jpeg', 94));
  }
} else {
  const end = Number(rest[0]);
  await prepare(+first, end);
  for (let f = +first; f < end; f++) {
    paint(f);
    if (!process.stdout.write(sheet.data())) await once(process.stdout, 'drain');
  }
}
