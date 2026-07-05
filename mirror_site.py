#!/usr/bin/env python3
"""Mirror zitar.liqium.com with all static assets."""

import os
import re
import hashlib
import urllib.request
import urllib.parse
import urllib.error
from pathlib import Path
from html.parser import HTMLParser
from collections import deque

BASE_URL = "https://zitar.liqium.com/"
OUTPUT_DIR = Path(__file__).parent.resolve()
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"

visited_urls: set[str] = set()
downloaded: set[str] = set()
failed: list[tuple[str, str]] = []


def normalize_url(url: str, page_url: str) -> str | None:
    url = url.strip()
    if not url or url.startswith(("#", "mailto:", "tel:", "javascript:", "data:")):
        return None
    if url.startswith("//"):
        url = "https:" + url
    elif url.startswith("/"):
        parsed = urllib.parse.urlparse(BASE_URL)
        url = f"{parsed.scheme}://{parsed.netloc}{url}"
    elif not url.startswith("http"):
        url = urllib.parse.urljoin(page_url, url)
    parsed = urllib.parse.urlparse(url)
    if parsed.netloc and parsed.netloc != urllib.parse.urlparse(BASE_URL).netloc:
        return None
    # strip fragment
    return urllib.parse.urlunparse(parsed._replace(fragment=""))


def url_to_local_path(url: str) -> Path:
    parsed = urllib.parse.urlparse(url)
    path = parsed.path
    if path.endswith("/") or not path or path == "/":
        path = path.rstrip("/") + "/index.html"
    if path.startswith("/"):
        path = path[1:]
    local = OUTPUT_DIR / path
    return local


def fetch(url: str) -> bytes | None:
    if url in downloaded:
        return None
    try:
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = resp.read()
            downloaded.add(url)
            return data
    except Exception as e:
        failed.append((url, str(e)))
        return None


def save_file(url: str, data: bytes) -> Path:
    local = url_to_local_path(url)
    local.parent.mkdir(parents=True, exist_ok=True)
    local.write_bytes(data)
    return local


def extract_urls_from_css(css_text: str, css_url: str) -> set[str]:
    urls = set()
    for match in re.finditer(r"url\s*\(\s*['\"]?([^'\"\)]+)['\"]?\s*\)", css_text):
        u = normalize_url(match.group(1), css_url)
        if u:
            urls.add(u)
    # @import
    for match in re.finditer(r"@import\s+['\"]([^'\"]+)['\"]", css_text):
        u = normalize_url(match.group(1), css_url)
        if u:
            urls.add(u)
    return urls


def extract_urls_from_html(html: str, page_url: str) -> tuple[set[str], set[str]]:
    assets: set[str] = set()
    pages: set[str] = set()

    # href, src, content (og:image), poster, data-src, data-bg, srcset
    patterns = [
        r'(?:href|src|content|poster|data-src|data-bg|data-background)\s*=\s*["\']([^"\']+)["\']',
        r'srcset\s*=\s*["\']([^"\']+)["\']',
    ]
    for pat in patterns:
        for match in re.finditer(pat, html, re.I):
            val = match.group(1)
            if "srcset" in pat:
                for part in val.split(","):
                    u = part.strip().split()[0]
                    n = normalize_url(u, page_url)
                    if n:
                        assets.add(n)
            else:
                n = normalize_url(val, page_url)
                if n:
                    if n.endswith((".html", ".htm", "/")) or re.search(r"/[^/]+\.(php|asp|aspx)$", n) or n.rstrip("/") == BASE_URL.rstrip("/") or n.endswith("/"):
                        pages.add(n)
                    else:
                        assets.add(n)

    # also find page links
    for match in re.finditer(r'href\s*=\s*["\']([^"\']+)["\']', html, re.I):
        n = normalize_url(match.group(1), page_url)
        if n:
            path = urllib.parse.urlparse(n).path
            if not re.search(r"\.(css|js|png|jpg|jpeg|gif|svg|webp|ico|woff2?|ttf|eot|mp4|webm|pdf|json|xml|map)$", path, re.I):
                pages.add(n)

    return assets, pages


def download_asset(url: str, queue: deque) -> None:
    if url in visited_urls:
        return
    visited_urls.add(url)

    data = fetch(url)
    if data is None:
        return

    local = save_file(url, data)
    print(f"  OK {url} -> {local.relative_to(OUTPUT_DIR)}")

    ct = ""
    path_lower = url.lower()
    if path_lower.endswith(".css") or "/css/" in path_lower:
        ct = "css"
    elif path_lower.endswith((".html", ".htm")) or path_lower.endswith("/"):
        ct = "html"

    try:
        text = data.decode("utf-8", errors="replace")
    except Exception:
        return

    if ct == "css":
        for u in extract_urls_from_css(text, url):
            queue.append(("asset", u))
    elif ct == "html":
        assets, pages = extract_urls_from_html(text, url)
        for u in assets:
            queue.append(("asset", u))
        for u in pages:
            queue.append(("page", u))


def main():
    print(f"Mirroring {BASE_URL}")
    print(f"Output: {OUTPUT_DIR}\n")

    queue: deque[tuple[str, str]] = deque()
    queue.append(("page", BASE_URL))

    # common static paths to try
    extra_paths = [
        "css/app.css",
        "js/app.js",
        "js/vendor.js",
        "js/main.js",
        "robots.txt",
        "sitemap.xml",
    ]
    for p in extra_paths:
        queue.append(("asset", urllib.parse.urljoin(BASE_URL, p)))

    while queue:
        kind, url = queue.popleft()
        if kind == "page":
            download_asset(url, queue)
        else:
            download_asset(url, queue)

    # rewrite absolute URLs in saved files to relative (optional - paths are already relative in HTML)

    print(f"\nDone. Downloaded: {len(downloaded)}, Failed: {len(failed)}")
    if failed:
        print("\nFailed URLs:")
        for u, e in failed[:30]:
            print(f"  {u}: {e}")
        if len(failed) > 30:
            print(f"  ... and {len(failed) - 30} more")

    # summary
    total_size = sum(f.stat().st_size for f in OUTPUT_DIR.rglob("*") if f.is_file() and f.name != "mirror_site.py")
    file_count = sum(1 for f in OUTPUT_DIR.rglob("*") if f.is_file() and f.name != "mirror_site.py")
    print(f"\nTotal files: {file_count}, Total size: {total_size / 1024 / 1024:.2f} MB")


if __name__ == "__main__":
    main()
