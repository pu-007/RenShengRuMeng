import { writeFileSync } from 'node:fs';
import { once } from 'node:events';
import {
  c,
  sheet,
  box,
  ease,
  fade,
  mouse,
  dial,
  place,
  within,
  film,
  finish,
} from '../v8/page.mjs';
import { player, prepare, begin } from '../v8/players.mjs';
import * as spring from '../v8/spring.mjs';
import * as summer from '../v8/summer.mjs';
import { sora, assignment } from '../v8/feature.mjs';
import * as pace from './pace.mjs';
import { names } from './names.mjs';

// Only plates adjacent to an edit are reprinted. The third field describes
// the incoming edge, timed to the existing paper track's 15 frame swish.
const pages = [
  [0, spring.shopping],
  [270, spring.january, 'right'],
  [480, spring.tea, 'left'],
  [720, spring.filmPage, 'down'],
  [1008, spring.double],
  [1200, spring.queue, 'right'],
  [1400, spring.graph],
  [1740, spring.bills, 'up'],
  [1940, sora, 'left'],
  [2280, pace.assignment, 'up'],
  [2600, summer.knob, 'lens'],
  [2760, summer.june, 'down'],
  [2930, pace.lab],
  [3240, summer.kimi3, 'right'],
  [3360, pace.poll],
  [3660, pace.julyWire],
  [3810, (t) => summer.anonymous(Math.max(17, t)), 'reel'],
  [3990, summer.drama],
  [4280, (t) => assignment(t, true)],
  [4500, summer.astra, 'up'],
  [5406, names],
];
function print(f) {
  begin(f);
  const [start, draw] = pages.findLast(([a]) => a <= f);
  box(0, 0, 1920, 1080, '#fff');
  draw(f - start);
  player(f);
}
// An independent item belongs to one date throughout the turn. Pull its
// whole plate a short distance against the stop. Change all the text on
// the impact, leaving only the shared object moving across the splice.
function register(f, end, kind) {
  if (kind === 'reel') return print(f);
  const u = ease(f, end - 15, end);
  const vertical = kind === 'up' || kind === 'down';
  const dir = kind === 'ticket' || kind === 'down' ? 1 : -1;
  const progress = Math.sin(Math.PI * u);
  const shift = dir * progress * (vertical ? 6 : 10);
  c.save();
  c.translate(vertical ? 0 : shift, vertical ? shift : 0);
  print(f);
  c.restore();
  const width = 57;
  c.save();
  if (vertical) {
    c.translate(1920, 0);
    c.rotate(Math.PI / 2);
  }
  if (dir < 0) {
    c.translate(vertical ? 1080 : 1920, 0);
    c.scale(-1, 1);
  }
  const grad = c.createLinearGradient(0, 0, width, 0);
  grad.addColorStop(0, '#78512d');
  grad.addColorStop(0.7, '#f0dbae');
  grad.addColorStop(1, '#fff7da00');
  fade(progress, () => box(0, 0, width, 1920, grad));
  c.restore();
  const x = vertical ? 1829 : dir < 0 ? 1828 : 25;
  const y = vertical ? (dir < 0 ? 808 : 198) : end === 1200 ? 739 : 534;
  fade(progress, () =>
    mouse(x + (vertical ? 0 : shift), y + (vertical ? shift : 0), 'background', f, 88),
  );
}
function bridge(f, end, kind) {
  if (kind !== 'lens') return register(f, end, kind);
  // Keep the masthead and credit on the same plate until the dial takes over.
  const u = ease(f, end - 15, end);
  print(f);
  const x = 268 + 199 * u;
  const y = 596 - 35 * u;
  fade(ease(u, 0, 0.3), () => place(x, y, 1, 0, () => dial(0, 0, 62 + 22 * u, 0)));
  fade(1 - ease(u, 0.85, 1), () => mouse(x + 63, y, 'background', f, 93));
}
function paint(f) {
  c.save();
  c.lineJoin = c.lineCap = 'round';
  box(0, 0, 1920, 1080, '#fff');
  const next = pages.find(([a]) => a > f);
  if (next && next[2] && f > next[0] - 15) bridge(f, next[0], next[2]);
  else print(f);
  if (f >= 3795 && f < 3834) {
    const u = ease(f, 3795, 3834);
    const left = 1041 + 900 * u;
    const top = 619 - 21 * u;
    within(box(left, top - 87, 787, 347, null), () =>
      film((f - 3660) / 30, left - 41, top, 1465, 0.77),
    );
  }
  finish();
  c.restore();
}
const [start, ...args] = process.argv.slice(2);
const proof = start === 'proof';
const frames = proof
  ? args.map(Number)
  : Array.from({ length: Number(args[0]) - Number(start) }, (_, i) => i + Number(start));
await prepare(Math.min(...frames), Math.max(...frames) + 15);
for (const f of frames) {
  paint(f);
  if (proof) writeFileSync('out/v9/work/f' + f + '.jpg', sheet.toBuffer('image/jpeg', 95));
  else if (!process.stdout.write(sheet.data())) await once(process.stdout, 'drain');
}
