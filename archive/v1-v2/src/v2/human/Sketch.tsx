import React from 'react';
import {range} from '../../components/Film';
import {amber, white} from '../../components/Singularity';
import {ease} from '../../transitions/motion';
import {Hand} from './Room';

const ink = '#12222b';
const stone = '#846141';

function Ruins({frame}: {frame: number}) {
  const trace = ease(frame, 4930, 5060);
  return (
    <g transform={'translate(' + -84 * ease(frame, 4740, 5100) + ' 0)'}>
      <circle cx="1350" cy="394" r="142" fill={white} />
      <path d="M0 675Q230 505 510 630T1000 591T1520 550T2200 493V920H0Z" fill="#7b6252" />
      <path d="M0 762L402 697L720 746L1300 685L2060 732V1080H0Z" fill={ink} />
      {[340, 565, 800, 1180, 1415, 1640].map((x, i) => {
        const top = [435, 590, 332, 350, 542, 466][i];
        return (
          <g transform={'translate(' + x + ' 0)'} key={x}>
            <path
              d={'M-54 715V' + top + 'l29 9 31 -27 48 13V715Z'}
              fill={ink}
              stroke={amber}
              strokeWidth="4"
            />
            <path
              d={'M-30 698V' + (top + 32) + 'm29 2V695m28 0V' + (top + 23)}
              stroke={stone}
              strokeWidth="10"
            />
            <path d="M-83 739V700H-67V668H67V700H83V739Z" fill={ink} stroke={stone} strokeWidth="5" />
            <path
              d="M-53 670V315H53V670M-77 315V283H77V315Z"
              fill="none"
              stroke={white}
              strokeWidth="4"
              strokeDasharray="13 8"
              opacity={trace * 0.75}
            />
          </g>
        );
      })}
      <path
        d="M286 287H1693M798 284Q992 110 1183 284M853 540C853 337 1127 337 1127 540"
        fill="none"
        stroke={white}
        strokeWidth="6"
        pathLength={1}
        strokeDasharray="1"
        strokeDashoffset={1 - trace}
      />
      {range(13).map((i) => (
        <path
          key={i}
          d="M-52 6L-36 -31H45L64 6Z"
          transform={
            'translate(' +
            (220 + i * 131) +
            ' ' +
            (739 + (i % 4) * 25) +
            ') rotate(' +
            (((i * 13) % 50) - 25) +
            ')'
          }
          fill={ink}
          stroke={stone}
          strokeWidth="3"
        />
      ))}
    </g>
  );
}

function Crossing({frame}: {frame: number}) {
  const stop = Math.min(frame, 5512);
  const zoom = 1 + 0.39 * ease(frame, 5630, 5850);
  const walk = ease(stop, 5130, 5512);
  const boat = 320 + 578 * ease(stop, 5100, 5540);
  const drift = ease(frame, 5100, 5370);
  return (
    <g transform={'translate(960 540) scale(' + zoom + ') translate(' + (-1090 + 130 * drift) + ' -540)'}>
      <circle cx="1170" cy="394" r="172" fill={white} />
      {range(11).map((i) => (
        <g key={i} transform={'translate(' + (i * 221 - 125) + ' ' + (408 + ((i * 73) % 134)) + ')'}>
          <path d="M0 220V0H201V220Z" fill="#8a6652" />
          <path d="M-32 -21Q-6 5 101 -52Q208 5 233 -21L213 9H-12Z" fill="#474049" />
          <path d="M15 47H186" stroke="#ffc184" strokeWidth="28" strokeDasharray="19 6" />
        </g>
      ))}
      <rect y="638" width="2450" height="500" fill="#38566a" />
      {range(45).map((i) => (
        <path
          key={i}
          d={
            'M' +
            (((i * 317) % 2170) + 16 * Math.sin(stop * 0.05 + i)) +
            ' ' +
            (((i * 173) % 370) + 650) +
            'h' +
            (((i * 11) % 152) + 27)
          }
          stroke={i % 3 ? white : amber}
          opacity=".37"
          strokeWidth="4"
        />
      ))}
      <path d="M-40 701Q960 176 1960 701L2410 725V830H1700Q960 246 220 830H-40Z" fill={ink} />
      {range(40).map((i) => {
        const x = i * 50;
        const y = 438 + (x - 960) ** 2 * 0.0002625;
        return <path key={i} d={'M' + x + ' ' + y + 'v-49'} stroke={ink} strokeWidth="10" />;
      })}
      <path d="M-40 659Q960 134 1960 659" stroke={ink} fill="none" strokeWidth="11" />
      <path
        d="M-40 704Q960 179 1960 704M225 830Q960 254 1695 830"
        stroke={amber}
        fill="none"
        strokeWidth="4"
      />
      <g transform={'translate(' + boat + ' 749)'}>
        <path d="M-225 -53Q-105 -3 215 -47L168 5H-182Z M-117 -30V-85Q-56 -138 92 -87V-30Z" fill={ink} />
        <path d="M-90 -74H61" stroke={amber} strokeWidth="21" strokeDasharray="28 9" />
      </g>
      {[480 + 480 * walk, 1390 - 249 * walk, 1660 - 120 * walk].map((x, i) => {
        const stride = Math.sin(stop * 0.16 + i) * 14;
        const y = 438 + (x - 960) ** 2 * 0.0002625;
        return (
          <g key={i} transform={'translate(' + x + ' ' + y + ')'} fill={ink}>
            <path
              d={'M-10 -39L' + (-10 - stride) + ' 0M10 -39L' + (10 + stride) + ' 0'}
              stroke={ink}
              strokeWidth="11"
            />
            <path d="M-28 -28L-12 -90H9L28 -28Z" />
            <circle cy="-100" r="15" />
            {i === 0 && (
              <g transform={'rotate(' + stride * 0.16 + ' 0 -84)'}>
                <path
                  d="M-86 -78Q0 -96 86 -78M-85 -78V-33M85 -78V-33"
                  fill="none"
                  stroke={ink}
                  strokeWidth="5"
                />
                <path d="M-111 -36H-59L-67 -11H-103ZM59 -36H111L103 -11H67Z" />
              </g>
            )}
          </g>
        );
      })}
    </g>
  );
}

export function Sketch({frame}: {frame: number}) {
  const touch = ease(frame, 5450, 5512) - ease(frame, 5545, 5620);
  return (
    <g>
      <rect width="1920" height="1080" fill="url(#sky)" />
      {frame < 5100 ? <Ruins frame={frame} /> : <Crossing frame={frame} />}
      <path d="M0 0H1920V138H0ZM0 793H1920V1080H0Z" fill="#07111e" />
      <path d="M120 832H1800" stroke="#6f8891" strokeWidth="5" />
      <circle cx={120 + 1680 * ease(frame, 4740, 5512)} cy="832" r="10" fill={amber} />
      {frame >= 5400 && (
        <g>
          <path
            d={frame < 5512 ? 'M165 685v60m26 -60v60' : 'M165 685l43 30 -43 30Z'}
            stroke={white}
            strokeWidth="12"
          />
          {touch > 0 && (
            <g transform={'translate(' + (-1260 + 566 * touch) + ' 318) scale(.8)'}>
              <Hand press={touch} />
            </g>
          )}
        </g>
      )}
    </g>
  );
}
