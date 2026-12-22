"""Assemble Episode 2: Shri Ram & Bharat — True Brotherly Love.

Mixes Gemini 3.8 Flash TTS Hindi narration + Lyria 4 Bansuri/Tanpura score
with zero pumping (gentle EQ pocket at 1.9 kHz + subtle outro swell),
aligns all 6 cohesive 9:16 scenes tightly to spoken words, and writes
project/ep2_storyboard.json.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from env_tools import ROOT_DIR, get_ffmpeg, probe_duration
from tts import group_chunks, write_srt

ASSET_DIR = ROOT_DIR / "public" / "assets" / "ram_bharat_brotherly_love"


def find_phrase(caps: list[dict], keywords: list[str], min_sec: float = 0.0) -> float:
    for i in range(len(caps) - len(keywords) + 1):
        if caps[i]["startSec"] < min_sec:
            continue
        win = [caps[i + j]["word"].strip("।?,—.-…'\"") for j in range(len(keywords))]
        if win == keywords:
            return float(caps[i]["startSec"])
    for c in caps:
        if c["startSec"] >= min_sec and keywords[0] in c["word"]:
            return float(c["startSec"])
    raise ValueError(f"Phrase not found: {keywords}")


def mix_zero_pump_audio(vo: Path, music: Path, out: Path, total_sec: float, vo_dur: float) -> None:
    ffmpeg = get_ffmpeg()
    fade_out_st = max(0.5, total_sec - 2.6)
    swell_st = max(0.0, vo_dur - 0.5)

    # Zero-pumping velvet mix:
    # - Voice upfront & crisp (1.06)
    # - Lyria 4 at 0.30 with gentle -3.5 dB vocal pocket at 1.9 kHz
    # - Swells smoothly up to 0.58 over the closing title card outro, then fades peacefully!
    fc = (
        f"[0:a]apad=whole_dur={total_sec:.3f},volume=1.06[vo];"
        f"[1:a]atrim=start=0:end={total_sec:.3f},asetpts=PTS-STARTPTS,"
        f"equalizer=f=1900:width_type=o:w=2.0:g=-3.5,"
        f"equalizer=f=110:width_type=o:w=1.2:g=1.2,"
        f"volume='if(lt(t,{swell_st:.2f}),0.30,min(0.58,0.30+(t-{swell_st:.2f})*0.20))':eval=frame,"
        f"afade=t=in:st=0:d=0.8,afade=t=out:st={fade_out_st:.3f}:d=2.6[music];"
        f"[vo][music]amix=inputs=2:duration=first:normalize=0,atrim=0:{total_sec:.3f}[out]"
    )
    subprocess.run(
        [
            ffmpeg, "-y", "-hide_banner", "-loglevel", "error",
            "-i", str(vo), "-i", str(music),
            "-filter_complex", fc,
            "-map", "[out]", "-ar", "48000", "-ac", "2", str(out),
        ],
        check=True,
    )


def main() -> None:
    vo = ASSET_DIR / "vo_clean.wav"
    music = ASSET_DIR / "lyria4_score.mp3"
    caps = json.loads((ASSET_DIR / "captions.json").read_text(encoding="utf-8"))

    vo_dur = probe_duration(vo)
    music_dur = probe_duration(music)
    total_sec = round(min(music_dur, vo_dur + 3.0), 2)

    final_audio = ASSET_DIR / "final_audio.wav"
    mix_zero_pump_audio(vo, music, final_audio, total_sec, vo_dur)
    write_srt(group_chunks(caps, chunk_size=3), ASSET_DIR / "captions.srt")

    t_s2 = find_phrase(caps, ["तो", "उन्होंने"], 4.0)
    t_s3 = find_phrase(caps, ["वन", "देवी", "ने"], 11.0)
    t_s4 = find_phrase(caps, ["श्री", "राम"], 18.0)
    t_s5 = find_phrase(caps, ["और", "भरत"], 28.0)
    t_s6 = round(max(vo_dur - 1.2, find_phrase(caps, ["सच्चा", "प्रेम"], 36.0) - 0.5), 2)

    storyboard = {
        "title": "श्रीराम और भरत — सच्चा भ्रातृप्रेम",
        "slug": "ram_bharat_brotherly_love",
        "fps": 30,
        "width": 1080,
        "height": 1920,
        "durationSec": total_sec,
        "theme": "ancient-gold",
        "brandingText": "Roots of Character  |  Ashutosh S. Bhakare",
        "hookText": "Roots of Character:\nBy Ashutosh S. Bhakare",
        "hookDurationSec": 4.4,
        "bloomAtSecs": [round(t_s2 + 1.2, 2), round(t_s4, 2)],
        "closingCard": {
            "lines": [
                "Roots of Character",
            ],
            "author": "— By Ashutosh S. Bhakare",
            "startSec": t_s6,
        },
        "voiceover": "assets/ram_bharat_brotherly_love/final_audio.wav",
        "voiceoverVolume": 1.0,
        "particles": True,
        "progressBar": True,
        "vignette": True,
        "captionChunkSize": 3,
        "scenes": [
            {
                "id": "s1_forest_arrival",
                "media": "assets/ram_bharat_brotherly_love/scene_01.jpg",
                "startSec": 0.0,
                "endSec": round(t_s2, 3),
                "motion": "zoom-in",
                "transition": "cut",
            },
            {
                "id": "s2_vandevi_prayer",
                "media": "assets/ram_bharat_brotherly_love/scene_02.jpg",
                "startSec": round(t_s2, 3),
                "endSec": round(t_s3, 3),
                "motion": "pan-right",
                "transition": "crossfade",
                "transitionDurationSec": 0.55,
            },
            {
                "id": "s3_vandevi_wonder",
                "media": "assets/ram_bharat_brotherly_love/scene_03.jpg",
                "startSec": round(t_s3, 3),
                "endSec": round(t_s4, 3),
                "motion": "zoom-in",
                "transition": "crossfade",
                "transitionDurationSec": 0.5,
            },
            {
                "id": "s4_ram_compassion",
                "media": "assets/ram_bharat_brotherly_love/scene_04.jpg",
                "startSec": round(t_s4, 3),
                "endSec": round(t_s5, 3),
                "motion": "drift-zoom",
                "transition": "crossfade",
                "transitionDurationSec": 0.65,
            },
            {
                "id": "s5_bharat_padukas",
                "media": "assets/ram_bharat_brotherly_love/scene_05.jpg",
                "startSec": round(t_s5, 3),
                "endSec": t_s6,
                "motion": "zoom-out",
                "transition": "crossfade",
                "transitionDurationSec": 0.6,
            },
            {
                "id": "s6_closing_card",
                "media": "assets/ram_bharat_brotherly_love/scene_06.jpg",
                "startSec": t_s6,
                "endSec": total_sec,
                "motion": "zoom-in",
                "transition": "crossfade",
                "transitionDurationSec": 0.75,
            },
        ],
        "captions": caps,
        "sfx": [],
    }

    sb_path = ROOT_DIR / "project" / "ep2_storyboard.json"
    sb_path.write_text(json.dumps(storyboard, indent=2, ensure_ascii=False), encoding="utf-8")

    print(
        json.dumps(
            {
                "vo_dur": round(vo_dur, 2),
                "total_sec": total_sec,
                "word_count": len(caps),
                "scenes": [
                    {"id": s["id"], "start": s["startSec"], "end": s["endSec"], "dur": round(s["endSec"] - s["startSec"], 2)}
                    for s in storyboard["scenes"]
                ],
                "storyboard": str(sb_path),
            },
            indent=2,
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
