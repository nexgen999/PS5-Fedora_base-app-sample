"""Lancement de l'application au démarrage de la session graphique."""

from __future__ import annotations

from pathlib import Path

from . import paths


def autostart_file() -> Path:
    return paths.AUTOSTART_DIR / f"{paths.APP_SLUG}.desktop"


def is_enabled() -> bool:
    return autostart_file().is_file()


def set_enabled(enabled: bool) -> bool:
    """Crée ou retire le fichier ~/.config/autostart/<slug>.desktop."""
    target = autostart_file()
    if not enabled:
        try:
            target.unlink(missing_ok=True)
        except OSError:
            return False
        return True
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        command = paths.launcher_path()
        if " " in command:
            command = f'"{command}"'
        target.write_text(
            "[Desktop Entry]\n"
            "Type=Application\n"
            f"Name={paths.APP_NAME}\n"
            f"Exec={command}\n"
            f"Icon={paths.APP_SLUG}\n"
            "Terminal=false\n"
            "X-GNOME-Autostart-enabled=true\n",
            encoding="utf-8",
        )
        return True
    except OSError:
        return False
