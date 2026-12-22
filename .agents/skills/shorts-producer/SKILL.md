---
name: shorts-producer
description: >-
  Master end-to-end production pipeline to turn any user script or topic into a
  polished 1080x1920 vertical Short (YouTube Shorts, Instagram Reels, TikTok).
  Use this skill whenever the user provides a script or asks to create, render,
  revise, or export a short-form vertical video in this workspace.
---

# Shorts Video Producer

Turns a user's script into a broadcast-ready `1080x1920`, `30fps`, `-14 LUFS` H.264/AAC vertical Short using local deterministic tools (Edge-TTS, Nano Banana `image-generator`, procedural SFX/drones, Remotion 4, and FFmpeg QA).

## Workspace Tools & Paths

- Python runtime: `.venv\Scripts\python.exe`
- Full FFmpeg & FFprobe: `tools\bin\ffmpeg.exe`, `tools\bin\ffprobe.exe`
- Remotion Studio & Renderer: `src/` (`npx --no-install remotion render ...` or `scripts/build_short.py`)
- Audio/Visual helpers:
  - `scripts/tts.py` — Edge-TTS neural voiceover + millisecond `WordBoundary` captions (`captions.json`, `.srt`, `.ass`)
  - `scripts/sfx_gen.py` — Procedural cinema SFX (`boom`, `whoosh`, `riser`, `hit_gong`, `heartbeat`, `tick`, `drone_ancient`, `drone_epic`, `drone_suspense`)
  - `scripts/build_short.py` — Renders via Remotion (Engine A) or FFmpeg (Engine B), masters audio to `-14 LUFS`, and runs platform compliance + contact-sheet QA
  - `scripts/fetch_media.py` — Optional Wikimedia Commons public-domain historical art & `yt-dlp` downloader
- Installed community skills in `.agents/skills/`:
  - `remotion-best-practices`, `remotion-captions`, `remotion-multimedia`, `remotion-render`
  - `ffmpeg-skill` (local FFmpeg editing, `check.py`, `look.py` visual QA)

## End-to-End Production Procedure

When the user supplies a script (or asks to build a Short):

### 1. Plan & Lock Parameters (Fast)
- Pick a clean slug (`<slug>`, e.g. `fall_of_babylon`).
- Choose a theme preset (`ancient-gold` default for historical/mythological topics, `crimson-myth` for dark/battle history, `hormozi-pop` for punchy viral facts, `clean-doc` for modern explainers).
- Choose a voice preset (`ancient-deep`, `cinematic-uk`, `viral-male`, `viral-female`, `epic-male`, `hindi-dramatic`, `hindi-female`).
- Also consult `.agents/skills/shorts-script-storyboard/SKILL.md` for hook, pacing, and visual prompt design.

### 2. Generate Voiceover & Exact Word Timestamps FIRST
Always generate audio **before** finalizing scene cut times so every visual cut lands on an exact spoken phrase.

**Preferred (Studio-Quality, ~\$0.12 total for voice + score — requires `GEMINI_API_KEY`):**
- Follow the proven **V4 / Ep 2 recipe** in `project/SERIES_CONTEXT.md` (reference: `scripts/ep2_ram_bharat_audio.py` and `scripts/ep2_build_storyboard.py`):
  - **Voiceover:** `gemini-3.8-flash-tts` (`api_version="v1beta"`, voice `Orus`). Pass **pure script text** directly (no long English acting instructions in `contents`). Write raw `audio/wav` bytes directly to avoid double WAV headers.
  - **Score:** `lyria-4` (pure instrumental matching the mood/era; `NO vocals, NO drums, NO EDM`).
  - **Word Alignment:** `gemini-3.8-flash` multimodal audio understanding returning strict JSON Devanagari/target-language word timestamps.
  - **Zero-Pumping Mix:** Gentle `-3.5 dB` vocal EQ pocket on music at `1.9 kHz`, smooth `0.30 → 0.56` outro swell (avoid aggressive `sidechaincompress` which pumps in pauses!).

**Zero-Cost Fallback (No API Key Needed):**
```powershell
.\.venv\Scripts\python.exe scripts/tts.py `
  --script-file project/<slug>_script.txt `
  --out-dir public/assets/<slug> `
  --preset ancient-deep `
  --theme ancient-gold
```

Inspect `public/assets/<slug>/captions.json` and note exact `durationSec` and phrase timestamps. Verify duration fits the target Short limit (ideally 30–55 seconds, strictly `<= 60s` for Shorts unless requested longer).

### 3. Ensure SFX & Ambient Bed Exist
```powershell
.\.venv\Scripts\python.exe scripts/sfx_gen.py
```
This populates `public/sfx/` with `boom.wav`, `whoosh.wav`, `riser.wav`, `hit_gong.wav`, `heartbeat.wav`, `tick.wav`, `drone_ancient.wav`, `drone_epic.wav`, and `drone_suspense.wav`.

### 4. Generate Consistent 9:16 Scene Visuals (Parallel!)
- Break the narration into visual beats every **2.5 to 4.5 seconds** (typically 8–16 scenes for a 35–55s Short).
- Define one locked **Visual Style Bible** (lighting, palette, film stock/brushwork, lens, era accuracy, no embedded text/watermarks) and include it in every prompt.
- Invoke Antigravity's built-in **`image-generator` subagent** in parallel batches (e.g., 4–6 scenes at once) requesting **vertical 9:16 portrait framing**, saving directly into `public/assets/<slug>/scene_01.png`, `scene_02.png`, etc. (Or copy generated images there).
- If the user wants real museum paintings or archival photos, supplement with `scripts/fetch_media.py wikimedia "<query>"`.
- If the user has `GEMINI_API_KEY` set and requests AI video clips (Veo / Gemini Omni Flash), consult the `gemini-api-cli` / `gemini-omni-flash-api` skills and set `"mediaType": "video"` in the scene entry.

### 5. Write `project/storyboard.json`
Assemble `project/storyboard.json` following the `ShortStoryboard` schema in `src/types.ts`:
- Populate `scenes[]` aligned to exact `startSec` / `endSec` from `captions.json`.
- Alternate camera motions (`zoom-in`, `pan-right`, `zoom-out`, `pan-left`, `drift-zoom`, `pan-up`) so consecutive scenes never feel static or repetitive.
- Place `sfx[]` cues right on major beat cuts (`boom.wav` on hook/climax, `whoosh.wav` on fast transitions, `hit_gong.wav` on ancient reveals, `riser.wav` 2.5s before a twist).
- Copy the word array from `public/assets/<slug>/captions.json` into `captions[]` and mark 10–15% high-impact power words with `"emphasis": true`.

### 6. Render, Master (`-14 LUFS`), and Run Visual QA
Primary render (Remotion — kinetic spring captions, particles, transitions, hook card):
```powershell
.\.venv\Scripts\python.exe scripts/build_short.py --storyboard project/storyboard.json --engine remotion
```
Fast pure-FFmpeg alternative (Engine B — if ultra-fast turnaround or headless CLI render is preferred):
```powershell
.\.venv\Scripts\python.exe scripts/build_short.py --storyboard project/storyboard.json --engine ffmpeg
```

### 7. Visually Inspect Before Delivering!
- Open the generated QA contact sheet `output/<slug>_qa_sheet.png` using `read_file` and verify:
  - No clipped or off-center captions; captions remain inside 9:16 safe zones.
  - No broken/black frames or stretched aspect ratios.
  - Hook card and era tags do not collide with captions.
- Confirm probe specs: `1080x1920`, `30fps`, `h264`, `yuv420p`, `aac`, `<= 60s`, integrated loudness near `-14 LUFS`.
- Deliver the clickable link to `output/<slug>.mp4` plus a concise summary of title/hook, duration, scenes, and suggested YouTube Shorts title + hashtags.
