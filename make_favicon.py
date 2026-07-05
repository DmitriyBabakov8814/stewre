#!/usr/bin/env python3
"""Generate all favicon sizes for Kvant from the source image."""
from pathlib import Path

from PIL import Image

SRC = Path(r"C:\Users\Dima\.cursor\projects\c-Users-Dima-Desktop-tg-sender\assets\kvant-favicon-source.png")
FAV = Path(__file__).parent / "img" / "favicon"
FAV.mkdir(parents=True, exist_ok=True)

im = Image.open(SRC).convert("RGBA")

# Crop to centered square
w, h = im.size
side = min(w, h)
left = (w - side) // 2
top = (h - side) // 2
im = im.crop((left, top, left + side, top + side))

def resized(size):
    return im.resize((size, size), Image.LANCZOS)

png_sizes = [16, 32, 48]
for s in png_sizes:
    resized(s).save(FAV / f"favicon-{s}x{s}.png")

apple_sizes = [57, 60, 72, 76, 114, 120, 144, 152, 167, 180, 1024]
for s in apple_sizes:
    resized(s).save(FAV / f"apple-touch-icon-{s}x{s}.png")

android_sizes = [36, 48, 72, 96, 144, 192, 256, 384, 512]
for s in android_sizes:
    resized(s).save(FAV / f"android-chrome-{s}x{s}.png")

# multi-resolution .ico
ico_sizes = [(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
im.save(FAV / "favicon.ico", sizes=ico_sizes)

# main svg-ish png reference used elsewhere
resized(512).save(FAV / "kvant-favicon.png")

print("Generated favicons:")
for f in sorted(FAV.glob("*")):
    print(" ", f.name, f.stat().st_size)
