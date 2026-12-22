---
name: shorts-audio-captions
description: >-
  Handles zero-cost neural voiceovers (Edge-TTS), millisecond word-level
  caption alignment (JSON/SRT/ASS), procedural cinematic SFX & ambient drone
  generation, and -14 LUFS loudness mastering for vertical Shorts. Use whenever
  generating narration, captions, sound design, or fixing audio levels.
---

# Shorts Audio, Voiceover, SFX & Captions

## 1. Zero-Cost Neural Voiceover + Word Timestamps (`scripts/tts.py`)

Uses `edge-tts` with `boundary="WordBoundary"` to produce broadcast-quality voiceover audio AND exact word-level timing files in a single pass:

```powershell
# List curated narrator presets
.\.venv\Scripts\python.exe scripts/tts.py --list-presets

# Synthesize from script file
.\.venv\Scripts\python.exe scripts/tts.py `
  --script-file project/script.txt `
  --out-dir public/assets/<slug> `
  --preset ancient-deep `
  --theme ancient-gold
```

### Curated Voice Presets

Preset | Edge-TTS Voice | Rate / Pitch | Best For
:--- | :--- | :--- | :---
`ancient-deep` | `en-US-ChristopherNeural` | `-4%` / `-4Hz` | Ancient history, civilizations, mysteries
`cinematic-uk` | `en-GB-RyanNeural` | `-2%` / `-2Hz` | Documentary gravitas, royal/mythic narration
`viral-male` | `en-US-AndrewMultilingualNeural` | `+6%` / `0Hz` | High-retention modern storytelling & facts
`viral-female` | `en-US-AvaMultilingualNeural` | `+5%` / `0Hz` | Engaging modern explainers & lore
`epic-male` | `en-US-SteffanNeural` | `0%` / `-2Hz` | Authoritative war, empire & biography Shorts
`hindi-dramatic` | `hi-IN-MadhurNeural` | `+3%` / `-2Hz` | Hindi / Hinglish dramatic Shorts
`hindi-female` | `hi-IN-SwaraNeural` | `+3%` / `0Hz` | Hindi / Hinglish clear female narrator

Any custom Edge-TTS voice can be passed via `--voice <VoiceId> --rate "+5%" --pitch "-2Hz"`.

### Generated Outputs
- `voiceover.mp3` — Clean narration track
- `captions.json` — Remotion `WordCaption[]` (`[{word, startSec, endSec}]`)
- `captions.srt` — Grouped subtitle file
- `captions.ass` — Styled 1080x1920 karaoke subtitle file for FFmpeg Engine B

## 2. Procedural Cinematic SFX & Ambient Drones (`scripts/sfx_gen.py`)

Generates royalty-free cinema sound design locally with NumPy + FFmpeg (no downloads or copyright strikes):

```powershell
.\.venv\Scripts\python.exe scripts/sfx_gen.py
```

Available assets in `public/sfx/`:
- **Ambient beds (60s seamless):** `drone_ancient.wav` (dark modal ancient bed), `drone_epic.wav` (warm brassy fifths), `drone_suspense.wav` (eerie minor-second tension)
- **Impacts & transitions:** `boom.wav` (trailer sub-bass drop), `hit_gong.wav` (ancient bronze chime), `whoosh.wav` (scene swoosh), `riser.wav` (2.8s climax swell), `heartbeat.wav` (double thump), `tick.wav` (clock tension)

### Mixing Guidelines
- **Voiceover:** `1.0` volume (always clear & dominant)
- **Background drone/music:** `0.18–0.24` volume (never fights voiceover clarity)
- **SFX transitions (`whoosh`):** `0.32–0.42` volume, triggered `0.15s` before the visual cut
- **SFX impacts (`boom`, `hit_gong`):** `0.42–0.55` volume at `0.05s` (hook) and climax reveal

## 3. Two-Pass Loudness Mastering (`scripts/master_audio.py`)

Platforms normalize Shorts around `-14 LUFS`. Always master the final video before export (automatic in `scripts/build_short.py`):

```powershell
.\.venv\Scripts\python.exe scripts/master_audio.py output/<slug>.mp4 --lufs -14 --tp -1.5
```

## 4. Optional Cloud Upgrade (Gemini API)

If `GEMINI_API_KEY` is later configured by the user, the installed `gemini-api-cli` skill enables:
- Expressive multi-speaker / emotional TTS (`gemini-api tts`)
- Custom AI-composed cinematic background music (`gemini-api music -m lyria-4`)
- Generative AI video clips (`gemini-api video -m gemini-omni-1.2-flash --aspect-ratio 9:16`)
