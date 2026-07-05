#!/usr/bin/env python3
"""Generate high-quality thesis slider and product grid images with readable Russian text."""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parent
IMG = ROOT / 'img'

W = H = 1024


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        r'C:\Windows\Fonts\arialbd.ttf' if bold else r'C:\Windows\Fonts\arial.ttf',
        r'C:\Windows\Fonts\segoeuib.ttf' if bold else r'C:\Windows\Fonts\segoeui.ttf',
    ]
    for path in candidates:
        p = Path(path)
        if p.exists():
            return ImageFont.truetype(str(p), size)
    return ImageFont.load_default()


def gradient_bg(c1: tuple[int, int, int], c2: tuple[int, int, int]) -> Image.Image:
    img = Image.new('RGB', (W, H))
    draw = ImageDraw.Draw(img)
    for y in range(H):
        t = y / H
        color = tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))
        draw.line([(0, y), (W, y)], fill=color)
    return img


def add_text_panel(
    draw: ImageDraw.ImageDraw,
    xy: tuple[int, int, int, int],
    text: str,
    *,
    anchor: str = 'lt',
    size: int = 52,
) -> None:
    x1, y1, x2, y2 = xy
    overlay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    odraw = ImageDraw.Draw(overlay)
    odraw.rectangle([x1, y1, x2, y2], fill=(0, 0, 0, 165))
    # merge later via caller

    f = font(size, bold=True)
    tw, th = draw.multiline_textbbox((0, 0), text, font=f, spacing=8)[2:]
    pad = 28
    if anchor == 'lt':
        tx, ty = x1 + pad, y1 + pad
    else:
        tx, ty = x2 - tw - pad, y2 - th - pad
    draw.multiline_text((tx, ty), text, font=f, fill=(255, 255, 255), spacing=8)
    return overlay


def save_thesis(name: str, base: Image.Image, panels: list, texts: list) -> None:
    img = base.convert('RGBA')
    overlay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    odraw = ImageDraw.Draw(overlay)
    for rect in panels:
        odraw.rectangle(rect, fill=(0, 0, 0, 175))
    img = Image.alpha_composite(img, overlay)
    draw = ImageDraw.Draw(img)
    for text, xy, anchor, size in texts:
        f = font(size, bold=True)
        pad = 32
        x1, y1, x2, y2 = xy
        bbox = draw.multiline_textbbox((0, 0), text, font=f, spacing=6)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        if anchor == 'lt':
            pos = (x1 + pad, y1 + pad)
        else:
            pos = (x2 - tw - pad, y2 - th - pad)
        draw.multiline_text(pos, text, font=f, fill=(255, 255, 255), spacing=6)
    out = img.convert('RGB').filter(ImageFilter.SHARPEN)
    out.save(IMG / name, quality=95)
    print('  thesis', name)


def make_thesis_images() -> None:
    # 01 — years of work: industrial factory mood
    base1 = gradient_bg((35, 40, 48), (75, 82, 92))
    d = ImageDraw.Draw(base1)
    d.ellipse([120, 500, 900, 980], fill=(55, 60, 68))
    d.rectangle([180, 280, 820, 720], fill=(90, 95, 102))
    save_thesis(
        'ts_1.jpg',
        base1,
        [(0, 0, 520, 200), (W - 560, H - 220, W, H)],
        [
            ('30+ лет', (0, 0, 520, 200), 'lt', 64),
            ('успешной\nработы', (W - 560, H - 220, W, H), 'rb', 56),
        ],
    )

    # 02 — delivery: containers style
    base2 = gradient_bg((18, 22, 30), (40, 55, 75))
    d = ImageDraw.Draw(base2)
    d.rectangle([80, 420, 520, 880], fill=(12, 12, 14))
    d.rectangle([360, 360, 760, 820], fill=(9, 58, 120))
    d.rectangle([600, 300, 940, 700], fill=(20, 24, 28))
    save_thesis(
        'ts_2.jpg',
        base2,
        [(0, 0, 500, 190), (W - 580, H - 240, W, H)],
        [
            ('Доставка', (0, 0, 500, 190), 'lt', 64),
            ('в любую\nточку мира', (W - 580, H - 240, W, H), 'rb', 52),
        ],
    )

    # 03 — new offers: modern abstract
    base3 = gradient_bg((12, 18, 28), (30, 70, 120))
    d = ImageDraw.Draw(base3)
    for i in range(6):
        d.polygon([(200 + i * 90, 900), (350 + i * 90, 350), (500 + i * 90, 900)], fill=(60 + i * 15, 110 + i * 10, 170))
    save_thesis(
        'ts_3.jpg',
        base3,
        [(0, 0, 560, 210), (W - 620, H - 250, W, H)],
        [
            ('Открыты для', (0, 0, 560, 210), 'lt', 58),
            ('новых\nпредложений', (W - 620, H - 250, W, H), 'rb', 52),
        ],
    )

    Image.open(IMG / 'ts_2.jpg').save(IMG / 'history-award.png', quality=95)
    try:
        Image.open(IMG / 'ts_2.jpg').save(IMG / 'history-award.webp', quality=90)
    except Exception:
        pass


def product_card(name: str, color: tuple[int, int, int], accent: tuple[int, int, int], label: str) -> None:
    img = gradient_bg(color, accent)
    d = ImageDraw.Draw(img)
    d.ellipse([220, 260, 820, 860], fill=(255, 255, 255, 30))
    d.rounded_rectangle([260, 340, 760, 780], radius=40, fill=(255, 255, 255, 25), outline=(255, 255, 255, 60), width=3)
    # product silhouette
    d.ellipse([360, 400, 660, 700], fill=(210, 214, 220))
    d.rectangle([470, 300, 550, 420], fill=(180, 186, 194))
    overlay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    od.rectangle([0, H - 180, W, H], fill=(0, 0, 0, 190))
    img = Image.alpha_composite(img.convert('RGBA'), overlay)
    draw = ImageDraw.Draw(img)
    f = font(46, bold=True)
    draw.text((48, H - 130), label, font=f, fill=(255, 255, 255))
    img.convert('RGB').save(IMG / name, quality=95)
    print('  product', name)


def make_product_images() -> None:
    casting = [
        ('pd_cast_1.jpg', 'Отливка чугунная'),
        ('pd_cast_2.jpg', 'Отливка стальная'),
        ('pd_cast_3.jpg', 'Корпус насоса'),
        ('pd_cast_4.jpg', 'Звено конвейера'),
        ('pd_cast_5.jpg', 'Фланец DN200'),
        ('pd_cast_6.jpg', 'Крышка подшипника'),
    ]
    design = [
        ('pd_design_1.jpg', 'Отливки чугунные'),
        ('pd_design_2.jpg', 'Отливки стальные'),
        ('pd_design_3.jpg', 'Корпусные детали'),
        ('pd_design_4.jpg', 'Фланцы и втулки'),
        ('pd_design_5.jpg', 'Звенья цепей'),
        ('pd_design_6.jpg', 'Крышки подшипников'),
    ]
    mech = [
        ('pd_mech_1.jpg', 'Вал приводной'),
        ('pd_mech_2.jpg', 'Корпус редуктора'),
        ('pd_mech_3.jpg', 'Фланец соединительный'),
        ('pd_mech_4.jpg', 'Крышка подшипника'),
        ('pd_mech_5.jpg', 'Втулка бронзовая'),
        ('pd_mech_6.jpg', 'Звено цепи'),
    ]
    palettes = [
        ((28, 32, 38), (55, 60, 68)),
        ((20, 45, 80), (9, 90, 165)),
        ((24, 28, 34), (48, 52, 60)),
        ((18, 50, 70), (30, 90, 120)),
        ((32, 34, 40), (70, 74, 82)),
        ((15, 40, 65), (25, 75, 130)),
    ]
    for group in (casting, design, mech):
        for i, (fname, label) in enumerate(group):
            product_card(fname, palettes[i][0], palettes[i][1], label)


def main() -> None:
    print('Generating thesis images...')
    make_thesis_images()
    print('Generating product grid images...')
    make_product_images()
    print('Done.')


if __name__ == '__main__':
    main()
