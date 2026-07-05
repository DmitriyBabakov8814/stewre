#!/usr/bin/env python3
"""Scrape content from td-mz.ru"""
import re
import json
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

BASE = "https://td-mz.ru/"
OUT = Path(__file__).parent / "content_td_mz.json"

class TextExtractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self.texts = []
        self.links = []
        self.images = []
        self._skip = False
        self._current = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag in ("script", "style", "noscript"):
            self._skip = True
        if tag == "a" and "href" in attrs:
            self.links.append({"href": attrs["href"], "text": ""})
        if tag == "img" and "src" in attrs:
            self.images.append(attrs.get("src", ""))
        if tag in ("h1", "h2", "h3", "h4", "p", "li", "span", "div"):
            self._current.append(tag)

    def handle_endtag(self, tag):
        if tag in ("script", "style", "noscript"):
            self._skip = False

    def handle_data(self, data):
        if self._skip:
            return
        t = data.strip()
        if t and len(t) > 2:
            self.texts.append(t)

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", errors="replace")

def extract_meta(html):
    title = re.search(r"<title>([^<]+)</title>", html, re.I)
    desc = re.search(r'name="description"\s+content="([^"]*)"', html, re.I)
    return {
        "title": title.group(1).strip() if title else "",
        "description": desc.group(1).strip() if desc else "",
    }

def extract_headings(html):
    result = []
    for level in range(1, 4):
        for m in re.finditer(rf"<h{level}[^>]*>(.*?)</h{level}>", html, re.I | re.S):
            text = re.sub(r"<[^>]+>", " ", m.group(1))
            text = re.sub(r"\s+", " ", text).strip()
            if text:
                result.append({"level": level, "text": text})
    return result

def extract_links(html):
    links = []
    for m in re.finditer(r'<a[^>]+href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', html, re.I | re.S):
        href = m.group(1)
        text = re.sub(r"<[^>]+>", " ", m.group(2))
        text = re.sub(r"\s+", " ", text).strip()
        if text and not href.startswith(("#", "javascript:", "tel:", "mailto:")):
            links.append({"href": href, "text": text})
    return links

def extract_images(html):
    imgs = []
    for m in re.finditer(r'<img[^>]+src=["\']([^"\']+)["\']', html, re.I):
        imgs.append(m.group(1))
    for m in re.finditer(r'url\s*\(\s*["\']?([^"\')]+\.(?:jpg|jpeg|png|webp|svg))["\']?\s*\)', html, re.I):
        imgs.append(m.group(1))
    return list(set(imgs))

pages_to_try = [
    "",
    "about/",
    "about",
    "o-kompanii/",
    "company/",
    "uslugi/",
    "services/",
    "proizvodstvo/",
    "production/",
    "litie/",
    "casting/",
    "kontakty/",
    "contacts/",
    "contact/",
    "novosti/",
    "news/",
    "blog/",
    "produkciya/",
    "products/",
    "catalog/",
]

data = {"base": BASE, "pages": {}}

for path in pages_to_try:
    url = BASE + path
    try:
        html = fetch(url)
        if len(html) < 500:
            continue
        meta = extract_meta(html)
        if "404" in meta["title"].lower() or "not found" in html[:500].lower():
            continue
        data["pages"][path or "index"] = {
            "url": url,
            "meta": meta,
            "headings": extract_headings(html),
            "links": extract_links(html)[:40],
            "images": extract_images(html)[:30],
            "html_length": len(html),
        }
        print(f"OK: {url} ({len(html)} bytes, {meta['title'][:60]})")
    except Exception as e:
        print(f"FAIL: {url} - {e}")

# extract internal links from homepage for more pages
if "index" in data["pages"]:
    home_html = fetch(BASE)
    internal = set()
    for m in re.finditer(r'href=["\'](/[^"\']+)["\']', home_html):
        p = m.group(1).lstrip("/")
        if p and p not in data["pages"]:
            internal.add(p)
    for path in list(internal)[:25]:
        url = BASE + path
        try:
            html = fetch(url)
            meta = extract_meta(html)
            data["pages"][path] = {
                "url": url,
                "meta": meta,
                "headings": extract_headings(html),
                "links": extract_links(html)[:40],
                "images": extract_images(html)[:30],
                "html_length": len(html),
            }
            print(f"OK (discovered): {url}")
        except Exception as e:
            print(f"FAIL: {url} - {e}")

OUT.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"\nSaved to {OUT}")
