"""Chemins, constantes et identification de l'application.

Pour une nouvelle app, change seulement le bloc « Identité » ci-dessous et
les icônes / traductions. Le reste de la base lit ces constantes.
"""

from __future__ import annotations

import os
import shutil
from pathlib import Path

# ------------------------------------------------------------------ Identité
APP_NAME = "PS5 Fedora - Base"
APP_ID = "io.github.nexgen999.Ps5Base"
APP_SLUG = "ps5-base"
APP_MODULE = "ps5base"
REPO_SLUG = "nexgen999/PS5-Fedora_base-app-sample"
BRANCH = "main"
REPO_URL = f"https://github.com/{REPO_SLUG}"
RAW_BASE = f"https://raw.githubusercontent.com/{REPO_SLUG}/{BRANCH}"
RELEASES_API = f"https://api.github.com/repos/{REPO_SLUG}/releases"
DEFAULT_PORT = 8780
LICENSE_ID = "GPL-3.0-or-later"

# ------------------------------------------------------------------- Dossiers
APP_DIR = Path(__file__).resolve().parent.parent
REPO_DIR = APP_DIR.parent
LANGS_DIR = APP_DIR / "langs"
ICONS_DIR = APP_DIR / "icons"
WEB_DIR = APP_DIR / "web"
ASSETS_DIR = APP_DIR / "assets"


def _read_version() -> str:
    try:
        value = (APP_DIR / "version.txt").read_text(encoding="utf-8").strip()
    except OSError:
        return "0.0.0"
    return value or "0.0.0"


APP_VERSION = _read_version()


def _xdg(env_name: str, default: str) -> Path:
    value = os.environ.get(env_name, "").strip()
    return Path(value).expanduser() if value else Path(default).expanduser()


CONFIG_HOME = _xdg("XDG_CONFIG_HOME", "~/.config") / APP_SLUG
DATA_HOME = _xdg("XDG_DATA_HOME", "~/.local/share") / APP_SLUG
STATE_HOME = _xdg("XDG_STATE_HOME", "~/.local/state") / APP_SLUG
CACHE_HOME = _xdg("XDG_CACHE_HOME", "~/.cache") / APP_SLUG
CONFIG_FILE = CONFIG_HOME / "config.json"
DOWNLOADS_HISTORY = STATE_HOME / "downloads.json"
DOWNLOADS_DIR = _xdg("XDG_DOWNLOAD_DIR", "~/Downloads") / APP_SLUG

AUTOSTART_DIR = _xdg("XDG_CONFIG_HOME", "~/.config") / "autostart"
USER_BIN_DIR = Path.home() / ".local" / "bin"
USER_APPLICATIONS_DIR = _xdg("XDG_DATA_HOME", "~/.local/share") / "applications"
USER_ICON_ROOT = _xdg("XDG_DATA_HOME", "~/.local/share") / "icons" / "hicolor"
ICON_SIZES = ("48", "64", "128", "256", "512")


def ensure_dirs() -> None:
    for folder in (CONFIG_HOME, STATE_HOME, DOWNLOADS_DIR):
        try:
            folder.mkdir(parents=True, exist_ok=True)
        except OSError:
            pass


def install_mode() -> str:
    """Mode d'installation : appimage, rpm, user (~/.local) ou dev (dépôt)."""
    if os.environ.get("APPIMAGE"):
        return "appimage"
    resolved = str(APP_DIR)
    if resolved.startswith("/usr/"):
        return "rpm"
    if resolved.startswith(str(Path.home() / ".local" / "share") + "/"):
        return "user"
    return "dev"


def launcher_path() -> str:
    """Commande qui lance l'application (pour le lancement au démarrage)."""
    if os.environ.get("APPIMAGE"):
        return os.environ["APPIMAGE"]
    found = shutil.which(APP_SLUG)
    if found:
        return found
    return str(APP_DIR / APP_SLUG)


def changelog_file(language: str) -> Path:
    """Notes de version : français (CHANGELOG.md) ou anglais (CHANGELOG_en.md)."""
    names = ("CHANGELOG.md",) if language == "fr" else ("CHANGELOG_en.md", "CHANGELOG.md")
    for base in (APP_DIR, REPO_DIR):
        for name in names:
            candidate = base / name
            if candidate.is_file():
                return candidate
    return APP_DIR / names[0]


def changelog_text(language: str) -> str:
    try:
        return changelog_file(language).read_text(encoding="utf-8")
    except OSError:
        return ""


def icon_file(size: int = 256) -> Path | None:
    for candidate in (
        ICONS_DIR / str(size) / f"{APP_SLUG}.png",
        ICONS_DIR / "256" / f"{APP_SLUG}.png",
        ICONS_DIR / f"{APP_SLUG}.png",
    ):
        if candidate.is_file():
            return candidate
    return None
