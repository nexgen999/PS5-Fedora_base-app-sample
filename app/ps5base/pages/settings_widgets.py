"""Construit les réglages (Adw.PreferencesGroup) à partir du schéma du contrôleur.

La même description sert à la fenêtre et à la page web : tout paramètre ajouté
au schéma (y compris ceux d'une app) apparaît des deux côtés.
"""

from __future__ import annotations

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, GLib, Gtk  # noqa: E402

from .. import i18n  # noqa: E402
from ..config import entry_choices  # noqa: E402

ENTRY_DEBOUNCE_MS = 600


def _label(text: str) -> str:
    return i18n.T(text) if "." in text else text


class SchemaForm:
    def __init__(self, controller, on_error=None) -> None:
        self.controller = controller
        self.on_error = on_error
        self._loading = False
        self.rows: dict[str, tuple[dict, Gtk.Widget]] = {}
        self._timers: dict[str, int] = {}

    # ------------------------------------------------------------------ erreurs
    def _report(self, exc: Exception) -> None:
        message = str(exc)
        self.controller.log(message, "err")
        if self.on_error is not None:
            self.on_error(message)

    # ------------------------------------------------------------------ groupes
    def add_section(self, page, section_id: str):
        entries = [e for e in self.controller.schema() if e.get("section") == section_id]
        if not entries:
            return None
        section_labels = dict(self.controller.sections())
        title = i18n.T(section_labels.get(section_id, ""))
        group = Adw.PreferencesGroup(title=title)
        for entry in entries:
            row = self._make_row(entry)
            if row is not None:
                group.add(row)
                self.rows[entry["key"]] = (entry, row)
        page.add(group)
        return group

    # ------------------------------------------------------------------ lignes
    def _make_row(self, entry: dict) -> Gtk.Widget | None:
        kind = entry.get("type", "string")
        key = entry["key"]
        title = i18n.T(str(entry.get("title", key)))
        subtitle = i18n.T(str(entry.get("subtitle", ""))) if entry.get("subtitle") else None
        value = self.controller.config.get(key)
        if kind == "bool":
            row = Adw.SwitchRow(title=title, subtitle=subtitle)
            row.set_active(bool(value))
            row.connect("notify::active", self._on_switch, key)
            return row
        if kind in ("choice", "language"):
            choices = entry_choices(entry)
            row = Adw.ComboRow(title=title, subtitle=subtitle)
            row.set_model(Gtk.StringList.new([_label(label) for _value, label in choices]))
            values = [choice_value for choice_value, _label in choices]
            index = values.index(str(value)) if str(value) in values else 0
            row.set_selected(index)
            row.connect("notify::selected", self._on_combo, key, values)
            return row
        if kind == "int":
            adjustment = Gtk.Adjustment(
                lower=float(entry.get("min", 0)),
                upper=float(entry.get("max", 9999)),
                step_increment=float(entry.get("step", 1)),
                page_increment=10.0,
                value=float(value if isinstance(value, (int, float)) else 0),
            )
            row = Adw.SpinRow(
                title=title,
                subtitle=subtitle,
                adjustment=adjustment,
                climb_rate=1.0,
                digits=0,
            )
            # Adw.SpinRow n'a pas de signal « value-changed » : on écoute la propriété.
            row.connect("notify::value", self._on_spin, key)
            return row
        if kind == "password":
            row = self._entry_row(title, subtitle, "", password=True)
            row.connect("apply", self._on_entry_apply, key)
            row.connect("changed", self._on_entry_changed, key)
            return row
        row = self._entry_row(title, subtitle, str(value or ""))
        row.connect("apply", self._on_entry_apply, key)
        row.connect("changed", self._on_entry_changed, key)
        return row

    @staticmethod
    def _entry_row(title: str, subtitle: str | None, text: str, password: bool = False):
        try:
            row = Adw.PasswordEntryRow(title=title)
        except Exception:  # noqa: BLE001 - libadwaita ancienne
            row = Adw.EntryRow(title=title)
            if password:
                row.set_input_purpose(Gtk.InputPurpose.PASSWORD)
        if not password:
            row.set_text(text)
        if subtitle:
            try:
                row.set_tooltip_text(subtitle)
            except Exception:  # noqa: BLE001
                pass
        return row

    # ------------------------------------------------------------------ rappels
    def _on_switch(self, row, _pspec, key: str) -> None:
        if self._loading:
            return
        try:
            self.controller.set_setting(key, bool(row.get_active()))
        except Exception as exc:  # noqa: BLE001
            self._report(exc)
            self.reload([key])

    def _on_combo(self, row, _pspec, key: str, values: list[str]) -> None:
        if self._loading:
            return
        index = row.get_selected()
        if index >= len(values):
            return
        try:
            self.controller.set_setting(key, values[index])
        except Exception as exc:  # noqa: BLE001
            self._report(exc)
            self.reload([key])

    def _on_spin(self, row, _pspec, key: str) -> None:
        if self._loading:
            return
        try:
            self.controller.set_setting(key, int(row.get_value()))
        except Exception as exc:  # noqa: BLE001
            self._report(exc)
            self.reload([key])

    def _on_entry_changed(self, _row, key: str) -> None:
        if self._loading:
            return
        timer = self._timers.pop(key, 0)
        if timer:
            GLib.source_remove(timer)
        self._timers[key] = GLib.timeout_add(ENTRY_DEBOUNCE_MS, self._save_entry, key)

    def _on_entry_apply(self, row, key: str) -> None:
        timer = self._timers.pop(key, 0)
        if timer:
            GLib.source_remove(timer)
        self._save_entry(key, row)

    def _save_entry(self, key: str, row=None) -> bool:
        entry = self.rows.get(key)
        if entry is None:
            return False
        entry_def, widget = entry
        if entry_def.get("type") == "password":
            return False
        try:
            self.controller.set_setting(key, widget.get_text())
        except Exception as exc:  # noqa: BLE001
            self._report(exc)
        return False

    # ------------------------------------------------------------------ relecture
    def reload(self, keys: set[str] | list[str] | None = None) -> None:
        wanted = set(keys) if keys else set(self.rows)
        self._loading = True
        try:
            for key, (entry, row) in self.rows.items():
                if key not in wanted:
                    continue
                kind = entry.get("type", "string")
                value = self.controller.config.get(key)
                if kind == "bool":
                    row.set_active(bool(value))
                elif kind in ("choice", "language"):
                    choices = entry_choices(entry)
                    values = [choice_value for choice_value, _label in choices]
                    if str(value) in values:
                        try:
                            row.set_selected(values.index(str(value)))
                        except Exception:  # noqa: BLE001
                            pass
                elif kind == "int":
                    try:
                        row.set_value(float(value if isinstance(value, (int, float)) else 0))
                    except Exception:  # noqa: BLE001
                        pass
                elif kind == "string":
                    text = str(value or "")
                    if row.get_text() != text:
                        row.set_text(text)
        finally:
            self._loading = False
