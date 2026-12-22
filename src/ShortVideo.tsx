import React from 'react';
import { AbsoluteFill, Audio, Sequence, staticFile, useVideoConfig } from 'remotion';
import { AtmosphericOverlay } from './components/AtmosphericOverlay';
import { BrandingBar } from './components/BrandingBar';
import { CaptionsOverlay } from './components/CaptionsOverlay';
import { ClosingCard } from './components/ClosingCard';
import { HookCard } from './components/HookCard';
import { SceneLayer } from './components/SceneLayer';
import type { ShortStoryboard } from './types';

const resolveMediaSrc = (pathStr: string): string => {
  if (pathStr.startsWith('http://') || pathStr.startsWith('https://')) {
    return pathStr;
  }
  return staticFile(pathStr);
};

export const ShortVideo: React.FC<ShortStoryboard> = (props) => {
  const { fps, durationInFrames } = useVideoConfig();
  const theme = props.theme ?? 'ancient-gold';
  const scenes = props.scenes ?? [];
  const captions = props.captions ?? [];
  const sfxList = props.sfx ?? [];

  return (
    <AbsoluteFill style={{ backgroundColor: '#050507' }}>
      {/* Visual scenes with exact narration-synced timing and smooth boundary transitions */}
      {scenes.map((scene, index) => {
        const isFirst = index === 0;
        const transitionSec = isFirst ? 0 : (scene.transitionDurationSec ?? 0.3);
        const transitionFrames = Math.round(transitionSec * fps);

        const rawStartFrame = Math.round(scene.startSec * fps);
        const rawEndFrame = Math.round(scene.endSec * fps);

        // Extend previous scene slightly underneath incoming transition so crossfades never flash black
        const nextScene = scenes[index + 1];
        const nextTransitionFrames = nextScene
          ? Math.round((nextScene.transitionDurationSec ?? 0.3) * fps)
          : 0;

        const from = Math.max(0, rawStartFrame);
        const end = index === scenes.length - 1
          ? Math.max(rawEndFrame, durationInFrames)
          : Math.min(durationInFrames, rawEndFrame + nextTransitionFrames);
        const sceneDuration = Math.max(1, end - from);

        return (
          <Sequence key={scene.id || `scene-${index}`} from={from} durationInFrames={sceneDuration}>
            <SceneLayer
              scene={scene}
              durationInFrames={sceneDuration}
              transitionFrames={Math.min(transitionFrames, Math.floor(sceneDuration / 2))}
              isFirst={isFirst}
              theme={theme}
            />
          </Sequence>
        );
      })}

      {/* Atmospheric vignette, layered parallax bokeh, grain, golden bloom, and progress bar */}
      <AtmosphericOverlay
        theme={theme}
        particles={props.particles ?? true}
        vignette={props.vignette ?? true}
        progressBar={props.progressBar ?? true}
        bloomAtSecs={props.bloomAtSecs ?? []}
      />

      {/* Persistent refined series/author branding */}
      {props.brandingText ? <BrandingBar text={props.brandingText} theme={theme} /> : null}

      {/* Optional scroll-stopping hook headline card */}
      {props.hookText ? (
        <HookCard
          text={props.hookText}
          durationInFrames={Math.round((props.hookDurationSec ?? 2.3) * fps)}
          theme={theme}
        />
      ) : null}

      {/* Optional closing tribute quote & author card */}
      {props.closingCard ? <ClosingCard config={props.closingCard} theme={theme} /> : null}

      {/* Viral word-highlighted karaoke captions strictly inside 9:16 safe zones */}
      <CaptionsOverlay
        captions={captions}
        theme={theme}
        chunkSize={props.captionChunkSize ?? 3}
      />

      {/* Voiceover track */}
      {props.voiceover ? (
        <Audio src={resolveMediaSrc(props.voiceover)} volume={props.voiceoverVolume ?? 1.0} />
      ) : null}

      {/* Background ambient score / drone with gentle fade-out at end */}
      {props.music ? (
        <Audio
          src={resolveMediaSrc(props.music)}
          loop
          volume={(f) => {
            const base = props.musicVolume ?? 0.22;
            const fadeOutFrames = Math.min(Math.round(fps * 1.2), Math.floor(durationInFrames / 3));
            const remaining = durationInFrames - f;
            if (remaining < fadeOutFrames) {
              return Math.max(0, base * (remaining / fadeOutFrames));
            }
            return base;
          }}
        />
      ) : null}

      {/* Frame-accurate cinematic SFX hits */}
      {sfxList.map((cue, idx) => {
        const atFrame = Math.max(0, Math.round(cue.atSec * fps));
        return (
          <Sequence key={`sfx-${idx}-${cue.atSec}`} from={atFrame}>
            <Audio src={resolveMediaSrc(cue.src)} volume={cue.volume ?? 0.52} />
          </Sequence>
        );
      })}
    </AbsoluteFill>
  );
};
