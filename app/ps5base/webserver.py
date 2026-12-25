"""API de contrôle web + page web statique (bibliothèque standard seulement).

Accès : http://<ip>:<port>/ (port dans les Réglages, actif au premier
lancement, sans mot de passe). Compte facultatif : nom + mot de passe créés
dans les Réglages ; la session utilise un cookie.

Routes JSON (/api/...) :
  GET  /api/auth            état de l'authentification
  POST /api/login           {"user", "password"}
  POST /api/logout
  GET  /api/lang            textes de la langue active
  GET  /api/state           état complet (app, réglages, tâches, MAJ, web)
  GET  /api/settings        schéma + valeurs
  POST /api/settings        {"key", "value"}
  POST /api/account         {"user", "password"} ou {"clear": true}
  POST /api/action          {"name"} (+ arguments)
  POST /api/command         {"command"}  /  POST /api/command/stop
  GET  /api/logs?since=N    /  POST /api/logs/clear
  POST /api/update/check    /  POST /api/update/install
  POST /api/downloads/add   {"url"}  /  pause, resume, cancel, remove, clear
  POST /api/uninstall
"""

from __future__ import annotations

import json
import secrets
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, unquote, urlparse

from . import i18n, paths
from .controller import ActionError

SESSION_COOKIE = "ps5base_session"
SESSION_TTL = 12 * 3600

MIME_TYPES = {
    ".html": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "application/javascript; charset=utf-8",
    ".json": "application/json; charset=utf-8",
    ".svg": "image/svg+xml",
    ".png": "image/png",
    ".ico": "image/x-icon",
}


def _translate_choice_label(label: str) -> str:
    return i18n.T(label) if "." in label else label


def translated_schema(controller) -> list[dict[str, Any]]:
    entries: list[dict[str, Any]] = []
    for entry in controller.schema():
        item = dict(entry)
        item["title"] = i18n.T(str(entry.get("title", "")))
        item["subtitle"] = i18n.T(str(entry.get("subtitle", "")))
        item["section_title"] = i18n.T(dict(controller.sections()).get(entry.get("section", ""), ""))
        if item.get("type") in ("choice", "language"):
            item["choices"] = [
                [value, _translate_choice_label(label)]
                for value, label in entry.get("choices", [])
            ]
        if item.get("type") == "language":
            item["choices"] = [
                [code, name] for code, name in i18n.language_choices()
            ]
        entries.append(item)
    return entries


class WebServer:
    def __init__(self, controller, host: str, port: int) -> None:
        self.controller = controller
        self.host = host
        self.port = int(port)
        self.httpd: ThreadingHTTPServer | None = None
        self.thread: threading.Thread | None = None
        self.sessions: dict[str, float] = {}
        self._lock = threading.Lock()
        self.error = ""

    @property
    def running(self) -> bool:
        return self.httpd is not None

    def start(self) -> bool:
        if self.httpd is not None:
            return True
        try:
            server = ThreadingHTTPServer((self.host, self.port), Handler)
        except OSError as exc:
            self.error = str(exc)
            return False
        server.daemon_threads = True
        server.controller = self.controller  # type: ignore[attr-defined]
        server.web = self  # type: ignore[attr-defined]
        self.httpd = server
        self.error = ""
        self.thread = threading.Thread(
            target=server.serve_forever, kwargs={"poll_interval": 0.3}, daemon=True
        )
        self.thread.start()
        return True

    def stop(self) -> None:
        if self.httpd is not None:
            server = self.httpd
            self.httpd = None
            try:
                server.shutdown()
                server.server_close()
            except Exception:  # noqa: BLE001
                pass
        with self._lock:
            self.sessions.clear()


class Handler(BaseHTTPRequestHandler):
    server_version = "PS5FedoraBase"
    protocol_version = "HTTP/1.1"

    # ------------------------------------------------------------ journalisation
    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
        return

    # ------------------------------------------------------------ outils
    @property
    def _controller(self):
        return self.server.controller  # type: ignore[attr-defined]

    @property
    def _web(self) -> WebServer:
        return self.server.web  # type: ignore[attr-defined]

    def _auth_required(self) -> bool:
        controller = self._controller
        return bool(controller.config.get("api_user")) and bool(
            controller.config.get("api_password_hash")
        )

    def _token(self) -> str:
        header = self.headers.get("Cookie", "")
        for part in header.split(";"):
            key, _, value = part.strip().partition("=")
            if key == SESSION_COOKIE:
                return value.strip()
        return ""

    def _logged_in(self) -> bool:
        if not self._auth_required():
            return True
        token = self._token()
        if not token:
            return False
        with self._web._lock:
            expiry = self._web.sessions.get(token)
            if expiry and expiry > time.time():
                return True
            self._web.sessions.pop(token, None)
        return False

    def _send(self, status: int, body: bytes, content_type: str, headers: dict[str, str] | None = None) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        for key, value in (headers or {}).items():
            self.send_header(key, value)
        self.end_headers()
        try:
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def _json(self, payload: dict[str, Any], status: int = 200) -> None:
        headers: dict[str, str] = {}
        if "_set_cookie" in payload:
            token = str(payload.pop("_set_cookie"))
            if token:
                cookie = f"{SESSION_COOKIE}={token}; Path=/; HttpOnly; SameSite=Lax; Max-Age={SESSION_TTL}"
            else:
                cookie = f"{SESSION_COOKIE}=; Path=/; HttpOnly; SameSite=Lax; Max-Age=0"
            headers["Set-Cookie"] = cookie
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self._send(status, body, "application/json; charset=utf-8", headers)

    # ------------------------------------------------------------ HTTP
    def do_GET(self) -> None:  # noqa: N802
        self._handle("GET")

    def do_POST(self) -> None:  # noqa: N802
        self._handle("POST")

    def do_DELETE(self) -> None:  # noqa: N802
        self._handle("DELETE")

    def _handle(self, method: str) -> None:
        parsed = urlparse(self.path)
        path = unquote(parsed.path)
        query = parse_qs(parsed.query)
        if path == "/api" or path.startswith("/api/"):
            length = 0
            try:
                length = int(self.headers.get("Content-Length") or 0)
            except ValueError:
                length = 0
            raw = self.rfile.read(length) if length > 0 else b""
            try:
                body = json.loads(raw.decode("utf-8")) if raw else {}
            except ValueError:
                self._json({"ok": False, "error": "JSON invalide"}, 400)
                return
            if not isinstance(body, dict):
                body = {}
            try:
                status, payload = self._api(method, path, query, body)
            except ActionError as exc:
                status, payload = 400, {"ok": False, "error": str(exc)}
            except ValueError as exc:
                status, payload = 400, {"ok": False, "error": str(exc)}
            except Exception as exc:  # noqa: BLE001
                status, payload = 500, {"ok": False, "error": str(exc)}
            self._json(payload, status)
            return
        if method != "GET":
            self._json({"ok": False, "error": "méthode refusée"}, 405)
            return
        self._static(path)

    # ------------------------------------------------------------ statique
    def _static(self, path: str) -> None:
        name = "index.html" if path in ("", "/") else path.lstrip("/")
        if name.startswith("api/") or ".." in name or name.startswith(".") or "/" in name:
            self._json({"ok": False, "error": "introuvable"}, 404)
            return
        target = (paths.WEB_DIR / name).resolve()
        try:
            target.relative_to(paths.WEB_DIR.resolve())
        except ValueError:
            self._json({"ok": False, "error": "introuvable"}, 404)
            return
        if not target.is_file():
            self._send(404, b"404 - introuvable", "text/plain; charset=utf-8")
            return
        content_type = MIME_TYPES.get(target.suffix.lower(), "application/octet-stream")
        self._send(200, target.read_bytes(), content_type)

    # ------------------------------------------------------------ API
    def _api(self, method: str, path: str, query: dict[str, list[str]], body: dict[str, Any]):
        controller = self._controller

        # --- routes publiques (sans session)
        if path == "/api/auth" and method == "GET":
            logged = self._logged_in()
            return 200, {
                "ok": True,
                "required": self._auth_required(),
                "logged_in": logged,
                "user": str(controller.config.get("api_user") or "") if logged else "",
            }
        if path == "/api/login" and method == "POST":
            user = str(body.get("user") or "")
            password = str(body.get("password") or "")
            if controller.verify_login(user, password):
                token = secrets.token_urlsafe(32)
                with self._web._lock:
                    self._web.sessions[token] = time.time() + SESSION_TTL
                return 200, {"ok": True, "_set_cookie": token}
            return 401, {"ok": False, "error": i18n.T("login.bad")}
        if path == "/api/logout" and method == "POST":
            token = self._token()
            with self._web._lock:
                self._web.sessions.pop(token, None)
            return 200, {"ok": True, "_set_cookie": ""}
        # Textes de l'interface : publics, la page de connexion en a besoin.
        if path == "/api/lang" and method == "GET":
            return 200, {
                "ok": True,
                "code": controller.language,
                "dir": "rtl" if i18n.is_rtl(controller.language) else "ltr",
                "texts": i18n.texts(controller.language),
                "languages": [[code, name] for code, name in i18n.language_choices()],
                "app_name": paths.APP_NAME,
                "version": paths.APP_VERSION,
            }

        # --- tout le reste demande la session si un compte existe
        if not self._logged_in():
            return 401, {"ok": False, "error": "auth"}

        if path == "/api/state" and method == "GET":
            state = controller.state()
            state["actions"] = [
                {
                    "name": action["name"],
                    "label": i18n.T(action["label_key"]),
                    "danger": action["danger"],
                }
                for action in controller.actions()
            ]
            state["translated"] = {
                "app_name": paths.APP_NAME,
                "sections": [[key, i18n.T(label)] for key, label in controller.sections()],
            }
            return 200, {"ok": True, "state": state}
        if path == "/api/settings" and method == "GET":
            return 200, {
                "ok": True,
                "schema": translated_schema(controller),
                "values": controller.settings(),
                "account": controller.account(),
            }
        if path == "/api/settings" and method == "POST":
            key = str(body.get("key") or "")
            controller.set_setting(key, body.get("value"))
            return 200, {"ok": True, "values": controller.settings()}
        if path == "/api/account" and method == "POST":
            if body.get("clear"):
                controller.clear_account()
                return 200, {"ok": True, "account": controller.account()}
            controller.set_account(str(body.get("user") or ""), str(body.get("password") or ""))
            return 200, {"ok": True, "account": controller.account()}
        if path == "/api/action" and method == "POST":
            name = str(body.get("name") or "")
            args = {key: value for key, value in body.items() if key != "name"}
            result = controller.action(name, **args)
            return 200, {"ok": True, "result": result}
        if path == "/api/command" and method == "POST":
            controller.run_command(str(body.get("command") or ""))
            return 200, {"ok": True}
        if path == "/api/command/stop" and method == "POST":
            return 200, {"ok": True, "stopped": controller.stop_command()}
        if path == "/api/logs" and method == "GET":
            try:
                since = int((query.get("since") or ["0"])[0])
            except ValueError:
                since = 0
            return 200, {
                "ok": True,
                "lines": controller.logs(since),
                "seq": controller.log_seq,
            }
        if path == "/api/logs/clear" and method == "POST":
            controller.clear_log()
            return 200, {"ok": True}
        if path == "/api/update/check" and method == "POST":
            controller.check_update_async()
            return 200, {"ok": True}
        if path == "/api/update/install" and method == "POST":
            controller.install_update_async()
            return 200, {"ok": True}
        if path == "/api/downloads/add" and method == "POST":
            item = controller.downloads.add(str(body.get("url") or ""))
            return 200, {"ok": True, "item": item.to_dict()}
        if path.startswith("/api/downloads/") and method == "POST":
            action = path.rsplit("/", 1)[-1]
            if action == "clear":
                controller.downloads.clear_finished()
                return 200, {"ok": True}
            try:
                item_id = int(body.get("id"))
            except (TypeError, ValueError):
                raise ValueError("identifiant attendu")
            if action == "pause":
                done = controller.downloads.pause(item_id)
            elif action == "resume":
                done = controller.downloads.resume(item_id)
            elif action == "cancel":
                done = controller.downloads.cancel(item_id)
            elif action == "remove":
                done = controller.downloads.remove(item_id)
            else:
                return 404, {"ok": False, "error": "route inconnue"}
            return 200, {"ok": True, "done": done}
        if path == "/api/uninstall" and method == "POST":
            controller.uninstall_async()
            return 200, {"ok": True}
        return 404, {"ok": False, "error": "route inconnue"}
