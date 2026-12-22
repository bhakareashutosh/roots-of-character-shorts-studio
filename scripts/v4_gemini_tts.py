"""Generate V4 STUDIO-GRADE Hindi voiceover using Gemini 3.8 Flash TTS (native human emotion!).

Saves raw audio/wav bytes directly (no double-header click!), polishes gently,
and extracts word/sentence timings via Gemini multimodal audio understanding.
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

ASSET_DIR = ROOT_DIR / "public" / "assets" / "jambavan_hanuman_elders"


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


def generate_voiceover(client: genai.Client) -> Path:
    prompt = (
        "Read the following Hindi script aloud in a deeply warm, calm, clear, authentic Indian male documentary narrator voice. "
        "Speak with genuine human emotion, reverence, and quiet wisdom — never robotic or rushed. "
        "Keep every word crisp and natural in native Indian Hindi. "
        "Take a clear half-second dramatic pause right before saying 'वे हमारे जीवन के जाम्बवंत हैं'. "
        "Read ONLY the script below, with no extra intro or outro commentary:\n\n"
        "क्या आप जानते हैं? एक श्राप की वजह से महाबली हनुमान भी अपनी असीमित शक्तियाँ भूल गए थे।\n\n"
        "लंका पार करने से पहले वे समुद्र किनारे चुपचाप बैठे थे। "
        "तभी वानर सेना के सबसे बुज़ुर्ग जाम्बवंत जी आगे आए। "
        "उन्होंने हनुमान जी को कोई नई ताकत नहीं दी — उन्होंने बस उन्हें याद दिलाया कि वे असल में कौन हैं।\n\n"
        "इसीलिए जीवन में बुज़ुर्गों का होना बेहद ज़रूरी है। "
        "जब ज़िंदगी की मुश्किलों में हम खुद पर शक करने लगते हैं, तब हमारे बुज़ुर्ग ही हमें वो ताकत याद दिलाते हैं जो हमारे अंदर पहले से होती है।\n\n"
        "वे सिर्फ उम्र में बड़े नहीं होते... "
        "वे हमारे जीवन के जाम्बवंत हैं। "
        "उनका सम्मान करें, और उनकी बात सुनें।"
    )

    resp = client.models.generate_content(
        model="gemini-3.8-flash-tts",
        contents=prompt,
        config=types.GenerateContentConfig(
            response_modalities=["AUDIO"],
            speech_config=types.SpeechConfig(
                voice_config=types.VoiceConfig(
                    prebuilt_voice_config=types.PrebuiltVoiceConfig(voice_name="Orus")
                )
            ),
        ),
    )

    part = resp.candidates[0].content.parts[0]
    data = part.inline_data.data
    mime = part.inline_data.mime_type
    print(f"Received audio: {len(data)} bytes, mime={mime}")

    raw_wav = ASSET_DIR / "vo_v4_gemini_raw.wav"
    if "wav" in mime.lower():
        raw_wav.write_bytes(data)
    else:
        import wave
        with wave.open(str(raw_wav), "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(24000)
            wf.writeframes(data)

    # Gentle silky studio vocal polish (zero pumping, zero artificial echo!)
    ffmpeg = get_ffmpeg()
    clean_wav = ASSET_DIR / "vo_v4_gemini_clean.wav"
    af = (
        "highpass=f=65,"
        "equalizer=f=125:width_type=o:w=1.3:g=1.8,"
        "equalizer=f=280:width_type=o:w=1.5:g=-1.0,"
        "equalizer=f=3600:width_type=o:w=1.5:g=1.2,"
        "acompressor=threshold=-20dB:ratio=2.2:attack=18:release=180:makeup=1.5,"
        "alimiter=limit=0.95"
    )
    subprocess.run(
        [
            ffmpeg, "-y", "-hide_banner", "-loglevel", "error",
            "-i", str(raw_wav), "-af", af, "-ar", "48000", "-ac", "2", str(clean_wav),
        ],
        check=True,
    )
    dur = probe_duration(clean_wav)
    print(f"Cleaned V4 voiceover saved: {clean_wav} ({dur:.2f}s)")
    return clean_wav


def align_word_timestamps(client: genai.Client, audio_path: Path) -> list[dict]:
    """Use Gemini 3.8 Flash audio understanding to extract accurate word-level timestamps in JSON."""
    dur = probe_duration(audio_path)
    audio_bytes = audio_path.read_bytes()

    # Downmix to tiny mono mp3 for super fast upload/inline analysis
    ffmpeg = get_ffmpeg()
    tmp_mp3 = ASSET_DIR / "_vo_v4_align.mp3"
    subprocess.run(
        [ffmpeg, "-y", "-hide_banner", "-loglevel", "error", "-i", str(audio_path), "-ac", "1", "-ar", "16000", "-b:a", "48k", str(tmp_mp3)],
        check=True,
    )
    mp3_bytes = tmp_mp3.read_bytes()
    tmp_mp3.unlink(missing_ok=True)

    align_prompt = (
        f"Listen carefully to this Hindi narration audio (total duration {dur:.2f} seconds). "
        "Return ONLY a valid JSON array of objects, one per spoken word in exact order, with exact timestamps in seconds: "
        '[{"word": "क्या", "startSec": 0.12, "endSec": 0.35}, ...]. '
        "Keep every word in Devanagari Hindi matching the spoken words. No markdown fences, no extra text."
    )

    resp = client.models.generate_content(
        model="gemini-3.8-flash",
        contents=[
            types.Part.from_bytes(data=mp3_bytes, mime_type="audio/mpeg"),
            align_prompt,
        ],
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            temperature=0.0,
        ),
    )
    txt = resp.text.strip()
    words = json.loads(txt)
    if not isinstance(words, list) or not words:
        raise ValueError("Alignment did not return a non-empty JSON list.")
    print(f"Aligned {len(words)} words (first={words[0]}, last={words[-1]})")
    return words


def main() -> None:
    api_key = get_api_key()
    client = genai.Client(api_key=api_key, http_options={"api_version": "v1beta"})
    clean_wav = generate_voiceover(client)
    words = align_word_timestamps(client, clean_wav)
    out_caps = ASSET_DIR / "captions_v4_gemini.json"
    out_caps.write_text(json.dumps(words, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Saved word timestamps -> {out_caps}")


if __name__ == "__main__":
    main()
