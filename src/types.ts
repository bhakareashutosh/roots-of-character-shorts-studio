export type ThemePreset = 'ancient-gold' | 'hormozi-pop' | 'crimson-myth' | 'clean-doc';

export type CameraMotion =
  | 'zoom-in'
  | 'zoom-out'
  | 'pan-left'
  | 'pan-right'
  | 'pan-up'
  | 'pan-down'
  | 'drift-zoom';

export type TransitionType = 'cut' | 'crossfade' | 'flash' | 'zoom-punch' | 'wipe-left';

export interface SceneItem {
  id: string;
  /** Path relative to public/, e.g. "assets/demo/scene_01.png" */
  media: string;
  /** "image" (default) or "video" */
  mediaType?: 'image' | 'video';
  /** Start time in seconds (synced to voiceover) */
  startSec: number;
  /** End time in seconds */
  endSec: number;
  /** Camera motion preset */
  motion?: CameraMotion;
  /** Transition entering this scene */
  transition?: TransitionType;
  /** Transition duration in seconds (default 0.35) */
  transitionDurationSec?: number;
  /** Optional subtle visual label/era stamp at top safe zone, e.g. "323 BC · BABYLON" */
  eraTag?: string;
}

export interface WordCaption {
  word: string;
  startSec: number;
  endSec: number;
  /** Optional emphasis color override for key power words */
  emphasis?: boolean;
}

export interface SfxCue {
  /** Path relative to public/, e.g. "sfx/boom.wav" */
  src: string;
  /** Trigger time in seconds */
  atSec: number;
  /** Volume 0.0 - 1.0 (default 0.55) */
  volume?: number;
}

export interface ClosingCardConfig {
  lines: string[];
  author?: string;
  startSec: number;
}

export type ShortStoryboard = {
  title: string;
  slug: string;
  fps?: number;
  width?: number;
  height?: number;
  durationSec?: number;
  theme?: ThemePreset;
  /** Persistent subtle series/author branding displayed throughout the video */
  brandingText?: string;
  /** Optional punchy hook headline shown for the first ~2.2–5 seconds */
  hookText?: string;
  hookDurationSec?: number;
  /** Optional closing quote / attribution card */
  closingCard?: ClosingCardConfig;
  /** Optional timestamps (seconds) for warm golden divine light bloom pulses */
  bloomAtSecs?: number[];
  /** Path relative to public/ for voiceover audio */
  voiceover?: string;
  voiceoverVolume?: number;
  /** Path relative to public/ for background music / ambient drone */
  music?: string;
  musicVolume?: number;
  /** Scenes timeline */
  scenes: SceneItem[];
  /** Word-level captions */
  captions: WordCaption[];
  /** Optional frame-accurate SFX hits */
  sfx?: SfxCue[];
  /** Show subtle dust/ember particles */
  particles?: boolean;
  /** Show subtle top progress bar */
  progressBar?: boolean;
  /** Show subtle cinematic film grain + vignette */
  vignette?: boolean;
  /** Words displayed per caption chunk (default 3) */
  captionChunkSize?: number;
};
