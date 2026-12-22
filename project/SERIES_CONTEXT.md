# Roots of Character — Series Context & Creative Bible

> **Purpose:** Keep 100% of our creative decisions, learned audio/video lessons, visual identity, and episode history inside the repository so nothing is ever lost across chats, machines, or GitHub shares.

## 1. Series Identity
- **Series Title:** *Roots of Character* (subtitle: *Ethics from Ancient India* / *By Ashutosh S. Bhakare*)
- **Author / Creator:** आशुतोष एस. भाकरे (`Ashutosh S. Bhakare`)
- **Persistent Branding Bar:** `Roots of Character  |  Ashutosh S. Bhakare`
- **Target Format:** `1080×1920` (9:16), `30fps` constant, `H.264` (`yuv420p`, `bt709`), `AAC` stereo `48 kHz`, `-14.0 LUFS` / `-1.5 dBTP`
- **Target Duration:** `30–55s` (YouTube Shorts / Instagram Reels / TikTok)

## 2. Winning Visual Style Bible
Include this consistent look across all scene prompts so every episode feels like one unified film series:
> Vertical 9:16 portrait cinematic composition, devotional ancient Indian epic cinema aesthetic — warm golden-amber sunlight and deep twilight indigo/emerald shadows, hyper-detailed painterly 70mm IMAX film still, atmospheric mist and drifting golden dust motes, natural darker shadow in the lower third for subtitle readability, ZERO text, ZERO letters, ZERO watermarks.

**Remotion Design Language (`ancient-gold` theme):**
- **Hook Title (`HookCard.tsx`):** Sleek unboxed serif title floating in the upper twilight sky with hairline glowing gold dividers (no heavy dark boxes).
- **Closing Tribute (`ClosingCard.tsx`):** Floating crisp Devanagari/serif quote + author signature with gold hairline dividers above a serene glowing diya backdrop.
- **Captions (`CaptionsOverlay.tsx`):** `"Nirmala UI"` / Devanagari-native safe-zone word-highlighted karaoke captions (`paddingBottom: 490`, `paddingLeft: 85`, `paddingRight: 135`), 3 words per chunk, high-impact words highlighted via `"emphasis": true`.
- **Atmosphere (`AtmosphericOverlay.tsx`):** Breathing warm top-right light-leak, golden divine bloom pulses on key narrative reveals (`bloomAtSecs`), layered parallax radial-gradient bokeh embers (GPU-fast — avoid SVG `feTurbulence` / `feGaussianBlur` filters which slow Chromium rendering ~4×), hairline top progress bar.

## 3. Winning Audio Recipe (Lessons Learned)
1. **Why V1–V3 sounded slightly "AI":**
   - `hi-IN-MadhurNeural` (Edge-TTS) has a flat news-reader cadence.
   - `en-US-BrianMultilingualNeural` sounds warmer, but carries a noticeable non-native American accent on Hindi words.
   - Procedural sine-wave Bansuri/Tanpura sounds synthetic compared to real recordings or `lyria-4`.
   - Heavy `sidechaincompress` (`ratio=4.2`) caused audible **volume pumping** in pauses.
2. **Exact V4 / Episode 2 Gold-Standard Formula (~\$0.12 total per Short!):**
   - **Voiceover:** `gemini-3.8-flash-tts` via `api_version="v1beta"`, voice **`Orus`**.
     - **Important:** Pass the **pure Hindi script** directly with natural punctuation (`…`, `,`, `\n\n`) — do NOT prepend long English acting instructions in `contents`, because the TTS model may read them aloud!
     - **Important:** When `mime_type` is `audio/wav`, write the raw bytes directly to disk (do NOT wrap with Python `wave.open`, which causes a header click).
   - **Music Score:** `lyria-4` (~\$0.10/track) — pure instrumental Indian Bansuri + Tanpura + delicate strings (`NO vocals, NO drums, NO EDM`).
   - **Zero-Pumping Mix (FFmpeg):**
     - Gentle `-3.5 dB` vocal pocket EQ on the music at `1.9 kHz` (`equalizer=f=1900:width_type=o:w=2.0:g=-3.5`)
     - Smooth constant music bed at `0.30` during narration, gently swelling to `0.56–0.58` over the final `2.5–3.0s` outro tail
     - Two-pass EBU R128 mastering (`scripts/master_audio.py`) to `-14.0 LUFS` / `-1.5 dBTP`
   - **Word Alignment:** `gemini-3.8-flash` multimodal audio understanding returning strict JSON `[{"word": "...", "startSec": ..., "endSec": ...}]` in Devanagari.

## 4. Episode History

| Episode | Title / Topic | Storyboard | Script | Final Render Notes |
| :--- | :--- | :--- | :--- | :--- |
| **Ep 1** | **जाम्बवंत और हनुमान जी — जीवन में बुज़ुर्गों का महत्व** | `project/storyboard.json` | `project/jambavan_hanuman_elders_script.txt` | V4 Master: `43.50s`, `6/7` scenes animated on `gemini-omni-1.2-flash` (`1080p`), `lyria-4` score, `gemini-3.8-flash-tts` (`Orus`), `-14.2 LUFS` / `-1.5 dBTP`. |
| **Ep 2** | **श्रीराम और भरत — सच्चा भ्रातृप्रेम (काँटे और पादुकाएँ)** | `project/ep2_storyboard.json` | `project/ram_bharat_script.txt` | `45.40s`, `6` cohesive Nano Banana `9:16` scenes, `lyria-4` score (`19.9s` swell synced to Shri Ram's smile), `gemini-3.8-flash-tts` (`Orus`), `-14.1 LUFS` / `-1.4 dBTP` (~\$0.12 total!). |

## 5. Strict Workspace Rules
- **NEVER delete any file, folder, cache, or draft from drive `C:` without explicit user permission.**
- **NEVER commit `GEMINI_API_KEY` or other secrets to Git.**
- Keep heavy binaries, renders (`output/*.mp4`), and generated media (`public/assets/`) gitignored; regenerate locally or store externally as needed.
