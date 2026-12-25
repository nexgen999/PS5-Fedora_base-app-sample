"""Gestionnaire de téléchargements commun.

File d'attente (un téléchargement à la fois), progression, pause / reprise
(en-tête HTTP Range), annulation, historique. Les téléchargements vont dans
``~/Downloads/<slug>/``.
"""

from __future__ import annotations

import json
import queue
import threading
import time
import urllib.parse
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Callable

from . import net, paths

ChangeCallback = Callable[[], None]
LogCallback = Callable[..., None]


class _Stopped(Exception):
    """Arrêt demandé par l'utilisateur (pause ou annulation)."""


@dataclass
class DownloadItem:
    id: int
    url: str
    name: str
    dest: str
    status: str = "queued"
    received: int = 0
    total: int | None = None
    error: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _file_name(url: str) -> str:
    parsed = urllib.parse.urlparse(url)
    name = urllib.parse.unquote(Path(parsed.path).name) if parsed.path else ""
    name = name.strip().strip(".") or "fichier"
    return name[:120]


class DownloadManager:
    def __init__(
        self,
        directory: Path,
        history_file: Path | None = None,
        on_change: ChangeCallback | None = None,
        on_log: LogCallback | None = None,
    ) -> None:
        self.directory = Path(directory)
        try:
            self.directory.mkdir(parents=True, exist_ok=True)
        except OSError:
            pass
        self.history_file = Path(history_file) if history_file else None
        self.on_change = on_change
        self.on_log = on_log
        self._lock = threading.RLock()
        self._items: list[DownloadItem] = []
        self._next_id = 1
        self._queue: "queue.Queue[int]" = queue.Queue()
        self._flags: dict[int, threading.Event] = {}
        self._reasons: dict[int, str] = {}
        self._last_emit: dict[int, float] = {}
        self.history: list[dict[str, Any]] = []
        self._load_history()
        self._worker = threading.Thread(target=self._work, daemon=True)
        self._worker.start()

    # ------------------------------------------------------------ utilitaires
    def _say(self, line: str, tag: str = "out") -> None:
        if self.on_log is not None:
            try:
                self.on_log(line, tag)
            except TypeError:
                self.on_log(line)

    def _changed(self) -> None:
        if self.on_change is not None:
            try:
                self.on_change()
            except Exception:  # noqa: BLE001 - notification sans conséquence
                pass

    def _find(self, item_id: int) -> DownloadItem | None:
        for item in self._items:
            if item.id == item_id:
                return item
        return None

    def _unique_dest(self, name: str) -> Path:
        candidate = self.directory / name
        stem = candidate.stem
        suffix = candidate.suffix
        index = 1
        while candidate.exists():
            candidate = self.directory / f"{stem} ({index}){suffix}"
            index += 1
        return candidate

    # -------------------------------------------------------------- historique
    def _load_history(self) -> None:
        if not self.history_file:
            return
        try:
            data = json.loads(self.history_file.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return
        if isinstance(data, list):
            self.history = [entry for entry in data if isinstance(entry, dict)][:100]

    def _save_history(self, item: DownloadItem) -> None:
        self.history.insert(
            0,
            {
                "url": item.url,
                "name": item.name,
                "dest": item.dest,
                "size": item.total or item.received,
                "time": int(time.time()),
            },
        )
        self.history = self.history[:100]
        if not self.history_file:
            return
        try:
            self.history_file.parent.mkdir(parents=True, exist_ok=True)
            self.history_file.write_text(
                json.dumps(self.history, ensure_ascii=False, indent=2), encoding="utf-8"
            )
        except OSError:
            pass

    # ------------------------------------------------------------------ actions
    def add(self, url: str, name: str | None = None) -> DownloadItem:
        url = str(url or "").strip()
        if not url.startswith(("http://", "https://")):
            raise ValueError("Adresse http:// ou https:// attendue")
        with self._lock:
            filename = _file_name(name or url)
            destination = self._unique_dest(filename)
            item = DownloadItem(
                id=self._next_id, url=url, name=destination.name, dest=str(destination)
            )
            self._next_id += 1
            self._items.append(item)
            self._flags[item.id] = threading.Event()
            self._reasons.pop(item.id, None)
            self._changed()
        self._queue.put(item.id)
        return item

    def _stop(self, item_id: int, reason: str) -> bool:
        with self._lock:
            item = self._find(item_id)
            if item is None:
                return False
            self._reasons[item_id] = reason
            flag = self._flags.setdefault(item_id, threading.Event())
            flag.set()
            if item.status in ("queued", "paused"):
                item.status = "paused" if reason == "paused" else "cancelled"
            self._changed()
            return True

    def pause(self, item_id: int) -> bool:
        return self._stop(item_id, "paused")

    def cancel(self, item_id: int) -> bool:
        ok = self._stop(item_id, "cancelled")
        if ok:
            with self._lock:
                item = self._find(item_id)
                if item is not None and item.status != "running":
                    self._remove_part(item)
                    item.received = 0
        return ok

    def resume(self, item_id: int) -> bool:
        with self._lock:
            item = self._find(item_id)
            if item is None or item.status not in ("paused", "error", "cancelled"):
                return False
            item.status = "queued"
            item.error = ""
            self._reasons.pop(item_id, None)
            flag = self._flags.setdefault(item_id, threading.Event())
            flag.clear()
            self._changed()
        self._queue.put(item_id)
        return True

    def remove(self, item_id: int) -> bool:
        with self._lock:
            item = self._find(item_id)
            if item is None or item.status == "running":
                return False
            self._items = [entry for entry in self._items if entry.id != item_id]
            self._flags.pop(item_id, None)
            self._reasons.pop(item_id, None)
            self._remove_part(item)
            if item.status == "done":
                try:
                    Path(item.dest).unlink(missing_ok=True)
                except OSError:
                    pass
            self._changed()
            return True

    def clear_finished(self) -> None:
        with self._lock:
            self._items = [
                item for item in self._items if item.status not in ("done", "cancelled")
            ]
            self._changed()

    def _remove_part(self, item: DownloadItem) -> None:
        part = Path(item.dest + ".part")
        try:
            part.unlink(missing_ok=True)
        except OSError:
            pass

    def to_list(self) -> list[dict[str, Any]]:
        with self._lock:
            return [item.to_dict() for item in self._items]

    def cancel_all(self) -> None:
        with self._lock:
            ids = [item.id for item in self._items if item.status in ("queued", "running")]
        for item_id in ids:
            self.cancel(item_id)

    # ------------------------------------------------------------------ travail
    def _work(self) -> None:
        while True:
            item_id = self._queue.get()
            with self._lock:
                item = self._find(item_id)
                if item is None or item.status != "queued":
                    continue
                flag = self._flags.setdefault(item_id, threading.Event())
                if flag.is_set():
                    continue
                item.status = "running"
                item.error = ""
                self._changed()
            self._download(item, flag)

    def _download(self, item: DownloadItem, flag: threading.Event) -> None:
        def on_progress(received: int, total: int | None) -> None:
            if flag.is_set():
                raise _Stopped()
            item.received = received
            item.total = total
            now = time.time()
            if now - self._last_emit.get(item.id, 0.0) > 0.2:
                self._last_emit[item.id] = now
                self._changed()

        destination = Path(item.dest)
        try:
            size = net.download(item.url, destination, progress=on_progress, resume=True)
        except _Stopped:
            reason = self._reasons.get(item.id, "paused")
            with self._lock:
                item.status = "paused" if reason == "paused" else "cancelled"
            self._say(
                f"{'Pause' if reason == 'paused' else 'Annulation'} : {item.name}",
                "warning",
            )
            self._changed()
            return
        except net.NetError as exc:
            with self._lock:
                item.status = "error"
                item.error = str(exc)
            self._say(f"Échec du téléchargement de {item.name} : {exc}", "err")
            self._changed()
            return
        with self._lock:
            item.status = "done"
            item.received = size
            item.total = size
            self._save_history(item)
        self._say(f"Téléchargement terminé : {item.name}", "ok")
        self._changed()
