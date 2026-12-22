import React from 'react';
import {
  AbsoluteFill,
  Easing,
  Img,
  OffthreadVideo,
  interpolate,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';
import type { SceneItem, ThemePreset } from '../types';

interface SceneLayerProps {
  scene: SceneItem;
  durationInFrames: number;
  transitionFrames: number;
  isFirst: boolean;
  theme: ThemePreset;
}

const THEME_FILTERS: Record<ThemePreset, string> = {
  'ancient-gold': 'contrast(1.08) saturate(1.1) sepia(0.14)',
  'hormozi-pop': 'contrast(1.1) saturate(1.18)',
  'crimson-myth': 'contrast(1.16) saturate(0.92) brightness(0.94)',
  'clean-doc': 'contrast(1.04) saturate(1.02)',
};

export const SceneLayer: React.FC<SceneLayerProps> = ({
  scene,
  durationInFrames,
  transitionFrames,
  isFirst,
  theme,
}) => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();

  const progress = interpolate(frame, [0, Math.max(1, durationInFrames - 1)], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  const motion = scene.motion ?? 'zoom-in';

  const isVideo = scene.mediaType === 'video';
  let scale = isVideo ? 1.02 : 1.08;
  let tx = 0;
  let ty = 0;

  if (isVideo) {
    // Let Gemini Omni Flash's real camera motion lead; add only whisper-subtle cinema drift
    scale = interpolate(progress, [0, 1], [1.0, 1.04]);
  } else switch (motion) {
    case 'zoom-in':
      scale = interpolate(progress, [0, 1], [1.03, 1.18]);
      break;
    case 'zoom-out':
      scale = interpolate(progress, [0, 1], [1.18, 1.03]);
      break;
    case 'pan-left':
      scale = 1.16;
      tx = interpolate(progress, [0, 1], [48, -48]);
      break;
    case 'pan-right':
      scale = 1.16;
      tx = interpolate(progress, [0, 1], [-48, 48]);
      break;
    case 'pan-up':
      scale = 1.16;
      ty = interpolate(progress, [0, 1], [54, -54]);
      break;
    case 'pan-down':
      scale = 1.16;
      ty = interpolate(progress, [0, 1], [-54, 54]);
      break;
    case 'drift-zoom':
    default:
      scale = interpolate(progress, [0, 1], [1.05, 1.17]);
      tx = Math.sin(progress * Math.PI) * 24;
      ty = Math.cos(progress * Math.PI) * 14;
      break;
  }

  // Entry transition
  const transition = isFirst ? 'cut' : (scene.transition ?? 'crossfade');
  const tf = Math.max(1, transitionFrames);

  let opacity = 1;
  let extraScale = 1;
  let clipPath: string | undefined = undefined;
  let flashOpacity = 0;

  if (!isFirst && frame < tf) {
    const tProg = interpolate(frame, [0, tf], [0, 1], {
      extrapolateLeft: 'clamp',
      extrapolateRight: 'clamp',
      easing: Easing.out(Easing.cubic),
    });

    if (transition === 'crossfade') {
      opacity = tProg;
    } else if (transition === 'zoom-punch') {
      opacity = interpolate(tProg, [0, 0.5], [0, 1], { extrapolateRight: 'clamp' });
      extraScale = interpolate(tProg, [0, 1], [1.22, 1.0]);
    } else if (transition === 'wipe-left') {
      const pct = (1 - tProg) * 100;
      clipPath = `inset(0 0 0 ${pct.toFixed(2)}%)`;
    } else if (transition === 'flash') {
      opacity = interpolate(tProg, [0, 0.35], [0, 1], { extrapolateRight: 'clamp' });
      flashOpacity = interpolate(tProg, [0, 0.25, 1], [0.85, 0.55, 0], {
        extrapolateLeft: 'clamp',
        extrapolateRight: 'clamp',
      });
    }
  }

  const src = scene.media.startsWith('http://') || scene.media.startsWith('https://')
    ? scene.media
    : staticFile(scene.media);

  const mediaStyle: React.CSSProperties = {
    width,
    height,
    objectFit: 'cover',
    transform: `scale(${(scale * extraScale).toFixed(4)}) translate(${tx.toFixed(2)}px, ${ty.toFixed(2)}px)`,
    filter: THEME_FILTERS[theme],
    willChange: 'transform',
  };

  return (
    <AbsoluteFill style={{ opacity, clipPath, backgroundColor: '#09090b', overflow: 'hidden' }}>
      {scene.mediaType === 'video' ? (
        <OffthreadVideo src={src} style={mediaStyle} muted />
      ) : (
        <Img src={src} style={mediaStyle} />
      )}

      {/* Optional top era/location tag inside top safe zone */}
      {scene.eraTag ? (
        <div
          style={{
            position: 'absolute',
            top: 235,
            left: 72,
            padding: '10px 22px',
            borderRadius: 999,
            background: 'rgba(10, 10, 14, 0.62)',
            border: '1px solid rgba(245, 196, 81, 0.48)',
            color: '#F8E7B9',
            fontFamily: 'Georgia, Cambria, serif',
            fontSize: 28,
            letterSpacing: 3,
            fontWeight: 700,
            textTransform: 'uppercase',
            boxShadow: '0 8px 24px rgba(0,0,0,0.45)',
            opacity: interpolate(frame, [0, 10, Math.max(12, durationInFrames - 10), durationInFrames], [0, 1, 1, 0], {
              extrapolateLeft: 'clamp',
              extrapolateRight: 'clamp',
            }),
          }}
        >
          {scene.eraTag}
        </div>
      ) : null}

      {/* Flash overlay for dramatic cuts */}
      {flashOpacity > 0.01 ? (
        <AbsoluteFill
          style={{
            backgroundColor: theme === 'ancient-gold' ? '#FFE9B0' : '#FFFFFF',
            opacity: flashOpacity,
            pointerEvents: 'none',
          }}
        />
      ) : null}
    </AbsoluteFill>
  );
};
