"""Search and download real acoustic CC/PD audio files from Wikimedia Commons."""

from __future__ import annotations

import json
import urllib.parse
import urllib.request
from pathlib import Path

from env_tools import ROOT_DIR, probe_duration

UA = "ShortsVideoStudio/1.0 (https://localhost; educational short video production)"
OUT = ROOT_DIR / "public" / "assets" / "jambavan_hanuman_elders" / "real_audio"


def search_audio(q: str, limit: int = 5) -> list[dict]:
    params = urllib.parse.urlencode(
        {
            "action": "query",
            "format": "json",
            "generator": "search",
            "gsrnamespace": "6",
            "gsrsearch": f"{q} filetype:audio",
            "gsrlimit": str(limit),
            "prop": "imageinfo",
            "iiprop": "url|size|mime|extmetadata",
        }
    )
    req = urllib.request.Request(
        f"https://commons.wikimedia.org/w/api.php?{params}",
        headers={"User-Agent": UA},
    )
    with urllib.request.urlopen(req, timeout=20) as r:
        data = json.loads(r.read().decode("utf-8"))
    results = []
    for p in data.get("query", {}).get("pages", {}).values():
        ii = (p.get("imageinfo") or [{}])[0]
        lic = ii.get("extmetadata", {}).get("LicenseShortName", {}).get("value", "?")
        sz_mb = round((ii.get("size") or 0) / 1024 / 1024, 2)
        results.append(
            {
                "title": p["title"],
                "size_mb": sz_mb,
                "license": lic,
                "mime": ii.get("mime", ""),
                "url": ii.get("url", ""),
            }
        )
    return results


def download(url: str, dst: Path) -> Path:
    dst.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=45) as r:
        dst.write_bytes(r.read())
    return dst


def main() -> None:
    queries = [
        "bansuri flute",
        "Indian Folk Classical Flute Music",
        "tanpura OR tambura",
        "Oceanwavescrushing OR pebble beach waves",
        "Nepalese Full Moon singing bowl OR Small tibetan singing bowl",
    ]
    for q in queries:
        print(f"\n=== {q} ===")
        hits = search_audio(q, 5)
        for h in hits:
            print(f"  {h['title']} | {h['size_mb']} MB | {h['license']} | {h['mime']}")
            print(f"    {h['url']}")


if __name__ == "__main__":
    main()
