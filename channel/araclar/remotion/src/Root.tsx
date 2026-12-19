import React from 'react';
import { Composition } from 'remotion';
import { Video } from './Video';
import plan from './plan.json';
export const Root: React.FC = () => (
  <Composition id="Kiyaslama" component={Video} width={1080} height={1920} fps={plan.fps}
    durationInFrames={Math.round(plan.duration * plan.fps)} />
);
