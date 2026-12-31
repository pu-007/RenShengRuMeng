import { once } from 'node:events';
import { c, sheet } from '../year/desk.mjs';
import { january, fold } from './spring.mjs';
import { elementsPage } from './elements.mjs';
import { mathPage } from './math.mjs';

const [first, stop] = process.argv.slice(2).map(Number);
for (let f = first; f < stop; f++) {
  c.save();
  c.fillStyle = '#fff';
  c.fillRect(0, 0, 1920, 1080);
  c.lineJoin = c.lineCap = 'round';
  if (f < 480) await january(f);
  else if (f < 1725) await fold(f);
  else if (f < 6072) elementsPage(f - 5952);
  else mathPage(f - 7092);
  c.restore();
  if (!process.stdout.write(sheet.data())) await once(process.stdout, 'drain');
}
