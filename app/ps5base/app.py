"""Point d'entrée GTK 4 / Libadwaita de PS5 Fedora - Base."""

from __future__ import annotations

import subprocess
import sys
import traceback

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")

from gi.repository import Adw, Gio, GLib, Gtk  # noqa: E402

from . import demo, deps, i18n, paths  # noqa: E402
from .controller import Controller  # noqa: E402
from .theme import ThemeSync  # noqa: E402
from .webserver import WebServer  # noqa: E402
from .window import MainWindow  # noqa: E402


class BaseApplication(Adw.Application):
    def __init__(self, initial_page: str | None = None) -> None:
        # Chaque lancement ouvre sa propre fenêtre : une ancienne instance
        # bloquée ne peut plus empêcher l'application de s'ouvrir.
        super().__init__(
            application_id=paths.APP_ID,
            flags=Gio.ApplicationFlags.NON_UNIQUE,
        )
        self.initial_page = initial_page
        self.window: MainWindow | None = None
        self.controller: Controller | None = None
        self.server: WebServer | None = None
        self.theme: ThemeSync | None = None
        self.connect("shutdown", self._on_shutdown)

    def do_activate(self) -> None:  # noqa: N802 - API GTK
        try:
            self._activate()
        except Exception as exc:  # noqa: BLE001 - erreur visible, pas de processus fantôme
            traceback.print_exc()
            deps.show_error(
                paths.APP_NAME,
                "Impossible de démarrer l'interface / Cannot start the interface:\n"
                + str(exc),
            )
            self.quit()

    def _activate(self) -> None:
        paths.ensure_dirs()
        if self.controller is None:
            self.controller = Controller(
                extra_schema=demo.DEMO_SCHEMA, extra_defaults=demo.DEMO_DEFAULTS
            )
            demo.register(self.controller)
            self.controller.subscribe(self._on_event)
        self.theme = ThemeSync()
        self.theme.apply(self.controller)
        self._apply_server()
        try:
            Gtk.Window.set_default_icon_name(paths.APP_SLUG)
        except Exception:  # noqa: BLE001
            pass
        if self.window is None:
            self.window = MainWindow(self, self.controller, self.initial_page)
            self.window.present()
            self.window.maybe_language_dialog()
            if self.controller.config.get("check_updates"):
                GLib.timeout_add(1500, self._auto_check)
        else:
            self.window.present()

    def _auto_check(self) -> bool:
        if self.controller is not None:
            self.controller.check_update_async(auto=True)
        return False

    def _apply_server(self) -> None:
        controller = self.controller
        if controller is None:
            return
        if self.server is not None:
            self.server.stop()
            self.server = None
        if not controller.config.get("api_enabled"):
            controller.web = {"running": False, "host": "", "port": 0, "error": ""}
            return
        host = str(controller.config.get("api_host") or "0.0.0.0")
        port = int(controller.config.get("api_port") or paths.DEFAULT_PORT)
        server = WebServer(controller, host, port)
        ok = server.start()
        self.server = server
        controller.web = {"running": ok, "host": host, "port": port, "error": server.error}
        if ok:
            controller.log(i18n.T("log.web.started", host=host, port=port), "info")
        else:
            controller.log(i18n.T("log.web.error", error=server.error), "err")

    def _on_event(self, kind: str, payload) -> None:
        try:
            GLib.idle_add(self._handle_event, kind, payload)
        except Exception:  # noqa: BLE001
            pass

    def _handle_event(self, kind: str, payload) -> bool:
        try:
            if (
                kind == "config"
                and isinstance(payload, dict)
                and payload.get("key") in ("api_enabled", "api_host", "api_port", "api_user")
            ):
                self._apply_server()
                if self.window is not None:
                    self.window.refresh_all()
            elif kind == "restart":
                self.restart_app()
            elif kind == "uninstall" and payload and payload.get("ok"):
                self.quit()
        except Exception as exc:  # noqa: BLE001
            if self.controller is not None:
                self.controller.log(str(exc), "err")
        return False

    def restart_app(self) -> None:
        """Relance l'application sur la nouvelle version, puis ferme l'ancienne."""
        launcher = paths.launcher_path()
        try:
            subprocess.Popen([launcher], start_new_session=True, close_fds=True)
        except OSError as exc:
            if self.controller is not None:
                self.controller.log(str(exc), "err")
            return
        self.quit()

    def _on_shutdown(self, *_args) -> None:
        if self.server is not None:
            self.server.stop()
            self.server = None
        if self.controller is not None:
            try:
                self.controller.downloads.cancel_all()
            except Exception:  # noqa: BLE001
                pass


def main(initial_page: str | None = None, remaining: list[str] | None = None) -> int:
    application = BaseApplication(initial_page)
    argv = [sys.argv[0], *(remaining or [])]
    return application.run(argv)


if __name__ == "__main__":
    raise SystemExit(main())
