#!/usr/bin/env python3
"""Draw the app icon (build/icon/icon.png, .ico, .icns) with Pillow — no image files to keep in the repo."""
import os, sys
from PIL import Image, ImageDraw, ImageFont

# Windows consoles default to an old character set (cp1252): print ✔ / ✘ / 🛡 as UTF-8, never crash on them
for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "icon")


def draw(size=1024):
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    pad = size // 16
    d.rounded_rectangle([pad, pad, size - pad, size - pad], radius=size // 5, fill=(46, 125, 50, 255))
    d.ellipse([size * 0.18, size * 0.60, size * 0.82, size * 0.92], fill=(129, 199, 132, 255))   # pond
    try:
        font = ImageFont.load_default(size=int(size * 0.44))
    except TypeError:
        font = ImageFont.load_default()
    d.text((size / 2, size * 0.40), "KE", font=font, anchor="mm", fill=(255, 255, 255, 255))
    d.rectangle([size * 0.30, size * 0.70, size * 0.70, size * 0.76], fill=(255, 255, 255, 230))   # book line
    return img


def main():
    os.makedirs(OUT, exist_ok=True)
    img = draw()
    img.save(os.path.join(OUT, "icon.png"))
    img.save(os.path.join(OUT, "icon.ico"), sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
    try:
        img.save(os.path.join(OUT, "icon.icns"))
    except Exception as e:   # older Pillow without .icns: PyInstaller can also use the .png
        print(f"(no .icns: {type(e).__name__})")
    print("✔ icon written to build/icon/")


if __name__ == "__main__":
    main()
