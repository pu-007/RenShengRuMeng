import React from 'react';

export const amber = '#FFB347';
export const white = '#FFF4D6';

type Point = {x: number; y: number};
type Props = Point & {size?: number; intensity?: number; color?: string; trail?: Point};

export const Singularity: React.FC<Props> = ({x, y, trail, color = amber, size = 14, intensity = 1}) => {
  const dx = x - (trail?.x ?? x);
  const dy = y - (trail?.y ?? y);
  const length = Math.hypot(dx, dy);
  return (
    <div style={{position: 'absolute', left: x, top: y, opacity: intensity}}>
      <div style={{
        position: 'absolute', right: 0, width: length, top: -1, height: 2,
        transformOrigin: 'right center', transform: 'rotate(' + Math.atan2(dy, dx) + 'rad)',
        background: 'linear-gradient(90deg, transparent,' + color + ')',
      }} />
      <div style={{
        position: 'absolute', boxSizing:'border-box', width: size * 2.6, height: size * 2.6, borderRadius: '50%',
        transform: 'translate(-50%, -50%)', border: '1.6px solid ' + color,
        boxShadow: '0 0 30px ' + color + '88, inset 0 0 13px ' + color + '77',
      }} />
      <div style={{
        position: 'absolute', width: size, height: size, borderRadius: '50%',
        transform: 'translate(-50%, -50%)', background: white,
        boxShadow: '0 0 9px ' + white + ', 0 0 28px ' + color + ', 0 0 64px 12px ' + color + '66',
      }} />
    </div>
  );
};
