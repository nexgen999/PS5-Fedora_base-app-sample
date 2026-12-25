"""Traductions JSON de l'application.

Un fichier ``app/langs/<code>.json`` par langue. L'anglais est la langue
principale : une clé absente est lue en anglais. La langue de la fenêtre peut
aussi être choisie par variable d'environnement ``PS5BASE_LANG`` (tests).
"""

from __future__ import annotations

import json
import os
from typing import Any

from . import paths

MAIN_LANGUAGE = "en"

# (code, nom affiché dans la langue elle-même). L'ordre est celui de la popup.
LANG_NAMES: list[tuple[str, str]] = [
    ("en", "English"),
    ("fr", "Français"),
    ("es", "Español"),
    ("de", "Deutsch"),
    ("it", "Italiano"),
    ("pt-BR", "Português (Brasil)"),
    ("es-AR", "Español (Argentina)"),
    ("ru", "Русский"),
    ("zh", "中文"),
    ("ja", "日本語"),
    ("ar", "العربية"),
    ("tr", "Türkçe"),
    ("ar-MA", "العربية (المغرب)"),
]

RTL_LANGUAGES = {"ar", "ar-MA", "he", "fa", "ur"}

LANG = MAIN_LANGUAGE
_CACHE: dict[str, dict[str, str]] = {}


def language_name(code: str) -> str:
    for lang_code, name in LANG_NAMES:
        if lang_code == code:
            return name
    return code


def available_languages() -> list[str]:
    """Codes des langues réellement présentes dans ``app/langs``, dans l'ordre."""
    return [code for code, _name in LANG_NAMES if (paths.LANGS_DIR / f"{code}.json").is_file()]


def language_choices() -> list[tuple[str, str]]:
    """Couples (code, nom natif) des langues disponibles."""
    available = set(available_languages())
    return [(code, name) for code, name in LANG_NAMES if code in available]


def _load(lang: str) -> dict[str, str]:
    if lang not in _CACHE:
        data: Any = {}
        try:
            data = json.loads((paths.LANGS_DIR / f"{lang}.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            data = {}
        if not isinstance(data, dict):
            data = {}
        _CACHE[lang] = {
            str(key): str(value)
            for key, value in data.items()
            if not str(key).startswith("_") and isinstance(value, (str, int, float))
        }
    return _CACHE[lang]


def reload() -> None:
    _CACHE.clear()


def set_language(lang: str) -> str:
    global LANG
    if lang not in available_languages():
        lang = MAIN_LANGUAGE
    LANG = lang
    _load(LANG)
    return LANG


def current() -> str:
    return LANG


def T(key: str, **fmt: Any) -> str:
    """Texte traduit, avec repli anglais puis clé brute."""
    value = _load(LANG).get(key) or _load(MAIN_LANGUAGE).get(key) or key
    if fmt:
        try:
            return value.format(**fmt)
        except (KeyError, IndexError, ValueError):
            return value
    return value


def is_rtl(lang: str | None = None) -> bool:
    return (lang or LANG) in RTL_LANGUAGES


def system_language() -> str:
    """Langue du système, si un fichier de traduction existe ; sinon anglais."""
    available = available_languages()
    raw = (
        os.environ.get("PS5BASE_LANG")
        or os.environ.get("LC_ALL")
        or os.environ.get("LC_MESSAGES")
        or os.environ.get("LANG")
        or ""
    )
    raw = raw.split(".")[0].strip().replace("-", "_")
    if not raw:
        return MAIN_LANGUAGE
    parts = raw.split("_")
    base = parts[0].lower()
    region = parts[1].upper() if len(parts) > 1 and len(parts[1]) == 2 else ""
    if region:
        candidate = f"{base}-{region}"
        if candidate in available:
            return candidate
    if base in available:
        return base
    return MAIN_LANGUAGE


def texts(lang: str | None = None) -> dict[str, str]:
    """Tous les textes d'une langue, avec repli anglais (pour la page web)."""
    code = lang if lang in available_languages() else MAIN_LANGUAGE
    merged = dict(_load(MAIN_LANGUAGE))
    merged.update(_load(code))
    return merged
