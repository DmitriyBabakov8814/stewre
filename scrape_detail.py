#!/usr/bin/env python3
import json, re, html as htmlmod, urllib.request
from pathlib import Path

OUT = Path(__file__).parent / "content_detail.json"

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")

def clean_html(s):
    s = re.sub(r"<[^>]+>", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return htmlmod.unescape(s)

pages = [
    "about-us/", "services/", "nasha-produkcziya/", "contact-us/",
    "category/novosti/", "produkciya/", "about/", "uslugi/", "contact/",
]
out = {}
for p in pages:
    url = "https://td-mz.ru/" + p
    try:
        h = fetch(url)
        title_m = re.search(r"<title>([^<]+)</title>", h, re.I)
        texts = [clean_html(m.group(1)) for m in re.finditer(r"<p[^>]*>(.*?)</p>", h, re.I | re.S)]
        texts = [t for t in texts if len(t) > 20]
        headings = []
        for lvl in range(1, 4):
            for m in re.finditer(rf"<h{lvl}[^>]*>(.*?)</h{lvl}>", h, re.I | re.S):
                t = clean_html(m.group(1))
                if t:
                    headings.append({"level": lvl, "text": t})
        imgs = []
        for m in re.finditer(r'(?:src|data-src|data-lazyload)=["\']([^"\']+)["\']', h, re.I):
            src = m.group(1)
            if src.startswith("//"):
                src = "https:" + src
            if "wp-content/uploads" in src or "logo" in src.lower():
                imgs.append(src)
        # contact info
        phones = list(set(re.findall(r"\+7[\d\s\(\)\-]{10,}", h)))
        emails = list(set(re.findall(r"[\w.\-]+@[\w.\-]+\.\w+", h)))
        out[p] = {
            "url": url,
            "title": clean_html(title_m.group(1)) if title_m else "",
            "headings": headings[:40],
            "paragraphs": texts[:30],
            "images": list(dict.fromkeys(imgs))[:25],
            "phones": phones[:5],
            "emails": [e for e in emails if "example" not in e][:5],
        }
        print(f"OK {p}: {len(texts)} paragraphs, {len(headings)} headings")
    except Exception as e:
        print(f"FAIL {p}: {e}")

OUT.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
print("Saved", OUT)
