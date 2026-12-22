import React, { useMemo } from 'react';
import { AbsoluteFill, interpolate, useCurrentFrame, useVideoConfig } from 'remotion';
import type { ThemePreset } from '../types';

interface AtmosphericOverlayProps {
  theme: ThemePreset;
  particles?: boolean;
  vignette?: boolean;
  progressBar?: boolean;
  /** Optional array of timestamps (seconds) where a warm divine golden light bloom pulses */
  bloomAtSecs?: number[];
}

interface ParticleSpec {
  id: number;
  xBase: number;
  yStart: number;
  size: number;
  speed: number;
  swayAmp: number;
  swayFreq: number;
  phase: number;
  maxOpacity: number;
  blur: number;
  layer: 'far' | 'mid' | 'near';
}

function seededRandom(seed: number): number {
  const x = Math.sin(seed * 9301 + 49297) * 233280;
  return x - Math.floor(x);
}

export const AtmosphericOverlay: React.FC<AtmosphericOverlayProps> = ({
  theme,
  particles = true,
  vignette = true,
  progressBar = true,
  bloomAtSecs = [],
}) => {
  const frame = useCurrentFrame();
  const { width, height, durationInFrames, fps } = useVideoConfig();

  const particleSpecs = useMemo<ParticleSpec[]>(() => {
    const list: ParticleSpec[] = [];
    for (let i = 0; i < 42; i++) {
      const r = seededRandom(i * 19 + 5);
      const layer: 'far' | 'mid' | 'near' = r < 0.5 ? 'far' : r < 0.82 ? 'mid' : 'near';
      const size =
        layer === 'far'
          ? 2.5 + seededRandom(i * 23 + 7) * 3.5
          : layer === 'mid'
            ? 5 + seededRandom(i * 23 + 7) * 5
            : 11 + seededRandom(i * 23 + 7) * 14;
      const speed =
        layer === 'far'
          ? 14 + seededRandom(i * 31 + 5) * 18
          : layer === 'mid'
            ? 28 + seededRandom(i * 31 + 5) * 28
            : 46 + seededRandom(i * 31 + 5) * 38;
      list.push({
        id: i,
        xBase: seededRandom(i * 11 + 1) * 1080,
        yStart: seededRandom(i * 17 + 3) * 1920,
        size,
        speed,
        swayAmp: 12 + seededRandom(i * 37 + 2) * 36,
        swayFreq: 0.35 + seededRandom(i * 41 + 9) * 0.85,
        phase: seededRandom(i * 53 + 4) * Math.PI * 2,
        maxOpacity:
          layer === 'far'
            ? 0.25 + seededRandom(i * 61 + 8) * 0.28
            : layer === 'mid'
              ? 0.32 + seededRandom(i * 61 + 8) * 0.36
              : 0.14 + seededRandom(i * 61 + 8) * 0.18,
        blur: layer === 'near' ? 4 : layer === 'mid' ? 1 : 0,
        layer,
      });
    }
    return list;
  }, []);

  const t = frame / fps;
  const particleColor =
    theme === 'crimson-myth'
      ? '#FF7640'
      : theme === 'ancient-gold'
        ? '#FFD97D'
        : '#FFFFFF';

  const barColor =
    theme === 'crimson-myth'
      ? '#FF453A'
      : theme === 'hormozi-pop'
        ? '#FFE600'
        : theme === 'clean-doc'
          ? '#60A5FA'
          : '#F5C451';

  const barProgress = interpolate(frame, [0, Math.max(1, durationInFrames - 1)], [0, 100], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  // Gentle breathing warm top-right light-leak glow
  const ambientGlow = 0.09 + 0.05 * Math.sin(t * 0.55);

  // Subtle divine golden bloom pulse on key story moments (e.g. awakening, closing)
  let bloomIntensity = 0;
  for (const at of bloomAtSecs) {
    const dt = t - at;
    if (dt >= -0.3 && dt <= 2.4) {
      const pulse =
        dt < 0
          ? interpolate(dt, [-0.3, 0], [0, 0.38])
          : interpolate(dt, [0, 0.35, 2.4], [0.38, 0.44, 0], { extrapolateRight: 'clamp' });
      bloomIntensity = Math.max(bloomIntensity, pulse);
    }
  }

  return (
    <AbsoluteFill style={{ pointerEvents: 'none' }}>
      {/* Warm cinema light-leak breathing subtly from upper corner */}
      <AbsoluteFill
        style={{
          background:
            theme === 'ancient-gold'
              ? `radial-gradient(ellipse at 78% 14%, rgba(255, 198, 92, ${ambientGlow.toFixed(3)}) 0%, rgba(255, 150, 48, 0) 58%)`
              : `radial-gradient(ellipse at 78% 14%, rgba(255, 255, 255, ${(ambientGlow * 0.6).toFixed(3)}) 0%, transparent 55%)`,
          mixBlendMode: 'screen',
        }}
      />

      {/* Divine golden light rays bloom on awakening / climax */}
      {bloomIntensity > 0.01 ? (
        <AbsoluteFill
          style={{
            background:
              'radial-gradient(circle at 52% 38%, rgba(255, 224, 130, 0.85) 0%, rgba(245, 168, 52, 0.35) 38%, rgba(0, 0, 0, 0) 72%)',
            opacity: bloomIntensity,
            mixBlendMode: 'screen',
          }}
        />
      ) : null}

      {/* Cinematic top & bottom gradient scrims for caption readability */}
      {vignette ? (
        <AbsoluteFill
          style={{
            background:
              'radial-gradient(ellipse at 50% 42%, rgba(0,0,0,0) 44%, rgba(0,0,0,0.68) 100%), linear-gradient(180deg, rgba(0,0,0,0.52) 0%, rgba(0,0,0,0) 20%, rgba(0,0,0,0) 56%, rgba(0,0,0,0.82) 100%)',
          }}
        />
      ) : null}

      {/* Layered parallax golden embers / bokeh dust (GPU-fast radial gradients) */}
      {particles ? (
        <svg width={width} height={height} style={{ position: 'absolute', inset: 0 }}>
          <defs>
            <radialGradient id="bokehGrad">
              <stop offset="0%" stopColor={particleColor} stopOpacity="0.95" />
              <stop offset="45%" stopColor={particleColor} stopOpacity="0.45" />
              <stop offset="100%" stopColor={particleColor} stopOpacity="0" />
            </radialGradient>
          </defs>
          {particleSpecs.map((p) => {
            const rawY = p.yStart - t * p.speed;
            const y = ((rawY % height) + height) % height;
            const x = p.xBase + Math.sin(t * p.swayFreq + p.phase) * p.swayAmp;
            const twinkle = 0.55 + 0.45 * Math.sin(t * 2.0 + p.phase);
            const r = p.layer === 'near' ? p.size * 1.15 : p.layer === 'mid' ? p.size * 0.72 : p.size * 0.5;
            return (
              <circle
                key={p.id}
                cx={x}
                cy={y}
                r={r}
                fill={p.layer === 'far' ? particleColor : 'url(#bokehGrad)'}
                opacity={p.maxOpacity * twinkle}
              />
            );
          })}
        </svg>
      ) : null}

      {/* Hairline subtle top retention progress bar */}
      {progressBar ? (
        <div
          style={{
            position: 'absolute',
            top: 0,
            left: 0,
            width: '100%',
            height: 6,
            backgroundColor: 'rgba(255,255,255,0.12)',
          }}
        >
          <div
            style={{
              width: `${barProgress.toFixed(2)}%`,
              height: '100%',
              background: `linear-gradient(90deg, ${barColor}CC, #FFF2C2)`,
              boxShadow: `0 0 14px ${barColor}`,
            }}
          />
        </div>
      ) : null}
    </AbsoluteFill>
  );
};
