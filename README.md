# Roots of Character — Shorts Video Studio

Local-first vertical Short / Reel production studio (`1080×1920`, `30fps`, `H.264/AAC`, `bt709`, `-14 LUFS`) built for **YouTube Shorts**, **Instagram Reels**, and **TikTok**.

Created for the series **Roots of Character — By Ashutosh S. Bhakare** (*Ethics & Wisdom from Ancient India*), combining:
- **Remotion 4** programmatic motion, kinetic Hindi/English captions, floating gold-divider titles, parallax bokeh embers, and divine bloom transitions
- **Gemini 3.8 Flash TTS (`Orus`, `v1beta`)** for natural, warm, native Indian Hindi narration (with **Edge-TTS** fallback for \$0 offline/free runs)
- **Lyria 4** for custom Indian classical Bansuri + Tanpura + Strings scores
- **Gemini Omni 1.2 Flash** (optional) for `9:16` animated image-to-video hero clips
- **FFmpeg** zero-pumping EQ-pocket mixing, two-pass `-14 LUFS` loudness mastering, platform compliance checking (`check.py`), and `3×2` visual QA contact sheets (`look.py`)

---

## Quick Setup (New Machine / Clone from GitHub)

### 1. Prerequisites
- **Node.js 20+** (reuses System Chrome/Edge — no duplicate Chromium download needed)
- **Python 3.10+**
- **FFmpeg & FFprobe** installed in `PATH` or extracted into `tools/bin/` (with `libx264`, `aac`, `libass`, `loudnorm`)
- **Git**

### 2. Install Dependencies
```powershell
# Node / Remotion
npm install

# Python venv (lightweight — no PyTorch or local ML weights)
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --no-cache-dir -r requirements.txt
```

### 3. Configure Gemini API Key (Recommended for Studio Audio & Video)
Get a key from [Google AI Studio](https://aistudio.google.com/apikey) and set it in your OS environment (never commit keys into Git):
```powershell
# Windows PowerShell
setx GEMINI_API_KEY "YOUR_API_KEY_HERE"
```
See `.env.example` for reference.

### 4. Verify & Preview
```powershell
npm run typecheck
.\.venv\Scripts\python.exe scripts/sfx_gen.py
npm run studio
```

---

## Typical Cost Per Short (Gemini API)

| Mode | Voice (`gemini-3.8-flash-tts`) | Score (`lyria-4`) | Visuals | Est. Total |
| :--- | :--- | :--- | :--- | :--- |
| **Stills Cinema** (default, fast) | ~$0.01 | $0.10 | Nano Banana 9:16 stills (Ken Burns + Remotion FX) | **~$0.12 / Short** |
| **Hybrid Hero Video** | ~$0.01 | $0.10 | 3–4 hero `720p` Omni Flash clips + stills | **~$1.80–$2.80 / Short** |
| **Full `1080p` Omni Video** | ~$0.01 | $0.10 | All ~50s animated at `1080p` | **~$5.45 / Short** |

---

## Folder Map

- `src/` — Remotion 4 composition (`ShortVideo.tsx`, `SceneLayer.tsx`, `CaptionsOverlay.tsx`, `AtmosphericOverlay.tsx`, `BrandingBar.tsx`, `HookCard.tsx`, `ClosingCard.tsx`, `types.ts`)
- `scripts/` — TTS, Lyria 4 scoring, word-level alignment, zero-pump audio mixing, pure-FFmpeg fallback renderer, `-14 LUFS` mastering, SFX synthesizer, media fetcher
- `project/` — Scripts, `SERIES_CONTEXT.md` (creative bible & history), and storyboard JSON files
- `.agents/skills/` — Installed & custom agent skills so any AI agent immediately knows the full studio workflow (`shorts-producer`, `shorts-script-storyboard`, `shorts-audio-captions`, `remotion-*`, `ffmpeg-skill`)
- `AGENTS.md` — Always-on studio rules (including the strict no-deletion-on-`C:` rule)

## How to Produce a New Short with an AI Agent

Open this repository in Antigravity (or any compatible agent) and simply paste your script:
> "Create the next episode of *Roots of Character* from this script: ..."

The agent automatically reads `AGENTS.md`, `project/SERIES_CONTEXT.md`, and `.agents/skills/shorts-producer/SKILL.md` — zero lost context!

👉 **New here? Read [`PROMPTING_GUIDE.md`](./PROMPTING_GUIDE.md)** for:
- Step-by-step clone → first Reel checklist
- Copy-paste prompt templates (script-to-Reel, hybrid hero video, voice swap, revisions, hashtags)
- Audio, visual safe-zone, cost, and Git safety rules to follow
