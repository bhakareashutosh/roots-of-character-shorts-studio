<div align="center">

# Roots of Character — Shorts Video Studio

**Turn any Hindi or English script into a cinema-grade `1080×1920` vertical Short / Reel.**

Built for **YouTube Shorts**, **Instagram Reels**, and **TikTok** — crafted for the series ***Roots of Character — By Ashutosh S. Bhakare***.

<br/>

![Format](https://img.shields.io/badge/Format-1080x1920%20%7C%209%3A16-d4a03e?style=flat-square)
![FPS](https://img.shields.io/badge/FPS-30%20Constant-1e293b?style=flat-square)
![Loudness](https://img.shields.io/badge/Audio--14%20LUFS-2563eb?style=flat-square)
![Remotion](https://img.shields.io/badge/Engine-Remotion%204-0f172a?style=flat-square)
![Gemini](https://img.shields.io/badge/AI-Gemini%20TTS%20%2B%20Lyria%204%20%2B%20Omni-7c3aed?style=flat-square)
![FFmpeg](https://img.shields.io/badge/Master-FFmpeg%20%2B%20QA-16a34a?style=flat-square)

<br/>

[Quick Start](#-quick-start) • [Prompting Guide](./PROMPTING_GUIDE.md) • [Pipeline](#-production-pipeline) • [Cost Modes](#-production-modes--cost) • [Episodes](#-episodes) • [Folder Map](#-architecture--folder-map)

</div>

---

## Why This Studio?

Most automated Short generators produce robotic voices, mismatched stock clips, and pumping background music. This studio is engineered around **one complete, repeatable workflow**:

- **Natural, Emotional Hindi Narration** — `gemini-3.8-flash-tts` (`Orus`) for warm, native storytelling with breathing room and dramatic pauses *(plus a free `edge-tts` fallback)*.
- **Custom Indian Classical Scores** — `lyria-4` composes pure instrumental Bansuri + Tanpura + Strings tailored to each episode's arc.
- **Zero-Pumping Theatrical Audio Mix** — gentle `-3.5 dB` vocal EQ pocket at `1.9 kHz` and smooth outro swell, mastered with two-pass EBU R128 to **`-14.0 LUFS` / `-1.5 dBTP`**.
- **Cohesive 9:16 Cinema Visuals** — Nano Banana stills + optional `gemini-omni-1.2-flash` animated hero clips locked to one visual style bible.
- **Remotion 4 Programmatic Composition** — Ken Burns drift, flash/crossfade cuts, layered parallax bokeh embers, breathing light-leaks, divine bloom pulses, unboxed serif/Devanagari hook & closing cards, and safe-zone word-highlighted karaoke captions.
- **Built-In Platform QA** — automated YouTube Shorts compliance check (`check.py`) + `3×2` visual frame contact sheet (`look.py`) before you ever hit publish.
- **Persistent AI Context** — `AGENTS.md`, `project/SERIES_CONTEXT.md`, and `.agents/skills/` preserve the full studio brain across machines, clones, and chats.

---

## Production Pipeline

```text
  Script (.txt)
       │
       ├──► 1. Voiceover         gemini-3.8-flash-tts (Orus, v1beta)  [or $0 Edge-TTS]
       ├──► 2. Word Timestamps   gemini-3.8-flash (exact Devanagari JSON sync)
       ├──► 3. Music Score       lyria-4 (Bansuri + Tanpura + Strings, no vocals)
       ├──► 4. Scene Visuals     Nano Banana 9:16 stills  [+ optional Omni 1.2 Flash MP4]
       │
       ▼
  5. Zero-Pump Audio Mix     FFmpeg (-3.5 dB pocket @ 1.9 kHz + smooth outro swell)
       │
       ▼
  6. Remotion 4 Render       1080×1920 @ 30fps, H.264, bt709, safe-zone captions
       │
       ▼
  7. Master & QA Verify      Two-pass -14 LUFS + check.py + 3×2 contact sheet (look.py)
       │
       ▼
  output/<slug>.mp4          Ready to upload to Shorts, Reels & TikTok!
```

---

## Production Modes & Cost

| Mode | Voice | Music | Visuals | Est. API Cost |
| :--- | :--- | :--- | :--- | :--- |
| **Free Fallback** | `edge-tts` | Procedural / CC audio | Nano Banana stills | **$0.00** |
| **Stills Cinema** *(Default)* | `gemini-3.8-flash-tts` (~$0.01) | `lyria-4` ($0.10) | 6–7 Nano Banana 9:16 stills + Remotion FX | **~$0.12 / Short** |
| **Hybrid Hero Video** | `gemini-3.8-flash-tts` (~$0.01) | `lyria-4` ($0.10) | 3–4 hero `720p` Omni Flash clips + stills | **~$1.80–$2.80 / Short** |
| **Full `1080p` Omni Video** | `gemini-3.8-flash-tts` (~$0.01) | `lyria-4` ($0.10) | All ~50s animated at `1080p` | **~$5.45 / Short** |

> **Cost tip:** Audio (`voice + music`) is only **~$0.12** per episode — **97% of spend is AI video generation**. Start in **Stills Cinema** mode and animate only your strongest hero scenes at `720p` when you want extra motion.

---

## Quick Start

### 1. Prerequisites
- **Node.js 20+** *(Remotion automatically reuses your installed System Chrome/Edge — no duplicate browser download)*
- **Python 3.10+**
- **FFmpeg & FFprobe** in `PATH` or placed in `tools/bin/` *(with `libx264`, `aac`, `libass`, `loudnorm`)*
- **Git**

### 2. Clone & Install
```powershell
git clone https://github.com/bhakareashutosh/roots-of-character-shorts-studio.git
cd roots-of-character-shorts-studio

# Install Remotion & Node packages
npm install

# Create lightweight Python environment (no PyTorch or heavy local weights)
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --no-cache-dir -r requirements.txt
```

### 3. Add Your Gemini API Key *(Recommended)*
Create a key in [Google AI Studio](https://aistudio.google.com/apikey) and save it in your OS environment (see [`.env.example`](./.env.example)):

```powershell
# Windows PowerShell
setx GEMINI_API_KEY "YOUR_API_KEY_HERE"
```
```bash
# macOS / Linux
export GEMINI_API_KEY="YOUR_API_KEY_HERE"
```

### 4. Verify & Preview
```powershell
npm run typecheck
.\.venv\Scripts\python.exe scripts/sfx_gen.py
npm run studio
```

---

## Make Your First Reel

Open this repository in **Antigravity** (or any AI coding agent that reads `AGENTS.md` and `.agents/skills/`) and paste:

```text
Create a new episode of "Roots of Character — By Ashutosh S. Bhakare" from this script.
Use Stills Cinema mode (~$0.12 total):
- Voice: gemini-3.8-flash-tts (Orus), calm and warm native Hindi
- Music: lyria-4 pure instrumental Indian Bansuri + Tanpura (zero-pumping EQ pocket mix)
- Captions: safe-zone Devanagari word-highlighted karaoke captions
- Branding: "Roots of Character | Ashutosh S. Bhakare"
- Master to -14 LUFS, run Shorts compliance check, and show me the QA contact sheet.

Script:
[Paste your script here]
```

> **Want more templates?** See **[`PROMPTING_GUIDE.md`](./PROMPTING_GUIDE.md)** for copy-paste prompts covering scriptwriting, `720p` hero video upgrades, voiceover swaps, pacing revisions, hashtags, and all audio/visual rules.

---

## Episodes

| Ep | Title | Duration | Mode | Spec | Script | Storyboard |
| :---: | :--- | :---: | :--- | :--- | :--- | :--- |
| **01** | **जाम्बवंत और हनुमान जी — जीवन में बुज़ुर्गों का महत्व** | `43.5s` | Full Omni `1080p` (`6/7`) + Lyria 4 + Gemini TTS | `-14.2 LUFS` · `bt709` | [Script](./project/jambavan_hanuman_elders_script.txt) | [JSON](./project/storyboard.json) |
| **02** | **श्रीराम और भरत — सच्चा भ्रातृप्रेम** | `45.4s` | Stills Cinema + Lyria 4 + Gemini TTS (~$0.12) | `-14.1 LUFS` · `bt709` | [Script](./project/ram_bharat_script.txt) | [JSON](./project/ep2_storyboard.json) |

---

## Architecture & Folder Map

<details>
<summary><b>Click to expand directory structure</b></summary>

```text
roots-of-character-shorts-studio/
├── AGENTS.md                       # Always-on studio rules & tool paths
├── PROMPTING_GUIDE.md              # Clone checklist, prompt templates & best practices
├── README.md                       # Studio overview & quick start
├── requirements.txt                # Lightweight Python dependencies
├── package.json                    # Remotion 4 + TypeScript dependencies
├── remotion.config.ts              # Reuses System Chrome, h264, yuv420p, bt709
├── .env.example                    # Safe environment variable template
├── project/
│   ├── SERIES_CONTEXT.md           # Creative bible, visual/audio lessons & episode log
│   ├── jambavan_hanuman_elders_script.txt
│   ├── ram_bharat_script.txt
│   ├── storyboard.json             # Ep 1 timeline
│   └── ep2_storyboard.json         # Ep 2 timeline
├── src/                            # Remotion 4 composition
│   ├── ShortVideo.tsx              # Master timeline assembly
│   ├── types.ts                    # Storyboard & caption TypeScript contracts
│   └── components/
│       ├── SceneLayer.tsx          # Ken Burns motion, video playback & transitions
│       ├── CaptionsOverlay.tsx     # Safe-zone Devanagari/English karaoke captions
│       ├── AtmosphericOverlay.tsx  # Parallax bokeh embers, light-leak & golden bloom
│       ├── BrandingBar.tsx         # Persistent series & author bar
│       ├── HookCard.tsx            # Floating unboxed opening title card
│       └── ClosingCard.tsx         # Floating closing quote & attribution card
├── scripts/                        # Deterministic local automation
│   ├── build_short.py              # One-command render → -14 LUFS master → QA
│   ├── ep2_ram_bharat_audio.py     # Reference Gemini TTS + Lyria 4 + alignment
│   ├── ep2_build_storyboard.py     # Reference zero-pump EQ-pocket mixer + storyboard
│   ├── master_audio.py             # Two-pass EBU R128 loudness mastering
│   ├── ffmpeg_short.py             # Fast pure-FFmpeg fallback renderer
│   ├── tts.py                      # Zero-cost Edge-TTS + word timestamps fallback
│   ├── sfx_gen.py                  # Procedural cinema SFX & ambient drones
│   └── fetch_media.py              # Wikimedia Commons & yt-dlp helper
└── .agents/skills/                 # Persistent AI agent playbooks
    ├── shorts-producer/            # End-to-end script-to-Short workflow
    ├── shorts-script-storyboard/   # Pacing, safe zones & style bible rules
    ├── shorts-audio-captions/      # TTS, music, SFX & mastering rules
    ├── remotion-*/                 # Official Remotion agent skills
    └── ffmpeg-skill/               # 42 local FFmpeg edit, check & QA scripts
```

</details>

<details>
<summary><b>Active Workspace Skills (<code>.agents/skills/</code>)</b></summary>

| Skill | Purpose |
| :--- | :--- |
| `shorts-producer` | Master script-to-Short workflow (Gemini V4/Ep2 + Edge-TTS fallback) |
| `shorts-script-storyboard` | Hooks, retention pacing, 9:16 safe zones, visual style bible, storyboard schema |
| `shorts-audio-captions` | Voiceovers, word-level sync, Lyria 4 / procedural SFX, `-14 LUFS` mastering |
| `remotion-best-practices` | Official Remotion 4 composition, timing & rendering rules |
| `remotion-captions` | Programmatic caption parsing and animation |
| `remotion-multimedia` | Media probing and duration utilities |
| `remotion-render` | Export presets and rendering optimization |
| `ffmpeg-skill` | Local FFmpeg editing, `check.py` compliance, and `look.py` contact sheets |

</details>

---

## Safety & Hygiene Rules

- **No Secrets in Git:** Always store `GEMINI_API_KEY` in environment variables — never inside repository files.
- **No Unapproved Deletions on `C:`:** Always list exact paths/sizes and ask for explicit permission before deleting files from drive `C:`.
- **Keep Renders Local:** `output/*.mp4`, `output/*.png`, `public/assets/`, `public/sfx/`, `node_modules/`, `.venv/`, and `tools/bin/` are all gitignored so the repo stays lightweight and fast to clone.

---

<div align="center">

Created for ***Roots of Character — By Ashutosh S. Bhakare***

</div>
