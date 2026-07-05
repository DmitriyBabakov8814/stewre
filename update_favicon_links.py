#!/usr/bin/env python3
"""Update favicon links + theme color across all HTML pages."""
import re
from pathlib import Path

ROOT = Path(__file__).parent

SVG_LINK = '<link rel="icon" type="image/svg+xml" href="img/favicon/favicon.svg">'

for html_file in ROOT.glob("*.html"):
    text = html_file.read_text(encoding="utf-8")
    orig = text

    # theme color -> brand blue
    text = text.replace(
        '<meta name="theme-color" content="#000">',
        '<meta name="theme-color" content="#095aa5">',
    )

    # add SVG favicon right after the .ico shortcut icon, once
    if "favicon.svg" not in text:
        text = text.replace(
            '<link rel="shortcut icon" href="img/favicon/favicon.ico">',
            '<link rel="shortcut icon" href="img/favicon/favicon.ico">' + SVG_LINK,
            1,
        )

    if text != orig:
        html_file.write_text(text, encoding="utf-8")
        print("updated", html_file.name)

print("done")
