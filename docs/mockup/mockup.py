#!/usr/bin/env python3
"""Générateur de mockups pour les captures d'écran du README.

Outil de développement seulement (Pillow requis). Les captures réelles sont
faites avec l'application ouverte, puis encadrées ici.

Usage :
  python3 docs/mockup/mockup.py frame docs/screenshots/accueil.png docs/screenshots/mockup-accueil.png --title "Accueil"
  python3 docs/mockup/mockup.py batch docs/screenshots --out docs/screenshots
  python3 docs/mockup/mockup.py placeholder docs/screenshots/mockup-accueil.png --title "Accueil"

« frame » ajoute un cadre d'écran, une ombre et une légende à une vraie capture.
« batch » encadre seulement les captures listées dans le manifeste
`docs/mockup/mockups.json` (source, sortie, titre) ; les autres fichiers du
dossier sont ignorés. Pour ajouter une capture, ajouter une entrée au manifeste.
« placeholder » fabrique une image d'attente (fond neutre) en attendant la capture.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
except ImportError:  # pragma: no cover
    Image = None  # type: ignore[assignment]

BG_TOP = (18, 32, 58)
BG_BOTTOM = (37, 99, 235)
CAPTION_COLOR = (255, 255, 255, 235)
MARGIN = 56
CAPTION_HEIGHT = 70
MANIFEST = Path(__file__).with_name("mockups.json")


def _font(size: int):
    env_font = os.environ.get("PS5_MOCKUP_FONT", "")
    candidates = (
        (env_font,) if env_font else ()
    ) + (
        "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/dejavu/DejaVuSans.ttf",
    )
    for candidate in candidates:
        if candidate and Path(candidate).is_file():
            try:
                return ImageFont.truetype(candidate, size)
            except OSError:
                continue
    return ImageFont.load_default()


def _background(width: int, height: int):
    image = Image.new("RGB", (width, height), BG_TOP)
    draw = ImageDraw.Draw(image)
    for y in range(height):
        t = y / max(1, height - 1)
        color = tuple(int(BG_TOP[i] + (BG_BOTTOM[i] - BG_TOP[i]) * t) for i in range(3))
        draw.line([(0, y), (width, y)], fill=color)
    return image


def frame(source: Path, output: Path, title: str = "") -> None:
    shot = Image.open(source).convert("RGBA")
    screen_w = 1100
    ratio = screen_w / shot.width
    screen_h = int(shot.height * ratio)
    shot = shot.resize((screen_w, screen_h), Image.LANCZOS)

    canvas_w = screen_w + MARGIN * 2
    canvas_h = screen_h + MARGIN * 2 + (CAPTION_HEIGHT if title else 0)
    canvas = _background(canvas_w, canvas_h).convert("RGBA")

    radius = 18
    bezel = Image.new("RGBA", (screen_w + 24, screen_h + 24), (0, 0, 0, 0))
    bezel_draw = ImageDraw.Draw(bezel)
    bezel_draw.rounded_rectangle(
        (0, 0, bezel.width - 1, bezel.height - 1), radius=radius + 6, fill=(20, 24, 34, 255)
    )
    shadow = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle(
        (MARGIN, MARGIN + 14, MARGIN + screen_w + 24, MARGIN + screen_h + 38),
        radius=radius + 6,
        fill=(0, 0, 0, 120),
    )
    shadow = shadow.filter(ImageFilter.GaussianBlur(18))
    canvas.alpha_composite(shadow)
    canvas.alpha_composite(bezel, (MARGIN - 12, MARGIN - 12))

    mask = Image.new("L", shot.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, shot.width - 1, shot.height - 1), radius=radius, fill=255)
    corner = Image.new("RGBA", shot.size, (0, 0, 0, 0))
    corner.paste(shot, (0, 0), mask)
    canvas.alpha_composite(corner, (MARGIN, MARGIN))

    if title:
        draw = ImageDraw.Draw(canvas)
        draw.text((canvas_w // 2, MARGIN + screen_h + 30), title, font=_font(30), fill=CAPTION_COLOR, anchor="mm")

    output.parent.mkdir(parents=True, exist_ok=True)
    canvas.convert("RGB").save(output, quality=92)
    print("Mockup :", output)


def placeholder(output: Path, title: str = "") -> None:
    screen_w, screen_h = 1100, 690
    canvas_w = screen_w + MARGIN * 2
    canvas_h = screen_h + MARGIN * 2 + (CAPTION_HEIGHT if title else 0)
    canvas = _background(canvas_w, canvas_h).convert("RGBA")
    draw = ImageDraw.Draw(canvas)
    draw.rounded_rectangle(
        (MARGIN - 12, MARGIN - 12, MARGIN + screen_w + 12, MARGIN + screen_h + 12),
        radius=24,
        fill=(20, 24, 34, 255),
    )
    draw.rounded_rectangle(
        (MARGIN, MARGIN, MARGIN + screen_w, MARGIN + screen_h),
        radius=18,
        fill=(243, 246, 251, 255),
    )
    draw.text(
        (canvas_w // 2, MARGIN + screen_h // 2 - 24),
        "Capture à venir · Screenshot to add",
        font=_font(34),
        fill=(60, 70, 90),
        anchor="mm",
    )
    draw.text(
        (canvas_w // 2, MARGIN + screen_h // 2 + 34),
        "Lance l'app sur Fedora puis : docs/mockup/mockup.py frame …",
        font=_font(20),
        fill=(110, 120, 140),
        anchor="mm",
    )
    if title:
        draw.text((canvas_w // 2, MARGIN + screen_h + 30), title, font=_font(30), fill=CAPTION_COLOR, anchor="mm")
    output.parent.mkdir(parents=True, exist_ok=True)
    canvas.convert("RGB").save(output, quality=92)
    print("Placeholder :", output)


def load_manifest(path: Path) -> list[dict[str, str]]:
    """Lit et valide le manifeste des captures : source, sortie, titre."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"Manifeste illisible ({path}) : {exc}") from exc
    captures = data.get("captures") if isinstance(data, dict) else None
    if not isinstance(captures, list) or not captures:
        raise ValueError(f"Manifeste invalide ({path}) : liste « captures » vide ou absente.")
    entries: list[dict[str, str]] = []
    seen_outputs: set[str] = set()
    seen_sources: set[str] = set()
    for index, item in enumerate(captures, start=1):
        if not isinstance(item, dict):
            raise ValueError(f"Manifeste invalide : entrée {index} n'est pas un objet.")
        entry = {}
        for key in ("source", "output", "title"):
            value = item.get(key)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"Manifeste invalide : entrée {index}, champ « {key} » manquant.")
            entry[key] = value.strip()
        if Path(entry["source"]).name != entry["source"] or Path(entry["output"]).name != entry["output"]:
            raise ValueError(f"Manifeste invalide : entrée {index}, chemin interdit.")
        if entry["source"].startswith("mockup-"):
            raise ValueError(f"Manifeste invalide : entrée {index}, la source ne peut pas être un mockup.")
        if not entry["output"].startswith("mockup-"):
            raise ValueError(f"Manifeste invalide : entrée {index}, la sortie doit commencer par « mockup- ».")
        if entry["output"] in seen_outputs:
            raise ValueError(f"Manifeste invalide : sortie en double « {entry['output']} ».")
        if entry["source"] in seen_sources:
            raise ValueError(f"Manifeste invalide : source en double « {entry['source']} ».")
        seen_outputs.add(entry["output"])
        seen_sources.add(entry["source"])
        entries.append(entry)
    return entries


def batch(folder: Path, out: Path, manifest: Path = MANIFEST) -> int:
    """Encadre uniquement les captures listées dans le manifeste."""
    try:
        entries = load_manifest(manifest)
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    if not folder.is_dir():
        print(f"Dossier introuvable : {folder}", file=sys.stderr)
        return 1
    out.mkdir(parents=True, exist_ok=True)
    sources = {entry["source"] for entry in entries}
    missing: list[str] = []
    for entry in entries:
        source = folder / entry["source"]
        if not source.is_file():
            missing.append(entry["source"])
            continue
        frame(source, out / entry["output"], title=entry["title"])
    for extra in sorted(folder.glob("*.png")):
        if extra.name.startswith("mockup-") or extra.name in sources:
            continue
        print("Ignoré (absent du manifeste) :", extra.name)
    if missing:
        print("Source(s) absente(s) : " + ", ".join(missing), file=sys.stderr)
        return 1
    return 0


def main(argv: list[str]) -> int:
    if Image is None:
        print("Pillow est requis : pip install --user pillow", file=sys.stderr)
        return 1
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    frame_parser = sub.add_parser("frame", help="encadre une vraie capture")
    frame_parser.add_argument("source", type=Path)
    frame_parser.add_argument("output", type=Path)
    frame_parser.add_argument("--title", default="")

    placeholder_parser = sub.add_parser("placeholder", help="image d'attente encadrée")
    placeholder_parser.add_argument("output", type=Path)
    placeholder_parser.add_argument("--title", default="")

    batch_parser = sub.add_parser("batch", help="encadre les captures listées dans le manifeste")
    batch_parser.add_argument("folder", type=Path)
    batch_parser.add_argument("--out", type=Path, default=None)
    batch_parser.add_argument("--manifest", type=Path, default=MANIFEST)

    args = parser.parse_args(argv)
    if args.command == "frame":
        frame(args.source, args.output, args.title)
    elif args.command == "placeholder":
        placeholder(args.output, args.title)
    elif args.command == "batch":
        return batch(args.folder, args.out or args.folder, args.manifest)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
