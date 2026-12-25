"""Visionneuse d'images commune : zoom avant / arrière, ajuster, 100 %, plein écran."""

from __future__ import annotations

from pathlib import Path

import gi

gi.require_version("Gtk", "4.0")
from gi.repository import Gdk, Gtk  # noqa: E402

from . import i18n  # noqa: E402

MIN_ZOOM = 0.1
MAX_ZOOM = 8.0


class ImageViewer(Gtk.Box):
    def __init__(self, window=None) -> None:
        super().__init__(orientation=Gtk.Orientation.VERTICAL)
        self.window = window
        self._width = 0
        self._height = 0
        self._zoom = 1.0
        self._path: Path | None = None

        toolbar = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        toolbar.add_css_class("ps5-img-toolbar")
        toolbar.set_halign(Gtk.Align.CENTER)
        toolbar.append(self._button("zoom-out-symbolic", i18n.T("image.zoom_out"), self.zoom_out))
        self.zoom_label = Gtk.Label(label="100 %", width_chars=6)
        toolbar.append(self.zoom_label)
        toolbar.append(self._button("zoom-in-symbolic", i18n.T("image.zoom_in"), self.zoom_in))
        fit_button = Gtk.Button(label=i18n.T("image.fit"))
        fit_button.connect("clicked", lambda *_: self.fit())
        toolbar.append(fit_button)
        reset_button = Gtk.Button(label="100 %")
        reset_button.connect("clicked", lambda *_: self.reset())
        toolbar.append(reset_button)
        full_button = Gtk.Button.new_from_icon_name("view-fullscreen-symbolic")
        full_button.set_tooltip_text(i18n.T("image.fullscreen"))
        full_button.connect("clicked", lambda *_: self.toggle_fullscreen())
        toolbar.append(full_button)
        self.append(toolbar)

        self.scroller = Gtk.ScrolledWindow(
            vexpand=True,
            hexpand=True,
            hscrollbar_policy=Gtk.PolicyType.AUTOMATIC,
            vscrollbar_policy=Gtk.PolicyType.AUTOMATIC,
        )
        self.picture = Gtk.Picture(hexpand=True, vexpand=True, can_shrink=True)
        self.picture.set_content_fit(Gtk.ContentFit.CONTAIN)
        self.scroller.set_child(self.picture)
        self.append(self.scroller)

        key_controller = Gtk.EventControllerKey()
        key_controller.connect("key-pressed", self._on_key)
        self.add_controller(key_controller)

    def _button(self, icon_name: str, tooltip: str, callback) -> Gtk.Button:
        button = Gtk.Button.new_from_icon_name(icon_name)
        button.set_tooltip_text(tooltip)
        button.connect("clicked", lambda *_: callback())
        return button

    # ------------------------------------------------------------------ image
    def open(self, path: str | Path) -> bool:
        target = Path(path)
        try:
            texture = Gdk.Texture.new_from_filename(str(target))
        except Exception:  # noqa: BLE001
            return False
        self._path = target
        self._width = max(1, texture.get_width())
        self._height = max(1, texture.get_height())
        self.picture.set_paintable(texture)
        self.fit()
        return True

    def set_zoom(self, zoom: float) -> None:
        self._zoom = max(MIN_ZOOM, min(MAX_ZOOM, float(zoom)))
        if self._width and self._height:
            scaled_width = max(1, int(self._width * self._zoom))
            scaled_height = max(1, int(self._height * self._zoom))
            self.picture.set_size_request(scaled_width, scaled_height)
        self.zoom_label.set_label(f"{int(round(self._zoom * 100))} %")

    def zoom_in(self) -> None:
        self.set_zoom(self._zoom * 1.25)

    def zoom_out(self) -> None:
        self.set_zoom(self._zoom / 1.25)

    def reset(self) -> None:
        self.set_zoom(1.0)

    def fit(self) -> None:
        if not self._width or not self._height:
            return
        available_width = self.scroller.get_width() or self.get_width() or self._width
        available_height = self.scroller.get_height() or self.get_height() or self._height
        available_height = max(1, available_height - 12)
        available_width = max(1, available_width - 12)
        zoom = min(available_width / self._width, available_height / self._height, 1.0)
        self.set_zoom(zoom if zoom > 0 else 1.0)

    def toggle_fullscreen(self) -> None:
        root = self.get_root()
        if root is None:
            return
        try:
            if root.is_fullscreen():
                root.unfullscreen()
            else:
                root.fullscreen()
        except AttributeError:
            pass

    def _on_key(self, _controller, keyval, _keycode, _state) -> bool:
        name = Gdk.keyval_name(keyval) or ""
        if name in ("plus", "equal", "KP_Add"):
            self.zoom_in()
            return True
        if name in ("minus", "KP_Subtract"):
            self.zoom_out()
            return True
        if name in ("0", "KP_0", "f", "F"):
            self.fit()
            return True
        if name in ("1", "KP_1"):
            self.reset()
            return True
        if name in ("F11",):
            self.toggle_fullscreen()
            return True
        return False
