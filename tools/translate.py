#!/usr/bin/env python3
"""Vérifie les fichiers de langue et liste les clés manquantes.

Usage :
  python3 tools/translate.py check            # vérifie tous les fichiers
  python3 tools/translate.py missing [code]   # liste les clés manquantes
  python3 tools/translate.py fix [code]       # complète avec l'anglais (à traduire ensuite)

L'anglais (app/langs/en.json) est la référence. Une clé absente ou un espace
réservé ({version}…) différent est signalé.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LANGS_DIR = ROOT / "app" / "langs"
MAIN = "en"
PLACEHOLDER = re.compile(r"\{[a-zA-Z_][a-zA-Z0-9_]*\}")


def load(code: str) -> dict[str, str]:
    path = LANGS_DIR / f"{code}.json"
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise SystemExit(f"{code}.json illisible : {exc}")
    if not isinstance(data, dict):
        raise SystemExit(f"{code}.json : objet JSON attendu")
    return {str(k): str(v) for k, v in data.items()}


def available() -> list[str]:
    return sorted(path.stem for path in LANGS_DIR.glob("*.json"))


def check(codes: list[str]) -> int:
    reference = load(MAIN)
    errors = 0
    for code in codes:
        try:
            data = load(code)
        except SystemExit as exc:
            print(exc)
            errors += 1
            continue
        if code == MAIN:
            print(f"{code}: {len(data)} clés (référence)")
            continue
        missing = [key for key in reference if key not in data]
        extra = [key for key in data if key not in reference]
        empty = [key for key, value in data.items() if not str(value).strip()]
        bad_placeholders = [
            key
            for key in reference
            if key in data
            and sorted(PLACEHOLDER.findall(reference[key])) != sorted(PLACEHOLDER.findall(data[key]))
        ]
        problems = []
        if missing:
            problems.append(f"{len(missing)} clé(s) manquante(s)")
        if extra:
            problems.append(f"{len(extra)} clé(s) en trop")
        if empty:
            problems.append(f"{len(empty)} texte(s) vide(s)")
        if bad_placeholders:
            problems.append(f"{len(bad_placeholders)} espace(s) réservé(s) différent(s)")
        status = "OK" if not problems else " / ".join(problems)
        print(f"{code}: {len(data)} clés — {status}")
        if problems:
            errors += 1
            for key in missing[:10]:
                print(f"    manquant : {key}")
            for key in extra[:10]:
                print(f"    en trop  : {key}")
            for key in bad_placeholders[:10]:
                print(f"    placeholder : {key}")
    return 1 if errors else 0


def missing(code: str | None) -> int:
    reference = load(MAIN)
    targets = [code] if code else [item for item in available() if item != MAIN]
    for target in targets:
        if target == MAIN:
            continue
        try:
            data = load(target)
        except SystemExit as exc:
            print(exc)
            continue
        gaps = [key for key in reference if key not in data]
        print(f"{target}: {len(gaps)} clé(s) manquante(s)")
        for key in gaps:
            print(f"    {key}")
    return 0


def fix(code: str | None) -> int:
    reference = load(MAIN)
    targets = [code] if code else [item for item in available() if item != MAIN]
    for target in targets:
        if target == MAIN:
            continue
        path = LANGS_DIR / f"{target}.json"
        try:
            data = load(target)
        except SystemExit:
            data = {}
        gaps = [key for key in reference if key not in data]
        if not gaps:
            print(f"{target}: rien à compléter")
            continue
        ordered = {key: data.get(key, reference[key]) for key in reference}
        path.write_text(json.dumps(ordered, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"{target}: {len(gaps)} clé(s) ajoutée(s) depuis l'anglais (à traduire)")
    return 0


def main(argv: list[str]) -> int:
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    command = argv[0]
    code = argv[1] if len(argv) > 1 else None
    if command == "check":
        return check([code] if code else available())
    if command == "missing":
        return missing(code)
    if command == "fix":
        return fix(code)
    print(f"Commande inconnue : {command}", file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
