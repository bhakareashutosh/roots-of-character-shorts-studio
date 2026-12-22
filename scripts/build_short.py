"""One-command Shorts Video Studio builder: Render (Remotion or FFmpeg) -> Master (-14 LUFS) -> QA."""

from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path

from env_tools import ROOT_DIR, ensure_tools_on_path, get_python, probe_media
from ffmpeg_short import render_ffmpeg_short
from master_audio import master_file
from sfx_gen import generate_library


def render_remotion(storyboard_path: Path, output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    env = ensure_tools_on_path()
    cmd = [
        "npx.cmd",
        "--no-install",
        "remotion",
        "render",
        "src/index.ts",
        "ShortVideo",
        str(output_path),
        f"--props={storyboard_path}",
    ]
    subprocess.run(cmd, cwd=str(ROOT_DIR), env=env, check=True)


def run_qa(video_path: Path, contact_sheet_path: Path) -> dict:
    env = ensure_tools_on_path()
    py = get_python()
    ffmpeg_skill_scripts = ROOT_DIR / ".agents" / "skills" / "ffmpeg-skill" / "scripts"
    qa_result: dict = {"video": str(video_path)}

    # 1. Probe metadata
    info = probe_media(video_path)
    vstream = next((s for s in info.get("streams", []) if s.get("codec_type") == "video"), {})
    astream = next((s for s in info.get("streams", []) if s.get("codec_type") == "audio"), {})
    qa_result["probe"] = {
        "width": vstream.get("width"),
        "height": vstream.get("height"),
        "codec": vstream.get("codec_name"),
        "pix_fmt": vstream.get("pix_fmt"),
        "fps": vstream.get("r_frame_rate"),
        "audio_codec": astream.get("codec_name"),
        "durationSec": round(float(info.get("format", {}).get("duration", 0)), 3),
        "sizeMB": round(video_path.stat().st_size / (1024 * 1024), 2),
    }

    # 2. If ffmpeg-skill is installed, run check.py & look.py contact sheet
    check_py = ffmpeg_skill_scripts / "check.py"
    look_py = ffmpeg_skill_scripts / "look.py"
    if check_py.exists():
        proc = subprocess.run(
            [py, str(check_py), str(video_path), "--platform", "youtube-shorts", "--json-brief"],
            env=env,
            capture_output=True,
            text=True,
        )
        qa_result["platformCheckExit"] = proc.returncode
        try:
            qa_result["platformCheck"] = json.loads(proc.stdout)
        except Exception:
            qa_result["platformCheckRaw"] = (proc.stdout + proc.stderr).strip()[:600]

    if look_py.exists():
        contact_sheet_path.parent.mkdir(parents=True, exist_ok=True)
        proc = subprocess.run(
            [py, str(look_py), str(video_path), "-o", str(contact_sheet_path), "--tiles", "3x2", "--overwrite", "--json-brief"],
            env=env,
            capture_output=True,
            text=True,
        )
        if proc.returncode == 0 and contact_sheet_path.exists():
            qa_result["contactSheet"] = str(contact_sheet_path)
        else:
            qa_result["lookError"] = (proc.stdout + proc.stderr).strip()[:400]

    return qa_result


def main() -> None:
    parser = argparse.ArgumentParser(description="Build, master, and QA-check a 9:16 Short video.")
    parser.add_argument("--storyboard", type=Path, default=ROOT_DIR / "project" / "storyboard.json")
    parser.add_argument("--engine", choices=["remotion", "ffmpeg"], default="remotion")
    parser.add_argument("-o", "--output", type=Path)
    parser.add_argument("--ensure-sfx", action="store_true")
    parser.add_argument("--no-master", action="store_true")
    parser.add_argument("--no-qa", action="store_true")
    args = parser.parse_args()

    sfx_dir = ROOT_DIR / "public" / "sfx"
    if args.ensure_sfx or not (sfx_dir / "boom.wav").exists():
        generate_library(sfx_dir)

    sb = json.loads(args.storyboard.read_text(encoding="utf-8"))
    slug = sb.get("slug", "short")
    output_path = args.output or (ROOT_DIR / "output" / f"{slug}.mp4")

    if args.engine == "remotion":
        render_remotion(args.storyboard, output_path)
        if not args.no_master and sb.get("voiceover"):
            master_result = master_file(output_path, output_path)
            print("Loudness master:", json.dumps(master_result))
    else:
        render_ffmpeg_short(args.storyboard, output_path, master=not args.no_master)

    if not args.no_qa:
        sheet = ROOT_DIR / "output" / f"{slug}_qa_sheet.png"
        qa = run_qa(output_path, sheet)
        print(json.dumps(qa, indent=2))


if __name__ == "__main__":
    main()
