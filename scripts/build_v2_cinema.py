"""Build V2 Cinema Audio & Storyboard for Jambavan & Hanuman Ji Short.

Upgrades from V1:
  - Warm, deep, human-sounding voice: en-US-BrianMultilingualNeural (one smooth continuous take!)
  - Precision 0.50s dramatic pause right before "वे हमारे जीवन के जाम्बवंत हैं"
  - Studio tube-mic vocal mastering chain (warm chest EQ, de-harshing, broadcast compression, subtle room)
  - REAL Public-Domain Bass Bansuri (bansuri_bass.ogg) keyed to E — soaring phrase on Awakening!
  - REAL Ocean Waves (ocean_waves.ogg) hugging the seashore scenes
  - REAL Bronze Singing Bowl (singing_bowl.ogg) timed to Hook, Awakening, and Closing
  - Ultra-soft harmonic E-key sub-tanpura bed matching the real Bansuri's exact pitch
  - Sidechain ducking so the flute swells organically in pauses and after the final word!
"""

from __future__ import annotations

import asyncio
import json
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from env_tools import ROOT_DIR, get_ffmpeg, probe_duration
from tts import group_chunks, synthesize, write_srt

ASSET_DIR = ROOT_DIR / "public" / "assets" / "jambavan_hanuman_elders"
REAL_AUDIO = ASSET_DIR / "real_audio"
SR = 48000

VOICE = "en-US-BrianMultilingualNeural"
RATE = "+0%"
PITCH = "-3Hz"

FULL_SCRIPT_PARTS = (
    "क्या आप जानते हैं? "
    "एक श्राप की वजह से महाबली हनुमान भी अपनी असीमित शक्तियाँ भूल गए थे। "
    "लंका पार करने से पहले वे समुद्र किनारे चुपचाप बैठे थे। "
    "तभी वानर सेना के सबसे बुज़ुर्ग, जाम्बवंत जी, आगे आए। "
    "उन्होंने हनुमान जी को कोई नई ताकत नहीं दी — "
    "उन्होंने बस उन्हें याद दिलाया कि वे असल में कौन हैं। "
    "इसीलिए जीवन में बुज़ुर्गों का होना बेहद ज़रूरी है। "
    "जब ज़िंदगी की मुश्किलों में हम खुद पर शक करने लगते हैं, "
    "तब हमारे बुज़ुर्ग ही हमें वो ताकत याद दिलाते हैं, जो हमारे अंदर पहले से होती है। "
    "वे सिर्फ उम्र में बड़े नहीं होते।"
)

PART2_TEXT = "वे हमारे जीवन के जाम्बवंत हैं। उनका सम्मान करें... और उनकी बात सुनें।"

EMPHASIS_WORDS = {
    "हनुमान",
    "असीमित",
    "शक्तियाँ",
    "जाम्बवंत",
    "ताकत",
    "याद",
    "बुज़ुर्गों",
    "बुज़ुर्ग",
    "सम्मान",
    "कौन",
}


def make_e_key_sub_bed(duration: float, swell_sec: float, out_wav: Path) -> None:
    """Ultra-warm, subtle harmonic E-key tanpura/cello sub-bed matching real E Bass Bansuri."""
    n = int(SR * duration)
    t = np.linspace(0, duration, n, endpoint=False)
    swell = 1.0 / (1.0 + np.exp(-(t - swell_sec) / 1.6))

    # E1=41.20 (subtle sub warmth), E2=82.41, B2=123.47, E3=164.81, gentle 5th breathing
    lfo1 = 0.72 + 0.28 * np.sin(2.0 * np.pi * 0.08 * t)
    lfo2 = 0.65 + 0.35 * np.sin(2.0 * np.pi * 0.11 * t + 1.2)
    bed = (
        0.38 * np.sin(2.0 * np.pi * 82.41 * t) * lfo1
        + 0.24 * np.sin(2.0 * np.pi * 123.47 * t) * lfo2 * (0.35 + 0.65 * swell)
        + 0.18 * np.sin(2.0 * np.pi * 164.81 * t) * (0.28 + 0.72 * swell)
        + 0.16 * np.sin(2.0 * np.pi * 41.20 * t) * swell
    )
    fade_in = int(SR * 1.5)
    fade_out = int(SR * 2.5)
    env = np.ones(n, dtype=np.float64)
    env[:fade_in] = np.linspace(0.0, 1.0, fade_in)
    env[-fade_out:] = np.linspace(1.0, 0.0, fade_out)
    sig = bed * env
    peak = float(np.max(np.abs(sig))) or 1.0
    pcm = np.clip((sig / peak) * 0.7 * 32767.0, -32768, 32767).astype(np.int16)
    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())


async def build_voiceover() -> tuple[Path, list[dict], float, float]:
    raw1 = ASSET_DIR / "_v2_p1.mp3"
    raw2 = ASSET_DIR / "_v2_p2.mp3"

    w1 = await synthesize(FULL_SCRIPT_PARTS, raw1, voice=VOICE, rate=RATE, pitch=PITCH)
    w2 = await synthesize(PART2_TEXT, raw2, voice=VOICE, rate="-4%", pitch="-4Hz")

    ffmpeg = get_ffmpeg()
    d1_end = (w1[-1]["endSec"] + 0.10) if w1 else probe_duration(raw1)
    d2_start = max(0.0, w2[0]["startSec"] - 0.05) if w2 else 0.0
    d2_end = (w2[-1]["endSec"] + 0.25) if w2 else probe_duration(raw2)

    p1_wav = ASSET_DIR / "_v2_p1.wav"
    p2_wav = ASSET_DIR / "_v2_p2.wav"

    # Trim edges tightly + insert exact 0.50s pause before "वे हमारे जीवन के जाम्बवंत हैं"
    subprocess.run(
        [
            ffmpeg, "-y", "-hide_banner", "-loglevel", "error", "-i", str(raw1),
            "-af", f"atrim=start=0:end={d1_end:.3f},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,apad=pad_dur=0.50",
            str(p1_wav),
        ],
        check=True,
    )
    subprocess.run(
        [
            ffmpeg, "-y", "-hide_banner", "-loglevel", "error", "-i", str(raw2),
            "-af", f"atrim=start={d2_start:.3f}:end={d2_end:.3f},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo",
            str(p2_wav),
        ],
        check=True,
    )

    p1_dur = probe_duration(p1_wav)
    vo_raw = ASSET_DIR / "_v2_vo_raw.wav"
    vo_master = ASSET_DIR / "voiceover_v2.wav"

    subprocess.run(
        [
            ffmpeg, "-y", "-hide_banner", "-loglevel", "error",
            "-i", str(p1_wav), "-i", str(p2_wav),
            "-filter_complex", "[0:a][1:a]concat=n=2:v=0:a=1[out]",
            "-map", "[out]", str(vo_raw),
        ],
        check=True,
    )

    # Studio Tube-Mic Vocal Mastering Chain (removes robotic harshness, adds warm human intimacy)
    vocal_chain = (
        "highpass=f=68,"
        "equalizer=f=130:width_type=o:w=1.3:g=3.2,"
        "equalizer=f=290:width_type=o:w=1.4:g=-1.6,"
        "equalizer=f=3200:width_type=o:w=1.6:g=-1.9,"
        "equalizer=f=7200:width_type=o:w=1.6:g=1.4,"
        "acompressor=threshold=-20dB:ratio=2.8:attack=14:release=160:makeup=2.2,"
        "aecho=0.82:0.86:19|34:0.065|0.032,"
        "alimiter=limit=0.92"
    )
    subprocess.run(
        [
            ffmpeg, "-y", "-hide_banner", "-loglevel", "error",
            "-i", str(vo_raw), "-af", vocal_chain, "-ar", "48000", "-ac", "2", str(vo_master),
        ],
        check=True,
    )

    merged = list(w1)
    for w in w2:
        merged.append(
            {
                "word": w["word"],
                "startSec": round(p1_dur + (w["startSec"] - d2_start), 3),
                "endSec": round(p1_dur + (w["endSec"] - d2_start), 3),
            }
        )
    for c in merged:
        if c["word"].strip("।?,—.-…") in EMPHASIS_WORDS:
            c["emphasis"] = True

    vo_dur = probe_duration(vo_master)
    pause_at = round(d1_end, 3)

    # Clean temps
    for f in [raw1, raw2, p1_wav, p2_wav, vo_raw]:
        f.unlink(missing_ok=True)

    return vo_master, merged, vo_dur, pause_at


def find_phrase(caps: list[dict], target: list[str], min_sec: float = 0.0) -> float:
    for i in range(len(caps) - len(target) + 1):
        if caps[i]["startSec"] < min_sec:
            continue
        win = [caps[i + j]["word"].strip("।?,—.-…") for j in range(len(target))]
        if win == target:
            return float(caps[i]["startSec"])
    raise ValueError(f"Phrase not found: {target}")


def build_cinema_score_and_mix(
    vo_master: Path,
    total_sec: float,
    t_awake: float,
    t_doubt: float,
    t_close: float,
) -> Path:
    """Build real acoustic soundscape + sidechain-ducked bansuri/ocean/bowl bed + voiceover."""
    ffmpeg = get_ffmpeg()
    e_bed = ASSET_DIR / "_e_sub_bed.wav"
    make_e_key_sub_bed(total_sec, swell_sec=t_awake - 0.8, out_wav=e_bed)

    bansuri = REAL_AUDIO / "bansuri_bass.ogg"
    ocean = REAL_AUDIO / "ocean_waves.ogg"
    bowl = REAL_AUDIO / "singing_bowl.ogg"

    score_wav = ASSET_DIR / "music_v2_acoustic.wav"
    # Act 1: bansuri_bass 0:00..0:21 (calm meditative), Act 2: bansuri_bass 0:34..1:10 (soaring, deeply moving!)
    act1_len = max(6.0, t_awake + 1.5)
    act2_start = max(1.0, t_awake - 1.5)
    act2_len = max(10.0, total_sec - act2_start + 1.0)
    xfade_d = 3.0

    fade_out_st = max(0.5, total_sec - 2.6)
    d_awake_ms = int(round(t_awake * 1000))
    d_close_ms = int(round(t_close * 1000))

    # Build layered acoustic score (NO voice yet)
    fc = (
        # Real bass bansuri Act 1 (meditative)
        f"[0:a]atrim=start=0:end={act1_len + xfade_d:.3f},asetpts=PTS-STARTPTS,"
        f"highpass=f=110,lowpass=f=5500,volume=0.82,"
        f"aecho=0.85:0.88:65|150:0.24|0.14[b1];"
        # Real bass bansuri Act 2 (soaring emotional rise)
        f"[0:a]atrim=start=34.0:end={34.0 + act2_len:.3f},asetpts=PTS-STARTPTS,"
        f"highpass=f=110,lowpass=f=6000,volume=1.08,"
        f"aecho=0.85:0.90:75|175|310:0.28|0.18|0.10[b2];"
        # Seamless crossfade between meditative and soaring bansuri
        f"[b1][b2]acrossfade=d={xfade_d}:c1=tri:c2=tri,atrim=0:{total_sec:.3f},"
        f"afade=t=in:st=0:d=1.2,afade=t=out:st={fade_out_st:.3f}:d=2.6[bansuri];"
        # Real crashing ocean waves (gentle under seashore, softer during modern courtyard)
        f"[1:a]atrim=start=2.0:end={2.0 + total_sec:.3f},asetpts=PTS-STARTPTS,"
        f"highpass=f=80,lowpass=f=2200,"
        f"volume='if(lt(t,{t_doubt:.2f}),0.22,if(lt(t,{t_close:.2f}),0.07,0.13))':eval=frame,"
        f"afade=t=in:st=0:d=1.4,afade=t=out:st={fade_out_st:.3f}:d=2.6[ocean];"
        # Warm harmonic E-key sub-tanpura bed matching the E bass bansuri
        f"[2:a]atrim=0:{total_sec:.3f},volume=0.34,"
        f"afade=t=in:st=0:d=1.5,afade=t=out:st={fade_out_st:.3f}:d=2.5[ebed];"
        # Three real bronze singing bowl strikes (hook, awakening, closing)
        f"[3:a]atrim=start=0:end=6.8,asetpts=PTS-STARTPTS,volume=0.36,afade=t=out:st=4.2:d=2.6,adelay=100|100[bowl1];"
        f"[3:a]atrim=start=0:end=6.8,asetpts=PTS-STARTPTS,volume=0.40,afade=t=out:st=4.2:d=2.6,adelay={d_awake_ms}|{d_awake_ms}[bowl2];"
        f"[3:a]atrim=start=0:end=7.5,asetpts=PTS-STARTPTS,volume=0.42,afade=t=out:st=4.8:d=2.7,adelay={d_close_ms}|{d_close_ms}[bowl3];"
        # Combine acoustic score layers
        f"[bansuri][ocean][ebed][bowl1][bowl2][bowl3]amix=inputs=6:duration=longest:normalize=0,"
        f"atrim=0:{total_sec:.3f},aresample=48000,aformat=channel_layouts=stereo[score]"
    )

    subprocess.run(
        [
            ffmpeg, "-y", "-hide_banner", "-loglevel", "error",
            "-i", str(bansuri),
            "-i", str(ocean),
            "-i", str(e_bed),
            "-i", str(bowl),
            "-filter_complex", fc,
            "-map", "[score]", str(score_wav),
        ],
        check=True,
    )

    # Now create final cinema mix: voiceover + sidechain-ducked acoustic score!
    final_mix = ASSET_DIR / "final_audio_v2.wav"
    mix_fc = (
        f"[0:a]apad=whole_dur={total_sec:.3f},asplit=2[vo_main][vo_sc];"
        f"[1:a]volume=0.58[bed];"
        f"[bed][vo_sc]sidechaincompress=threshold=0.025:ratio=4.5:attack=45:release=420:makeup=1[bed_ducked];"
        f"[vo_main][bed_ducked]amix=inputs=2:duration=first:normalize=0,atrim=0:{total_sec:.3f}[out]"
    )
    subprocess.run(
        [
            ffmpeg, "-y", "-hide_banner", "-loglevel", "error",
            "-i", str(vo_master),
            "-i", str(score_wav),
            "-filter_complex", mix_fc,
            "-map", "[out]", "-ar", "48000", "-ac", "2", str(final_mix),
        ],
        check=True,
    )

    e_bed.unlink(missing_ok=True)
    return final_mix


def main() -> None:
    vo_master, caps, vo_dur, pause_at = asyncio.run(build_voiceover())
    total_sec = round(vo_dur + 2.2, 2)  # serene 2.2s bansuri + diya breath tail at end!

    (ASSET_DIR / "captions.json").write_text(json.dumps(caps, indent=2, ensure_ascii=False), encoding="utf-8")
    write_srt(group_chunks(caps, chunk_size=3), ASSET_DIR / "captions.srt")

    t_scene2 = find_phrase(caps, ["लंका", "पार"], 4.0)
    t_scene3 = find_phrase(caps, ["तभी", "वानर"], 8.0)
    t_scene4 = find_phrase(caps, ["उन्होंने", "बस"], 13.0)
    t_scene5 = find_phrase(caps, ["जब", "ज़िंदगी"], 20.0)
    t_scene6 = find_phrase(caps, ["तब", "हमारे"], 25.0)
    t_scene7 = find_phrase(caps, ["वे", "हमारे", "जीवन"], 32.0)

    final_mix = build_cinema_score_and_mix(
        vo_master, total_sec, t_awake=t_scene4, t_doubt=t_scene5, t_close=t_scene7
    )

    storyboard = {
        "title": "जाम्बवंत और हनुमान जी — जीवन में बुज़ुर्गों का महत्व",
        "slug": "jambavan_hanuman_elders_v2",
        "fps": 30,
        "width": 1080,
        "height": 1920,
        "durationSec": total_sec,
        "theme": "ancient-gold",
        "brandingText": "Roots of Character  |  Ashutosh S. Bhakare",
        "hookText": "Roots of Character:\nEthics from Ancient India",
        "hookDurationSec": 5.6,
        "bloomAtSecs": [round(t_scene4, 2), round(t_scene7, 2)],
        "closingCard": {
            "lines": [
                "बुज़ुर्गों का सम्मान करें।",
                "अपनी जड़ों को सहेजें।",
            ],
            "author": "— आशुतोष एस. भाकरे",
            "startSec": round(t_scene7 + 0.3, 2),
        },
        # Use pre-mixed, sidechain-ducked real acoustic cinema track directly!
        "voiceover": "assets/jambavan_hanuman_elders/final_audio_v2.wav",
        "voiceoverVolume": 1.0,
        "particles": True,
        "progressBar": True,
        "vignette": True,
        "captionChunkSize": 3,
        "scenes": [
            {
                "id": "scene_01_hook",
                "media": "assets/jambavan_hanuman_elders/scene_01.jpg",
                "startSec": 0.0,
                "endSec": round(t_scene2, 3),
                "motion": "zoom-in",
                "transition": "cut",
            },
            {
                "id": "scene_02_shore",
                "media": "assets/jambavan_hanuman_elders/scene_02.jpg",
                "startSec": round(t_scene2, 3),
                "endSec": round(t_scene3, 3),
                "motion": "pan-right",
                "transition": "crossfade",
                "transitionDurationSec": 0.55,
            },
            {
                "id": "scene_03_jambavan",
                "media": "assets/jambavan_hanuman_elders/scene_03.jpg",
                "startSec": round(t_scene3, 3),
                "endSec": round(t_scene4, 3),
                "motion": "zoom-in",
                "transition": "crossfade",
                "transitionDurationSec": 0.55,
            },
            {
                "id": "scene_04_awakening",
                "media": "assets/jambavan_hanuman_elders/scene_04.jpg",
                "startSec": round(t_scene4, 3),
                "endSec": round(t_scene5, 3),
                "motion": "zoom-out",
                "transition": "flash",
                "transitionDurationSec": 0.45,
            },
            {
                "id": "scene_05_doubt",
                "media": "assets/jambavan_hanuman_elders/scene_05.jpg",
                "startSec": round(t_scene5, 3),
                "endSec": round(t_scene6, 3),
                "motion": "drift-zoom",
                "transition": "crossfade",
                "transitionDurationSec": 0.6,
            },
            {
                "id": "scene_06_elder_hand",
                "media": "assets/jambavan_hanuman_elders/scene_06.jpg",
                "startSec": round(t_scene6, 3),
                "endSec": round(t_scene7, 3),
                "motion": "zoom-in",
                "transition": "crossfade",
                "transitionDurationSec": 0.55,
            },
            {
                "id": "scene_07_closing",
                "media": "assets/jambavan_hanuman_elders/scene_07.jpg",
                "startSec": round(t_scene7, 3),
                "endSec": total_sec,
                "motion": "zoom-in",
                "transition": "crossfade",
                "transitionDurationSec": 0.65,
            },
        ],
        "captions": caps,
        "sfx": [],
    }

    sb_path = ROOT_DIR / "project" / "storyboard.json"
    sb_path.write_text(json.dumps(storyboard, indent=2, ensure_ascii=False), encoding="utf-8")

    print(
        json.dumps(
            {
                "voice": VOICE,
                "voiceoverSec": round(vo_dur, 3),
                "totalSec": total_sec,
                "pauseAtSec": pause_at,
                "finalMix": str(final_mix),
                "sceneCuts": [
                    {"id": s["id"], "start": s["startSec"], "end": s["endSec"]}
                    for s in storyboard["scenes"]
                ],
            },
            indent=2,
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
