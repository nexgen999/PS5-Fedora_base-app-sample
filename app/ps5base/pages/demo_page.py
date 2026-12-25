"""Page de démonstration : actions de l'application, image, téléchargement."""

from __future__ import annotations

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gtk  # noqa: E402

from .. import i18n, paths  # noqa: E402
from .common import icon_button  # noqa: E402


class DemoPage(Adw.NavigationPage):
    def __init__(self, window) -> None:
        super().__init__(title=i18n.T("nav.demo"), tag="demo")
        self.window = window
        self.controller = window.controller

        toolbar = Adw.ToolbarView()
        header = Adw.HeaderBar()
        header.set_title_widget(
            Adw.WindowTitle(title=i18n.T("demo.title"), subtitle=i18n.T("demo.subtitle"))
        )
        toolbar.add_top_bar(header)

        page = Adw.PreferencesPage()
        group = Adw.PreferencesGroup(
            title=i18n.T("demo.section.actions"),
            description=i18n.T("demo.section.actions.sub"),
        )
        self.state_row = Adw.ActionRow(title=i18n.T("demo.state"))
        group.add(self.state_row)

        greet_row = Adw.ActionRow(
            title=i18n.T("demo.action.greet"), subtitle=i18n.T("demo.action.greet.sub")
        )
        greet_button = Gtk.Button(label=i18n.T("demo.run"), valign=Gtk.Align.CENTER)
        greet_button.connect("clicked", lambda *_: self._action("demo.greet"))
        greet_row.add_suffix(greet_button)
        group.add(greet_row)

        counter_row = Adw.ActionRow(
            title=i18n.T("demo.counter"), subtitle=i18n.T("demo.counter.sub")
        )
        add_button = Gtk.Button(label="+1", valign=Gtk.Align.CENTER)
        add_button.connect("clicked", lambda *_: self._action("demo.add"))
        counter_row.add_suffix(add_button)
        counter_row.add_suffix(
            icon_button(
                "edit-undo-symbolic",
                i18n.T("demo.action.reset"),
                lambda: self._action("demo.reset"),
            )
        )
        group.add(counter_row)

        image_row = Adw.ActionRow(
            title=i18n.T("demo.image"), subtitle=i18n.T("demo.image.sub")
        )
        image_button = Gtk.Button(label=i18n.T("demo.open"), valign=Gtk.Align.CENTER)
        image_button.connect("clicked", lambda *_: self._open_image())
        image_row.add_suffix(image_button)
        group.add(image_row)

        download_row = Adw.ActionRow(
            title=i18n.T("demo.download"), subtitle=i18n.T("demo.download.sub")
        )
        download_button = Gtk.Button(label=i18n.T("demo.download.button"), valign=Gtk.Align.CENTER)
        download_button.connect("clicked", lambda *_: self._action("demo.download"))
        download_row.add_suffix(download_button)
        group.add(download_row)

        page.add(group)
        toolbar.set_content(page)
        self.set_child(toolbar)
        self.reload()

    def _action(self, name: str) -> None:
        try:
            result = self.controller.action(name)
        except Exception as exc:  # noqa: BLE001
            self.window.toast(str(exc))
            return
        message = result.get("message") if isinstance(result, dict) else ""
        if message:
            self.window.toast(str(message))
        self.reload()

    def _open_image(self) -> None:
        path = paths.icon_file(512)
        if path is None:
            self.window.toast(i18n.T("demo.image.missing"))
            return
        self.window.open_image(path)

    def reload(self) -> None:
        c = self.controller
        quality = i18n.T("demo.quality." + str(c.config.get("demo_quality") or "medium"))
        self.state_row.set_subtitle(
            i18n.T(
                "demo.state.value",
                message=str(c.config.get("demo_message") or ""),
                counter=c.config.get("demo_counter"),
                quality=quality,
            )
        )
