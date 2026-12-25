"""Configuration de l'application et description des réglages.

Le schéma ``SCHEMA`` décrit chaque réglage : type, section, libellé traduit,
valeurs possibles et « apply » (ce qu'il faut rafraîchir après un changement).
La page Réglages de la fenêtre et la page web sont construites à partir de ce
schéma : chaque paramètre est donc présent partout, y compris les paramètres
propres à une app (``extra_schema``).
"""

from __future__ import annotations

import json
import threading
from pathlib import Path
from typing import Any

from . import i18n, paths

# Sections de réglages, dans l'ordre d'affichage.
SECTIONS: list[tuple[str, str]] = [
    ("appearance", "settings.section.appearance"),
    ("language", "settings.section.language"),
    ("updates", "settings.section.updates"),
    ("application", "settings.section.application"),
    ("network", "settings.section.network"),
]

DEFAULTS: dict[str, Any] = {
    "language": "",
    "language_chosen": False,
    "theme": "system",
    "accent": "system",
    "animations": True,
    "density": "comfortable",
    "check_updates": True,
    "auto_update": True,
    "auto_restart": True,
    "autostart": False,
    "api_enabled": True,
    "api_host": "0.0.0.0",
    "api_port": paths.DEFAULT_PORT,
    "api_user": "",
    "api_password_hash": "",
}

SCHEMA: list[dict[str, Any]] = [
    {
        "key": "theme",
        "type": "choice",
        "section": "appearance",
        "title": "settings.theme",
        "subtitle": "settings.theme.sub",
        "choices": [
            ("system", "settings.theme.system"),
            ("light", "settings.theme.light"),
            ("dark", "settings.theme.dark"),
        ],
        "apply": "theme",
    },
    {
        "key": "accent",
        "type": "choice",
        "section": "appearance",
        "title": "settings.accent",
        "subtitle": "settings.accent.sub",
        "choices": [
            ("system", "settings.accent.system"),
            ("blue", "settings.accent.blue"),
            ("teal", "settings.accent.teal"),
            ("green", "settings.accent.green"),
            ("yellow", "settings.accent.yellow"),
            ("orange", "settings.accent.orange"),
            ("red", "settings.accent.red"),
            ("pink", "settings.accent.pink"),
            ("purple", "settings.accent.purple"),
        ],
        "apply": "theme",
    },
    {
        "key": "animations",
        "type": "bool",
        "section": "appearance",
        "title": "settings.animations",
        "subtitle": "settings.animations.sub",
        "apply": "theme",
    },
    {
        "key": "density",
        "type": "choice",
        "section": "appearance",
        "title": "settings.density",
        "subtitle": "settings.density.sub",
        "choices": [
            ("comfortable", "settings.density.comfortable"),
            ("compact", "settings.density.compact"),
        ],
        "apply": "theme",
    },
    {
        "key": "language",
        "type": "language",
        "section": "language",
        "title": "settings.language",
        "subtitle": "settings.language.sub",
        "apply": "language",
    },
    {
        "key": "check_updates",
        "type": "bool",
        "section": "updates",
        "title": "settings.check_updates",
        "subtitle": "settings.check_updates.sub",
        "apply": "none",
    },
    {
        "key": "auto_update",
        "type": "bool",
        "section": "updates",
        "title": "settings.auto_update",
        "subtitle": "settings.auto_update.sub",
        "apply": "none",
    },
    {
        "key": "auto_restart",
        "type": "bool",
        "section": "updates",
        "title": "settings.auto_restart",
        "subtitle": "settings.auto_restart.sub",
        "apply": "none",
    },
    {
        "key": "autostart",
        "type": "bool",
        "section": "application",
        "title": "settings.autostart",
        "subtitle": "settings.autostart.sub",
        "apply": "autostart",
    },
    {
        "key": "api_enabled",
        "type": "bool",
        "section": "network",
        "title": "settings.api_enabled",
        "subtitle": "settings.api_enabled.sub",
        "apply": "api",
    },
    {
        "key": "api_host",
        "type": "choice",
        "section": "network",
        "title": "settings.api_host",
        "subtitle": "settings.api_host.sub",
        "choices": [
            ("0.0.0.0", "settings.api_host.lan"),
            ("127.0.0.1", "settings.api_host.local"),
        ],
        "apply": "api",
    },
    {
        "key": "api_port",
        "type": "int",
        "section": "network",
        "title": "settings.api_port",
        "subtitle": "settings.api_port.sub",
        "min": 1024,
        "max": 65535,
        "step": 1,
        "apply": "api",
    },
]

# Clés jamais envoyées telles quelles à la page web.
SECRET_KEYS = {"api_password_hash"}


def _to_bool(value: Any) -> bool:
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)):
        return bool(value)
    text = str(value).strip().lower()
    if text in ("1", "true", "on", "yes", "oui", "vrai"):
        return True
    if text in ("0", "false", "off", "no", "non", "faux"):
        return False
    raise ValueError("bool attendu")


def entry_choices(entry: dict[str, Any]) -> list[tuple[str, str]]:
    if entry.get("type") == "language":
        return i18n.language_choices()
    return [(str(value), str(label)) for value, label in entry.get("choices", [])]


def coerce(entry: dict[str, Any], value: Any) -> Any:
    """Convertit et vérifie une valeur pour une entrée du schéma."""
    kind = entry.get("type", "string")
    if kind == "bool":
        return _to_bool(value)
    if kind == "int":
        try:
            number = int(float(value))
        except (TypeError, ValueError) as exc:
            raise ValueError("entier attendu") from exc
        low = int(entry.get("min", -10**9))
        high = int(entry.get("max", 10**9))
        if number < low or number > high:
            raise ValueError(f"valeur entre {low} et {high} attendue")
        return number
    if kind in ("choice", "language"):
        text = str(value)
        allowed = [choice[0] for choice in entry_choices(entry)]
        if text not in allowed:
            raise ValueError("choix invalide")
        return text
    if kind == "password":
        return str(value)
    return str(value)[:500]


class Config:
    """Réglages persistants (fichier JSON), avec les réglages propres à l'app."""

    def __init__(
        self,
        path: Path | None = None,
        extra_schema: list[dict[str, Any]] | None = None,
        extra_defaults: dict[str, Any] | None = None,
    ) -> None:
        self.path = Path(path) if path else paths.CONFIG_FILE
        self.schema: list[dict[str, Any]] = list(SCHEMA) + list(extra_schema or [])
        self.entries: dict[str, dict[str, Any]] = {entry["key"]: entry for entry in self.schema}
        self.sections: list[tuple[str, str]] = list(SECTIONS)
        self.defaults: dict[str, Any] = dict(DEFAULTS)
        self.defaults.update(extra_defaults or {})
        self._data: dict[str, Any] = dict(self.defaults)
        self._lock = threading.RLock()
        self.load()

    def load(self) -> None:
        with self._lock:
            data = dict(self.defaults)
            try:
                raw = json.loads(self.path.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                raw = {}
            if isinstance(raw, dict):
                for key, value in raw.items():
                    if key not in self.defaults:
                        continue
                    entry = self.entries.get(key)
                    try:
                        data[key] = coerce(entry, value) if entry else value
                    except ValueError:
                        data[key] = self.defaults[key]
            self._data = data

    def _save(self) -> None:
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            temporary = self.path.with_name(self.path.name + ".tmp")
            temporary.write_text(
                json.dumps(self._data, ensure_ascii=False, indent=2), encoding="utf-8"
            )
            temporary.replace(self.path)
        except OSError:
            pass

    def get(self, key: str) -> Any:
        with self._lock:
            return self._data.get(key, self.defaults.get(key))

    def set(self, key: str, value: Any) -> Any:
        entry = self.entries.get(key)
        if entry is None:
            # Clé interne (language_chosen, api_user, api_password_hash…).
            if key not in self.defaults:
                raise ValueError(f"réglage inconnu : {key}")
            converted = value
        else:
            converted = coerce(entry, value)
        with self._lock:
            self._data[key] = converted
            self._save()
        return converted

    def values(self, include_secrets: bool = False) -> dict[str, Any]:
        with self._lock:
            data = dict(self._data)
        if not include_secrets:
            for key in SECRET_KEYS:
                data.pop(key, None)
        return data

    def resolve_language(self) -> str:
        """Langue active : choix mémorisé, sinon langue du système, sinon anglais."""
        if self.get("language_chosen") and self.get("language"):
            return str(self.get("language"))
        return i18n.system_language()
