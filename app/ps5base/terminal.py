"""Panneau terminal : journal coloré, commandes, progression, saisie."""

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
    def __init__(self, controller, on_close=None, page_mode: bool = False, on_error=None) -> None:
        super().__init__(orientation=Gtk.Orientation.VERTICAL)
        self.controller = controller
        self.on_error = on_error
        self.page_mode = page_mode
        self.history: list[str] = []
        self._history_index = 0
        self.add_css_class("ps5-terminal")
        if not page_mode:
            self.set_size_request(360, -1)
        self._pulsing = False

        header = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        header.add_css_class("ps5-term-header")
        if page_mode:
            header.append(Gtk.Box(hexpand=True))
        else:
            header.append(Gtk.Image.new_from_icon_name("utilities-terminal-symbolic"))
            self.title = Gtk.Label(
                label=i18n.T("terminal.title"),
                xalign=0,
                hexpand=True,
                ellipsize=Pango.EllipsizeMode.END,
                css_classes=["ps5-term-title"],
            )
            header.append(self.title)
        if page_mode:
            self.title = Gtk.Label(
                label=i18n.T("terminal.title"),
                visible=False,
            )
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

        self.entry = None
        self.send_button = None
        if page_mode:
            self._build_input()

    # ------------------------------------------------------------------ saisie
    def _build_input(self) -> None:
        row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        row.add_css_class("ps5-term-input")
        self.entry = Gtk.Entry(
            hexpand=True,
            placeholder_text=i18n.T("terminal.input.placeholder"),
            valign=Gtk.Align.CENTER,
        )
        self.entry.connect("activate", lambda *_: self._submit())
        keys = Gtk.EventControllerKey()
        keys.connect("key-pressed", self._on_key)
        self.entry.add_controller(keys)
        self.send_button = Gtk.Button(
            icon_name="go-next-symbolic",
            tooltip_text=i18n.T("terminal.send"),
            valign=Gtk.Align.CENTER,
            css_classes=["suggested-action"],
        )
        self.send_button.connect("clicked", lambda *_: self._submit())
        row.append(self.entry)
        row.append(self.send_button)
        self.append(row)

    def _on_key(self, _controller, keyval, _keycode, state) -> bool:
        if self.entry is None:
            return False
        if state & (Gdk.ModifierType.CONTROL_MASK | Gdk.ModifierType.ALT_MASK):
            return False
        if keyval == Gdk.KEY_Up and self.history:
            self._history_index = max(0, self._history_index - 1)
            self.entry.set_text(self.history[self._history_index])
            self.entry.set_position(-1)
            return True
        if keyval == Gdk.KEY_Down and self.history:
            self._history_index = min(len(self.history), self._history_index + 1)
            if self._history_index >= len(self.history):
                self.entry.set_text("")
            else:
                self.entry.set_text(self.history[self._history_index])
            self.entry.set_position(-1)
            return True
        return False

    def _submit(self) -> None:
        if self.entry is None:
            return
        command = self.entry.get_text().strip()
        if not command:
            return
        try:
            self.controller.run_command(command)
        except Exception as exc:  # noqa: BLE001 - ValueError / ActionError
            if self.on_error is not None:
                self.on_error(str(exc))
            return
        if not self.history or self.history[-1] != command:
            self.history.append(command)
        self._history_index = len(self.history)
        self.entry.set_text("")

    def _set_input_sensitive(self, sensitive: bool) -> None:
        if self.entry is not None:
            self.entry.set_sensitive(sensitive)
        if self.send_button is not None:
            self.send_button.set_sensitive(sensitive)

    def focus_input(self) -> None:
        if self.entry is not None and self.entry.get_sensitive():
            try:
                self.entry.grab_focus()
            except Exception:  # noqa: BLE001
                pass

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
        self._set_input_sensitive(False)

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
        self._set_input_sensitive(True)
        if self.page_mode:
            GLib.idle_add(self._focus_idle)

    def _focus_idle(self) -> bool:
        self.focus_input()
        return False
