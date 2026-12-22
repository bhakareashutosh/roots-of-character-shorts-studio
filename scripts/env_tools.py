"""Shared environment & binary path discovery for Shorts Video Studio."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent


def _candidate_bin_dirs() -> list[Path]:
    dirs = [
        ROOT_DIR / "tools" / "bin",
        ROOT_DIR / "node_modules" / "@remotion" / "compositor-win32-x64-msvc",
    ]
    return [d for d in dirs if d.exists()]


def get_binary(name: str) -> str:
    exe = f"{name}.exe" if os.name == "nt" and not name.endswith(".exe") else name
    for d in _candidate_bin_dirs():
        candidate = d / exe
        if candidate.exists():
            return str(candidate)
    found = shutil.which(name) or shutil.which(exe)
    if found:
        return found
    raise FileNotFoundError(
        f"Could not locate '{name}'. Checked tools/bin, Remotion compositor, and PATH."
    )


def get_ffmpeg() -> str:
    return get_binary("ffmpeg")


def get_ffprobe() -> str:
    return get_binary("ffprobe")


def get_python() -> str:
    venv_py = ROOT_DIR / ".venv" / "Scripts" / "python.exe"
    if venv_py.exists():
        return str(venv_py)
    return shutil.which("python") or "python"


def ensure_tools_on_path(env: dict[str, str] | None = None) -> dict[str, str]:
    merged = dict(os.environ if env is None else env)
    prepend = [str(d) for d in _candidate_bin_dirs()]
    venv_scripts = ROOT_DIR / ".venv" / "Scripts"
    if venv_scripts.exists():
        prepend.append(str(venv_scripts))
    existing = merged.get("PATH", "")
    merged["PATH"] = os.pathsep.join(prepend + ([existing] if existing else []))
    return merged


def probe_media(path: str | Path) -> dict:
    ffprobe = get_ffprobe()
    cmd = [
        ffprobe,
        "-v",
        "quiet",
        "-print_format",
        "json",
        "-show_format",
        "-show_streams",
        str(path),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=True)
    return json.loads(proc.stdout)


def probe_duration(path: str | Path) -> float:
    info = probe_media(path)
    dur = info.get("format", {}).get("duration")
    if dur is not None:
        return float(dur)
    for stream in info.get("streams", []):
        if "duration" in stream:
            return float(stream["duration"])
    return 0.0
