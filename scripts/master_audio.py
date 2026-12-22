"""Two-pass EBU R128 loudness mastering (-14 LUFS) for YouTube Shorts / Reels / TikTok."""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
from pathlib import Path

from env_tools import get_ffmpeg


def measure_loudness(media_path: Path, target_i: float = -14.0, target_tp: float = -1.5, target_lra: float = 11.0) -> dict:
    ffmpeg = get_ffmpeg()
    af = f"loudnorm=I={target_i}:TP={target_tp}:LRA={target_lra}:print_format=json"
    cmd = [ffmpeg, "-hide_banner", "-i", str(media_path), "-af", af, "-f", "null", "-"]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=True)
    match = re.search(r"\{\s*\"input_i\"[\s\S]*?\}", proc.stderr)
    if not match:
        raise RuntimeError(f"Could not parse loudnorm JSON from FFmpeg output:\n{proc.stderr[-600:]}")
    return json.loads(match.group(0))


def master_file(
    input_path: Path,
    output_path: Path,
    target_i: float = -14.0,
    target_tp: float = -1.5,
    target_lra: float = 11.0,
) -> dict:
    stats = measure_loudness(input_path, target_i, target_tp, target_lra)
    ffmpeg = get_ffmpeg()

    af = (
        f"loudnorm=I={target_i}:TP={target_tp}:LRA={target_lra}"
        f":measured_I={stats['input_i']}"
        f":measured_LRA={stats['input_lra']}"
        f":measured_TP={stats['input_tp']}"
        f":measured_thresh={stats['input_thresh']}"
        f":offset={stats['target_offset']}"
        f":linear=true:print_format=summary"
    )

    in_place = input_path.resolve() == output_path.resolve()
    actual_out = output_path.with_suffix(".master_tmp" + output_path.suffix) if in_place else output_path
    actual_out.parent.mkdir(parents=True, exist_ok=True)

    is_audio_only = input_path.suffix.lower() in {".wav", ".mp3", ".m4a", ".aac", ".flac", ".ogg"}
    cmd = [ffmpeg, "-y", "-hide_banner", "-loglevel", "error", "-i", str(input_path)]
    if is_audio_only:
        cmd += ["-af", af, "-ar", "48000", str(actual_out)]
    else:
        cmd += [
            "-c:v",
            "copy",
            "-af",
            af,
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-ar",
            "48000",
            "-movflags",
            "+faststart",
            str(actual_out),
        ]

    subprocess.run(cmd, check=True)
    if in_place:
        os.replace(actual_out, output_path)

    after = measure_loudness(output_path, target_i, target_tp, target_lra)
    return {
        "input": str(input_path),
        "output": str(output_path),
        "before_lufs": stats["input_i"],
        "after_lufs": after["input_i"],
        "after_true_peak": after["input_tp"],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Master video/audio to -14 LUFS for Shorts/Reels/TikTok.")
    parser.add_argument("input", type=Path)
    parser.add_argument("-o", "--output", type=Path, help="Output path (defaults to in-place overwrite)")
    parser.add_argument("--lufs", type=float, default=-14.0)
    parser.add_argument("--tp", type=float, default=-1.5)
    args = parser.parse_args()

    out = args.output or args.input
    result = master_file(args.input, out, target_i=args.lufs, target_tp=args.tp)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
