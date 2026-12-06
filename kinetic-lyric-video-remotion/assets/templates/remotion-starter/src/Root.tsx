import React from 'react';
import {Composition} from 'remotion';
import {Main, MainProps, Timeline} from './Main';
import timelineJson from './timeline.json';

const timeline = timelineJson as Timeline;
const FPS = timeline.fps ?? 30;

export const Root: React.FC = () => {
  return (
    <Composition
      id="Main"
      component={Main}
      width={1080}
      height={1920}
      fps={FPS}
      durationInFrames={Math.max(1, Math.ceil(timeline.durationSec * FPS))}
      defaultProps={{timeline} as MainProps}
    />
  );
};
