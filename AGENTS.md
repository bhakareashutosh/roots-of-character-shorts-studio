# Shorts Video Studio — Workspace Guide

This workspace is a local-first vertical Short video production studio (`1080x1920`, `30fps`, `H.264/AAC`, `bt709`, `-14 LUFS`) for YouTube Shorts, Instagram Reels, and TikTok — built for the series **Roots of Character — By Ashutosh S. Bhakare**.

**Read `project/SERIES_CONTEXT.md` first** for the full visual style bible, episode history, and proven V4 audio/music lessons learned!

## Tool Locations

- **Python venv:** `.venv\Scripts\python.exe` (installed via `requirements.txt`: `edge-tts`, `google-genai`, `Pillow`, `numpy`, `pysubs2`, `yt-dlp`)
- **Full FFmpeg & FFprobe:** `tools\bin\ffmpeg.exe` and `tools\bin\ffprobe.exe`
  - Prepend `tools\bin` to `$env:PATH` before running `ffmpeg`, `ffprobe`, or `.agents/skills/ffmpeg-skill/scripts/*.py`.
- **Remotion 4 Studio:** `src/` (`remotion.config.ts` automatically reuses System Chrome — do NOT download a duplicate Chromium browser).
- **AI Visuals:** Use the built-in `image-generator` subagent (Nano Banana) in parallel batches for 9:16 vertical scene artwork.
- **Gemini API (when `GEMINI_API_KEY` is set):**
  - **Voiceover (gold standard):** `gemini-3.8-flash-tts` (`api_version="v1beta"`, voice `Orus`) — pass pure Hindi/target script directly; write raw `audio/wav` bytes directly to avoid double WAV headers.
  - **Music Score:** `lyria-4` (~\$0.10/track) — pure instrumental Indian Bansuri + Tanpura + Strings.
  - **Word Alignment:** `gemini-3.8-flash` multimodal audio-to-JSON timestamps.
  - **Hero Video Clips (optional):** `gemini-omni-1.2-flash` (`720p` recommended for ~33% lower cost, or `1080p`).
- **Audio Mixing Best Practice:** Use a **zero-pumping** EQ pocket mix (`-3.5 dB` at `1.9 kHz` on music, smooth `0.30 → 0.56` outro swell) rather than aggressive sidechain compression.

## Strict Safety Rule — No Deletions on `C:`

- **NEVER delete any file, folder, cache, or draft from drive `C:` without asking the user for explicit permission first.** Always list the exact paths and sizes and wait for confirmation before deleting anything on `C:`.

## Security Rule — No Secrets in Git

- **NEVER write or commit `GEMINI_API_KEY` or any API key into repository files.** Always read it from environment variables (`.env.example` shows the setup).

## Disk Space Hygiene

Drive `C:` has limited free space; avoid installing PyTorch, heavy local ML weights, or duplicate browsers on `C:`. Use `--no-cache-dir` for any `pip install`.

## Active Workspace Skills (`.agents/skills/`)

- `shorts-producer` — Master script-to-Short workflow
- `shorts-script-storyboard` — Retention pacing, safe zones, style bible, and storyboard JSON schema
- `shorts-audio-captions` — Gemini TTS / Edge-TTS voiceovers, word timestamps, Lyria 4 / procedural SFX, `-14 LUFS` mastering
- `remotion-best-practices`, `remotion-captions`, `remotion-multimedia`, `remotion-render` — Official Remotion skills
- `ffmpeg-skill` — Local FFmpeg editing, compliance checking (`check.py`), and visual contact-sheet QA (`look.py`)
