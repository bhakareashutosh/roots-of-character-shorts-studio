"""Build V3 TRUE MOVING CINEMA Short: Gemini Omni 1.2 Flash 1080p clips + Lyria 4 score + Remotion."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from env_tools import ROOT_DIR, get_ffmpeg, probe_duration

ASSET_DIR = ROOT_DIR / "public" / "assets" / "jambavan_hanuman_elders"


def mix_v3_audio(total_sec: float, t_awake: float, t_doubt: float, t_close: float) -> Path:
    """Mix studio voiceover + custom Lyria 4 Indian score + whisper of ocean waves with sidechain ducking."""
    ffmpeg = get_ffmpeg()
    vo = ASSET_DIR / "voiceover_v2.wav"
    lyria = ASSET_DIR / "lyria4_score.mp3"
    ocean = ASSET_DIR / "real_audio" / "ocean_waves.ogg"
    out = ASSET_DIR / "final_audio_v3_lyria4.wav"

    fade_out_st = max(0.5, total_sec - 3.0)
    # Sidechain-duck the gorgeous Lyria 4 score gently under speech so it swells in pauses & after final word!
    fc = (
        f"[0:a]apad=whole_dur={total_sec:.3f},asplit=2[vo_main][vo_sc];"
        f"[1:a]atrim=start=0:end={total_sec:.3f},asetpts=PTS-STARTPTS,"
        f"afade=t=in:st=0:d=0.8,afade=t=out:st={fade_out_st:.3f}:d=3.0,"
        f"volume=0.62[music_raw];"
        f"[2:a]atrim=start=2.0:end={2.0 + total_sec:.3f},asetpts=PTS-STARTPTS,"
        f"highpass=f=90,lowpass=f=1900,"
        f"volume='if(lt(t,{t_doubt:.2f}),0.14,if(lt(t,{t_close:.2f}),0.03,0.08))':eval=frame,"
        f"afade=t=in:st=0:d=1.2,afade=t=out:st={fade_out_st:.3f}:d=3.0[ocean];"
        f"[music_raw][ocean]amix=inputs=2:duration=longest:normalize=0,aresample=48000,aformat=channel_layouts=stereo[bed];"
        f"[bed][vo_sc]sidechaincompress=threshold=0.028:ratio=4.2:attack=40:release=450:makeup=1.08[bed_ducked];"
        f"[vo_main][bed_ducked]amix=inputs=2:duration=first:normalize=0,atrim=0:{total_sec:.3f}[out]"
    )

    subprocess.run(
        [
            ffmpeg, "-y", "-hide_banner", "-loglevel", "error",
            "-i", str(vo),
            "-i", str(lyria),
            "-i", str(ocean),
            "-filter_complex", fc,
            "-map", "[out]", "-ar", "48000", "-ac", "2", str(out),
        ],
        check=True,
    )
    return out


def main() -> None:
    sb_path = ROOT_DIR / "project" / "storyboard.json"
    sb = json.loads(sb_path.read_text(encoding="utf-8"))

    # Use V3 video clips wherever generated successfully (fallback gracefully to high-res still if any failed)
    for idx, scene in enumerate(sb["scenes"], start=1):
        vid_name = f"video_{idx:02d}.mp4"
        vid_path = ASSET_DIR / vid_name
        if vid_path.exists() and vid_path.stat().st_size > 100_000:
            scene["media"] = f"assets/jambavan_hanuman_elders/{vid_name}"
            scene["mediaType"] = "video"
            dur = probe_duration(vid_path)
            print(f"Scene {idx}: VIDEO ({vid_name}, {dur:.2f}s, {round(vid_path.stat().st_size/1024/1024, 1)} MB)")
        else:
            scene["mediaType"] = "image"
            print(f"Scene {idx}: IMAGE FALLBACK ({scene['media']})")

    total_sec = float(sb["durationSec"])
    t_awake = sb["scenes"][3]["startSec"]
    t_doubt = sb["scenes"][4]["startSec"]
    t_close = sb["scenes"][6]["startSec"]

    audio_v3 = mix_v3_audio(total_sec, t_awake=t_awake, t_doubt=t_doubt, t_close=t_close)
    sb["slug"] = "jambavan_hanuman_elders_v3_omni_lyria4"
    sb["voiceover"] = "assets/jambavan_hanuman_elders/final_audio_v3_lyria4.wav"
    sb["voiceoverVolume"] = 1.0
    sb["sfx"] = []
    # Gentle motion on video clips stays subtle & cinematic
    for s in sb["scenes"]:
        if s.get("mediaType") == "video":
            s["motion"] = "zoom-in"

    sb_path.write_text(json.dumps(sb, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"V3 audio mixed -> {audio_v3}")
    print(f"Updated storyboard -> {sb_path} (slug={sb['slug']})")


if __name__ == "__main__":
    main()
