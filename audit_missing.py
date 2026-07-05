"""Audit missing assets in mirror."""
import re
from pathlib import Path

root = Path(__file__).parent.resolve()
downloaded = {
    str(p.relative_to(root)).replace("\\", "/")
    for p in root.rglob("*")
    if p.is_file() and p.name not in ("mirror_site.py", "audit_missing.py")
}

missing = set()
asset_re = re.compile(
    r'(?:href|src|content|poster|data-src|data-bg|data-background)\s*=\s*["\']([^"\']+)["\']',
    re.I,
)
url_re = re.compile(r'url\s*\(\s*["\']?([^"\')]+)["\']?\s*\)', re.I)
js_asset_re = re.compile(r'["\']((?:img|video|fonts|js|css)/[^"\']+)["\']')

for f in root.rglob("*"):
    if not f.is_file() or f.suffix not in (".html", ".css", ".js", ".json"):
        continue
    if f.name in ("mirror_site.py", "audit_missing.py"):
        continue
    text = f.read_text(encoding="utf-8", errors="replace")
    for m in asset_re.finditer(text):
        u = m.group(1).strip()
        if u.startswith(("http", "//", "#", "mailto:", "tel:", "javascript:", "data:")):
            continue
        path = u.lstrip("./")
        if path and path not in downloaded:
            missing.add(path)
    for m in url_re.finditer(text):
        u = m.group(1).strip()
        if u.startswith("data:"):
            continue
        path = u.lstrip("./")
        if path and path not in downloaded:
            missing.add(path)
    for m in js_asset_re.finditer(text):
        path = m.group(1)
        if path not in downloaded:
            missing.add(path)

print(f"Downloaded: {len(downloaded)}")
print(f"Missing refs: {len(missing)}")
for u in sorted(missing):
    print(u)
