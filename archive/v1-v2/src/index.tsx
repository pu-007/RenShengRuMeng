import React from 'react';
import {Composition, registerRoot, useCurrentFrame} from 'remotion';
import {FullYear, yearFrames} from './v2/news/FullYear';
import {Chair} from './v2/vertigo/Chair';
import {Room} from './v2/human/Room';

const format = {fps: 30, width: 1920, height: 1080};
const Study = () => <Room frame={useCurrentFrame()} />;
const Archive = () => (
  <>
    <Composition {...format} id="NewsYear" component={FullYear} durationInFrames={yearFrames} />
    <Composition {...format} id="Chair" component={Chair} durationInFrames={240} />
    <Composition {...format} id="Room" component={Study} durationInFrames={3600} />
  </>
);
registerRoot(Archive);
