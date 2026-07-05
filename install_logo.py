#!/usr/bin/env python3
import re
from pathlib import Path

ROOT = Path(__file__).parent

LOGO_HTML = """<a href="./" class="header__logo">
                    <svg width="112" height="69" viewBox="0 0 112 69" fill="none" xmlns="http://www.w3.org/2000/svg">
                        <path d="M17.5 0H0L8.8 12.2L17.5 0Z" fill="white"></path>
                        <text fill="white" font-family="MonumentExtended, sans-serif" font-size="31" letter-spacing="2.5">
                            <tspan x="0" y="50">КВАНТ</tspan>
                        </text>
                    </svg>
                </a>"""

for html_file in ROOT.glob("*.html"):
    text = html_file.read_text(encoding="utf-8")
    new_text = re.sub(
        r'<a href="\./" class="header__logo">.*?</a>',
        LOGO_HTML,
        text,
        count=1,
        flags=re.S,
    )
    if "kvant-logo.css" not in new_text:
        new_text = new_text.replace(
            'href="css/app.css" rel="stylesheet">',
            'href="css/app.css" rel="stylesheet">\n<link href="css/kvant-logo.css" rel="stylesheet">',
        )
    if new_text != text:
        html_file.write_text(new_text, encoding="utf-8")
        print("updated", html_file.name)

print("done")
