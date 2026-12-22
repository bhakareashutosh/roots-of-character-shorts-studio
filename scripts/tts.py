"""Zero-cost neural TTS + exact word-level caption generator powered by Edge-TTS.

Generates:
  - voiceover.mp3 (or .wav)
  - captions.json (Remotion WordCaption[] array: {word, startSec, endSec})
  - captions.srt  (Standard SRT grouped into punchy short-form chunks)
  - captions.ass  (Styled 1080x1920 safe-zone karaoke ASS for FFmpeg burn-in)
"""

from __future__ import annotations

import argparse
import asyncio
import json
import re
from pathlib import Path

import edge_tts
import pysubs2

from env_tools import probe_duration

VOICE_PRESETS: dict[str, dict[str, str]] = {
    "ancient-deep": {
        "voice": "en-US-ChristopherNeural",
        "rate": "-4%",
        "pitch": "-4Hz",
        "desc": "Deep dramatic narrator ideal for ancient history & mysteries",
    },
    "cinematic-uk": {
        "voice": "en-GB-RyanNeural",
        "rate": "-2%",
        "pitch": "-2Hz",
        "desc": "Authoritative British documentary narrator",
    },
    "viral-male": {
        "voice": "en-US-AndrewMultilingualNeural",
        "rate": "+6%",
        "pitch": "+0Hz",
        "desc": "Crisp, punchy high-retention Shorts storyteller (male)",
    },
    "viral-female": {
        "voice": "en-US-AvaMultilingualNeural",
        "rate": "+5%",
        "pitch": "+0Hz",
        "desc": "Warm, engaging modern Shorts narrator (female)",
    },
    "epic-male": {
        "voice": "en-US-SteffanNeural",
        "rate": "+0%",
        "pitch": "-2Hz",
        "desc": "Balanced, commanding voice for epics & explainers",
    },
    "hindi-dramatic": {
        "voice": "hi-IN-MadhurNeural",
        "rate": "+3%",
        "pitch": "-2Hz",
        "desc": "Clear dramatic Hindi/Hinglish male narrator",
    },
    "hindi-female": {
        "voice": "hi-IN-SwaraNeural",
        "rate": "+3%",
        "pitch": "+0Hz",
        "desc": "Clear Hindi/Hinglish female narrator",
    },
}


async def synthesize(
    text: str,
    audio_out: Path,
    voice: str,
    rate: str = "+0%",
    pitch: str = "+0Hz",
) -> list[dict]:
    audio_out.parent.mkdir(parents=True, exist_ok=True)
    clean_text = re.sub(r"\s+", " ", text).strip()
    comm = edge_tts.Communicate(
        clean_text,
        voice=voice,
        rate=rate,
        pitch=pitch,
        boundary="WordBoundary",
    )

    words: list[dict] = []
    with audio_out.open("wb") as audio_file:
        async for chunk in comm.stream():
            ctype = chunk.get("type")
            if ctype == "audio":
                audio_file.write(chunk["data"])
            elif ctype == "WordBoundary":
                start_sec = chunk["offset"] / 10_000_000.0
                dur_sec = chunk["duration"] / 10_000_000.0
                word_text = str(chunk.get("text", "")).strip()
                if word_text:
                    words.append(
                        {
                            "word": word_text,
                            "startSec": round(start_sec, 3),
                            "endSec": round(start_sec + max(dur_sec, 0.08), 3),
                        }
                    )

    # Fallback if a specific voice only emits SentenceBoundary
    if not words:
        duration = probe_duration(audio_out)
        tokens = clean_text.split()
        if tokens and duration > 0:
            step = duration / len(tokens)
            for idx, tok in enumerate(tokens):
                words.append(
                    {
                        "word": tok,
                        "startSec": round(idx * step, 3),
                        "endSec": round((idx + 1) * step, 3),
                    }
                )
    return words


def group_chunks(words: list[dict], chunk_size: int = 3) -> list[list[dict]]:
    chunks: list[list[dict]] = []
    current: list[dict] = []
    for w in words:
        prev = current[-1] if current else None
        gap = (w["startSec"] - prev["endSec"]) if prev else 0.0
        prev_punct = bool(prev and re.search(r"[.!?,;:—]$", prev["word"]))
        char_len = sum(len(x["word"]) + 1 for x in current)
        if (
            len(current) >= chunk_size
            or (current and gap > 0.38)
            or (current and prev_punct)
            or (current and char_len + len(w["word"]) > 22)
        ):
            chunks.append(current)
            current = []
        current.append(w)
    if current:
        chunks.append(current)
    return chunks


def write_srt(chunks: list[list[dict]], srt_path: Path) -> None:
    subs = pysubs2.SSAFile()
    for ch in chunks:
        start_ms = int(ch[0]["startSec"] * 1000)
        end_ms = int(ch[-1]["endSec"] * 1000)
        text = " ".join(w["word"] for w in ch)
        subs.append(pysubs2.SSAEvent(start=start_ms, end=max(end_ms, start_ms + 120), text=text))
    subs.save(str(srt_path), format_="srt")


def write_ass_karaoke(
    chunks: list[list[dict]],
    ass_path: Path,
    theme: str = "ancient-gold",
) -> None:
    # ASS colors are &HAABBGGRR
    palette = {
        "ancient-gold": ("&H0051C4F5", "&H00FFFFFF", "&H0006080A"),  # gold active, white base
        "hormozi-pop": ("&H0000E6FF", "&H00FFFFFF", "&H00000000"),   # yellow active
        "crimson-myth": ("&H003A45FF", "&H00F7F5F5", "&H00050309"),  # crimson active
        "clean-doc": ("&H00FA A560".replace(" ", ""), "&H00FFFFFF", "&H00000000"),
    }
    active_c, base_c, outline_c = palette.get(theme, palette["ancient-gold"])

    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Shorts,Impact,82,{base_c},{base_c},{outline_c},&H90000000,-1,0,0,0,100,100,2,0,1,6,4,2,85,135,500,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

    def fmt_ass(sec: float) -> str:
        cs = max(0, int(round(sec * 100)))
        h = cs // 360000
        m = (cs % 360000) // 6000
        s = (cs % 6000) // 100
        frac = cs % 100
        return f"{h}:{m:02d}:{s:02d}.{frac:02d}"

    lines = [header]
    for ch in chunks:
        for active_idx, word_obj in enumerate(ch):
            start_s = word_obj["startSec"]
            end_s = ch[active_idx + 1]["startSec"] if active_idx + 1 < len(ch) else word_obj["endSec"] + 0.08
            if end_s <= start_s:
                end_s = start_s + 0.08
            parts = []
            for j, w in enumerate(ch):
                txt = w["word"].upper() if theme != "clean-doc" else w["word"]
                txt = txt.replace("{", "").replace("}", "")
                if j == active_idx:
                    parts.append(f"{{\\c{active_c}\\fscx112\\fscy112}}{txt}{{\\c{base_c}\\fscx100\\fscy100}}")
                else:
                    parts.append(txt)
            lines.append(f"Dialogue: 0,{fmt_ass(start_s)},{fmt_ass(end_s)},Shorts,,0,0,0,,{' '.join(parts)}\n")

    ass_path.write_text("".join(lines), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate Edge-TTS voiceover + word-level captions.")
    parser.add_argument("--text", type=str, help="Inline script text to synthesize")
    parser.add_argument("--script-file", type=Path, help="Path to UTF-8 text script file")
    parser.add_argument("--out-dir", type=Path, default=Path("public/assets/current"))
    parser.add_argument("--preset", choices=sorted(VOICE_PRESETS.keys()), default="ancient-deep")
    parser.add_argument("--voice", type=str, help="Explicit Edge-TTS voice ID (overrides preset)")
    parser.add_argument("--rate", type=str, help="Speech rate e.g. '+5%', '-4%'")
    parser.add_argument("--pitch", type=str, help="Pitch e.g. '-4Hz', '+2Hz'")
    parser.add_argument("--theme", type=str, default="ancient-gold")
    parser.add_argument("--chunk-size", type=int, default=3)
    parser.add_argument("--list-presets", action="store_true")
    args = parser.parse_args()

    if args.list_presets:
        print(json.dumps(VOICE_PRESETS, indent=2))
        return

    text = args.text
    if args.script_file:
        text = args.script_file.read_text(encoding="utf-8")
    if not text or not text.strip():
        raise SystemExit("Provide --text or --script-file")

    preset = VOICE_PRESETS[args.preset]
    voice = args.voice or preset["voice"]
    rate = args.rate or preset["rate"]
    pitch = args.pitch or preset["pitch"]

    out_dir = args.out_dir
    out_dir.mkdir(parents=True, exist_ok=True)
    audio_out = out_dir / "voiceover.mp3"
    captions_json = out_dir / "captions.json"
    srt_path = out_dir / "captions.srt"
    ass_path = out_dir / "captions.ass"

    words = asyncio.run(synthesize(text, audio_out, voice=voice, rate=rate, pitch=pitch))
    duration = probe_duration(audio_out)

    captions_json.write_text(json.dumps(words, indent=2, ensure_ascii=False), encoding="utf-8")
    chunks = group_chunks(words, chunk_size=args.chunk_size)
    write_srt(chunks, srt_path)
    write_ass_karaoke(chunks, ass_path, theme=args.theme)

    summary = {
        "audio": str(audio_out),
        "durationSec": round(duration, 3),
        "wordCount": len(words),
        "voice": voice,
        "rate": rate,
        "pitch": pitch,
        "captionsJson": str(captions_json),
        "srt": str(srt_path),
        "ass": str(ass_path),
    }
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
