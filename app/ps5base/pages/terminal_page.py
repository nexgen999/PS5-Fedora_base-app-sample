"""Page plein écran du terminal : journal, saisie de commandes et retour."""

from __future__ import annotations

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw  # noqa: E402

from .. import i18n  # noqa: E402
from ..terminal import TerminalPane  # noqa: E402


class TerminalPage(Adw.NavigationPage):
    def __init__(self, window) -> None:
        super().__init__(title=i18n.T("terminal.title"), tag="terminal")
        self.window = window
        self.controller = window.controller
        self.pane = TerminalPane(
            self.controller,
            page_mode=True,
            on_error=window.toast,
        )
        for entry in self.controller.logs(0):
            self.pane.add_line(str(entry.get("line", "")), str(entry.get("tag", "out")))
        if self.controller.task_running:
            self.pane.begin(i18n.T("terminal.title"))
        self.set_child(self.pane)

    def focus_input(self) -> None:
        self.pane.focus_input()
