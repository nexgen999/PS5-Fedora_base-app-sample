"""Panneau terminal (à droite) : journal coloré, commandes, progression."""

from __future__ import annotations

import gi

gi.require_version("Gtk", "4.0")
from gi.repository import Gdk, GLib, Gtk, Pango  # noqa: E402

from . import i18n  # noqa: E402

COLORS = {
    "out": None,
    "cmd": "#3584e4",
    "err": "#e01b24",
    "ok": "#26a269",
    "info": "#8a8a8a",
    "warning": "#e5a50a",
}
MAX_CHARS = 200_000


class TerminalPane(Gtk.Box):
    def __init__(self, controller, on_close=None) -> None:
        super().__init__(orientation=Gtk.Orientation.VERTICAL)
        self.controller = controller
        self.add_css_class("ps5-terminal")
        self.set_size_request(360, -1)
        self._pulsing = False

        header = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        header.add_css_class("ps5-term-header")
        header.append(Gtk.Image.new_from_icon_name("utilities-terminal-symbolic"))
        self.title = Gtk.Label(
            label=i18n.T("terminal.title"),
            xalign=0,
            hexpand=True,
            ellipsize=Pango.EllipsizeMode.END,
            css_classes=["ps5-term-title"],
        )
        header.append(self.title)
        self.spinner = Gtk.Spinner(visible=False, valign=Gtk.Align.CENTER)
        header.append(self.spinner)
        self.stop_button = self._button(
            "process-stop-symbolic", i18n.T("terminal.stop"), self._on_stop, ["destructive-action"]
        )
        self.stop_button.set_sensitive(False)
        header.append(self.stop_button)
        header.append(self._button("edit-copy-symbolic", i18n.T("terminal.copy"), self._on_copy))
        header.append(self._button("user-trash-symbolic", i18n.T("terminal.clear"), self._on_clear))
        if on_close is not None:
            header.append(self._button("window-close-symbolic", i18n.T("common.close"), on_close))
        self.append(header)

        self.progress = Gtk.ProgressBar(visible=False)
        self.append(self.progress)

        scroller = Gtk.ScrolledWindow(
            vexpand=True,
            hexpand=True,
            hscrollbar_policy=Gtk.PolicyType.AUTOMATIC,
            vscrollbar_policy=Gtk.PolicyType.AUTOMATIC,
        )
        self.view = Gtk.TextView(
            editable=False,
            cursor_visible=False,
            wrap_mode=Gtk.WrapMode.WORD_CHAR,
            left_margin=10,
            right_margin=10,
            top_margin=8,
            bottom_margin=8,
            monospace=True,
        )
        self.view.add_css_class("ps5-terminal-view")
        self.buffer = self.view.get_buffer()
        self.tags: dict[str, Gtk.TextTag] = {}
        for name, color in COLORS.items():
            if color:
                self.tags[name] = self.buffer.create_tag(f"tag-{name}", foreground=color)
        scroller.set_child(self.view)
        self.append(scroller)
        self._append(i18n.T("terminal.hint"), "info")

    def _button(self, icon_name: str, tooltip: str, callback, css: list[str] | None = None) -> Gtk.Button:
        button = Gtk.Button.new_from_icon_name(icon_name)
        button.set_tooltip_text(tooltip)
        button.set_valign(Gtk.Align.CENTER)
        for name in css or []:
            button.add_css_class(name)
        button.connect("clicked", lambda *_: callback())
        return button

    # ------------------------------------------------------------------ journal
    def _append(self, line: str, tag: str = "out") -> bool:
        text_tag = self.tags.get(tag)
        end = self.buffer.get_end_iter()
        if self.buffer.get_char_count() > 0:
            self.buffer.insert(end, "\n")
        if text_tag is not None:
            self.buffer.insert_with_tags(self.buffer.get_end_iter(), line, text_tag)
        else:
            self.buffer.insert(self.buffer.get_end_iter(), line)
        if self.buffer.get_char_count() > MAX_CHARS:
            cut = self.buffer.get_iter_at_offset(self.buffer.get_char_count() - MAX_CHARS + 20_000)
            self.buffer.delete(self.buffer.get_start_iter(), cut)
        GLib.idle_add(self._scroll_to_end)
        return False

    def _scroll_to_end(self) -> bool:
        adjustment = self.view.get_vadjustment()
        if adjustment is not None:
            adjustment.set_value(max(0.0, adjustment.get_upper() - adjustment.get_page_size()))
        return False

    def add_line(self, line: str, tag: str = "out") -> None:
        # Ne pas nommer cette méthode « append » : elle masquerait Gtk.Box.append.
        self._append(line, tag)

    def clear(self) -> None:
        self.buffer.set_text("")
        self._append(i18n.T("terminal.hint"), "info")

    # ------------------------------------------------------------------ actions
    def _on_stop(self) -> None:
        self.controller.stop_command()

    def _on_copy(self) -> None:
        text = self.buffer.get_text(
            self.buffer.get_start_iter(), self.buffer.get_end_iter(), False
        )
        display = Gdk.Display.get_default()
        if display is not None:
            try:
                display.get_clipboard().set(text)
            except Exception:  # noqa: BLE001
                pass

    def _on_clear(self) -> None:
        self.controller.clear_log()
        self.clear()

    # ------------------------------------------------------------------ état
    def begin(self, title: str) -> None:
        self.title.set_label(title)
        self.title.set_tooltip_text(title)
        self.spinner.set_visible(True)
        self.spinner.start()
        self.stop_button.set_sensitive(True)
        self.progress.set_visible(True)
        self.set_fraction(None)

    def set_fraction(self, fraction: float | None) -> None:
        if fraction is None:
            self.progress.pulse()
            return
        self.progress.set_fraction(max(0.0, min(1.0, float(fraction))))

    def end(self) -> None:
        self.spinner.stop()
        self.spinner.set_visible(False)
        self.stop_button.set_sensitive(False)
        self.progress.set_visible(False)
        self.progress.set_fraction(0.0)
        self.title.set_label(i18n.T("terminal.title"))
        self.title.set_tooltip_text(None)
