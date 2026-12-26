"""Fenêtre principale commune : barre latérale, en-tête, pages, terminal, toilettes."""

from __future__ import annotations

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, GLib, Gtk  # noqa: E402

from . import i18n, paths  # noqa: E402
from .controller import ActionError  # noqa: E402
from .pages.changelog import ChangelogPage  # noqa: E402
from .pages.demo_page import DemoPage  # noqa: E402
from .pages.downloads import DownloadsPage  # noqa: E402
from .pages.home import HomePage  # noqa: E402
from .pages.image_page import ImagePage  # noqa: E402
from .pages.language_dialog import LanguageDialog  # noqa: E402
from .pages.terminal_page import TerminalPage  # noqa: E402
from .theme import ThemeSync  # noqa: E402

NAV_ENTRIES = (
    ("home", "go-home-symbolic", "nav.home"),
    ("demo", "system-run-symbolic", "nav.demo"),
    ("downloads", "folder-download-symbolic", "nav.downloads"),
)


class MainWindow(Adw.ApplicationWindow):
    def __init__(self, app, controller, initial_page: str | None = None) -> None:
        super().__init__(application=app, title=paths.APP_NAME)
        self.app = app
        self.controller = controller
        self.theme = ThemeSync()
        self._initial_page = initial_page or "home"
        self._current_tag = "home"
        self._home_tab = "info"
        self.terminal = None
        self._pulse_source = 0
        self._dialog_shown = False
        self.set_default_size(1280, 800)
        self.set_size_request(960, 640)
        self._build()
        self.controller.subscribe(self._on_event)
        self.connect("close-request", self._on_close)
        self.theme.apply(self.controller)
        self.refresh_all()
        if self._initial_page in self.pages and self._initial_page != "home":
            row = self._sidebar_rows.get(self._initial_page)
            if row is not None:
                self.sidebar_list.select_row(row)

    # ------------------------------------------------------------------ construction
    def _build(self) -> None:
        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        self.set_content(root)

        self.split = Adw.NavigationSplitView()
        try:
            self.split.set_min_sidebar_width(230)
            self.split.set_max_sidebar_width(290)
        except AttributeError:
            pass

        # Barre latérale : logo + titre de l'app, puis « Accueil » toujours en premier.
        sidebar_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        sidebar_header = Adw.HeaderBar()
        brand = Gtk.Box(spacing=8)
        brand_icon_path = paths.icon_file(64)
        if brand_icon_path is not None:
            brand_icon = Gtk.Image.new_from_file(str(brand_icon_path))
        else:
            brand_icon = Gtk.Image.new_from_icon_name(paths.APP_SLUG)
        brand_icon.set_pixel_size(24)
        brand_label = Gtk.Label(label=paths.APP_NAME, css_classes=["title"])
        brand.append(brand_icon)
        brand.append(brand_label)
        sidebar_header.set_title_widget(brand)
        sidebar_box.append(sidebar_header)

        self.sidebar_list = Gtk.ListBox(selection_mode=Gtk.SelectionMode.SINGLE)
        self.sidebar_list.add_css_class("navigation-sidebar")
        self._sidebar_rows: dict[str, Gtk.ListBoxRow] = {}
        for tag, icon_name, label_key in NAV_ENTRIES:
            row = Gtk.ListBoxRow()
            row.tag = tag  # type: ignore[attr-defined]
            box = Gtk.Box(
                orientation=Gtk.Orientation.HORIZONTAL,
                spacing=12,
                margin_start=12,
                margin_end=12,
                margin_top=8,
                margin_bottom=8,
            )
            box.append(Gtk.Image.new_from_icon_name(icon_name))
            box.append(Gtk.Label(label=i18n.T(label_key), xalign=0))
            row.set_child(box)
            self.sidebar_list.append(row)
            self._sidebar_rows[tag] = row
        self.sidebar_list.connect("row-selected", self._on_sidebar_selected)
        scroller = Gtk.ScrolledWindow(vexpand=True)
        scroller.set_child(self.sidebar_list)
        sidebar_box.append(scroller)
        sidebar_page = Adw.NavigationPage(
            child=sidebar_box, title=paths.APP_NAME, tag="sidebar"
        )
        self.split.set_sidebar(sidebar_page)

        # Une seule barre du haut pour le contenu : titre de la page, version,
        # bouton de mise à jour, bouton terminal.
        self.toolbar = Adw.ToolbarView()
        self.header = Adw.HeaderBar()
        self.header_title = Adw.WindowTitle(title=i18n.T("nav.home"))
        self.header.set_title_widget(self.header_title)
        self.back_button = Gtk.Button(
            icon_name="go-previous-symbolic",
            tooltip_text=i18n.T("common.back"),
            valign=Gtk.Align.CENTER,
            css_classes=["flat"],
            visible=False,
        )
        self.back_button.connect("clicked", self._on_back_clicked)
        self.header.pack_start(self.back_button)
        self.actions_box = Gtk.Box(spacing=6, valign=Gtk.Align.CENTER)
        self.header.pack_start(self.actions_box)

        self.version_label = Gtk.Label(
            label=f"v{paths.APP_VERSION}",
            css_classes=["ps5-version-pill"],
            valign=Gtk.Align.CENTER,
            tooltip_text=i18n.T("header.version.tip"),
        )
        self.update_button = Gtk.Button(
            icon_name="software-update-available-symbolic",
            tooltip_text=i18n.T("header.update.tip"),
            valign=Gtk.Align.CENTER,
            css_classes=["flat"],
        )
        self.update_button.connect("clicked", self._on_update_clicked)
        self.terminal_button = Gtk.Button(
            icon_name="utilities-terminal-symbolic",
            tooltip_text=i18n.T("header.terminal.tip"),
            valign=Gtk.Align.CENTER,
            css_classes=["flat"],
        )
        self.terminal_button.connect("clicked", self._on_terminal_clicked)
        # De gauche à droite : version, bouton de mise à jour, icône terminal.
        self.header.pack_end(self.terminal_button)
        self.header.pack_end(self.update_button)
        self.header.pack_end(self.version_label)
        self.toolbar.add_top_bar(self.header)

        self.global_bar = Gtk.ProgressBar(visible=False)
        self.toolbar.add_bottom_bar(self.global_bar)

        self.pages = {
            "home": HomePage(self),
            "demo": DemoPage(self),
            "downloads": DownloadsPage(self),
        }

        self.nav = Adw.NavigationView()
        self.toolbar.set_content(self.nav)
        content_page = Adw.NavigationPage(
            child=self.toolbar, title=paths.APP_NAME, tag="content"
        )
        self.split.set_content(content_page)
        self.split.set_hexpand(True)

        self.terminal = None
        self.toast_overlay = Adw.ToastOverlay(child=self.split, vexpand=True)
        root.append(self.toast_overlay)

        try:
            self.nav.connect("notify::visible-page", lambda *_: self._sync_header())
        except Exception:  # noqa: BLE001
            pass

        target = self._current_tag if self._current_tag in self._sidebar_rows else "home"
        row = self._sidebar_rows.get(target) or self._sidebar_rows.get("home")
        if row is not None:
            self.sidebar_list.select_row(row)

    # ------------------------------------------------------------------ navigation
    def _on_sidebar_selected(self, _listbox, row) -> None:
        if row is None:
            return
        tag = str(getattr(row, "tag", "home"))
        self.show_page(tag)

    def show_page(self, tag: str) -> None:
        page = self.pages.get(tag)
        if page is None:
            page = self.pages["home"]
            tag = "home"
        self._current_tag = tag
        try:
            self.nav.replace([page])
        except Exception:  # noqa: BLE001
            pass
        try:
            self.split.set_show_content(True)
        except AttributeError:
            pass
        self._sync_header(page)

    def _on_back_clicked(self, *_args) -> None:
        try:
            self.nav.pop()
        except Exception:  # noqa: BLE001
            pass
        self._sync_header()

    def _sync_header(self, page=None) -> None:
        """Titre de la page, flèche de retour et actions propres à la page."""
        if page is None:
            try:
                page = self.nav.get_visible_page()
            except Exception:  # noqa: BLE001
                page = None
        title = ""
        if page is not None:
            try:
                title = str(page.get_title() or "")
            except Exception:  # noqa: BLE001
                title = ""
        if not title:
            title = paths.APP_NAME
        self.header_title.set_title(title)

        depth = 1
        try:
            depth = int(self.nav.get_navigation_stack().get_n_items())
        except Exception:  # noqa: BLE001
            pass
        self.back_button.set_visible(depth > 1)

        child = self.actions_box.get_first_child()
        while child is not None:
            next_child = child.get_next_sibling()
            self.actions_box.remove(child)
            child = next_child
        for icon_name, tooltip, callback in getattr(page, "header_buttons", []) or []:
            button = Gtk.Button.new_from_icon_name(icon_name)
            button.set_tooltip_text(tooltip)
            button.set_valign(Gtk.Align.CENTER)
            button.add_css_class("flat")
            button.connect("clicked", lambda *_, cb=callback: cb())
            self.actions_box.append(button)

    def open_changelog(self) -> None:
        try:
            self.nav.push(ChangelogPage(self))
        except Exception:  # noqa: BLE001
            pass
        self._sync_header()

    def open_image(self, path) -> None:
        try:
            self.nav.push(ImagePage(self, path))
        except Exception:  # noqa: BLE001
            pass
        self._sync_header()

    def open_terminal(self) -> None:
        """Ouvre le terminal en page pleine, comme les notes de version."""
        try:
            visible = self.nav.get_visible_page()
        except Exception:  # noqa: BLE001
            visible = None
        if getattr(visible, "tag", "") == "terminal":
            return
        page = TerminalPage(self)
        self.terminal = page.pane
        try:
            self.nav.push(page)
        except Exception:  # noqa: BLE001
            pass
        self._sync_header()
        GLib.idle_add(lambda: (page.focus_input(), False)[1])

    # ------------------------------------------------------------------ en-tête
    def _on_terminal_clicked(self, *_args) -> None:
        self.open_terminal()

    def _on_update_clicked(self, *_args) -> None:
        c = self.controller
        status = str((c.update or {}).get("status") or "idle")
        if status in ("checking", "installing"):
            return
        if c.update.get("available"):
            try:
                c.install_update_async()
            except ActionError as exc:
                self.toast(str(exc))
        else:
            c.check_update_async()

    # ------------------------------------------------------------------ événements
    def _on_event(self, kind: str, payload) -> None:
        GLib.idle_add(self._handle_event, kind, payload)

    def _handle_event(self, kind: str, payload) -> bool:
        try:
            if kind == "log":
                self._on_log(payload)
            elif kind == "task":
                self._on_task(payload)
            elif kind == "progress":
                self._on_progress(payload)
            elif kind == "config":
                self._on_config(payload)
            elif kind == "language":
                self.rebuild()
            elif kind == "update":
                self.refresh_all()
            elif kind == "downloads":
                downloads = self.pages.get("downloads")
                if downloads is not None:
                    downloads.rebuild_list()
            elif kind == "restart":
                self.app.restart_app()
            elif kind == "uninstall":
                if payload and payload.get("ok"):
                    self.app.quit()
                elif payload:
                    self.toast(str(payload.get("message") or ""))
        except Exception as exc:  # noqa: BLE001
            try:
                self.controller.log(str(exc), "err")
            except Exception:  # noqa: BLE001
                pass
        return False

    def _on_log(self, payload) -> None:
        if not isinstance(payload, dict):
            return
        if payload.get("cleared"):
            if self.terminal is not None:
                self.terminal.clear()
        elif "line" in payload and self.terminal is not None:
            self.terminal.add_line(str(payload["line"]), str(payload.get("tag", "out")))

    def _on_task(self, payload) -> None:
        if payload and payload.get("running"):
            if self.terminal is not None:
                self.terminal.begin(str(payload.get("title") or i18n.T("terminal.title")))
            self.global_bar.set_visible(True)
            self.global_bar.set_fraction(0.0)
            self._start_pulse()
        else:
            if self.terminal is not None:
                self.terminal.end()
            self._stop_pulse()
            self.global_bar.set_visible(False)
            self.global_bar.set_fraction(0.0)

    def _on_progress(self, payload) -> None:
        if not isinstance(payload, dict):
            return
        fraction = payload.get("fraction")
        self.global_bar.set_visible(True)
        if fraction is None:
            self.global_bar.pulse()
        else:
            self.global_bar.set_fraction(max(0.0, min(1.0, float(fraction))))
        if self.terminal is not None:
            self.terminal.set_fraction(fraction)

    def _start_pulse(self) -> None:
        if self._pulse_source:
            return
        self._pulse_source = GLib.timeout_add(150, self._pulse_tick)

    def _pulse_tick(self) -> bool:
        if self.global_bar.get_visible() and self.global_bar.get_fraction() == 0.0:
            self.global_bar.pulse()
        return True

    def _stop_pulse(self) -> None:
        if self._pulse_source:
            GLib.source_remove(self._pulse_source)
            self._pulse_source = 0

    def _on_config(self, payload) -> None:
        key = payload.get("key") if isinstance(payload, dict) else None
        if key in ("theme", "accent", "animations", "density"):
            self.theme.apply(self.controller)
        self.refresh_all()

    # ------------------------------------------------------------------ rafraîchir
    def refresh_all(self) -> None:
        home = self.pages.get("home")
        if home is not None:
            home.reload()
        demo = self.pages.get("demo")
        if demo is not None:
            demo.reload()
        self._refresh_update_button()

    def _refresh_update_button(self) -> None:
        update = self.controller.update or {}
        status = str(update.get("status") or "idle")
        info = update.get("info") or {}
        if status == "checking":
            self.update_button.set_tooltip_text(i18n.T("updates.checking"))
        elif status == "installing":
            self.update_button.set_tooltip_text(i18n.T("updates.installing"))
        elif update.get("available"):
            self.update_button.set_tooltip_text(
                i18n.T("header.update.available", version=info.get("version", ""))
            )
        else:
            self.update_button.set_tooltip_text(i18n.T("header.update.tip"))
        self.update_button.set_sensitive(status not in ("checking", "installing"))

    def rebuild(self) -> None:
        home = self.pages.get("home")
        if home is not None:
            self._home_tab = home.current_tab()
        self._build()
        self.theme.apply(self.controller)
        home = self.pages.get("home")
        if home is not None:
            home.set_tab(self._home_tab)
        self.refresh_all()

    # ------------------------------------------------------------------ dialogues
    def toast(self, message: str) -> None:
        try:
            toast = Adw.Toast(title=str(message))
            toast.set_timeout(4)
            self.toast_overlay.add_toast(toast)
        except Exception:  # noqa: BLE001
            pass

    def confirm(self, title: str, body: str, action_label: str, callback) -> None:
        dialog = Adw.MessageDialog(
            transient_for=self, modal=True, heading=title, body=body
        )
        dialog.add_response("cancel", i18n.T("common.cancel"))
        dialog.add_response("ok", action_label)
        dialog.set_response_appearance("ok", Adw.ResponseAppearance.DESTRUCTIVE)
        dialog.set_default_response("cancel")
        dialog.set_close_response("cancel")
        dialog.connect(
            "response",
            lambda _dlg, response: callback() if response == "ok" else None,
        )
        dialog.present()

    def request_uninstall(self) -> None:
        self.confirm(
            i18n.T("uninstall.confirm.title"),
            i18n.T("uninstall.confirm.body"),
            i18n.T("uninstall.button"),
            lambda: self.controller.uninstall_async(),
        )

    def maybe_language_dialog(self) -> None:
        if self._dialog_shown:
            return
        if self.controller.config.get("language_chosen"):
            return
        self._dialog_shown = True
        dialog = LanguageDialog(self, self.controller)
        dialog.present()

    def _on_close(self, *_args) -> bool:
        try:
            if self.controller.task_running:
                self.controller.stop_command()
        except Exception:  # noqa: BLE001
            pass
        self.app.quit()
        return False
