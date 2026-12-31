import { writeFileSync } from 'node:fs';
import { once } from 'node:events';
import { film } from './ink.mjs';
import { night } from './night.mjs';
const [clip, ...frames] = process.argv.slice(2);
const draw = clip === 'performance' ? night : (await import('./opening.mjs')).opening;
if (frames.length) {
  for (const f of frames) {
    draw(+f, clip);
    writeFileSync('out/' + clip + f + '.jpg', film.toBuffer('image/jpeg', 94));
  }
} else {
  for (let f = 0; f < (clip === 'performance' ? 240 : 780); f++) {
    draw(f, clip);
    if (!process.stdout.write(film.data())) await once(process.stdout, 'drain');
  }
}
