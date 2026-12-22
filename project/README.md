# Project Working Folder

Drop scripts here (e.g. `project/my_short_script.txt`) and ask Antigravity to produce a Short!

Quick manual commands (from workspace root):

```powershell
# 1. Generate voiceover + word timestamps
.\.venv\Scripts\python.exe scripts/tts.py --script-file project/my_script.txt --out-dir public/assets/my_short --preset ancient-deep

# 2. Synthesize procedural cinema SFX & ambient drones
.\.venv\Scripts\python.exe scripts/sfx_gen.py

# 3. Render via Remotion (Engine A) + master to -14 LUFS + QA contact sheet
.\.venv\Scripts\python.exe scripts/build_short.py --storyboard project/storyboard.json --engine remotion

# 4. Or render ultra-fast via pure FFmpeg (Engine B)
.\.venv\Scripts\python.exe scripts/build_short.py --storyboard project/storyboard.json --engine ffmpeg

# 5. Open live Remotion Studio preview in browser
npm run studio
```
