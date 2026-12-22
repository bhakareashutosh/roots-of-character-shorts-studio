"""Build V4 MASTER CINEMA Short:
  - Pure native Indian Hindi voiceover from Gemini 3.8 Flash TTS ('Orus') — trimmed cleanly at 27.85s!
  - Exact millisecond word-level alignment via Gemini 3.8 Flash
  - Zero-pumping transparent mix: Lyria 4 Bansuri/Tanpura/Strings + subtle EQ pocket + whisper of ocean waves
  - All 6 real 1080p Gemini Omni 1.2 Flash video clips + Scene 2 pan-right art tightly synced to exact beats!
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

from google import genai
from google.genai import types

sys.path.insert(0, str(Path(__file__).resolve().parent))
from env_tools import ROOT_DIR, get_ffmpeg, probe_duration
from tts import group_chunks, write_srt

ASSET_DIR = ROOT_DIR / "public" / "assets" / "jambavan_hanuman_elders"

EMPHASIS_WORDS = {
    "हनुमान",
    "असीमित",
    "शक्तियाँ",
    "शक्तियां",
    "जाम्बवंत",
    "ताकत",
    "याद",
    "बुज़ुर्गों",
    "बुज़ुर्ग",
    "सम्मान",
    "कौन",
}


def get_api_key() -> str:
    key = os.environ.get("GEMINI_API_KEY")
    if not key and os.name == "nt":
        import winreg
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Environment") as reg:
                key, _ = winreg.QueryValueEx(reg, "GEMINI_API_KEY")
        except Exception:
            pass
    if not key:
        raise RuntimeError("GEMINI_API_KEY not found.")
    return key


def trim_voiceover(src: Path, dst: Path, start_sec: float = 27.85) -> float:
    ffmpeg = get_ffmpeg()
    subprocess.run(
        [
            ffmpeg, "-y", "-hide_banner", "-loglevel", "error",
            "-ss", f"{start_sec:.3f}", "-i", str(src),
            "-af", "asetpts=PTS-STARTPTS,afade=t=in:st=0:d=0.08",
            "-ar", "48000", "-ac", "2", str(dst),
        ],
        check=True,
    )
    dur = probe_duration(dst)
    print(f"Trimmed pure Hindi voiceover -> {dst} ({dur:.2f}s)")
    return dur


def align_words(audio_path: Path) -> list[dict]:
    client = genai.Client(api_key=get_api_key(), http_options={"api_version": "v1beta"})
    dur = probe_duration(audio_path)

    ffmpeg = get_ffmpeg()
    tmp_mp3 = ASSET_DIR / "_v4_align.mp3"
    subprocess.run(
        [ffmpeg, "-y", "-hide_banner", "-loglevel", "error", "-i", str(audio_path), "-ac", "1", "-ar", "16000", "-b:a", "48k", str(tmp_mp3)],
        check=True,
    )
    mp3_bytes = tmp_mp3.read_bytes()
    tmp_mp3.unlink(missing_ok=True)

    prompt = (
        f"Listen carefully to this Hindi narration audio (total duration {dur:.2f} seconds). "
        "Return ONLY a valid JSON array of objects, one per spoken word in exact order, with accurate timestamps in seconds: "
        '[{"word": "क्या", "startSec": 0.12, "endSec": 0.35}, ...]. '
        "Every word must be in Devanagari Hindi matching the speech. Use startSec/endSec strictly within 0.00 to "
        f"{dur:.2f}. No markdown fences, no commentary."
    )
    resp = client.models.generate_content(
        model="gemini-3.8-flash",
        contents=[
            types.Part.from_bytes(data=mp3_bytes, mime_type="audio/mpeg"),
            prompt,
        ],
        config=types.GenerateContentConfig(response_mime_type="application/json", temperature=0.0),
    )
    words = json.loads(resp.text.strip())
    if not isinstance(words, list) or not words:
        raise ValueError("Empty word alignment returned.")
    # Clamp & mark emphasis
    for w in words:
        w["startSec"] = round(max(0.0, min(dur, float(w["startSec"]))), 3)
        w["endSec"] = round(max(w["startSec"] + 0.06, min(dur, float(w["endSec"]))), 3)
        if w["word"].strip("।?,—.-…") in EMPHASIS_WORDS:
            w["emphasis"] = True
    return words


def find_phrase(caps: list[dict], keywords: list[str], min_sec: float = 0.0) -> float:
    for i in range(len(caps) - len(keywords) + 1):
        if caps[i]["startSec"] < min_sec:
            continue
        win = [caps[i + j]["word"].strip("।?,—.-…") for j in range(len(keywords))]
        if win == keywords:
            return float(caps[i]["startSec"])
    # Fallback substring search on first keyword
    for c in caps:
        if c["startSec"] >= min_sec and keywords[0] in c["word"]:
            return float(c["startSec"])
    raise ValueError(f"Could not locate phrase: {keywords}")


def mix_zero_pump_cinema(vo: Path, total_sec: float, vo_dur: float, t_doubt: float, t_close: float) -> Path:
    """Transparent, velvety, ZERO-PUMPING theatrical cinema mix!"""
    ffmpeg = get_ffmpeg()
    lyria = ASSET_DIR / "lyria4_score.mp3"
    ocean = ASSET_DIR / "real_audio" / "ocean_waves.ogg"
    out = ASSET_DIR / "final_audio_v4_master.wav"

    fade_out_st = max(0.5, total_sec - 2.8)
    swell_st = max(0.0, vo_dur - 0.6)

    # Smooth volume ramp (NO pumping compressor!):
    # 0.28 gently under speech -> rises softly to 0.56 over the final 2.8s closing diya tail!
    # Gentle EQ scoop at 1.9 kHz (-3.5 dB) carves a velvet pocket for the Hindi voice!
    fc = (
        f"[0:a]apad=whole_dur={total_sec:.3f},volume=1.08[vo];"
        f"[1:a]atrim=start=0:end={total_sec:.3f},asetpts=PTS-STARTPTS,"
        f"equalizer=f=1900:width_type=o:w=2.0:g=-3.5,"
        f"equalizer=f=110:width_type=o:w=1.2:g=1.2,"
        f"volume='if(lt(t,{swell_st:.2f}),0.30,min(0.56,0.30+(t-{swell_st:.2f})*0.18))':eval=frame,"
        f"afade=t=in:st=0:d=0.8,afade=t=out:st={fade_out_st:.3f}:d=2.8[music];"
        f"[2:a]atrim=start=2.0:end={2.0 + total_sec:.3f},asetpts=PTS-STARTPTS,"
        f"highpass=f=90,lowpass=f=1700,"
        f"volume='if(lt(t,{t_doubt:.2f}),0.11,if(lt(t,{t_close:.2f}),0.02,0.07))':eval=frame,"
        f"afade=t=in:st=0:d=1.2,afade=t=out:st={fade_out_st:.3f}:d=2.8[ocean];"
        f"[vo][music][ocean]amix=inputs=3:duration=first:normalize=0,atrim=0:{total_sec:.3f}[out]"
    )

    subprocess.run(
        [
            ffmpeg, "-y", "-hide_banner", "-loglevel", "error",
            "-i", str(vo), "-i", str(lyria), "-i", str(ocean),
            "-filter_complex", fc,
            "-map", "[out]", "-ar", "48000", "-ac", "2", str(out),
        ],
        check=True,
    )
    print(f"Mixed zero-pump cinema master -> {out} ({probe_duration(out):.2f}s)")
    return out


def main() -> None:
    src_vo = ASSET_DIR / "vo_v4_gemini_clean.wav"
    hindi_vo = ASSET_DIR / "vo_v4_hindi_only.wav"
    vo_dur = trim_voiceover(src_vo, hindi_vo, start_sec=27.85)
    total_sec = round(vo_dur + 2.8, 2)  # serene 2.8s Lyria 4 closing diya exhale

    caps = align_words(hindi_vo)
    (ASSET_DIR / "captions_v4_hindi.json").write_text(json.dumps(caps, indent=2, ensure_ascii=False), encoding="utf-8")
    write_srt(group_chunks(caps, chunk_size=3), ASSET_DIR / "captions_v4_hindi.srt")

    t_scene2 = find_phrase(caps, ["लंका"], 3.0)
    t_scene3 = find_phrase(caps, ["तभी"], 7.0)
    t_scene4 = find_phrase(caps, ["उन्होंने", "बस"], 12.0)
    t_scene5 = find_phrase(caps, ["जब"], 19.0)
    t_scene6 = find_phrase(caps, ["तब"], 24.0)
    t_scene7 = find_phrase(caps, ["वे", "हमारे"], 30.0) if any("वे" in c["word"] for c in caps if c["startSec"] >= 30.0) else find_phrase(caps, ["जाम्बवंत"], 30.0)

    # Mix zero-pump cinema audio
    final_audio = mix_zero_pump_cinema(hindi_vo, total_sec, vo_dur, t_doubt=t_scene5, t_close=t_scene7)

    storyboard = {
        "title": "जाम्बवंत और हनुमान जी — जीवन में बुज़ुर्गों का महत्व",
        "slug": "jambavan_hanuman_elders_v4_cinema_master",
        "fps": 30,
        "width": 1080,
        "height": 1920,
        "durationSec": total_sec,
        "theme": "ancient-gold",
        "brandingText": "Roots of Character  |  Ashutosh S. Bhakare",
        "hookText": "Roots of Character:\nEthics from Ancient India",
        "hookDurationSec": 5.2,
        "bloomAtSecs": [round(t_scene4, 2), round(t_scene7, 2)],
        "closingCard": {
            "lines": [
                "बुज़ुर्गों का सम्मान करें।",
                "अपनी जड़ों को सहेजें।",
            ],
            "author": "— आशुतोष एस. भाकरे",
            "startSec": round(t_scene7 + 0.25, 2),
        },
        "voiceover": "assets/jambavan_hanuman_elders/final_audio_v4_master.wav",
        "voiceoverVolume": 1.0,
        "particles": True,
        "progressBar": True,
        "vignette": True,
        "captionChunkSize": 3,
        "scenes": [
            {"id": "s1", "media": "assets/jambavan_hanuman_elders/video_01.mp4", "mediaType": "video", "startSec": 0.0, "endSec": round(t_scene2, 3), "motion": "zoom-in", "transition": "cut"},
            {"id": "s2", "media": "assets/jambavan_hanuman_elders/scene_02.jpg", "mediaType": "image", "startSec": round(t_scene2, 3), "endSec": round(t_scene3, 3), "motion": "pan-right", "transition": "crossfade", "transitionDurationSec": 0.5},
            {"id": "s3", "media": "assets/jambavan_hanuman_elders/video_03.mp4", "mediaType": "video", "startSec": round(t_scene3, 3), "endSec": round(t_scene4, 3), "motion": "zoom-in", "transition": "crossfade", "transitionDurationSec": 0.5},
            {"id": "s4", "media": "assets/jambavan_hanuman_elders/video_04.mp4", "mediaType": "video", "startSec": round(t_scene4, 3), "endSec": round(t_scene5, 3), "motion": "zoom-in", "transition": "flash", "transitionDurationSec": 0.45},
            {"id": "s5", "media": "assets/jambavan_hanuman_elders/video_05.mp4", "mediaType": "video", "startSec": round(t_scene5, 3), "endSec": round(t_scene6, 3), "motion": "zoom-in", "transition": "crossfade", "transitionDurationSec": 0.55},
            {"id": "s6", "media": "assets/jambavan_hanuman_elders/video_06.mp4", "mediaType": "video", "startSec": round(t_scene6, 3), "endSec": round(t_scene7, 3), "motion": "zoom-in", "transition": "crossfade", "transitionDurationSec": 0.5},
            {"id": "s7", "media": "assets/jambavan_hanuman_elders/video_07.mp4", "mediaType": "video", "startSec": round(t_scene7, 3), "endSec": total_sec, "motion": "zoom-in", "transition": "crossfade", "transitionDurationSec": 0.6},
        ],
        "captions": caps,
        "sfx": [],
    }

    sb_path = ROOT_DIR / "project" / "storyboard.json"
    sb_path.write_text(json.dumps(storyboard, indent=2, ensure_ascii=False), encoding="utf-8")

    print(
        json.dumps(
            {
                "vo_dur": round(vo_dur, 2),
                "total_sec": total_sec,
                "word_count": len(caps),
                "final_audio": str(final_audio),
                "scenes": [{"id": s["id"], "start": s["startSec"], "end": s["endSec"], "dur": round(s["endSec"] - s["startSec"], 2)} for s in storyboard["scenes"]],
            },
            indent=2,
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
