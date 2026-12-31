import { loadImage } from '@napi-rs/canvas';
import { once } from 'node:events';
import { writeFileSync } from 'node:fs';
import { sheet, c, box, finish, within, fade, ease, place, blue } from '../v8/page.mjs';
import { begin, prepare, player } from '../v8/players.mjs';
import { breath } from './sky.mjs';
import { sora, filmPage } from './film.mjs';
import { fold, ribbon, mapEnd, links, relay } from './turns.mjs';
import { swarm } from './swarm.mjs';
import * as spring from '../v8/spring.mjs';
import * as summer from '../v8/summer.mjs';
import * as winter from '../v8/winter.mjs';
import * as pace from '../v9/pace.mjs';
import { assignment } from '../v8/feature.mjs';
import { names } from '../v9/names.mjs';

const pages = [
  [270, spring.january],
  [480, spring.tea],
  [720, filmPage],
  [1200, spring.queue],
  [1400, spring.graph],
  [1740, spring.bills],
  [1940, sora],
  [2280, pace.assignment],
  [2600, summer.knob],
  [2760, summer.june],
  [2930, pace.lab],
  [3240, summer.kimi3],
  [3360, pace.poll],
  [3660, pace.julyWire],
  [3810, (t) => summer.anonymous(Math.max(17, t))],
  [3990, summer.drama],
  [4140, summer.ox],
  [4280, (t) => assignment(t, true)],
  [4500, summer.astra],
  [5180, summer.grok],
  [5260, (t) => sora(t, true)],
  [5406, names],
  [5766, (t) => breath(t - 42)],
  [6053, mapEnd],
  [6068, winter.prototype],
  [6248, winter.history],
  [6425, winter.physics],
  [6578, winter.jobs],
];
function layer(f) {
  const [at, draw] = pages.findLast(([start]) => start <= f);
  if (f >= 1008 && f < 1234) fold(f);
  else if (at === 6578) {
    within(box(0, 0, 1920, 898, null), () => draw(f - at));
    within(box(0, 900, 1920, 180, null), () => draw(50));
  } else draw(f - at);
  if (f >= 3795 && f < 3838) ribbon(f);
  if (f >= 360 && f < 440)
    within(box(87, 605, 1750, 135, null), () => swarm('press', f - 360, [1639, 663], [130, 680]));
  if (f >= 1400 && f < 1480)
    within(box(272, 360, 1153, 470, null), () => swarm('graph', f - 1400, [365, 809], [866, 496]));
  if (f >= 2280 && f < 2360)
    within(box(101, 494, 1704, 185, null), () => swarm('rollers', f - 2280, [268, 620], [716, 596]));
  if (f >= 6252 && f < 6332)
    within(box(572, 403, 1192, 450, null), () => swarm('gate', f - 6252, [687, 676], [1212, 614]));
  if (f >= 5388 && f < 5420) {
    const spin = ease(f, 5388, 5411);
    const x = 404 + 17 * spin,
      y = 506 + 111 * spin;
    fade(Math.sin(spin * Math.PI) * 0.66, () =>
      place(x, y, 1, -0.065 * spin, () => {
        const r = 89 + 125 * spin;
        c.beginPath();
        c.roundRect(-r, -r, r * 2, r * 2, Math.max(3, r * (1 - spin)));
        c.strokeStyle = blue;
        c.lineWidth = 6;
        c.stroke();
      }),
    );
  }
  if (f >= 1200 && f < 1234) {
    const distance = 1004 * ease(f, 1171, 1234);
    within(box(960 - distance, 190, 2 * distance, 706, null), () => player(f));
  } else player(f);
}
function bend(f) {
  const match = links.find(([edge, pre, post]) => f >= edge - pre && f < edge + post);
  if (!match) {
    layer(f);
    return;
  }
  const [edge, pre, post, kind, a, b] = match;
  const u = ease(f, edge - pre, edge + post);
  const v = f < edge ? u : u - 1;
  // Paper accelerates out of and coasts into the same track. Header and
  // source are always cut as one plate; only the motif crosses the splice.
  const dx = (b[0] - a[0]) * 0.065 * v,
    dy = (b[1] - a[1]) * 0.1 * v;
  const angle = kind === 'dial' || kind === 'sun' ? -0.054 * v : 0;
  if (kind === 'mail' && f < edge) {
    layer(f);
    relay(f);
    return;
  }
  place(960 + dx, 540 + dy, 1 - 0.026 * Math.abs(v), angle, () => {
    c.translate(-960, -540);
    layer(f);
  });
  relay(f);
}
async function paint(f) {
  begin(f);
  c.save();
  c.lineCap = c.lineJoin = 'round';
  box(0, 0, 1920, 1080, '#fff');
  if (f >= 5841 && f < 5948) {
    c.drawImage(await loadImage('out/v10/work/plate-' + f + '.png'), 0, 0);
  } else {
    bend(f);
    if (f >= 6053 && f < 6068) {
      c.restore();
      return;
    }
    finish();
  }
  c.restore();
}
const [first, ...args] = process.argv.slice(2);
const still = first === 'proof';
const frames = still
  ? args.map(Number)
  : Array.from({ length: +args[0] - Number(first) }, (_, i) => i + Number(first));
await prepare(Math.min(...frames), Math.max(...frames) + 1);
for (const f of frames) {
  await paint(f);
  if (still) writeFileSync('out/v10/work/f' + f + '.jpg', sheet.toBuffer('image/jpeg', 94));
  else if (!process.stdout.write(sheet.data())) await once(process.stdout, 'drain');
}
