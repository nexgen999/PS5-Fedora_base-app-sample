#!/usr/bin/env python3
"""Génère l'icône de démonstration de la base (SVG + PNG 48 → 512).

Outil de développement seulement : Pillow est requis pour les PNG.
Usage : python3 tools/make_icon.py
"""

from __future__ import annotations

from pathlib import Path

try:
    from PIL import Image, ImageDraw
except ImportError:  # pragma: no cover
    Image = None  # type: ignore[assignment]

ROOT = Path(__file__).resolve().parent.parent
SLUG = "ps5-base"
ICONS = ROOT / "app" / "icons"
SIZES = (48, 64, 128, 256, 512)
MASTER = 1024

COLOR_A = (37, 99, 235)
COLOR_B = (124, 58, 237)

SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#2563eb"/>
      <stop offset="1" stop-color="#7c3aed"/>
    </linearGradient>
  </defs>
  <rect x="0" y="0" width="512" height="512" rx="112" fill="url(#bg)"/>
  <polygon points="256,140 364,202 256,266 148,202" fill="#ffffff"/>
  <polygon points="148,202 256,266 256,398 148,336" fill="#dbe4ff"/>
  <polygon points="256,266 364,202 364,336 256,398" fill="#b8caff"/>
  <circle cx="392" cy="120" r="26" fill="#26a269" stroke="#ffffff" stroke-width="10"/>
</svg>
"""


def _draw_master() -> "Image.Image":
    img = Image.new("RGBA", (MASTER, MASTER), (0, 0, 0, 0))
    gradient = Image.new("RGBA", (MASTER, MASTER))
    pixels = gradient.load()
    for y in range(MASTER):
        for x in range(MASTER):
            t = (x + y) / (2 * MASTER)
            pixels[x, y] = (
                int(COLOR_A[0] + (COLOR_B[0] - COLOR_A[0]) * t),
                int(COLOR_A[1] + (COLOR_B[1] - COLOR_A[1]) * t),
                int(COLOR_A[2] + (COLOR_B[2] - COLOR_A[2]) * t),
                255,
            )
    mask = Image.new("L", (MASTER, MASTER), 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        (0, 0, MASTER - 1, MASTER - 1), radius=int(MASTER * 0.22), fill=255
    )
    img.paste(gradient, (0, 0), mask)
    draw = ImageDraw.Draw(img)
    cx, cy = MASTER * 0.5, MASTER * 0.52
    radius = MASTER * 0.24
    offset = radius * 0.866
    top = (cx, cy - radius * 1.15)
    upper_right = (cx + offset, cy - radius * 0.58)
    lower_right = (cx + offset, cy + radius * 0.58)
    bottom = (cx, cy + radius * 1.15)
    lower_left = (cx - offset, cy + radius * 0.58)
    upper_left = (cx - offset, cy - radius * 0.58)
    draw.polygon([top, upper_right, (cx, cy), upper_left], fill=(255, 255, 255, 255))
    draw.polygon([upper_left, (cx, cy), bottom, lower_left], fill=(219, 228, 255, 255))
    draw.polygon([(cx, cy), upper_right, lower_right, bottom], fill=(184, 202, 255, 255))
    dot = (MASTER * 0.77, MASTER * 0.235)
    draw.ellipse(
        (dot[0] - 30, dot[1] - 30, dot[0] + 30, dot[1] + 30),
        fill=(38, 162, 105, 255),
        outline=(255, 255, 255, 255),
        width=11,
    )
    return img


def main() -> int:
    ICONS.mkdir(parents=True, exist_ok=True)
    (ICONS / f"{SLUG}.svg").write_text(SVG, encoding="utf-8")
    if Image is None:
        print("Pillow absent : seul le SVG a été écrit.")
        return 0
    master = _draw_master()
    for size in SIZES:
        folder = ICONS / str(size)
        folder.mkdir(parents=True, exist_ok=True)
        master.resize((size, size), Image.LANCZOS).save(folder / f"{SLUG}.png")
    master.resize((512, 512), Image.LANCZOS).save(ICONS / f"{SLUG}.png")
    master.resize((256, 256), Image.LANCZOS).save(ROOT / "app" / "web" / "icon.png")
    print("Icônes écrites dans", ICONS)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
