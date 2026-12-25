"""Page Téléchargements : file d'attente, progression, pause, reprise, retrait."""

from __future__ import annotations

from pathlib import Path

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gtk  # noqa: E402

from .. import i18n, paths  # noqa: E402
from .common import icon_button, open_folder  # noqa: E402

STATUS_KEYS = {
    "queued": "downloads.status.queued",
    "running": "downloads.status.running",
    "paused": "downloads.status.paused",
    "done": "downloads.status.done",
    "error": "downloads.status.error",
    "cancelled": "downloads.status.cancelled",
}


def human_size(value: int | float | None) -> str:
    if not value:
        return "0 o"
    size = float(value)
    for unit in ("o", "Ko", "Mo", "Go"):
        if size < 1024 or unit == "Go":
            return f"{size:.0f} {unit}" if unit == "o" else f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} Go"


class DownloadsPage(Adw.NavigationPage):
    def __init__(self, window) -> None:
        super().__init__(title=i18n.T("nav.downloads"), tag="downloads")
        self.window = window
        self.controller = window.controller
        self._rows: list[Gtk.Widget] = []

        toolbar = Adw.ToolbarView()
        header = Adw.HeaderBar()
        header.set_title_widget(Adw.WindowTitle(title=i18n.T("downloads.title")))
        header.pack_end(
            icon_button(
                "folder-open-symbolic",
                i18n.T("downloads.open_folder"),
                lambda: open_folder(paths.DOWNLOADS_DIR),
            )
        )
        header.pack_end(icon_button("user-trash-symbolic", i18n.T("downloads.clear"), self._clear))
        toolbar.add_top_bar(header)

        page = Adw.PreferencesPage()
        add_group = Adw.PreferencesGroup(
            title=i18n.T("downloads.add"), description=i18n.T("downloads.add.sub")
        )
        self.url_row = Adw.EntryRow(title=i18n.T("downloads.url"))
        self.url_row.connect("apply", self._on_add)
        self.url_row.add_suffix(
            icon_button("list-add-symbolic", i18n.T("downloads.add.button"), self._on_add)
        )
        add_group.add(self.url_row)
        page.add(add_group)

        self.list_group = Adw.PreferencesGroup(title=i18n.T("downloads.list"))
        page.add(self.list_group)
        self._empty_row = Adw.ActionRow(
            title=i18n.T("downloads.empty"), subtitle=i18n.T("downloads.empty.sub")
        )
        toolbar.set_content(page)
        self.set_child(toolbar)
        self.rebuild_list()

    # ------------------------------------------------------------------ actions
    def _on_add(self, *_args) -> None:
        url = self.url_row.get_text().strip()
        if not url:
            return
        try:
            self.controller.downloads.add(url)
        except ValueError as exc:
            self.window.toast(str(exc))
            return
        self.url_row.set_text("")

    def _clear(self) -> None:
        self.controller.downloads.clear_finished()

    # ------------------------------------------------------------------ liste
    def rebuild_list(self) -> None:
        for row in self._rows:
            self.list_group.remove(row)
        self._rows = []
        items = self.controller.downloads.to_list()
        if not items:
            self.list_group.add(self._empty_row)
            self._rows.append(self._empty_row)
            return
        for item in items:
            row = self._make_row(item)
            self.list_group.add(row)
            self._rows.append(row)

    def _make_row(self, item: dict) -> Gtk.Widget:
        name = str(item.get("name") or item.get("url") or "")
        status = str(item.get("status") or "queued")
        received = int(item.get("received") or 0)
        total = item.get("total")
        subtitle = i18n.T(STATUS_KEYS.get(status, "downloads.status.queued"))
        if total:
            subtitle += f" · {human_size(received)} / {human_size(total)}"
        elif received:
            subtitle += f" · {human_size(received)}"
        if item.get("error"):
            subtitle += " — " + str(item["error"])
        row = Adw.ActionRow(title=name, subtitle=subtitle)
        try:
            row.set_subtitle_lines(2)
        except Exception:  # noqa: BLE001
            pass
        if status in ("running", "paused", "queued"):
            bar = Gtk.ProgressBar(width_request=110, valign=Gtk.Align.CENTER, margin_end=6)
            if total:
                bar.set_fraction(min(1.0, received / max(1, int(total))))
            elif status == "running":
                bar.pulse()
            row.add_suffix(bar)
        item_id = int(item["id"])
        downloads = self.controller.downloads
        if status in ("running", "queued"):
            row.add_suffix(
                icon_button(
                    "media-playback-pause-symbolic",
                    i18n.T("downloads.pause"),
                    lambda i=item_id: downloads.pause(i),
                )
            )
            row.add_suffix(
                icon_button(
                    "process-stop-symbolic",
                    i18n.T("downloads.cancel"),
                    lambda i=item_id: downloads.cancel(i),
                    ["destructive-action"],
                )
            )
        elif status in ("paused", "error", "cancelled"):
            row.add_suffix(
                icon_button(
                    "media-playback-start-symbolic",
                    i18n.T("downloads.resume"),
                    lambda i=item_id: downloads.resume(i),
                )
            )
            row.add_suffix(
                icon_button(
                    "user-trash-symbolic",
                    i18n.T("downloads.remove"),
                    lambda i=item_id: downloads.remove(i),
                )
            )
        elif status == "done":
            destination = str(item.get("dest") or "")
            row.add_suffix(
                icon_button(
                    "folder-open-symbolic",
                    i18n.T("downloads.open_folder"),
                    lambda p=destination: open_folder(Path(p).parent),
                )
            )
            row.add_suffix(
                icon_button(
                    "user-trash-symbolic",
                    i18n.T("downloads.remove"),
                    lambda i=item_id: downloads.remove(i),
                )
            )
        return row
