"""Vérification et installation automatique des dépendances système.

La base utilise Python et GTK 4 du système (AppImage légère). Au lancement,
si un paquet manque, il est installé avec ``dnf`` après la demande de mot de
passe administrateur graphique (``pkexec``). L'utilisateur n'a rien à chercher.
"""

from __future__ import annotations

import os
import shutil
import subprocess
from importlib import import_module
from typing import Callable

Log = Callable[[str], None]

# Paquets Fedora nécessaires à l'interface.
GUI_PACKAGES = ["python3-gobject", "gtk4", "libadwaita"]

# (module GIR, version, paquet Fedora).
_GIR_CHECKS = (("Gtk", "4.0", "gtk4"), ("Adw", "1", "libadwaita"))


def missing_gui_packages() -> list[str]:
    """Liste des paquets Fedora manquants pour lancer l'interface."""
    try:
        import gi  # noqa: F401
    except Exception:  # noqa: BLE001 - PyGObject absent
        return list(GUI_PACKAGES)
    missing: list[str] = []
    for module, version, package in _GIR_CHECKS:
        try:
            gi.require_version(module, version)
            import_module(f"gi.repository.{module}")
        except Exception:  # noqa: BLE001 - typelib absente
            missing.append(package)
    return missing


def install_packages(packages: list[str], log: Log | None = None) -> bool:
    """Installe des paquets Fedora avec dnf (et pkexec si besoin)."""
    say = log or print
    if not packages:
        return True
    dnf = shutil.which("dnf")
    if not dnf:
        say("dnf introuvable : installe à la main : sudo dnf install " + " ".join(packages))
        return False
    command = [dnf, "install", "-y", *packages]
    if os.geteuid() != 0:
        pkexec = shutil.which("pkexec")
        if not pkexec:
            say("Mot de passe admin requis : lance sudo dnf install " + " ".join(packages))
            return False
        command = [pkexec, *command]
    say("Installation des dépendances : " + " ".join(packages))
    try:
        result = subprocess.run(command, check=False)
    except OSError as exc:
        say(f"Échec de l'installation : {exc}")
        return False
    return result.returncode == 0


def ensure_gui_dependencies(log: Log | None = None) -> tuple[bool, list[str]]:
    """Vérifie les dépendances, les installe si besoin, renvoie (ok, manquants)."""
    say = log or print
    missing = missing_gui_packages()
    if not missing:
        return True, []
    say("Paquets manquants : " + ", ".join(missing))
    install_packages(missing, say)
    remaining = missing_gui_packages()
    return (not remaining), remaining


def show_error(title: str, message: str) -> None:
    """Boîte d'erreur simple (zenity / kdialog), sinon message dans le terminal."""
    for command in (
        ["zenity", "--error", f"--title={title}", f"--text={message}"],
        ["kdialog", "--title", title, "--error", message],
    ):
        if shutil.which(command[0]):
            try:
                subprocess.run(command, check=False)
                return
            except OSError:
                continue
    print(f"{title} : {message}")
