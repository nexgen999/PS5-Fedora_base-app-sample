"""Petits utilitaires d'interface partagés par les pages."""

from __future__ import annotations

import subprocess
from pathlib import Path

import gi

gi.require_version("Gtk", "4.0")
from gi.repository import Gtk  # noqa: E402


def open_uri(uri: str) -> None:
    """Ouvre une adresse http(s) / fichier dans l'application du système."""
    try:
        launcher = Gtk.UriLauncher.new(uri)
        launcher.launch(None, None, None, None)
        return
    except Exception:  # noqa: BLE001
        pass
    try:
        subprocess.Popen(
            ["xdg-open", uri], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
        )
    except OSError:
        pass


def open_folder(path: str | Path) -> None:
    open_uri(Path(path).expanduser().as_uri())


def icon_button(icon_name: str, tooltip: str, callback, css: list[str] | None = None) -> Gtk.Button:
    button = Gtk.Button.new_from_icon_name(icon_name)
    button.set_tooltip_text(tooltip)
    button.set_valign(Gtk.Align.CENTER)
    for name in css or []:
        button.add_css_class(name)
    if callback is not None:
        button.connect("clicked", lambda *_: callback())
    return button
