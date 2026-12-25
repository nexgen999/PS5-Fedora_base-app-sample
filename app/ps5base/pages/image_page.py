"""Page plein écran de la visionneuse d'images (avec flèche de retour)."""

from __future__ import annotations

from pathlib import Path

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw  # noqa: E402

from .. import i18n  # noqa: E402
from ..imageview import ImageViewer  # noqa: E402


class ImagePage(Adw.NavigationPage):
    def __init__(self, window, path: str | Path) -> None:
        super().__init__(title=i18n.T("image.title"), tag="image")
        self.window = window
        toolbar = Adw.ToolbarView()
        header = Adw.HeaderBar()
        header.set_title_widget(Adw.WindowTitle(title=Path(path).name))
        toolbar.add_top_bar(header)
        self.viewer = ImageViewer(window)
        toolbar.set_content(self.viewer)
        self.set_child(toolbar)
        self.viewer.open(path)
