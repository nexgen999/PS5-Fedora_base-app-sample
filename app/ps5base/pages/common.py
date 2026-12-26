"""Petits utilitaires d'interface partagés par les pages."""

from __future__ import annotations

import subprocess
from pathlib import Path

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gtk  # noqa: E402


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


class WidePage(Gtk.ScrolledWindow):
    """Page de réglages défilante à colonne centrée, large et lisible.

    La colonne garde une largeur confortable (980 px au maximum) et se réduit
    sur une fenêtre étroite. Les groupes s'ajoutent avec add(), comme sur une
    Adw.PreferencesPage.
    """

    MAX_WIDTH = 980
    SIDE_MARGIN = 24

    def __init__(self) -> None:
        super().__init__(hexpand=True, vexpand=True)
        self.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        self.column = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=24)
        self.column.set_hexpand(True)
        self.column.set_halign(Gtk.Align.FILL)
        self.column.set_margin_top(12)
        self.column.set_margin_bottom(24)
        self.column.set_margin_start(self.SIDE_MARGIN)
        self.column.set_margin_end(self.SIDE_MARGIN)
        self.set_child(self.column)
        self._side = self.SIDE_MARGIN
        try:
            self.add_tick_callback(self._sync_width)
        except Exception:  # noqa: BLE001
            pass

    def add(self, group) -> None:
        self.column.append(group)

    def _sync_width(self, _widget, _clock, *_data) -> bool:
        """Centre la colonne : marges égales dès que la page dépasse 980 px."""
        available = self.get_width()
        if available <= 0:
            return True
        side = max(self.SIDE_MARGIN, int((available - self.MAX_WIDTH) / 2))
        if side != self._side:
            self._side = side
            self.column.set_margin_start(side)
            self.column.set_margin_end(side)
        return True


def icon_button(icon_name: str, tooltip: str, callback, css: list[str] | None = None) -> Gtk.Button:
    button = Gtk.Button.new_from_icon_name(icon_name)
    button.set_tooltip_text(tooltip)
    button.set_valign(Gtk.Align.CENTER)
    for name in css or []:
        button.add_css_class(name)
    if callback is not None:
        button.connect("clicked", lambda *_: callback())
    return button
