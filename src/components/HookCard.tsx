import React from 'react';
import { AbsoluteFill, Easing, interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';
import type { ThemePreset } from '../types';

interface HookCardProps {
  text: string;
  durationInFrames: number;
  theme: ThemePreset;
}

export const HookCard: React.FC<HookCardProps> = ({ text, durationInFrames, theme }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  if (frame > durationInFrames) return null;

  const enter = spring({
    frame,
    fps,
    config: { damping: 16, stiffness: 120, mass: 0.75 },
  });

  const enterOpacity = interpolate(frame, [0, 18], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
    easing: Easing.out(Easing.cubic),
  });

  const exitOpacity = interpolate(
    frame,
    [Math.max(1, durationInFrames - 22), durationInFrames],
    [1, 0],
    { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.in(Easing.cubic) }
  );

  const lineWidth = interpolate(frame, [6, 30], [0, 320], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
    easing: Easing.out(Easing.cubic),
  });

  const accent =
    theme === 'crimson-myth'
      ? '#FF5E52'
      : theme === 'hormozi-pop'
        ? '#FFE600'
        : theme === 'clean-doc'
          ? '#60A5FA'
          : '#F5C451';

  // Sleek, unboxed cinema opening title floating gracefully over twilight sky
  return (
    <AbsoluteFill
      style={{
        justifyContent: 'flex-start',
        alignItems: 'center',
        paddingTop: 285,
        paddingLeft: 80,
        paddingRight: 80,
        opacity: enterOpacity * exitOpacity,
        pointerEvents: 'none',
      }}
    >
      <div
        style={{
          transform: `translateY(${((1 - enter) * 20).toFixed(1)}px) scale(${(0.96 + 0.04 * enter).toFixed(4)})`,
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          gap: 16,
          maxWidth: 900,
          textAlign: 'center',
        }}
      >
        <div
          style={{
            width: lineWidth,
            height: 2,
            borderRadius: 99,
            background: `linear-gradient(90deg, transparent, ${accent}, transparent)`,
            boxShadow: `0 0 12px ${accent}`,
          }}
        />
        <div
          style={{
            fontFamily:
              theme === 'ancient-gold'
                ? 'Georgia, Cambria, "Times New Roman", serif'
                : 'Impact, "Arial Black", sans-serif',
            fontSize: 48,
            fontWeight: 700,
            lineHeight: 1.25,
            letterSpacing: 1.4,
            color: '#FFF9EC',
            whiteSpace: 'pre-line',
            textShadow: `0 4px 26px rgba(0,0,0,0.95), 0 0 22px ${accent}55`,
          }}
        >
          {text}
        </div>
        <div
          style={{
            width: lineWidth * 0.72,
            height: 2,
            borderRadius: 99,
            background: `linear-gradient(90deg, transparent, ${accent}CC, transparent)`,
          }}
        />
      </div>
    </AbsoluteFill>
  );
};
