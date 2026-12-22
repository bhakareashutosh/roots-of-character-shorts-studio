import React from 'react';
import { AbsoluteFill, Easing, interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';
import type { ClosingCardConfig, ThemePreset } from '../types';

interface ClosingCardProps {
  config: ClosingCardConfig;
  theme: ThemePreset;
}

const HAS_DEVANAGARI = /[\u0900-\u097F]/;

export const ClosingCard: React.FC<ClosingCardProps> = ({ config, theme }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const startFrame = Math.round(config.startSec * fps);

  if (frame < startFrame) return null;

  const localFrame = frame - startFrame;
  const enter = spring({
    frame: localFrame,
    fps,
    config: { damping: 16, stiffness: 105, mass: 0.85 },
  });
  const opacity = interpolate(localFrame, [0, 22], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
    easing: Easing.out(Easing.cubic),
  });
  const lineWidth = interpolate(localFrame, [8, 34], [0, 340], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
    easing: Easing.out(Easing.cubic),
  });

  const accent =
    theme === 'crimson-myth'
      ? '#FF5E52'
      : theme === 'clean-doc'
        ? '#60A5FA'
        : '#F5C451';

  const isDevanagari = config.lines.some((l) => HAS_DEVANAGARI.test(l));

  // Refined floating cinema end-slate — zero clunky dark box!
  return (
    <AbsoluteFill
      style={{
        justifyContent: 'flex-start',
        alignItems: 'center',
        paddingTop: 440,
        paddingLeft: 80,
        paddingRight: 80,
        opacity,
        pointerEvents: 'none',
      }}
    >
      <div
        style={{
          transform: `translateY(${((1 - enter) * 22).toFixed(1)}px) scale(${(0.95 + 0.05 * enter).toFixed(4)})`,
          maxWidth: 880,
          textAlign: 'center',
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          gap: 20,
        }}
      >
        <div
          style={{
            width: lineWidth,
            height: 2.5,
            borderRadius: 99,
            background: `linear-gradient(90deg, transparent, ${accent}, transparent)`,
            boxShadow: `0 0 14px ${accent}`,
          }}
        />

        {config.lines.map((line, i) => (
          <div
            key={i}
            style={{
              fontFamily: isDevanagari
                ? '"Nirmala UI", "Mangal", "Segoe UI", sans-serif'
                : 'Georgia, Cambria, serif',
              fontSize: isDevanagari ? 58 : 50,
              fontWeight: 700,
              lineHeight: 1.38,
              letterSpacing: isDevanagari ? 0 : 0.8,
              color: '#FFF9EC',
              textShadow: `0 6px 26px rgba(0, 0, 0, 0.96), 0 0 24px ${accent}44`,
            }}
          >
            {line}
          </div>
        ))}

        {config.author ? (
          <div
            style={{
              marginTop: 6,
              fontFamily: HAS_DEVANAGARI.test(config.author)
                ? '"Nirmala UI", "Mangal", "Segoe UI", sans-serif'
                : 'Georgia, Cambria, serif',
              fontSize: 36,
              fontWeight: 600,
              letterSpacing: HAS_DEVANAGARI.test(config.author) ? 0 : 1,
              color: accent,
              textShadow: `0 4px 18px rgba(0, 0, 0, 0.96), 0 0 18px ${accent}55`,
            }}
          >
            {config.author}
          </div>
        ) : null}

        <div
          style={{
            width: lineWidth * 0.72,
            height: 2.5,
            borderRadius: 99,
            background: `linear-gradient(90deg, transparent, ${accent}CC, transparent)`,
          }}
        />
      </div>
    </AbsoluteFill>
  );
};
