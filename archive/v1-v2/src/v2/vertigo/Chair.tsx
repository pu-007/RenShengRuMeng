import React from 'react';
import {AbsoluteFill, interpolate, useCurrentFrame} from 'remotion';
import {blue, Grain} from '../../components/Film';
import {amber, white} from '../../components/Singularity';
import {clamp, ease} from '../../transitions/motion';

// The chair takes the weight on frame 2190 of the old cut.
const contact = 2190 - 2160;

export function Chair() {
  const f = useCurrentFrame();
  const slide = interpolate(f, [0, 7, 18, contact, 34, 42], [78, 78, 60, 0, -4, 0], clamp);
  const drop = ease(f, 1, contact);
  const settle = ease(f, contact, 53);
  const compression = interpolate(f, [0, contact, 34, 40, 48], [0, 0, 9, -2, 0], clamp);
  const travel = ease(f, 0, 110);
  return (
    <AbsoluteFill style={{background: '#05090d'}}>
      {/* Match the desk, chair and phosphor in human/Room.tsx at 5ff309e, f0. */}
      <svg width="1920" height="1080" fill="#06111b">
        <defs>
          <radialGradient id="screenHalo">
            <stop stopColor={blue} stopOpacity=".7" />
            <stop offset="1" stopColor={blue} stopOpacity="0" />
          </radialGradient>
          <linearGradient id="seatEdge">
            <stop stopColor="#122433" />
            <stop offset=".6" stopColor="#4e5f63" />
            <stop offset="1" stopColor="#172128" />
          </linearGradient>
          <linearGradient id="monitorGlass" x2=".8" y2="1">
            <stop stopColor="#163748" />
            <stop offset="1" stopColor="#0c1622" />
          </linearGradient>
          <linearGradient id="outline">
            <stop stopColor="#142735" />
            <stop offset="1" stopColor={blue} />
          </linearGradient>
        </defs>
        <path d="M1436 473V577H1349V587H1567V577H1482V473Z" />
        <path d="M1232 260L1670 222V543L1232 512Z" stroke="#78bec9" strokeWidth="2" />
        <ellipse cx="1439" cy="381" rx="452" ry="390" fill="url(#screenHalo)" />
        <path d="M1240 269L1661 232V530L1240 503Z" fill="url(#monitorGlass)" />
        <path
          d="M1275 287L1612 265M1275 329L1565 317M1308 362L1508 356"
          stroke={blue}
          strokeWidth="3"
          opacity=".58"
          strokeDasharray={130 + 220 * travel + ' 400'}
        />
        <g transform={'translate(' + -176 * (1 - travel) + ' 0)'}>
          <circle cx="1589" cy="451" r="38" stroke={amber} fill="none" opacity=".6" />
          <circle cx="1589" cy="451" r="14" fill={white} />
        </g>
        <path d="M1160 587H1720M1672 584V786" stroke="#54707a" strokeWidth="4" />
        <g transform={'translate(' + slide + ' 0)'}>
          <path d="M190 654L182 992H209L230 656M415 654L441 992H468L459 644M232 671L265 932H291L276 677M354 671L380 932H404L402 651" />
          <g transform={'translate(0 ' + compression + ')'}>
            <path
              d="M187 641L130 375Q129 312 193 307L335 302Q372 301 376 344L407 639H379L356 464L336 468L356 638H332L311 471L266 474L286 638H264L242 475H182L213 641Z"
              stroke="#4c6670"
              strokeWidth="3"
            />
            <rect
              x="174"
              y="635"
              width="302"
              height="25"
              rx="12"
              transform="rotate(-2 325 647)"
              fill="url(#seatEdge)"
            />
          </g>
        </g>
        {/* An anonymous silhouette settles before dissolving into the empty match shot. */}
        <g
          opacity={1 - ease(f, 60, 106)}
          stroke="url(#outline)"
          strokeWidth="4"
          fill="#0b1924"
          strokeLinejoin="round"
        >
          <path
            d={
              'M' +
              (622 - 280 * drop) +
              ' ' +
              (392 + 200 * drop + compression) +
              ' Q525 530 625 570 Q680 581 670 644 L640 935 L712 974 Q736 992 701 995 H566 L553 946 L558 680 L' +
              (591 - 284 * drop) +
              ' ' +
              (454 + 179 * drop + compression) +
              'Z'
            }
          />
          <g
            transform={
              'translate(' +
              (622 - 280 * drop) +
              ' ' +
              (448 + 187 * drop + compression) +
              ') rotate(' +
              (23 - 34 * drop + 14 * settle) +
              ')'
            }
          >
            <path d="M-74-8 Q-102-39-68-149 L-69-260 Q-58-338-9-351 L33-344 Q84-330 97-229 L74-80 L96-30 Q50 7-74-8Z" />
            <g transform={'rotate(' + (8 + 29 * settle) + ' 24 -328)'}>
              <path d="M-18-323L-19-371 Q-70-460 12-480 Q99-492 99-404 L115-376 L98-370 Q99-321 57-329 L52-304" />
            </g>
            <path
              d="M58-275 L97-144 L219-103 L250-81 L235-71 L208-81 L58-94 Q27-100 25-132 L-1-240"
              transform={'rotate(' + (26 * settle - 12 * drop) + ' 42 -270)'}
            />
          </g>
        </g>
      </svg>
      <Grain />
      <AbsoluteFill
        style={{
          background:
            'linear-gradient(0deg,#020714f8,transparent 32%),radial-gradient(ellipse at center,transparent 55%,#030b1b59)',
        }}
      />
    </AbsoluteFill>
  );
}
