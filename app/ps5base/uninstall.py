"""Désinstallation de l'application (bouton dans l'app ou question posée par la page web).

Les réglages de l'utilisateur (~/.config/<slug>) sont conservés.
"""

from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path
from typing import Callable

from . import paths

Log = Callable[[str], None]

_PRIVATE_DIRS = ("langs", "icons", "web", "assets")
_PRIVATE_FILES = (
    "version.txt",
    "CHANGELOG.md",
    "CHANGELOG_en.md",
    "LICENSE",
    "install.sh",
    f"{paths.APP_SLUG}.desktop",
)


def uninstall(log: Log | None = None) -> tuple[bool, str]:
    say = log or (lambda _line: None)
    mode = paths.install_mode()

    if mode == "dev":
        return False, (
            "L'application tourne depuis le dossier de développement : "
            "rien n'est installé, donc rien à désinstaller."
        )

    if mode == "appimage":
        image = Path(os.environ.get("APPIMAGE", ""))
        if not image.is_file():
            return False, "Fichier AppImage introuvable."
        try:
            image.unlink()
        except OSError as exc:
            return False, f"Suppression impossible : {exc}"
        _remove_autostart()
        say(f"AppImage supprimée : {image}")
        return True, "Application désinstallée. Les réglages de l'utilisateur sont conservés."

    if mode == "rpm":
        command = ["dnf", "remove", "-y", paths.APP_SLUG]
        if os.geteuid() != 0:
            pkexec = shutil.which("pkexec")
            if not pkexec:
                return False, "Mot de passe admin requis : lance sudo dnf remove " + paths.APP_SLUG
            command = [pkexec, *command]
        say("$ " + " ".join(command))
        try:
            code = subprocess.run(command, check=False).returncode
        except OSError as exc:
            return False, str(exc)
        if code != 0:
            return False, "La suppression du paquet RPM a échoué."
        _remove_autostart()
        return True, "Application désinstallée. Les réglages de l'utilisateur sont conservés."

    # Installation utilisateur dans ~/.local (sans root).
    app_dir = paths.APP_DIR
    targets: list[Path] = [app_dir / paths.APP_SLUG, app_dir / paths.APP_MODULE]
    targets += [app_dir / name for name in _PRIVATE_DIRS]
    targets += [app_dir / name for name in _PRIVATE_FILES]
    for target in targets:
        try:
            if target.is_symlink() or target.is_file():
                target.unlink()
            elif target.is_dir():
                shutil.rmtree(target)
        except OSError as exc:
            say(f"Impossible de supprimer {target} : {exc}")

    link = paths.USER_BIN_DIR / paths.APP_SLUG
    try:
        if link.is_symlink() or link.is_file():
            link.unlink()
    except OSError:
        pass
    desktop = paths.USER_APPLICATIONS_DIR / f"{paths.APP_SLUG}.desktop"
    try:
        desktop.unlink(missing_ok=True)
    except OSError:
        pass
    for size in paths.ICON_SIZES:
        icon = paths.USER_ICON_ROOT / f"{size}x{size}" / "apps" / f"{paths.APP_SLUG}.png"
        try:
            icon.unlink(missing_ok=True)
        except OSError:
            pass
    for icon in (
        paths.USER_ICON_ROOT / "scalable" / "apps" / f"{paths.APP_SLUG}.svg",
        paths.USER_ICON_ROOT / "scalable" / "apps" / f"{paths.APP_SLUG}.png",
    ):
        try:
            icon.unlink(missing_ok=True)
        except OSError:
            pass
    _remove_autostart()
    try:
        app_dir.rmdir()
    except OSError:
        pass
    return True, "Application désinstallée. Les réglages de l'utilisateur sont conservés."


def _remove_autostart() -> None:
    try:
        (paths.AUTOSTART_DIR / f"{paths.APP_SLUG}.desktop").unlink(missing_ok=True)
    except OSError:
        pass
