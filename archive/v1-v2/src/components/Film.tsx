import React from 'react';
import {AbsoluteFill, getStaticFiles, OffthreadVideo, Sequence, staticFile} from 'remotion';
import {Singularity, white} from './Singularity';
import {ease} from '../transitions/motion';
export type Shot = {frame: number; copy: string[]};
export const serif = '"Noto Serif CJK SC",serif';
export const sans = '"Noto Sans CJK SC",sans-serif';
export const mono = '"JetBrains Mono", "Noto Sans Mono", monospace';
export const blue = '#6FD3E8';
export const ink = '#112632';
export const paper = 'linear-gradient(109deg,#dfcca9,#f8eed6 42%,#e0cba5 74%,#f6e9c8)';
export const night = 'radial-gradient(ellipse at 55% 38%,#234554,#0b1e29 55%,#040b12)';
export const pos = (left: number, top: number): React.CSSProperties => ({position: 'absolute', left, top});
export const range = (length: number) => Array.from({length}, (_, i) => i);
export const show = (frame: number, start: number, end: number, ramp = 12) =>
  ease(frame, start, start + ramp) * (1 - ease(frame, end - ramp, end));
export const Label: React.FC<
  React.PropsWithChildren<{x: number; y: number; size?: number; style?: React.CSSProperties}>
> = ({x, y, size = 32, style, children}) => (
  <div style={{...pos(x, y), fontSize: size, lineHeight: 1.3, whiteSpace: 'pre', ...style}}>{children}</div>
);
export const Dot: React.FC<{
  x: number;
  y: number;
  r?: number;
  dx?: number;
  dy?: number;
  opacity?: number;
}> = ({x, y, r = 8, dx = 0, dy = 0, opacity = 1}) => (
  <Singularity x={x} y={y} size={r / 1.3} intensity={opacity} trail={{x: x - dx, y: y - dy}} />
);

// Plates have local frame zero, including after a seek into the middle of a scene.
export const Plate: React.FC<React.PropsWithChildren<{file: string; from: number; frames: number}>> = ({
  file,
  from,
  frames,
  children,
}) => {
  const path = 'footage/' + file + '.mp4';
  const exists = getStaticFiles().some((asset) => asset.name === path && asset.sizeInBytes > 256);
  return (
    <Sequence from={from} durationInFrames={frames} name={file}>
      {exists ? (
        <OffthreadVideo
          src={staticFile(path)}
          muted
          style={{width: '100%', height: '100%', objectFit: 'contain'}}
        />
      ) : (
        children
      )}
    </Sequence>
  );
};

export const Grain: React.FC = () => (
  <AbsoluteFill
    style={{
      background:
        'radial-gradient(transparent 56%,#0309183d),repeating-linear-gradient(0deg,#fff1 0 1px,transparent 1px 4px)',
      opacity: 0.35,
    }}
  />
);
