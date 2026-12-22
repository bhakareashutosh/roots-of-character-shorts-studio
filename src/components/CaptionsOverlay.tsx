import React, { useMemo } from 'react';
import { AbsoluteFill, spring, useCurrentFrame, useVideoConfig } from 'remotion';
import type { ThemePreset, WordCaption } from '../types';

interface CaptionsOverlayProps {
  captions: WordCaption[];
  theme: ThemePreset;
  chunkSize?: number;
}

interface CaptionChunk {
  words: WordCaption[];
  startSec: number;
  endSec: number;
}

const HAS_DEVANAGARI = /[\u0900-\u097F]/;

const THEME_CAPTION_STYLES: Record<
  ThemePreset,
  {
    fontFamily: string;
    activeColor: string;
    inactiveColor: string;
    emphasisColor: string;
    glow: string;
    strokeColor: string;
    pillBg?: string;
  }
> = {
  'ancient-gold': {
    fontFamily: 'Impact, "Arial Black", "Segoe UI", sans-serif',
    activeColor: '#F5C451',
    inactiveColor: '#FFFFFF',
    emphasisColor: '#FF8A3D',
    glow: '0 0 28px rgba(245, 196, 81, 0.65), 0 8px 22px rgba(0, 0, 0, 0.92)',
    strokeColor: '#0A0806',
  },
  'hormozi-pop': {
    fontFamily: 'Impact, "Arial Black", sans-serif',
    activeColor: '#FFE600',
    inactiveColor: '#FFFFFF',
    emphasisColor: '#4ADE80',
    glow: '0 0 24px rgba(255, 230, 0, 0.55), 0 8px 20px rgba(0, 0, 0, 0.95)',
    strokeColor: '#000000',
  },
  'crimson-myth': {
    fontFamily: 'Impact, "Arial Black", Georgia, serif',
    activeColor: '#FF453A',
    inactiveColor: '#F5F5F7',
    emphasisColor: '#FFB340',
    glow: '0 0 30px rgba(255, 69, 58, 0.7), 0 8px 22px rgba(0, 0, 0, 0.95)',
    strokeColor: '#090305',
  },
  'clean-doc': {
    fontFamily: '"Segoe UI", Arial, sans-serif',
    activeColor: '#FFFFFF',
    inactiveColor: 'rgba(255, 255, 255, 0.78)',
    emphasisColor: '#60A5FA',
    glow: '0 4px 16px rgba(0, 0, 0, 0.85)',
    strokeColor: '#000000',
    pillBg: 'rgba(10, 12, 18, 0.72)',
  },
};

export const CaptionsOverlay: React.FC<CaptionsOverlayProps> = ({
  captions,
  theme,
  chunkSize = 3,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const currentTimeSec = frame / fps;

  const chunks = useMemo<CaptionChunk[]>(() => {
    if (!captions || captions.length === 0) return [];
    const result: CaptionChunk[] = [];
    let current: WordCaption[] = [];

    for (let i = 0; i < captions.length; i++) {
      const w = captions[i];
      const prev = current[current.length - 1];
      const gap = prev ? w.startSec - prev.endSec : 0;
      const charCount = current.reduce((acc, item) => acc + item.word.length + 1, 0);

      // Start a new chunk on natural pauses, punctuation, or chunk length
      const prevEndsSentence = prev ? /[.!?,;:—]$/.test(prev.word.trim()) : false;
      if (
        current.length >= chunkSize ||
        (current.length > 0 && gap > 0.38) ||
        (current.length > 0 && prevEndsSentence) ||
        (current.length > 0 && charCount + w.word.length > 22)
      ) {
        result.push({
          words: current,
          startSec: current[0].startSec,
          endSec: current[current.length - 1].endSec,
        });
        current = [];
      }
      current.push(w);
    }

    if (current.length > 0) {
      result.push({
        words: current,
        startSec: current[0].startSec,
        endSec: current[current.length - 1].endSec,
      });
    }
    return result;
  }, [captions, chunkSize]);

  const activeChunk = chunks.find(
    (c) => currentTimeSec >= c.startSec - 0.04 && currentTimeSec <= c.endSec + 0.14
  );

  if (!activeChunk) {
    return null;
  }

  const style = THEME_CAPTION_STYLES[theme];
  const chunkStartFrame = Math.floor(activeChunk.startSec * fps);
  const pop = spring({
    frame: Math.max(0, frame - chunkStartFrame),
    fps,
    config: { damping: 14, stiffness: 220, mass: 0.55 },
  });
  const chunkScale = 0.88 + 0.12 * pop;

  return (
    <AbsoluteFill
      style={{
        justifyContent: 'flex-end',
        alignItems: 'center',
        // Strict YouTube Shorts / Reels / TikTok safe zone:
        // Bottom >= 460px clears captions/description/audio bar; side padding clears right-hand action icons
        paddingBottom: 490,
        paddingLeft: 85,
        paddingRight: 135,
        pointerEvents: 'none',
      }}
    >
      <div
        style={{
          display: 'flex',
          flexWrap: 'wrap',
          justifyContent: 'center',
          alignItems: 'center',
          gap: '16px 28px',
          maxWidth: 860,
          transform: `scale(${chunkScale.toFixed(4)})`,
          padding: style.pillBg ? '16px 28px' : '6px 12px',
          borderRadius: style.pillBg ? 22 : 0,
          backgroundColor: style.pillBg ?? 'transparent',
        }}
      >
        {activeChunk.words.map((item, idx) => {
          const nextWord = activeChunk.words[idx + 1];
          const effectiveEnd = nextWord ? Math.min(item.endSec + 0.04, nextWord.startSec) : item.endSec + 0.14;
          const isActive =
            currentTimeSec >= item.startSec - 0.01 && currentTimeSec < effectiveEnd;
          const isSpoken = currentTimeSec >= effectiveEnd;

          const wordStartFrame = Math.floor(item.startSec * fps);
          const wordPop = isActive
            ? spring({
                frame: Math.max(0, frame - wordStartFrame),
                fps,
                config: { damping: 13, stiffness: 280, mass: 0.45 },
              })
            : 0;

          const wordScale = isActive ? 1 + 0.1 * wordPop : 1;
          const color = isActive
            ? item.emphasis
              ? style.emphasisColor
              : style.activeColor
            : isSpoken
              ? style.inactiveColor
              : theme === 'clean-doc'
                ? style.inactiveColor
                : 'rgba(255, 255, 255, 0.92)';

          const isHindi = HAS_DEVANAGARI.test(item.word);
          const fontFamily = isHindi
            ? '"Nirmala UI", "Mangal", "Segoe UI", sans-serif'
            : style.fontFamily;

          return (
            <span
              key={`${idx}-${item.word}`}
              style={{
                fontFamily,
                fontSize: isHindi ? 64 : theme === 'clean-doc' ? 62 : 76,
                fontWeight: isHindi ? 800 : 900,
                lineHeight: isHindi ? 1.28 : 1.08,
                letterSpacing: isHindi ? 0 : theme === 'clean-doc' ? 0.5 : 2,
                textTransform: isHindi || theme === 'clean-doc' ? 'none' : 'uppercase',
                color,
                display: 'inline-block',
                transform: `scale(${wordScale.toFixed(4)})`,
                WebkitTextStroke: isHindi
                  ? `3px ${style.strokeColor}`
                  : theme === 'clean-doc'
                    ? '2px rgba(0,0,0,0.8)'
                    : `4px ${style.strokeColor}`,
                paintOrder: 'stroke fill',
                textShadow: isActive
                  ? style.glow
                  : '0 6px 18px rgba(0, 0, 0, 0.95), 0 2px 4px rgba(0, 0, 0, 0.9)',
              }}
            >
              {item.word}
            </span>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};
