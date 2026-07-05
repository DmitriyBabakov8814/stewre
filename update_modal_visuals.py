"""Replace modal service PNG pictures with inline SVG references."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent

PICTURE_RE = re.compile(
    r'<span class="modal__products-img">\s*'
    r'<picture>\s*'
    r'<source data-srcset="img/mp_(\d)\.webp" type="image/webp">\s*'
    r'<img class="js-lazy" data-src="img/mp_\1\.png" alt="#">\s*'
    r'</picture>\s*'
    r'</span>',
    re.MULTILINE,
)

REPLACEMENT = (
    r'<span class="modal__products-img modal__products-img--mp\1">\n'
    r'                                    <img src="img/mp_\1.svg" alt="" '
    r'class="modal__visual" aria-hidden="true">\n'
    r'                                </span>'
)

for path in ROOT.glob("*.html"):
    text = path.read_text(encoding="utf-8")
    new_text, count = PICTURE_RE.subn(REPLACEMENT, text)
    if count:
        path.write_text(new_text, encoding="utf-8")
        print(f"{path.name}: {count} blocks updated")
