"""Page Accueil : 3 onglets (Informations, Mises à jour, Réglages)."""

from __future__ import annotations

import socket

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gdk, Gtk  # noqa: E402

from .. import i18n, paths  # noqa: E402
from ..controller import ActionError  # noqa: E402
from .common import WidePage, icon_button, open_uri  # noqa: E402
from .settings_widgets import SchemaForm  # noqa: E402


def local_ip() -> str:
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            sock.connect(("192.0.2.1", 9))
            return sock.getsockname()[0]
        finally:
            sock.close()
    except OSError:
        pass
    try:
        return socket.gethostbyname(socket.gethostname())
    except OSError:
        return "127.0.0.1"


def web_url(controller) -> str:
    web = controller.web or {}
    if not web.get("running"):
        return ""
    host = str(web.get("host") or "0.0.0.0")
    if host in ("0.0.0.0", "::", ""):
        host = local_ip()
    return f"http://{host}:{int(web.get('port') or 0)}/"


class InfoTab(WidePage):
    def __init__(self, window) -> None:
        super().__init__()
        self.window = window
        self.controller = window.controller

        group_app = Adw.PreferencesGroup(title=i18n.T("info.section.app"))
        self.version_row = Adw.ActionRow(title=i18n.T("info.version"))
        self.mode_row = Adw.ActionRow(title=i18n.T("info.mode"))
        self.lang_row = Adw.ActionRow(title=i18n.T("info.language"))
        license_row = Adw.ActionRow(title=i18n.T("info.license"), subtitle=paths.LICENSE_ID)
        for row in (self.version_row, self.mode_row, self.lang_row, license_row):
            group_app.add(row)
        self.add(group_app)

        group_web = Adw.PreferencesGroup(title=i18n.T("info.section.web"))
        self.web_row = Adw.ActionRow(title=i18n.T("info.web"))
        self.web_open = icon_button(
            "web-browser-symbolic", i18n.T("info.web.open"), self._open_url
        )
        self.web_copy = icon_button(
            "edit-copy-symbolic", i18n.T("common.copy"), self._copy_url
        )
        self.web_row.add_suffix(self.web_open)
        self.web_row.add_suffix(self.web_copy)
        self.account_row = Adw.ActionRow(title=i18n.T("info.account"))
        group_web.add(self.web_row)
        group_web.add(self.account_row)
        self.add(group_web)

        group_links = Adw.PreferencesGroup(title=i18n.T("info.section.links"))
        changelog_row = Adw.ActionRow(title=i18n.T("info.changelog"), activatable=True)
        changelog_row.add_suffix(Gtk.Image.new_from_icon_name("go-next-symbolic"))
        changelog_row.connect("activated", lambda *_: self.window.open_changelog())
        repo_row = Adw.ActionRow(title=i18n.T("info.repo"), subtitle=paths.REPO_URL)
        repo_row.add_suffix(
            icon_button(
                "external-link-symbolic",
                i18n.T("info.repo.open"),
                lambda: open_uri(paths.REPO_URL),
            )
        )
        group_links.add(changelog_row)
        group_links.add(repo_row)
        self.add(group_links)

        group_danger = Adw.PreferencesGroup(title=i18n.T("info.section.danger"))
        uninstall_row = Adw.ActionRow(
            title=i18n.T("uninstall.title"), subtitle=i18n.T("uninstall.sub")
        )
        uninstall_button = Gtk.Button(
            label=i18n.T("uninstall.button"),
            valign=Gtk.Align.CENTER,
            css_classes=["destructive-action"],
        )
        uninstall_button.connect("clicked", lambda *_: self.window.request_uninstall())
        uninstall_row.add_suffix(uninstall_button)
        group_danger.add(uninstall_row)
        self.add(group_danger)

    def _open_url(self) -> None:
        url = web_url(self.controller)
        if not url:
            return
        open_uri(url)

    def _copy_url(self) -> None:
        url = web_url(self.controller)
        if not url:
            return
        display = Gdk.Display.get_default()
        if display is not None:
            try:
                display.get_clipboard().set(url)
                self.window.toast(i18n.T("info.web.copied"))
            except Exception:  # noqa: BLE001
                pass

    def reload(self) -> None:
        c = self.controller
        self.version_row.set_subtitle(paths.APP_VERSION)
        self.mode_row.set_subtitle(i18n.T("info.mode." + paths.install_mode()))
        self.lang_row.set_subtitle(i18n.language_name(c.language))
        url = web_url(c)
        if url:
            self.web_row.set_subtitle(url)
            self.web_open.set_visible(True)
            self.web_copy.set_visible(True)
        else:
            error = str((c.web or {}).get("error") or "")
            self.web_row.set_subtitle(
                i18n.T("info.web.off") if not error else i18n.T("info.web.error", error=error)
            )
            self.web_open.set_visible(False)
            self.web_copy.set_visible(False)
        account = c.account()
        if account["protected"]:
            self.account_row.set_subtitle(i18n.T("info.account.protected", user=account["user"]))
        else:
            self.account_row.set_subtitle(i18n.T("info.account.open"))


class UpdatesTab(WidePage):
    def __init__(self, window) -> None:
        super().__init__()
        self.window = window
        self.controller = window.controller

        group = Adw.PreferencesGroup(title=i18n.T("updates.section"))
        self.installed_row = Adw.ActionRow(
            title=i18n.T("updates.installed"), subtitle=paths.APP_VERSION
        )
        self.latest_row = Adw.ActionRow(title=i18n.T("updates.latest"), subtitle="—")
        self.state_row = Adw.ActionRow(title=i18n.T("updates.state"))
        group.add(self.installed_row)
        group.add(self.latest_row)
        group.add(self.state_row)

        self.check_button = Gtk.Button(
            label=i18n.T("updates.check"), icon_name="view-refresh-symbolic", valign=Gtk.Align.CENTER
        )
        self.check_button.connect("clicked", lambda *_: self.controller.check_update_async())
        self.install_button = Gtk.Button(
            label=i18n.T("updates.install"),
            icon_name="software-update-available-symbolic",
            valign=Gtk.Align.CENTER,
            css_classes=["suggested-action"],
        )
        self.install_button.connect("clicked", lambda *_: self._install())
        self.install_button.set_sensitive(False)
        actions_row = Adw.ActionRow(activatable=False)
        buttons = Gtk.Box(spacing=6, valign=Gtk.Align.CENTER)
        buttons.append(self.check_button)
        buttons.append(self.install_button)
        actions_row.set_child(buttons)
        group.add(actions_row)

        changelog_row = Adw.ActionRow(title=i18n.T("info.changelog"), activatable=True)
        changelog_row.add_suffix(Gtk.Image.new_from_icon_name("go-next-symbolic"))
        changelog_row.connect("activated", lambda *_: self.window.open_changelog())
        group.add(changelog_row)
        self.add(group)

        self.form = SchemaForm(self.controller, on_error=self.window.toast)
        self.form.add_section(self, "updates")

    def _install(self) -> None:
        try:
            self.controller.install_update_async()
        except ActionError as exc:
            self.window.toast(str(exc))

    def reload(self) -> None:
        update = self.controller.update or {}
        status = str(update.get("status") or "idle")
        info = update.get("info") or {}
        message = str(update.get("message") or "")
        if status == "idle":
            message = i18n.T("updates.status.idle")
        self.state_row.set_subtitle(message or i18n.T("updates.status.idle"))
        if info.get("version") and update.get("available"):
            self.latest_row.set_subtitle(
                i18n.T("updates.version_available", version=info["version"])
            )
        elif status == "done" and info.get("version"):
            self.latest_row.set_subtitle(i18n.T("updates.version_none", version=info["version"]))
        elif status == "idle":
            self.latest_row.set_subtitle("—")
        busy = status in ("checking", "installing")
        self.check_button.set_sensitive(not busy)
        self.install_button.set_sensitive(bool(update.get("available")) and not busy)
        self.form.reload()


class AccountGroup(Adw.PreferencesGroup):
    def __init__(self, window) -> None:
        super().__init__(
            title=i18n.T("settings.section.account"), description=i18n.T("account.sub")
        )
        self.window = window
        self.controller = window.controller
        self.status_row = Adw.ActionRow(title=i18n.T("account.status"))
        self.user_row = Adw.EntryRow(title=i18n.T("account.user"))
        self.password_row = self._password_row(i18n.T("account.password"))
        self.add(self.status_row)
        self.add(self.user_row)
        self.add(self.password_row)

        buttons = Gtk.Box(spacing=8, halign=Gtk.Align.END, margin_top=6, margin_bottom=6, margin_end=6)
        self.remove_button = Gtk.Button(
            label=i18n.T("account.remove"), css_classes=["destructive-action"]
        )
        self.remove_button.connect("clicked", lambda *_: self._remove())
        self.save_button = Gtk.Button(label=i18n.T("account.save"), css_classes=["suggested-action"])
        self.save_button.connect("clicked", lambda *_: self._save())
        buttons.append(self.remove_button)
        buttons.append(self.save_button)
        holder = Adw.PreferencesRow(activatable=False)
        holder.set_child(buttons)
        self.add(holder)
        self.reload()

    @staticmethod
    def _password_row(title: str):
        """Adw.PasswordEntryRow n'existe que depuis libadwaita 1.6."""
        try:
            return Adw.PasswordEntryRow(title=title)
        except Exception:  # noqa: BLE001 - libadwaita plus ancienne
            row = Adw.EntryRow(title=title)
            row.set_input_purpose(Gtk.InputPurpose.PASSWORD)
            return row

    def _save(self) -> None:
        user = self.user_row.get_text().strip()
        password = self.password_row.get_text()
        try:
            self.controller.set_account(user, password)
        except ValueError as exc:
            self.window.toast(str(exc))
            return
        self.password_row.set_text("")
        self.window.toast(i18n.T("account.saved"))
        self.reload()

    def _remove(self) -> None:
        self.controller.clear_account()
        self.password_row.set_text("")
        self.window.toast(i18n.T("account.removed"))
        self.reload()

    def reload(self) -> None:
        account = self.controller.account()
        self.status_row.set_subtitle(
            i18n.T("account.protected", user=account["user"])
            if account["protected"]
            else i18n.T("account.open")
        )
        if self.user_row.get_text() != account["user"]:
            self.user_row.set_text(account["user"])
        self.remove_button.set_sensitive(bool(account["protected"]))


class SettingsTab(WidePage):
    def __init__(self, window) -> None:
        super().__init__()
        self.window = window
        self.controller = window.controller
        self.form = SchemaForm(self.controller, on_error=window.toast)
        for section in ("appearance", "language", "application", "network"):
            self.form.add_section(self, section)
        self.account = AccountGroup(window)
        self.add(self.account)

    def reload(self, keys: set[str] | None = None) -> None:
        self.form.reload(keys)
        self.account.reload()


class HomePage(Adw.NavigationPage):
    def __init__(self, window) -> None:
        super().__init__(title=i18n.T("nav.home"), tag="home")
        self.window = window
        self.controller = window.controller

        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)

        # En-tête centré : grand logo, titre de l'app, version installée.
        hero = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL,
            halign=Gtk.Align.CENTER,
            spacing=6,
            margin_top=20,
            margin_bottom=10,
        )
        icon_path = paths.icon_file(128)
        if icon_path is not None:
            icon = Gtk.Image.new_from_file(str(icon_path))
        else:
            icon = Gtk.Image.new_from_icon_name(paths.APP_SLUG)
        icon.set_pixel_size(96)
        title = Gtk.Label(label=paths.APP_NAME, css_classes=["title-1"])
        subtitle = Gtk.Label(
            label=i18n.T("home.subtitle", version=paths.APP_VERSION),
            css_classes=["dim-label"],
            wrap=True,
            justify=Gtk.Justification.CENTER,
        )
        hero.append(icon)
        hero.append(title)
        hero.append(subtitle)
        box.append(hero)

        # Les 3 onglets, centrés sous le titre.
        self.stack = Adw.ViewStack()
        try:
            switcher = Adw.ViewSwitcher(stack=self.stack, policy=Adw.ViewSwitcherPolicy.WIDE)
        except TypeError:
            switcher = Adw.ViewSwitcher()
            switcher.set_stack(self.stack)
        switcher_box = Gtk.Box(halign=Gtk.Align.CENTER, margin_bottom=6)
        switcher_box.append(switcher)
        box.append(switcher_box)

        self.info_tab = InfoTab(window)
        self.updates_tab = UpdatesTab(window)
        self.settings_tab = SettingsTab(window)
        self.stack.add_titled_with_icon(
            self.info_tab, "info", i18n.T("home.tab.info"), "dialog-information-symbolic"
        )
        self.stack.add_titled_with_icon(
            self.updates_tab,
            "updates",
            i18n.T("home.tab.updates"),
            "software-update-available-symbolic",
        )
        self.stack.add_titled_with_icon(
            self.settings_tab,
            "settings",
            i18n.T("home.tab.settings"),
            "emblem-system-symbolic",
        )
        self.stack.set_vexpand(True)
        box.append(self.stack)
        self.set_child(box)

    def current_tab(self) -> str:
        return str(self.stack.get_visible_child_name() or "info")

    def set_tab(self, name: str) -> None:
        try:
            self.stack.set_visible_child_name(name)
        except Exception:  # noqa: BLE001
            pass

    def reload(self, keys: set[str] | None = None) -> None:
        self.info_tab.reload()
        self.updates_tab.reload()
        self.settings_tab.reload(keys)
