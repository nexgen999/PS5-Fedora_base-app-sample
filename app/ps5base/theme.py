"""Thème de l'application : clair / sombre / système, accent, densité, animations, RTL."""

from __future__ import annotations

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")

from gi.repository import Adw, Gdk, Gtk  # noqa: E402

from . import i18n  # noqa: E402

# Couleur d'accent : (fond, texte sur le fond).
ACCENTS: dict[str, tuple[str, str]] = {
    "blue": ("#3584e4", "#ffffff"),
    "teal": ("#2190a4", "#ffffff"),
    "green": ("#3a944a", "#ffffff"),
    "yellow": ("#c88800", "#000000"),
    "orange": ("#ed5b00", "#ffffff"),
    "red": ("#e62d42", "#ffffff"),
    "pink": ("#d56199", "#ffffff"),
    "purple": ("#9141ac", "#ffffff"),
}

COMPACT_CSS = """
.compact list > row,
.compact preferencesgroup row {
  min-height: 32px;
}
.compact .navigation-sidebar > row {
  padding-top: 4px;
  padding-bottom: 4px;
}
"""

TERMINAL_CSS = """
.ps5-term-header {
  padding: 8px 10px;
}
.ps5-term-title {
  font-weight: 600;
}
.ps5-terminal-view {
  font-family: "DejaVu Sans Mono", "Liberation Mono", monospace;
  font-size: 0.92em;
}
.ps5-img-toolbar {
  padding: 8px;
}
.ps5-version-pill {
  padding: 3px 10px;
  border-radius: 999px;
  background-color: alpha(currentColor, 0.09);
  font-weight: 600;
}
.ps5-term-input {
  padding: 8px 10px;
}
"""


def build_css(accent: str, compact: bool) -> str:
    parts: list[str] = []
    if accent in ACCENTS:
        background, foreground = ACCENTS[accent]
        parts.append(
            f"@define-color accent_bg_color {background};\n"
            f"@define-color accent_color {background};\n"
            f"@define-color accent_fg_color {foreground};\n"
        )
    parts.append(TERMINAL_CSS)
    if compact:
        parts.append(COMPACT_CSS)
    return "\n".join(parts)


class ThemeSync:
    """Applique la configuration à l'interface (peut être rappelé à chaque changement)."""

    def __init__(self) -> None:
        self._provider = None

    def apply(self, controller) -> None:
        config = controller.config
        scheme_name = str(config.get("theme") or "system")
        schemes = {
            "light": Adw.ColorScheme.FORCE_LIGHT,
            "dark": Adw.ColorScheme.FORCE_DARK,
            "system": Adw.ColorScheme.DEFAULT,
        }
        try:
            Adw.StyleManager.get_default().set_color_scheme(
                schemes.get(scheme_name, Adw.ColorScheme.DEFAULT)
            )
        except Exception:  # noqa: BLE001
            pass
        settings = Gtk.Settings.get_default()
        if settings is not None:
            try:
                settings.set_property("gtk-enable-animations", bool(config.get("animations")))
            except Exception:  # noqa: BLE001
                pass
        display = Gdk.Display.get_default()
        if display is None:
            return
        if self._provider is not None:
            try:
                Gtk.StyleContext.remove_provider_for_display(display, self._provider)
            except Exception:  # noqa: BLE001
                pass
        accent = str(config.get("accent") or "system")
        compact = str(config.get("density") or "comfortable") == "compact"
        css = build_css(accent, compact).encode("utf-8")
        provider = Gtk.CssProvider()
        try:
            provider.load_from_data(css, -1)
        except TypeError:
            provider.load_from_data(css)
        except Exception:  # noqa: BLE001
            return
        Gtk.StyleContext.add_provider_for_display(
            display, provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )
        self._provider = provider
        Gtk.Widget.set_default_direction(
            Gtk.TextDirection.RTL if i18n.is_rtl() else Gtk.TextDirection.LTR
        )
