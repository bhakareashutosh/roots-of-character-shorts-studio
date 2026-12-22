"""Generate audio assets for Episode 2: Shri Ram & Bharat — True Brotherly Love.

1. Pure native Indian Hindi voiceover via gemini-3.8-flash-tts ('Orus') — ~36-40s!
2. Custom Lyria 4 Indian classical Bansuri + Tanpura + Strings score!
3. Exact Devanagari word-level timestamps via gemini-3.8-flash!
"""

from __future__ import annotations

import base64
import json
import os
import subprocess
import sys
import wave
from pathlib import Path

from google import genai
from google.genai import types

sys.path.insert(0, str(Path(__file__).resolve().parent))
from env_tools import ROOT_DIR, get_ffmpeg, probe_duration

ASSET_DIR = ROOT_DIR / "public" / "assets" / "ram_bharat_brotherly_love"
ASSET_DIR.mkdir(parents=True, exist_ok=True)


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


def generate_tts(client: genai.Client) -> Path:
    # Keep prompt concise with clear sentinel OR pure Hindi!
    # We'll test pure Hindi directly with punctuation-driven emotion so it never speaks English directions!
    script_hindi = (
        "वनवास के दौरान, जब श्रीराम को पता चला कि भरत उन्हें वापस ले जाने आ रहे हैं… "
        "तो उन्होंने वनदेवी से कहा, "
        "'देवी, जिस रास्ते से हम आए हैं, वहाँ के सारे काँटे और पत्थर हटा दीजिए।'\n\n"
        "वनदेवी ने पूछा, "
        "'प्रभु, क्या आपके भाई इतने कोमल हैं कि काँटे भी नहीं सह सकते?'\n\n"
        "श्रीराम मुस्कुराए… और धीरे से बोले, "
        "'नहीं… वे मुझसे भी ज़्यादा मजबूत हैं। "
        "लेकिन अगर उन्होंने ये काँटे देखे, तो वे खुद को कोसेंगे कि मेरी इस पीड़ा की वजह वे हैं।'\n\n"
        "और भरत ने भी चौदह साल ज़मीन के नीचे रहकर, सिंहासन पर श्रीराम की पादुकाएँ रखीं। "
        "यही है… एक भाई का दूसरे भाई के प्रति सच्चा प्रेम।"
    )

    resp = client.models.generate_content(
        model="gemini-3.8-flash-tts",
        contents=script_hindi,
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
    raw_wav = ASSET_DIR / "vo_raw.wav"
    if "wav" in mime.lower():
        raw_wav.write_bytes(data)
    else:
        with wave.open(str(raw_wav), "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(24000)
            wf.writeframes(data)

    ffmpeg = get_ffmpeg()
    clean_wav = ASSET_DIR / "vo_clean.wav"
    af = (
        "highpass=f=65,"
        "equalizer=f=125:width_type=o:w=1.3:g=1.8,"
        "equalizer=f=280:width_type=o:w=1.5:g=-1.0,"
        "equalizer=f=3600:width_type=o:w=1.5:g=1.1,"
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
    print(f"TTS saved -> {clean_wav} ({dur:.2f}s, mime={mime})")
    return clean_wav


def generate_lyria_score(client_v1: genai.Client) -> Path:
    prompt = (
        "A tender, deeply emotional, sacred Indian classical instrumental film score about selfless brotherly love. "
        "Gentle acoustic tanpura drone with a warm, breathy solo bass bansuri bamboo flute playing a soulful Rag Yaman / Bhupali inspired melody. "
        "First 18 seconds: calm, intimate, serene and contemplative. "
        "From 18 seconds to 36 seconds: swells gently with heartfelt emotion, warm delicate Indian strings, and deeply moving bansuri phrasing. "
        "Final seconds: peaceful, lingering, slowly fading single bansuri note and soft tanpura resonance. "
        "Pure instrumental, NO vocals, NO drums, NO percussion, NO EDM."
    )
    res = client_v1.interactions.create(model="lyria-4", input=prompt)
    out_audio = getattr(res, "output_audio", None)
    if not out_audio:
        raise RuntimeError(f"Lyria 4 returned no output_audio (status={getattr(res, 'status', None)})")
    data = out_audio.data
    if isinstance(data, str):
        data = base64.b64decode(data)
    dst = ASSET_DIR / "lyria4_score.mp3"
    dst.write_bytes(data)
    print(f"Lyria 4 saved -> {dst} ({probe_duration(dst):.2f}s, {len(data)} bytes)")
    return dst


def align_words(client: genai.Client, audio_path: Path) -> list[dict]:
    dur = probe_duration(audio_path)
    ffmpeg = get_ffmpeg()
    tmp_mp3 = ASSET_DIR / "_align.mp3"
    subprocess.run(
        [ffmpeg, "-y", "-hide_banner", "-loglevel", "error", "-i", str(audio_path), "-ac", "1", "-ar", "16000", "-b:a", "48k", str(tmp_mp3)],
        check=True,
    )
    mp3_bytes = tmp_mp3.read_bytes()
    tmp_mp3.unlink(missing_ok=True)

    prompt = (
        f"Listen carefully to this Hindi narration audio (total duration {dur:.2f} seconds). "
        "Return ONLY a valid JSON array of objects, one per spoken word in exact order, with accurate timestamps in seconds: "
        '[{"word": "वनवास", "startSec": 0.12, "endSec": 0.45}, ...]. '
        "Keep every word in Devanagari Hindi matching the spoken audio. Strictly within 0.00 to "
        f"{dur:.2f}. No markdown fences, no commentary."
    )
    resp = client.models.generate_content(
        model="gemini-3.8-flash",
        contents=[types.Part.from_bytes(data=mp3_bytes, mime_type="audio/mpeg"), prompt],
        config=types.GenerateContentConfig(response_mime_type="application/json", temperature=0.0),
    )
    words = json.loads(resp.text.strip())
    if not isinstance(words, list) or not words:
        raise ValueError("Empty word alignment returned.")

    emphasis_set = {
        "श्रीराम", "भरत", "वनदेवी", "काँटे", "पत्थर", "कोमल",
        "मजबूत", "पीड़ा", "चौदह", "पादुकाएँ", "सच्चा", "प्रेम",
    }
    for w in words:
        w["startSec"] = round(max(0.0, min(dur, float(w["startSec"]))), 3)
        w["endSec"] = round(max(w["startSec"] + 0.06, min(dur, float(w["endSec"]))), 3)
        if w["word"].strip("।?,—.-…'\"") in emphasis_set:
            w["emphasis"] = True
    out = ASSET_DIR / "captions.json"
    out.write_text(json.dumps(words, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Aligned {len(words)} words -> {out}")
    return words


def main() -> None:
    key = get_api_key()
    client_beta = genai.Client(api_key=key, http_options={"api_version": "v1beta"})
    client_v1 = genai.Client(api_key=key)

    vo = generate_tts(client_beta)
    generate_lyria_score(client_v1)
    align_words(client_beta, vo)


if __name__ == "__main__":
    main()
