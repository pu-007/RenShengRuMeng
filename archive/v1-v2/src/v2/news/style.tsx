import React from 'react';
import {AbsoluteFill, random} from 'remotion';
import {blue, mono, serif, sans, pos, range} from '../../components/Film';
import {white, amber} from '../../components/Singularity';
import {ease} from '../../transitions/motion';

export {blue, mono, serif, sans, range, white, amber, ease};
export const soft = '#bed6d8';
// A small seeded tile keeps grain independent of render order and seek position.
const specks = range(1400)
  .map((i) => 'M' + Math.floor(random(i) * 150) + ' ' + Math.floor(random(i + 1400) * 150) + 'h1.4')
  .join('');
export function Texture({f}: {f: number}) {
  return (
    <svg width="1920" height="1080" style={pos(0, 0)}>
      <defs>
        <pattern
          id="specks"
          width="150"
          height="150"
          patternUnits="userSpaceOnUse"
          x={(Math.floor(f / 5) % 7) * 19}
          y={(Math.floor(f / 5) % 5) * 23}
        >
          <path d={specks} stroke="white" strokeWidth="1.4" opacity=".048" />
        </pattern>
      </defs>
      <rect width="1920" height="1080" fill="url(#specks)" />
    </svg>
  );
}
