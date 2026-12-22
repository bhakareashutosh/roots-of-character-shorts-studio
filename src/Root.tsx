import React from 'react';
import { Composition } from 'remotion';
import { ShortVideo } from './ShortVideo';
import type { ShortStoryboard } from './types';

const defaultStoryboard: ShortStoryboard = {
  title: 'Short Video Preview',
  slug: 'preview',
  fps: 30,
  width: 1080,
  height: 1920,
  durationSec: 5,
  theme: 'ancient-gold',
  hookText: 'READY FOR YOUR SCRIPT',
  hookDurationSec: 2.2,
  scenes: [],
  captions: [
    { word: 'READY', startSec: 0.2, endSec: 0.7 },
    { word: 'TO', startSec: 0.7, endSec: 1.0 },
    { word: 'CREATE', startSec: 1.0, endSec: 1.6, emphasis: true },
    { word: 'CINEMATIC', startSec: 1.8, endSec: 2.5, emphasis: true },
    { word: 'SHORTS', startSec: 2.5, endSec: 3.4 },
  ],
  sfx: [],
  particles: true,
  progressBar: true,
  vignette: true,
  captionChunkSize: 3,
};

export const RemotionRoot: React.FC = () => {
  return (
    <Composition
      id="ShortVideo"
      component={ShortVideo}
      durationInFrames={150}
      fps={30}
      width={1080}
      height={1920}
      defaultProps={defaultStoryboard}
      calculateMetadata={({ props }) => {
        const sb = props as unknown as ShortStoryboard;
        const fps = sb.fps ?? 30;
        const width = sb.width ?? 1080;
        const height = sb.height ?? 1920;

        let maxSec = sb.durationSec ?? 0;
        for (const s of sb.scenes ?? []) {
          if (s.endSec > maxSec) maxSec = s.endSec;
        }
        for (const c of sb.captions ?? []) {
          if (c.endSec + 0.35 > maxSec) maxSec = c.endSec + 0.35;
        }
        if (maxSec <= 0) maxSec = 5;

        return {
          fps,
          width,
          height,
          durationInFrames: Math.max(1, Math.ceil(maxSec * fps)),
        };
      }}
    />
  );
};
