"""Contrôleur partagé entre la fenêtre GTK et la page web.

La fenêtre et la page web passent par les mêmes méthodes : régler un
paramètre, lancer une action, exécuter une commande dans le terminal, lancer
une mise à jour, gérer les téléchargements. Un changement fait d'un côté
s'applique donc tout de suite de l'autre.
"""

from __future__ import annotations

import hashlib
import hmac
import os
import secrets
import signal
import subprocess
import threading
from typing import Any, Callable

from . import autostart, i18n, paths, uninstall, updater
from .config import Config
from .downloads import DownloadManager

MAX_LOG = 3000
Listener = Callable[[str, Any], None]


class ActionError(RuntimeError):
    """Action refusée ou impossible, message lisible par l'utilisateur."""


class Controller:
    def __init__(
        self,
        config_path=None,
        extra_schema: list[dict[str, Any]] | None = None,
        extra_defaults: dict[str, Any] | None = None,
    ) -> None:
        paths.ensure_dirs()
        self.config = Config(config_path, extra_schema=extra_schema, extra_defaults=extra_defaults)
        self._lock = threading.RLock()
        self._listeners: list[Listener] = []
        self._log_lines: list[dict[str, Any]] = []
        self._log_seq = 0
        self.language = i18n.set_language(self.config.resolve_language())
        self._proc: subprocess.Popen | None = None
        self._actions: dict[str, dict[str, Any]] = {}
        self._state_provider: Callable[[], dict[str, Any]] | None = None
        self.web: dict[str, Any] = {"running": False, "host": "", "port": 0, "error": ""}
        self.update: dict[str, Any] = {"status": "idle", "info": None, "available": False, "message": ""}
        self.restart_requested = False
        self.uninstalled = False
        self.downloads = DownloadManager(
            paths.DOWNLOADS_DIR,
            history_file=paths.DOWNLOADS_HISTORY,
            on_change=lambda: self.emit("downloads", None),
            on_log=self.log,
        )
        self.log(i18n.T("log.started"), "info")

    # ------------------------------------------------------------------ événements
    def subscribe(self, listener: Listener) -> None:
        with self._lock:
            self._listeners.append(listener)

    def emit(self, kind: str, payload: Any = None) -> None:
        with self._lock:
            listeners = list(self._listeners)
        for listener in listeners:
            try:
                listener(kind, payload)
            except Exception:  # noqa: BLE001 - un abonné ne bloque pas les autres
                pass

    # ------------------------------------------------------------------ journal
    @property
    def log_seq(self) -> int:
        return self._log_seq

    @property
    def task_running(self) -> bool:
        with self._lock:
            return self._proc is not None

    def log(self, line: Any, tag: str = "out") -> None:
        with self._lock:
            self._log_seq += 1
            entry = {"seq": self._log_seq, "line": str(line), "tag": tag}
            self._log_lines.append(entry)
            if len(self._log_lines) > MAX_LOG:
                del self._log_lines[: len(self._log_lines) - MAX_LOG]
        self.emit("log", entry)

    def logs(self, since: int = 0) -> list[dict[str, Any]]:
        with self._lock:
            return [entry for entry in self._log_lines if entry["seq"] > since]

    def clear_log(self) -> None:
        with self._lock:
            self._log_lines.clear()
        self.emit("log", {"cleared": True})

    # ------------------------------------------------------------------ réglages
    def schema(self) -> list[dict[str, Any]]:
        return [dict(entry) for entry in self.config.schema]

    def sections(self) -> list[tuple[str, str]]:
        return list(self.config.sections)

    def settings(self) -> dict[str, Any]:
        return self.config.values()

    def set_setting(self, key: str, value: Any) -> Any:
        converted = self.config.set(key, value)
        if key == "language":
            self.language = i18n.set_language(str(converted))
            self.config.set("language_chosen", True)
            self.emit("language", self.language)
        elif key == "autostart":
            autostart.set_enabled(bool(converted))
        self.emit("config", {"key": key, "value": converted})
        return converted

    def choose_language(self, code: str) -> None:
        """Choix fait dans la popup du premier lancement."""
        self.set_setting("language", code)

    def finish_language_popup(self, code: str | None = None) -> str:
        """Popup fermée : si aucun choix, langue du système sinon anglais."""
        if code:
            self.set_setting("language", code)
        else:
            resolved = i18n.system_language()
            self.config.set("language", resolved)
            self.config.set("language_chosen", True)
            self.language = i18n.set_language(resolved)
            self.emit("language", self.language)
        return self.language

    # ------------------------------------------------------------------ compte
    @staticmethod
    def hash_password(password: str, salt: str | None = None) -> str:
        salt = salt or secrets.token_hex(16)
        digest = hashlib.pbkdf2_hmac(
            "sha256", password.encode("utf-8"), bytes.fromhex(salt), 200_000
        ).hex()
        return f"pbkdf2_sha256${salt}${digest}"

    def account(self) -> dict[str, Any]:
        return {
            "user": str(self.config.get("api_user") or ""),
            "protected": bool(self.config.get("api_user") and self.config.get("api_password_hash")),
        }

    def set_account(self, user: str, password: str) -> None:
        user = str(user or "").strip()
        password = str(password or "")
        if not user or not password:
            raise ValueError(i18n.T("account.error.empty"))
        self.config.set("api_user", user)
        self.config.set("api_password_hash", self.hash_password(password))
        self.emit("config", {"key": "api_user", "value": user})

    def clear_account(self) -> None:
        self.config.set("api_user", "")
        self.config.set("api_password_hash", "")
        self.emit("config", {"key": "api_user", "value": ""})

    def verify_login(self, user: str, password: str) -> bool:
        stored_user = str(self.config.get("api_user") or "")
        stored = str(self.config.get("api_password_hash") or "")
        if not stored_user or not stored:
            return False
        if not hmac.compare_digest(str(user).encode("utf-8"), stored_user.encode("utf-8")):
            return False
        parts = stored.split("$")
        if len(parts) != 3:
            return False
        _scheme, salt, digest = parts
        try:
            candidate = hashlib.pbkdf2_hmac(
                "sha256", str(password).encode("utf-8"), bytes.fromhex(salt), 200_000
            ).hex()
        except ValueError:
            return False
        return hmac.compare_digest(candidate, digest)

    # ------------------------------------------------------------------ terminal
    def run_command(self, command: str) -> None:
        command = str(command or "").strip()
        if not command:
            raise ValueError(i18n.T("terminal.empty"))
        with self._lock:
            if self._proc is not None:
                raise ActionError(i18n.T("terminal.busy"))
        threading.Thread(target=self._command_worker, args=(command,), daemon=True).start()

    def _command_worker(self, command: str) -> None:
        self.log("$ " + command, "cmd")
        self.emit("task", {"running": True, "title": command})
        try:
            proc = subprocess.Popen(
                command,
                shell=True,
                executable="/bin/bash",
                stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                errors="replace",
                bufsize=1,
                start_new_session=True,
            )
        except OSError as exc:
            self.log(str(exc), "err")
            self.emit("task", {"running": False, "ok": False})
            return
        with self._lock:
            self._proc = proc
        code = 1
        try:
            assert proc.stdout is not None
            for line in proc.stdout:
                self.log(line.rstrip("\n"), "out")
            code = proc.wait()
        finally:
            with self._lock:
                self._proc = None
        self.log(
            i18n.T("terminal.exit", code=code),
            "ok" if code == 0 else "err",
        )
        self.emit("task", {"running": False, "ok": code == 0})

    def stop_command(self) -> bool:
        with self._lock:
            proc = self._proc
        if proc is None:
            return False
        try:
            os.killpg(os.getpgid(proc.pid), signal.SIGTERM)
        except OSError:
            try:
                proc.terminate()
            except OSError:
                pass
        self.log(i18n.T("terminal.stopped"), "warning")
        return True

    # ------------------------------------------------------------------ actions
    def register_action(
        self,
        name: str,
        label_key: str,
        handler: Callable[..., Any],
        danger: bool = False,
    ) -> None:
        self._actions[name] = {
            "name": name,
            "label_key": label_key,
            "handler": handler,
            "danger": danger,
        }

    def register_state(self, provider: Callable[[], dict[str, Any]]) -> None:
        self._state_provider = provider

    def actions(self) -> list[dict[str, Any]]:
        return [
            {"name": spec["name"], "label_key": spec["label_key"], "danger": spec["danger"]}
            for spec in self._actions.values()
        ]

    def action(self, name: str, **kwargs: Any) -> dict[str, Any]:
        spec = self._actions.get(name)
        if spec is None:
            raise ActionError(i18n.T("action.unknown"))
        result = spec["handler"](self, **kwargs)
        if result is None:
            return {"ok": True}
        if isinstance(result, dict):
            return result
        return {"ok": True, "message": str(result)}

    # ------------------------------------------------------------------ état
    def state(self) -> dict[str, Any]:
        data: dict[str, Any] = {
            "app": {
                "name": paths.APP_NAME,
                "version": paths.APP_VERSION,
                "slug": paths.APP_SLUG,
                "repo": paths.REPO_URL,
                "license": paths.LICENSE_ID,
                "install_mode": paths.install_mode(),
            },
            "language": self.language,
            "language_chosen": bool(self.config.get("language_chosen")),
            "settings": self.config.values(),
            "account": self.account(),
            "task": {"running": self.task_running},
            "log_seq": self.log_seq,
            "downloads": self.downloads.to_list(),
            "update": self._localized_update(),
            "actions": [{"name": a["name"], "danger": a["danger"]} for a in self.actions()],
            "web": dict(self.web),
            "restart_requested": self.restart_requested,
            "uninstalled": self.uninstalled,
        }
        if self._state_provider is not None:
            try:
                extra = self._state_provider() or {}
            except Exception:  # noqa: BLE001
                extra = {}
            data["app_state"] = extra.get("state", extra)
        return data

    # ------------------------------------------------------------------ mises à jour
    def _localized_update(self) -> dict[str, Any]:
        """État de MAJ avec un message traduit dans la langue courante."""
        update = dict(self.update)
        key = update.get("message_key")
        if key:
            update["message"] = i18n.T(key, **(update.get("message_vars") or {}))
        return update

    def check_update_async(self, auto: bool = False) -> None:
        with self._lock:
            if self.update.get("status") == "checking":
                return
        self.update = {
            "status": "checking",
            "info": None,
            "available": False,
            "message": i18n.T("updates.checking"),
            "message_key": "updates.checking",
            "message_vars": {},
        }
        self.emit("update", self.update)
        self.log(i18n.T("updates.checking"), "info")
        threading.Thread(target=self._check_worker, args=(auto,), daemon=True).start()

    def _check_worker(self, auto: bool) -> None:
        info = updater.check()
        available = bool(info.available)
        if info.error:
            key, text_vars = "updates.error", {"error": info.error}
            self.log(i18n.T(key, **text_vars), "err")
        elif available:
            key, text_vars = "updates.available", {"version": info.version}
            self.log(i18n.T(key, **text_vars), "ok")
        else:
            key, text_vars = "updates.up_to_date", {"version": paths.APP_VERSION}
            self.log(i18n.T(key, **text_vars), "ok")
        self.update = {
            "status": "done",
            "info": info.to_dict(),
            "available": available,
            "message": i18n.T(key, **text_vars),
            "message_key": key,
            "message_vars": text_vars,
        }
        self.emit("update", self.update)
        if auto and available and self.config.get("auto_update"):
            try:
                self.install_update_async()
            except ActionError as exc:
                self.log(str(exc), "err")

    def install_update_async(self) -> None:
        info_dict = self.update.get("info") or {}
        if not info_dict.get("available"):
            raise ActionError(i18n.T("updates.none"))
        with self._lock:
            if self.update.get("status") == "installing":
                return
        self.update = {
            **self.update,
            "status": "installing",
            "message": i18n.T("updates.installing"),
            "message_key": "updates.installing",
            "message_vars": {},
        }
        self.emit("update", self.update)
        info = updater.UpdateInfo(**info_dict)
        threading.Thread(target=self._install_worker, args=(info,), daemon=True).start()

    def _install_worker(self, info: updater.UpdateInfo) -> None:
        def progress(received: int, total: int | None) -> None:
            fraction = (received / total) if total else None
            self.emit("progress", {"fraction": fraction, "received": received, "total": total})

        ok, message = updater.install(
            info,
            log=lambda line: self.log(line, "out"),
            progress=progress,
        )
        if ok:
            self.log(message, "ok")
            self.update = {
                "status": "installed",
                "info": info.to_dict(),
                "available": False,
                "message": message,
            }
            self.restart_requested = True
            self.emit("update", self.update)
            self.emit("restart", {"ok": True})
        else:
            self.log(message, "err")
            self.update = {**self.update, "status": "error", "message": message}
            self.emit("update", self.update)

    # ------------------------------------------------------------------ désinstallation
    def uninstall_async(self) -> None:
        self.log(i18n.T("uninstall.start"), "warning")
        threading.Thread(target=self._uninstall_worker, daemon=True).start()

    def _uninstall_worker(self) -> None:
        ok, message = uninstall.uninstall(log=lambda line: self.log(line, "out"))
        if ok:
            self.log(message, "ok")
            self.uninstalled = True
            self.emit("uninstall", {"ok": True, "message": message})
        else:
            self.log(message, "err")
            self.emit("uninstall", {"ok": False, "message": message})
