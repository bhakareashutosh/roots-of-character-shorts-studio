import React from 'react';
import { AbsoluteFill, interpolate, useCurrentFrame } from 'remotion';
import type { ThemePreset } from '../types';

interface BrandingBarProps {
  text: string;
  theme: ThemePreset;
}

export const BrandingBar: React.FC<BrandingBarProps> = ({ text, theme }) => {
  const frame = useCurrentFrame();
  const opacity = interpolate(frame, [0, 15], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  const accent =
    theme === 'crimson-myth'
      ? 'rgba(255, 110, 96, 0.55)'
      : theme === 'clean-doc'
        ? 'rgba(147, 197, 253, 0.5)'
        : 'rgba(245, 196, 81, 0.52)';

  return (
    <AbsoluteFill
      style={{
        justifyContent: 'flex-start',
        alignItems: 'center',
        paddingTop: 192,
        paddingLeft: 60,
        paddingRight: 60,
        opacity,
        pointerEvents: 'none',
      }}
    >
      <div
        style={{
          padding: '9px 24px',
          borderRadius: 999,
          backgroundColor: 'rgba(8, 8, 14, 0.56)',
          border: `1px solid ${accent}`,
          boxShadow: '0 6px 20px rgba(0, 0, 0, 0.45)',
        }}
      >
        <span
          style={{
            fontFamily: 'Georgia, Cambria, "Segoe UI", serif',
            fontSize: 25,
            fontWeight: 600,
            letterSpacing: 1.5,
            color: '#F9EAC3',
            textShadow: '0 2px 8px rgba(0, 0, 0, 0.85)',
          }}
        >
          {text}
        </span>
      </div>
    </AbsoluteFill>
  );
};
