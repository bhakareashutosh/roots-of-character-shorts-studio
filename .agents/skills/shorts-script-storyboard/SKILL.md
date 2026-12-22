---
name: shorts-script-storyboard
description: >-
  Designs retention-engineered vertical Shorts scripts, scene beats, visual
  style bibles, 9:16 safe-zone layouts, and project/storyboard.json files.
  Use when structuring a user's script into timed scenes, writing image prompts
  for ancient history or viral Shorts, or tuning pacing and visual cohesion.
---

# Shorts Script & Storyboard Engineering

## 1. Retention Pacing Blueprint (30–58s Short)

- **0.0–2.5s (The Hook):** Open on the strongest visual shock, paradox, or mystery. Never start with "Hey guys" or "In this video". Pair with a crisp `hookText` card and a subtle `boom.wav` or `hit_gong.wav` at `0.05s`.
- **2.5–45s (Escalating Beats):** Cut visuals every **2.5–4.5 seconds** (roughly every 7–14 spoken words). Every cut should visually depict the *exact noun or action* being narrated right then.
- **Climax / Twist:** Place a `riser.wav` ending right on the reveal sentence, followed by a `flash` or `zoom-punch` scene cut and `boom.wav` / `hit_gong.wav`.
- **Final 3s (Loop / Payoff):** End on a resonant final statement or question that seamlessly loops back to the opening hook. Keep final silence tail `<= 0.4s`.

## 2. 9:16 Safe Zones (1080x1920 Canvas)

Always keep critical text and focal subjects clear of platform UI chrome (YouTube Shorts, Reels, TikTok):

- **Top Unsafe Zone:** `y = 0..220px` (status bar, search/Reels header)
- **Bottom Unsafe Zone:** `y = 1500..1920px` (channel handle, description, audio ticker, scrubber)
- **Right Unsafe Zone:** `x = 930..1080px` (like, dislike, comment, share, remix icons)
- **Caption Golden Zone:** `y = 1220..1430px`, `x = 85..945px` (built into `CaptionsOverlay.tsx` and `captions.ass`)
- **Hook Card / Era Tag Zone:** `y = 235..430px` (top safe band, never overlapping subjects' faces or lower captions)

## 3. Visual Style Bible for Cohesive AI Scenes

Before generating images with `image-generator`, lock ONE consistent style block and append it verbatim to every scene prompt so the Short looks like a unified film rather than mismatched stock art.

Example Style Bible for **Ancient History / Mythology** (`ancient-gold` / `crimson-myth`):
> Vertical 9:16 cinematic composition, dramatic Rembrandt chiaroscuro lighting, rich bronze and obsidian palette with warm torchlight gold highlights, hyper-detailed historical oil painting meets 70mm IMAX film still, atmospheric dust motes, deep foreground/background depth, leave lower third darker and uncluttered for subtitles, zero text, zero letters, zero watermarks.

Prompting rules:
- Explicitly request **9:16 vertical portrait framing** and **uncluttered lower third** (where captions sit!).
- Keep recurring characters/civilizations visually consistent (same armor, architecture, palette, weather).
- Avoid asking AI image generators to render text inside images — use Remotion's `hookText` and `eraTag` overlays for razor-sharp typography.

## 4. Camera Motion & Transition Choreography

Never repeat the same camera motion twice in a row. Match motion to narrative energy:
- `zoom-in`: Dread, focus, revealing a secret or artifact
- `zoom-out`: Scale reveal (a single soldier widening to an entire ancient city/army)
- `pan-left` / `pan-right`: Traversing battlefields, scrolls, timelines, architectural horizons
- `pan-up`: Towering temples, statues, gods, monuments
- `pan-down`: Descending into tombs, ruins, underworlds
- `drift-zoom`: Atmospheric contemplation

Transitions (`scene.transition`):
- `crossfade` (default `0.3s`): Smooth documentary flow
- `flash` (`0.25s`): Dramatic shock, lightning, revelation
- `zoom-punch` (`0.22s`): Energetic viral cut
- `wipe-left` (`0.3s`): Era jump or location change
- `cut`: Hard rhythmic punch

## 5. `project/storyboard.json` Reference Schema

```json
{
  "title": "The Lost Library of Alexandria",
  "slug": "lost_library_alexandria",
  "fps": 30,
  "width": 1080,
  "height": 1920,
  "durationSec": 42.5,
  "theme": "ancient-gold",
  "hookText": "HUMANITY'S GREATEST LOSS",
  "hookDurationSec": 2.3,
  "voiceover": "assets/lost_library_alexandria/voiceover.mp3",
  "voiceoverVolume": 1.0,
  "music": "sfx/drone_ancient.wav",
  "musicVolume": 0.22,
  "particles": true,
  "progressBar": true,
  "vignette": true,
  "captionChunkSize": 3,
  "scenes": [
    {
      "id": "scene_01",
      "media": "assets/lost_library_alexandria/scene_01.png",
      "startSec": 0.0,
      "endSec": 3.4,
      "motion": "zoom-in",
      "transition": "cut",
      "eraTag": "48 BC · ALEXANDRIA"
    }
  ],
  "captions": [
    { "word": "Over", "startSec": 0.05, "endSec": 0.32 },
    { "word": "two", "startSec": 0.32, "endSec": 0.54 },
    { "word": "thousand", "startSec": 0.54, "endSec": 0.96, "emphasis": true }
  ],
  "sfx": [
    { "src": "sfx/hit_gong.wav", "atSec": 0.05, "volume": 0.45 },
    { "src": "sfx/whoosh.wav", "atSec": 3.25, "volume": 0.40 }
  ]
}
```
