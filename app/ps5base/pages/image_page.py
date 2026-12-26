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
        self.viewer = ImageViewer(window)
        self.set_child(self.viewer)
        self.viewer.open(path)
