"""Build precision-synced storyboard.json for Jambavan & Hanuman Ji Short."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSET_DIR = ROOT / "public" / "assets" / "jambavan_hanuman_elders"
caps = json.loads((ASSET_DIR / "captions.json").read_text(encoding="utf-8"))

# Mark key high-impact Hindi words with warm accent emphasis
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
}
for c in caps:
    clean = c["word"].strip("।?,—.-")
    if clean in EMPHASIS_WORDS:
        c["emphasis"] = True


def find_phrase_start(target_words: list[str], min_sec: float = 0.0) -> float:
    for i in range(len(caps) - len(target_words) + 1):
        if caps[i]["startSec"] < min_sec:
            continue
        window = [caps[i + j]["word"].strip("।?,—.-") for j in range(len(target_words))]
        if window == target_words:
            return float(caps[i]["startSec"])
    raise ValueError(f"Phrase not found: {target_words}")


t_scene2 = find_phrase_start(["लंका", "पार"], 5.0)
t_scene3 = find_phrase_start(["तभी", "वानर"], 10.0)
t_scene4 = find_phrase_start(["उन्होंने", "बस"], 15.0)
t_scene5 = find_phrase_start(["जब", "ज़िंदगी"], 22.0)
t_scene6 = find_phrase_start(["तब", "हमारे"], 28.0)
t_scene7 = find_phrase_start(["वे", "हमारे", "जीवन"], 35.0)

total_sec = 46.5

storyboard = {
    "title": "जाम्बवंत और हनुमान जी — जीवन में बुज़ुर्गों का महत्व",
    "slug": "jambavan_hanuman_elders",
    "fps": 30,
    "width": 1080,
    "height": 1920,
    "durationSec": total_sec,
    "theme": "ancient-gold",
    "brandingText": "Roots of Character  |  Ashutosh S. Bhakare",
    "hookText": "Roots of Character:\nEthics from Ancient India",
    "hookDurationSec": 5.8,
    "closingCard": {
        "lines": [
            "बुज़ुर्गों का सम्मान करें।",
            "अपनी जड़ों को सहेजें।",
        ],
        "author": "— आशुतोष एस. भाकरे",
        "startSec": round(t_scene7 + 0.35, 2),
    },
    "voiceover": "assets/jambavan_hanuman_elders/voiceover.wav",
    "voiceoverVolume": 1.0,
    "music": "assets/jambavan_hanuman_elders/tanpura_bansuri.wav",
    "musicVolume": 0.25,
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
            "transitionDurationSec": 0.45,
        },
        {
            "id": "scene_03_jambavan",
            "media": "assets/jambavan_hanuman_elders/scene_03.jpg",
            "startSec": round(t_scene3, 3),
            "endSec": round(t_scene4, 3),
            "motion": "zoom-in",
            "transition": "crossfade",
            "transitionDurationSec": 0.45,
        },
        {
            "id": "scene_04_awakening",
            "media": "assets/jambavan_hanuman_elders/scene_04.jpg",
            "startSec": round(t_scene4, 3),
            "endSec": round(t_scene5, 3),
            "motion": "zoom-out",
            "transition": "flash",
            "transitionDurationSec": 0.4,
        },
        {
            "id": "scene_05_doubt",
            "media": "assets/jambavan_hanuman_elders/scene_05.jpg",
            "startSec": round(t_scene5, 3),
            "endSec": round(t_scene6, 3),
            "motion": "drift-zoom",
            "transition": "crossfade",
            "transitionDurationSec": 0.5,
        },
        {
            "id": "scene_06_elder_hand",
            "media": "assets/jambavan_hanuman_elders/scene_06.jpg",
            "startSec": round(t_scene6, 3),
            "endSec": round(t_scene7, 3),
            "motion": "zoom-in",
            "transition": "crossfade",
            "transitionDurationSec": 0.45,
        },
        {
            "id": "scene_07_closing",
            "media": "assets/jambavan_hanuman_elders/scene_07.jpg",
            "startSec": round(t_scene7, 3),
            "endSec": total_sec,
            "motion": "zoom-in",
            "transition": "crossfade",
            "transitionDurationSec": 0.55,
        },
    ],
    "captions": caps,
    "sfx": [
        {"src": "sfx/hit_gong.wav", "atSec": 0.05, "volume": 0.22},
        {"src": "sfx/hit_gong.wav", "atSec": round(t_scene4, 3), "volume": 0.28},
        {"src": "sfx/hit_gong.wav", "atSec": round(t_scene7, 3), "volume": 0.26},
    ],
}

out_sb = ROOT / "project" / "storyboard.json"
out_sb.write_text(json.dumps(storyboard, indent=2, ensure_ascii=False), encoding="utf-8")

# Also regenerate Tanpura + Bansuri score swelled right on the Golden Awakening beat!
print(
    json.dumps(
        {
            "storyboard": str(out_sb),
            "scene_cuts": [
                {"id": s["id"], "startSec": s["startSec"], "endSec": s["endSec"]}
                for s in storyboard["scenes"]
            ],
            "closingCardStartSec": storyboard["closingCard"]["startSec"],
            "swellSecRecommended": round(t_scene4 - 0.5, 2),
        },
        indent=2,
        ensure_ascii=False,
    )
)
