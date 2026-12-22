"""Engine B: Ultra-fast pure-FFmpeg 9:16 Shorts renderer reading project/storyboard.json.

Uses Ken Burns smooth supersampled zoompan, xfade scene transitions, ASS karaoke burn-in,
voiceover + auto-ducked ambient drone + timed SFX hits, and -14 LUFS mastering.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import tempfile
from pathlib import Path

from env_tools import ROOT_DIR, get_ffmpeg
from master_audio import master_file
from tts import group_chunks, write_ass_karaoke


def _escape_ffmpeg_path(p: Path) -> str:
    # Escape drive colon & backslashes for FFmpeg subtitles filter on Windows
    s = str(p.resolve()).replace("\\", "/")
    return s.replace(":", "\\:").replace("'", "\\'")


def _zoompan_expr(motion: str, frames: int, fps: int) -> str:
    f = max(1, frames)
    if motion == "zoom-out":
        z = f"1.18-0.15*on/{f}"
        x = "iw/2-(iw/zoom/2)"
        y = "ih/2-(ih/zoom/2)"
    elif motion == "pan-left":
        z = "1.16"
        x = f"(iw-iw/zoom)*(1-on/{f})"
        y = "ih/2-(ih/zoom/2)"
    elif motion == "pan-right":
        z = "1.16"
        x = f"(iw-iw/zoom)*(on/{f})"
        y = "ih/2-(ih/zoom/2)"
    elif motion == "pan-up":
        z = "1.16"
        x = "iw/2-(iw/zoom/2)"
        y = f"(ih-ih/zoom)*(1-on/{f})"
    elif motion == "pan-down":
        z = "1.16"
        x = "iw/2-(iw/zoom/2)"
        y = f"(ih-ih/zoom)*(on/{f})"
    else:  # zoom-in / drift-zoom
        z = f"1.03+0.15*on/{f}"
        x = "iw/2-(iw/zoom/2)"
        y = "ih/2-(ih/zoom/2)"
    return f"zoompan=z='{z}':x='{x}':y='{y}':d={f}:s=1080x1920:fps={fps}"


def render_ffmpeg_short(storyboard_path: Path, output_path: Path, master: bool = True) -> Path:
    sb = json.loads(storyboard_path.read_text(encoding="utf-8"))
    public_dir = ROOT_DIR / "public"
    ffmpeg = get_ffmpeg()

    fps = int(sb.get("fps", 30))
    theme = sb.get("theme", "ancient-gold")
    scenes = sb.get("scenes", [])
    captions = sb.get("captions", [])
    if not scenes:
        raise ValueError("Storyboard has no scenes.")

    total_sec = float(sb.get("durationSec") or max(s["endSec"] for s in scenes))
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="short_ff_") as tmpdir:
        tmp = Path(tmpdir)
        clip_paths: list[Path] = []
        clip_durs: list[float] = []

        # 1. Render each scene clip with supersampled Ken Burns
        for idx, scene in enumerate(scenes):
            media_path = public_dir / scene["media"]
            dur = max(0.5, float(scene["endSec"]) - float(scene["startSec"]))
            # Add tiny overlap pad for xfade between scenes
            xfade_pad = 0.3 if idx < len(scenes) - 1 else 0.0
            clip_dur = dur + xfade_pad
            frames = int(round(clip_dur * fps))
            clip_out = tmp / f"scene_{idx:02d}.mp4"

            if scene.get("mediaType") == "video":
                vf = (
                    f"scale=1080:1920:force_original_aspect_ratio=increase,"
                    f"crop=1080:1920,fps={fps},format=yuv420p"
                )
                cmd = [
                    ffmpeg, "-y", "-hide_banner", "-loglevel", "error",
                    "-stream_loop", "-1", "-i", str(media_path),
                    "-t", f"{clip_dur:.3f}", "-an",
                    "-vf", vf,
                    "-c:v", "libx264", "-preset", "fast", "-crf", "18",
                    str(clip_out),
                ]
            else:
                zp = _zoompan_expr(scene.get("motion", "zoom-in"), frames, fps)
                vf = (
                    f"scale=2160:3840:force_original_aspect_ratio=increase,"
                    f"crop=2160:3840,{zp},format=yuv420p"
                )
                cmd = [
                    ffmpeg, "-y", "-hide_banner", "-loglevel", "error",
                    "-i", str(media_path),
                    "-vf", vf,
                    "-t", f"{clip_dur:.3f}",
                    "-c:v", "libx264", "-preset", "fast", "-crf", "18",
                    str(clip_out),
                ]
            subprocess.run(cmd, check=True)
            clip_paths.append(clip_out)
            clip_durs.append(clip_dur)

        # 2. Stitch scenes with xfade + vignette + ASS karaoke captions
        ass_path = tmp / "captions.ass"
        if captions:
            chunks = group_chunks(captions, chunk_size=int(sb.get("captionChunkSize", 3)))
            write_ass_karaoke(chunks, ass_path, theme=theme)

        stitched_v = tmp / "video_only.mp4"
        v_cmd = [ffmpeg, "-y", "-hide_banner", "-loglevel", "error"]
        for cp in clip_paths:
            v_cmd += ["-i", str(cp)]

        fc_parts: list[str] = []
        if len(clip_paths) == 1:
            last_v = "[0:v]"
        else:
            offset = 0.0
            prev = "[0:v]"
            for i in range(1, len(clip_paths)):
                offset += clip_durs[i - 1] - 0.3
                out_tag = f"[v{i}]"
                fc_parts.append(
                    f"{prev}[{i}:v]xfade=transition=fade:duration=0.3:offset={max(0.1, offset):.3f}{out_tag}"
                )
                prev = out_tag
            last_v = prev

        post_filters = ["vignette=PI/4"]
        if captions:
            post_filters.append(f"ass='{_escape_ffmpeg_path(ass_path)}'")
        post_filters.append("format=yuv420p")
        fc_parts.append(f"{last_v}{','.join(post_filters)}[vfinal]")

        v_cmd += [
            "-filter_complex", ";".join(fc_parts),
            "-map", "[vfinal]",
            "-t", f"{total_sec:.3f}",
            "-c:v", "libx264", "-preset", "medium", "-crf", "18",
            str(stitched_v),
        ]
        subprocess.run(v_cmd, check=True)

        # 3. Mix audio (voiceover + ducked music + timed SFX)
        audio_inputs: list[tuple[Path, str]] = []
        voice_rel = sb.get("voiceover")
        music_rel = sb.get("music")
        sfx_list = sb.get("sfx", [])

        if voice_rel:
            audio_inputs.append((public_dir / voice_rel, "voice"))
        if music_rel:
            audio_inputs.append((public_dir / music_rel, "music"))
        for cue in sfx_list:
            audio_inputs.append((public_dir / cue["src"], f"sfx:{cue['atSec']}:{cue.get('volume', 0.5)}"))

        if not audio_inputs:
            subprocess.run(
                [ffmpeg, "-y", "-hide_banner", "-loglevel", "error", "-i", str(stitched_v), "-c", "copy", str(output_path)],
                check=True,
            )
            return output_path

        mix_cmd = [ffmpeg, "-y", "-hide_banner", "-loglevel", "error", "-i", str(stitched_v)]
        a_filters: list[str] = []
        mix_labels: list[str] = []

        for idx, (path_obj, kind) in enumerate(audio_inputs, start=1):
            if kind == "music":
                mix_cmd += ["-stream_loop", "-1", "-i", str(path_obj)]
                vol = float(sb.get("musicVolume", 0.22))
                fade_start = max(0.0, total_sec - 1.2)
                a_filters.append(
                    f"[{idx}:a]atrim=0:{total_sec:.3f},volume={vol:.3f},afade=t=out:st={fade_start:.3f}:d=1.2[a{idx}]"
                )
                mix_labels.append(f"[a{idx}]")
            elif kind == "voice":
                mix_cmd += ["-i", str(path_obj)]
                vol = float(sb.get("voiceoverVolume", 1.0))
                a_filters.append(f"[{idx}:a]volume={vol:.3f}[a{idx}]")
                mix_labels.append(f"[a{idx}]")
            else:
                _, at_s, vol_s = kind.split(":")
                delay_ms = max(0, int(round(float(at_s) * 1000)))
                mix_cmd += ["-i", str(path_obj)]
                a_filters.append(
                    f"[{idx}:a]volume={float(vol_s):.3f},adelay={delay_ms}|{delay_ms}[a{idx}]"
                )
                mix_labels.append(f"[a{idx}]")

        a_filters.append(
            f"{''.join(mix_labels)}amix=inputs={len(mix_labels)}:duration=longest:normalize=0,atrim=0:{total_sec:.3f}[afinal]"
        )

        raw_out = tmp / "pre_master.mp4"
        mix_cmd += [
            "-filter_complex", ";".join(a_filters),
            "-map", "0:v", "-map", "[afinal]",
            "-c:v", "copy",
            "-c:a", "aac", "-ac", "2", "-b:a", "192k", "-ar", "48000",
            "-shortest", "-movflags", "+faststart",
            str(raw_out),
        ]
        subprocess.run(mix_cmd, check=True)

        if master:
            master_file(raw_out, output_path)
        else:
            output_path.write_bytes(raw_out.read_bytes())

    return output_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Render 9:16 Short via pure FFmpeg.")
    parser.add_argument("--storyboard", type=Path, default=ROOT_DIR / "project" / "storyboard.json")
    parser.add_argument("-o", "--output", type=Path, default=ROOT_DIR / "output" / "short_ffmpeg.mp4")
    parser.add_argument("--no-master", action="store_true")
    args = parser.parse_args()

    out = render_ffmpeg_short(args.storyboard, args.output, master=not args.no_master)
    print(json.dumps({"rendered": str(out)}, indent=2))


if __name__ == "__main__":
    main()
