"""Fetch free public-domain historical imagery (Wikimedia Commons) or reference video (yt-dlp)."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import urllib.parse
import urllib.request
from pathlib import Path

from env_tools import get_python

USER_AGENT = "ShortsVideoStudio/1.0 (local research toolkit)"


def search_wikimedia(query: str, limit: int = 5) -> list[dict]:
    params = urllib.parse.urlencode(
        {
            "action": "query",
            "format": "json",
            "generator": "search",
            "gsrnamespace": "6",
            "gsrsearch": f"{query} filetype:bitmap",
            "gsrlimit": str(limit),
            "prop": "imageinfo",
            "iiprop": "url|size|mime|extmetadata",
            "iiurlwidth": "1440",
        }
    )
    url = f"https://commons.wikimedia.org/w/api.php?{params}"
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    pages = data.get("query", {}).get("pages", {})
    results = []
    for page in pages.values():
        infos = page.get("imageinfo", [])
        if not infos:
            continue
        info = infos[0]
        meta = info.get("extmetadata", {})
        license_name = meta.get("LicenseShortName", {}).get("value", "unknown")
        results.append(
            {
                "title": page.get("title", ""),
                "url": info.get("thumburl") or info.get("url"),
                "original_url": info.get("url"),
                "width": info.get("width"),
                "height": info.get("height"),
                "mime": info.get("mime"),
                "license": license_name,
            }
        )
    return results


def download_file(url: str, out_path: Path) -> Path:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=30) as resp:
        out_path.write_bytes(resp.read())
    return out_path


def download_video_ytdlp(url: str, out_dir: Path, max_height: int = 1080) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    py = get_python()
    cmd = [
        py,
        "-m",
        "yt_dlp",
        "-f",
        f"bv*[height<={max_height}][ext=mp4]+ba[ext=m4a]/b[ext=mp4]/best",
        "-o",
        str(out_dir / "%(title).60s.%(ext)s"),
        url,
    ]
    subprocess.run(cmd, check=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="Search/download Wikimedia historical artwork or yt-dlp media.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_wm = sub.add_parser("wikimedia", help="Search Wikimedia Commons images")
    p_wm.add_argument("query")
    p_wm.add_argument("--limit", type=int, default=5)
    p_wm.add_argument("--download", type=Path, help="Download top result to this path")

    p_yt = sub.add_parser("ytdlp", help="Download a reference clip via yt-dlp")
    p_yt.add_argument("url")
    p_yt.add_argument("--out-dir", type=Path, default=Path("public/assets/downloads"))

    args = parser.parse_args()
    if args.cmd == "wikimedia":
        hits = search_wikimedia(args.query, limit=args.limit)
        if args.download and hits:
            download_file(hits[0]["url"], args.download)
            print(json.dumps({"downloaded": str(args.download), "source": hits[0]}, indent=2))
        else:
            print(json.dumps(hits, indent=2))
    elif args.cmd == "ytdlp":
        download_video_ytdlp(args.url, args.out_dir)


if __name__ == "__main__":
    main()
