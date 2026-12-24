#!/usr/bin/env python3
"""Submit all UltraSizePDF sitemap URLs to IndexNow (Bing, Yandex, Naver, Seznam)."""

import json
import sys
from pathlib import Path
import requests

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from guides import GUIDES  # noqa: E402
from seo_pages import INDEXNOW_KEY, SEO_PAGES, SITE_URL  # noqa: E402


def main() -> None:
    urls = [f"{SITE_URL}{p}" if p != "/" else f"{SITE_URL}/" for p in SEO_PAGES]
    urls += [f"{SITE_URL}{g['path']}" for g in GUIDES.values()]
    urls += [f"{SITE_URL}{p}" for p in ("/about", "/contact", "/privacy", "/terms")]

    payload = {
        "host": "ultrasizepdf.com",
        "key": INDEXNOW_KEY,
        "keyLocation": f"{SITE_URL}/{INDEXNOW_KEY}.txt",
        "urlList": urls,
    }
    resp = requests.post(
        "https://api.indexnow.org/indexnow",
        headers={"Content-Type": "application/json; charset=utf-8"},
        data=json.dumps(payload),
        timeout=20,
    )
    print(f"Submitted {len(urls)} URLs to IndexNow -> HTTP {resp.status_code}")
    if resp.text:
        print(resp.text[:500])


if __name__ == "__main__":
    main()
