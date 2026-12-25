"""Popup de choix de la langue, au premier lancement seulement.

Les textes sont bilingues (français et anglais) : même un utilisateur qui ne
lit pas le français peut choisir sa langue tout de suite. Le choix est
mémorisé ; la langue se change ensuite dans les Réglages.
"""

from __future__ import annotations

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gtk  # noqa: E402

from .. import i18n  # noqa: E402

HEADING = "Choisissez votre langue · Choose your language"
SUBTITLE = (
    "Choisissez la langue de l'application. You can change it later "
    "dans les réglages / in the settings."
)
BUTTON = "Continuer · Continue"


class LanguageDialog(Adw.Window):
    def __init__(self, parent, controller) -> None:
        super().__init__(transient_for=parent, modal=True, title="Language · Langue")
        self.controller = controller
        self._done = False
        self.set_default_size(440, 560)

        main = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL,
            spacing=12,
            margin_top=20,
            margin_bottom=20,
            margin_start=20,
            margin_end=20,
        )
        heading = Gtk.Label(
            label=HEADING,
            wrap=True,
            justify=Gtk.Justification.CENTER,
            css_classes=["title-1"],
        )
        subtitle = Gtk.Label(
            label=SUBTITLE,
            wrap=True,
            justify=Gtk.Justification.CENTER,
            css_classes=["dim-label"],
        )
        main.append(heading)
        main.append(subtitle)

        scroller = Gtk.ScrolledWindow(vexpand=True)
        self.listbox = Gtk.ListBox(selection_mode=Gtk.SelectionMode.SINGLE)
        self.listbox.add_css_class("boxed-list")
        current = i18n.current()
        selected_row = None
        for code, name in i18n.language_choices():
            row = Gtk.ListBoxRow()
            row.lang = code  # type: ignore[attr-defined]
            label = Gtk.Label(label=name, xalign=0, margin_top=10, margin_bottom=10, margin_start=12, margin_end=12)
            row.set_child(label)
            self.listbox.append(row)
            if code == current:
                selected_row = row
        self.listbox.connect("row-activated", lambda *_: self._accept())
        scroller.set_child(self.listbox)
        main.append(scroller)
        if selected_row is not None:
            self.listbox.select_row(selected_row)

        button = Gtk.Button(
            label=BUTTON,
            halign=Gtk.Align.CENTER,
            css_classes=["suggested-action", "pill"],
        )
        button.connect("clicked", lambda *_: self._accept())
        main.append(button)
        self.set_content(main)
        self.connect("close-request", self._on_close)

    def _selected(self) -> str | None:
        row = self.listbox.get_selected_row()
        if row is None:
            return None
        return getattr(row, "lang", None)

    def _accept(self) -> None:
        code = self._selected()
        self._done = True
        if code:
            self.controller.choose_language(code)
        else:
            self.controller.finish_language_popup(None)
        self.destroy()

    def _on_close(self, *_args) -> bool:
        if not self._done:
            self._done = True
            self.controller.finish_language_popup(None)
        return False
