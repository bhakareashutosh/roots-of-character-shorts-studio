# How to Prompt & Make Reels (Contributor Guide)

Anyone who clones this repo can go from **zero to a finished `1080×1920` Reel / YouTube Short** in a few minutes by following this guide.

---

## 1. Quick Start Checklist (Clone → First Reel)

1. **Clone & install dependencies:**
   ```powershell
   git clone https://github.com/bhakareashutosh/roots-of-character-shorts-studio.git
   cd roots-of-character-shorts-studio

   npm install
   python -m venv .venv
   .\.venv\Scripts\python.exe -m pip install --no-cache-dir -r requirements.txt
   ```
2. **Make sure FFmpeg & FFprobe are available** (either in your system `PATH` or inside `tools/bin/`).
   - Check with: `ffmpeg -version`
3. **Set your Gemini API key** (never paste keys into files or commit them to Git!):
   ```powershell
   # Windows PowerShell
   setx GEMINI_API_KEY "YOUR_API_KEY_HERE"
   ```
   *(Restart your terminal / IDE after `setx`. See `.env.example` for reference.)*
   - *No API key?* You can still make Shorts for **$0** using the built-in `edge-tts` fallback (`scripts/tts.py`) + procedural SFX (`scripts/sfx_gen.py`)!
4. **Open this folder in Antigravity (or another AI coding agent that reads `AGENTS.md` / `.agents/skills/`).**
5. **Paste one of the prompt templates below** and let the agent produce the video, master audio to `-14 LUFS`, and generate a `3×2` QA contact sheet.

---

## 2. Copy-Paste Prompt Templates

### A. Make a Reel from Your Own Script (Recommended — ~$0.12)
Use this when you already have a script and want the best **quality-to-cost** ratio (warm Hindi voice + custom `lyria-4` score + cohesive `9:16` scenes + Remotion motion):

```text
Create a new episode of "Roots of Character — By Ashutosh S. Bhakare" from this script.
Use Stills Cinema mode (Nano Banana 9:16 scenes + Remotion motion, ~$0.12 total):
- Voice: gemini-3.8-flash-tts (Orus), calm and warm native Hindi
- Music: lyria-4 pure instrumental Indian Bansuri + Tanpura (zero-pumping EQ pocket mix)
- Captions: safe-zone Devanagari word-highlighted karaoke captions
- Branding: "Roots of Character | Ashutosh S. Bhakare"
- Master to -14 LUFS, run Shorts compliance check, and show me the QA contact sheet.

Script:
[Paste your scene-by-scene script here]
```

### B. Ask the Agent to Write the Script First
```text
Write a 35–45 second Hindi Reel script for "Roots of Character — By Ashutosh S. Bhakare"
about [YOUR TOPIC, e.g., Vidura's advice on integrity / Yudhishthira and honesty].
Structure it as:
- Hook (0–5s)
- Story / Dialogue (5–28s)
- Moral / Closing Card (28–40s)
Wait for my approval before generating images or audio.
```

### C. Upgrade Hero Scenes to Real Moving Video (Hybrid — ~$1.80–$2.80)
After reviewing a Stills Cinema cut, animate only the most emotional 2–4 shots at `720p` to keep costs low:

```text
Animate Scene 2 (prayer & dissolving thorns) and Scene 5 (diya & meditation)
using gemini-omni-1.2-flash at 9:16 720p, keep the other scenes as stills,
re-render the Short, and verify -14 LUFS + QA contact sheet.
```

### D. Full Animated Cinema Mode (~$5.45 per ~50s Short)
```text
Animate all scenes of this storyboard with gemini-omni-1.2-flash (9:16, 1080p)
and composite them with our Lyria 4 score and Gemini 3.8 Flash TTS narration.
```

### E. Revise / Fix an Existing Reel
```text
Update the latest Reel:
- Make the pacing slightly tighter (~35–40s)
- Add a 0.5s pause right before "[EXACT LINE]"
- Keep the music bed softer during dialogue (zero pumping)
- Re-render and inspect the QA contact sheet before sharing.
```

### F. Swap in Your Own Real Recorded Voice
```text
I dropped my recorded voiceover at public/assets/<slug>/my_voice.wav.
Replace the TTS voiceover with it, re-align Devanagari word captions using
gemini-3.8-flash, remix with the existing Lyria 4 score (zero-pumping EQ pocket),
master to -14 LUFS, and re-render.
```

### G. Get Ready-to-Post Captions & Hashtags
```text
Give me a short Hindi hook caption plus YouTube Shorts and Instagram Reels
hashtags for the latest episode.
```

---

## 3. Rules & Best Practices to Follow

### Script & Pacing Rules
- **Sweet spot:** `30–50 seconds` total (`<= 60s` for YouTube Shorts).
- **Hook fast:** Open with curiosity, paradox, or emotion in the first **3–5 seconds** — never start with *"Hello guys"* or *"In this video"*.
- **Use punctuation for emotion:** Ellipses (`…`), commas, and blank lines give `gemini-3.8-flash-tts` natural breathing room and dramatic pauses.
- **Specify emotional shifts:** Tell the agent *which exact line* should slow down, soften, or carry a `0.5s` pause.

### Audio Rules (Biggest Quality Difference!)
- **Always use pure script text** when calling `gemini-3.8-flash-tts` — never prepend long English acting instructions inside the same prompt text, or the model may read them aloud.
- **Write raw `audio/wav` bytes directly** (do not double-wrap with `wave.open`, which creates a click/static artifact).
- **No heavy sidechain pumping:** Use the **zero-pumping EQ-pocket mix** (`-3.5 dB` at `1.9 kHz` on the music track, smooth `0.30 → 0.56` swell on the outro).
- **Match the music mood:** Always prompt `lyria-4` for *pure instrumental* (`NO vocals, NO drums, NO EDM`) unless you specifically want percussion.
- **Always master to `-14 LUFS` / `-1.5 dBTP`** before publishing (`scripts/master_audio.py` or automatically via `scripts/build_short.py`).

### Visual & Safe-Zone Rules
- **One locked Style Bible per episode:** Keep lighting, palette, lens feel, and aspect ratio (`9:16` vertical) identical across every scene prompt.
- **Never put text inside AI-generated images:** Leave the **lower third darker and uncluttered** so Remotion renders razor-sharp Devanagari/English captions on top.
- **Respect 9:16 UI safe zones:** Keep captions above the bottom `460px` and away from the right-hand action icons (`CaptionsOverlay.tsx` already enforces this).
- **Fast Remotion rendering:** Avoid SVG `feTurbulence` / `feGaussianBlur` filters in overlays — use radial-gradient bokeh for smooth 3–4× faster renders.

### Cost, Safety & Git Rules
- **Know your spend:** Voice (`~$0.01`) + Music (`$0.10`) are tiny; **97% of API cost is video generation (`gemini-omni-1.2-flash`)**. Start with Stills Cinema (`~$0.12`), then animate only hero shots at `720p` when needed.
- **Never commit API keys or secrets:** Keep `GEMINI_API_KEY` in your OS environment variables only.
- **Always inspect the QA contact sheet (`output/<slug>_qa_sheet.png`)** before posting — verify framing, caption readability, spelling, and `0 failed` compliance checks.
- **Ask before deleting files on `C:`** (workspace rule in `AGENTS.md`).

---

## 4. What Gets Shared in Git vs. Kept Local

| Tracked on GitHub (Shared Context) | Ignored Locally (Regenerate / Personal) |
| :--- | :--- |
| `AGENTS.md`, `README.md`, `PROMPTING_GUIDE.md` | `.env`, `.env.*`, `*.key` (your API keys) |
| `project/SERIES_CONTEXT.md`, scripts, storyboards | `public/assets/`, `public/sfx/` (media files) |
| `.agents/skills/` (all studio & community skills) | `output/*.mp4`, `output/*.png` (renders) |
| `src/` (Remotion 4 studio), `scripts/` (pipeline) | `node_modules/`, `.venv/`, `tools/bin/` |
