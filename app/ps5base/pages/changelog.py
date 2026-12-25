"""Notes de version en plein écran dans l'application (retour automatique)."""

from __future__ import annotations

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gtk  # noqa: E402

from .. import i18n, paths  # noqa: E402


class ChangelogPage(Adw.NavigationPage):
    def __init__(self, window) -> None:
        super().__init__(title=i18n.T("changelog.title"), tag="changelog")
        self.window = window
        toolbar = Adw.ToolbarView()
        header = Adw.HeaderBar()
        header.set_title_widget(Adw.WindowTitle(title=i18n.T("changelog.title")))
        toolbar.add_top_bar(header)

        text = paths.changelog_text("fr" if i18n.current() == "fr" else "en")
        if not text.strip():
            text = i18n.T("changelog.empty")
        view = Gtk.TextView(
            editable=False,
            cursor_visible=False,
            wrap_mode=Gtk.WrapMode.WORD_CHAR,
            left_margin=24,
            right_margin=24,
            top_margin=18,
            bottom_margin=18,
        )
        view.get_buffer().set_text(text)
        scroller = Gtk.ScrolledWindow(hexpand=True, vexpand=True)
        scroller.set_child(view)
        toolbar.set_content(scroller)
        self.set_child(toolbar)
