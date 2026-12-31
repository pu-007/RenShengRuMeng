import React from 'react';
import {random} from 'remotion';
import {amber, white} from '../components/Singularity';
import {mix} from './motion';

export const left = 168;
export const span = 1120;
export const floors = [385, 576, 767];
const pane = 28;
const columns = span / pane;
const blue = '#6FD3E8';

// A static plate behind the three rows shared by the apartment facade and the chart.
const facade = (
  <g>
    <rect x="90" y="173" width="1280" height="1050" fill="url(#wall)" />
    <path d="M78 198H1380V171H78Z M130 171V142H350V171 M800 171V120H982V171" fill="#152733" />
    <path d="M228 150V30 M176 44L287 24 M164 75L307 48 M867 145V70 M831 75H902 M851 90H880" stroke="#111f29" strokeWidth="4" />
    <path d="M-40 60Q260 240 867 78T2050 42" stroke="#0a1720" strokeWidth="3" fill="none" />
    {floors.concat(938, 1129).map((y) => (
      <g key={y}>
        <rect x="95" y={y - 73} width="1270" height="134" fill="#07131c" />
        {Array.from({length: columns}, (_, i) => {
          const x = left + i * pane;
          const light = random('room-' + i + y);
          return (
            <g key={i}>
              <rect x={x} y={y - 56} width="23" height="112" fill={light > .81 ? 'url(#lamp)' : 'url(#glass)'} opacity={.52 + light * .48} />
              <path d={'M' + x + ' ' + (y - 20) + 'h23v3h-23z'} fill="#11202a" />
              {i % 5 === 4 && <rect x={x + 23} y={y - 83} width="6" height="184" fill="#1f323b" />}
            </g>
          );
        })}
        <path d={'M100 ' + (y + 51) + 'h1260v14H100Z'} fill="#20343e" />
        <path d={'M90 ' + (y + 65) + 'h1280v9H90Z'} fill="#0b161e" />
      </g>
    ))}
    <g fill="#09141c" transform="translate(266 385)">
      <circle cx="0" cy="-3" r="8" />
      <path d="M-9 54L-10 17Q-10 4 1 5L17 25H43V29H10L2 23V54Z M19 30H87V55H82V34H20Z M42 29L46 5H71L66 29Z" />
    </g>
  </g>
);

const skyline = Array.from({length: 32}, (_, i) => {
  const height = 250 + random('tower-' + i) * 590;
  return <rect key={i} x={i * 70 - 90} y={1080 - height} width={80 + random(i) * 80} height={height} fill="url(#tower)" />;
});

type WindowsProps = {flat: number; progress: number[]; ratios: number[]; pointX: number};

export const NightWindows: React.FC<WindowsProps> = ({flat, progress, ratios, pointX}) => {
  const zoom = mix(2.35, 1, flat);
  return (
    <svg width="1920" height="1080" style={{position: 'absolute'}}>
      <defs>
        <linearGradient id="glass" x2="1" y2="1">
          <stop stopColor="#416a77" /><stop offset="1" stopColor="#152f3d" />
        </linearGradient>
        <linearGradient id="lamp" x2="0" y2="1">
          <stop stopColor="#ffe7b4" /><stop offset="1" stopColor="#bd6a30" />
        </linearGradient>
        <linearGradient id="wall" x2="1" y2="0">
          <stop stopColor="#12222c" /><stop offset="1" stopColor="#365461" />
        </linearGradient>
        <pattern id="tower" width="18" height="31" patternUnits="userSpaceOnUse">
          <rect width="18" height="31" fill="#0f2631" /><rect width="7" height="12" fill="#234451" />
        </pattern>
        <pattern id="panes" width={pane} height="100" x={left} patternUnits="userSpaceOnUse">
          <rect width="23" height="100" fill="white" />
        </pattern>
        <mask id="windowMask"><rect width="1920" height="1080" fill="url(#panes)" /></mask>
      </defs>
      <g opacity={1 - flat * .88} transform={'translate(' + (-100 * flat) + ' 0)'}>{skyline}</g>
      <g transform={'translate(168 385) scale(' + zoom + ') translate(-168 -385)'}>
        <g opacity={1 - flat}>{facade}</g>
        {floors.map((y, index) => (
          <g key={y} mask="url(#windowMask)" opacity={flat * (.35 + .65 * progress[index])}>
            <rect x={left} y={y - 25} width={span} height="50" fill="#203944" />
            <rect x={left} y={y - 25} width={span * ratios[index] * progress[index]} height="50" fill={index === 0 ? amber : blue} />
          </g>
        ))}
      </g>
      <rect x={left} y="329" width={23 * zoom} height="112" fill={white} opacity={(1 - flat) * Math.max(0, 1 - Math.abs(pointX - left) / 90)} />
    </svg>
  );
};

// Replace the plate and this foreground mullion independently with Blender beauty and holdout passes.
export const Mullion: React.FC<{x: number}> = ({x}) => (
  <div style={{
    position: 'absolute', left: x, top: -100, bottom: -100, width: 55,
    background: 'linear-gradient(90deg,#040c12,#0c1821 75%,#3c4b4e)',
    boxShadow: '0 0 32px #020609', filter: 'blur(3px)',
  }} />
);
