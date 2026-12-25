"""Mise à jour de l'application.

Vérification : GitHub Releases d'abord, puis repli sur app/version.txt de la
branche main. Installation : archive (installation ~/.local), paquet RPM
(dnf) ou AppImage (remplacement du fichier). Le redémarrage est fait par
l'application après le succès.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import tarfile
import tempfile
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Callable

from . import net, paths

Log = Callable[[str], None]
Progress = Callable[[int, "int | None"], None]

_VERSION_RE = re.compile(r"^v?(\d+(?:\.\d+)*)$")

# Fichiers et dossiers copiés lors d'une mise à jour d'une installation ~/.local.
_UPDATE_DIRS = ("ps5base", "langs", "icons", "web", "assets")
_UPDATE_FILES = (
    paths.APP_SLUG,
    "version.txt",
    "CHANGELOG.md",
    "CHANGELOG_en.md",
    "LICENSE",
    "install.sh",
    f"{paths.APP_SLUG}.desktop",
)


@dataclass
class UpdateInfo:
    version: str
    available: bool = False
    source: str = "none"
    asset: str = ""
    url: str = ""
    notes: str = ""
    error: str = ""
    assets: dict[str, str] = field(default_factory=dict)

    def to_dict(self) -> dict:
        return asdict(self)


def parse_version(text: str) -> tuple[int, ...] | None:
    match = _VERSION_RE.match(str(text or "").strip())
    if not match:
        return None
    return tuple(int(part) for part in match.group(1).split("."))


def is_newer(latest: str, current: str) -> bool:
    latest_parts = parse_version(latest)
    current_parts = parse_version(current)
    if latest_parts is None or current_parts is None:
        return False
    size = max(len(latest_parts), len(current_parts))
    latest_padded = latest_parts + (0,) * (size - len(latest_parts))
    current_padded = current_parts + (0,) * (size - len(current_parts))
    return latest_padded > current_padded


def _pick_tar(assets: list[dict]) -> dict | None:
    candidates = [
        asset
        for asset in assets
        if isinstance(asset, dict) and str(asset.get("name", "")).endswith(".tar.gz")
    ]
    for asset in candidates:
        if asset.get("name") == f"{paths.APP_SLUG}-latest.tar.gz":
            return asset
    for asset in candidates:
        if paths.APP_SLUG in str(asset.get("name", "")):
            return asset
    return candidates[0] if candidates else None


def check(releases_url: str | None = None, version_url: str | None = None) -> UpdateInfo:
    current = paths.APP_VERSION
    api_error = ""
    try:
        releases = net.fetch_json(releases_url or paths.RELEASES_API)
    except net.NetError as exc:
        releases = None
        api_error = str(exc)

    if isinstance(releases, list):
        for release in releases:
            if not isinstance(release, dict):
                continue
            if release.get("draft") or release.get("prerelease"):
                continue
            match = _VERSION_RE.match(str(release.get("tag_name") or ""))
            if not match:
                continue
            version = match.group(1)
            assets = release.get("assets") or []
            tar = _pick_tar(assets)
            urls = {
                str(asset.get("name", "")): str(asset.get("browser_download_url", ""))
                for asset in assets
                if isinstance(asset, dict) and asset.get("browser_download_url")
            }
            return UpdateInfo(
                version=version,
                available=is_newer(version, current),
                source="release",
                asset=str(tar.get("name", "")) if tar else "",
                url=str(tar.get("browser_download_url", "")) if tar else "",
                notes=str(release.get("body") or ""),
                assets=urls,
            )

    # Repli : version.txt de la branche main.
    try:
        latest = net.fetch_text(version_url or f"{paths.RAW_BASE}/app/version.txt").strip()
    except net.NetError as exc:
        return UpdateInfo(version=current, available=False, error=api_error or str(exc))
    if parse_version(latest) is None:
        return UpdateInfo(version=current, available=False, error="version.txt illisible")
    return UpdateInfo(
        version=latest,
        available=is_newer(latest, current),
        source="main",
        error="",
    )


def _release_url(version: str, filename: str) -> str:
    return f"{paths.REPO_URL}/releases/download/v{version}/{filename}"


def _run_stream(command: list[str], log: Log) -> int:
    log("$ " + " ".join(command))
    try:
        process = subprocess.Popen(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            errors="replace",
            bufsize=1,
        )
    except OSError as exc:
        log(str(exc))
        return 1
    assert process.stdout is not None
    for line in process.stdout:
        log(line.rstrip("\n"))
    return process.wait()


def _extract(archive: Path, target: Path) -> None:
    target.mkdir(parents=True, exist_ok=True)
    root = target.resolve()
    with tarfile.open(archive, "r:gz") as tar:
        for member in tar.getmembers():
            destination = (target / member.name).resolve()
            if not str(destination).startswith(str(root) + os.sep) and destination != root:
                raise ValueError("archive invalide")
        tar.extractall(target, filter="data")


def _find_app_source(extracted: Path) -> Path | None:
    for candidate in (
        extracted / "app",
        extracted,
        *[child / "app" for child in extracted.iterdir() if child.is_dir()],
    ):
        if (candidate / paths.APP_MODULE / "__init__.py").is_file():
            return candidate
    for found in extracted.rglob("__init__.py"):
        if found.parent.name == paths.APP_MODULE:
            return found.parent.parent
    return None


def install(info: UpdateInfo, log: Log | None = None, progress: Progress | None = None) -> tuple[bool, str]:
    """Installe une mise à jour. Renvoie (ok, message)."""
    say = log or (lambda _line: None)
    if not info.available:
        return False, "Aucune mise à jour disponible."
    mode = paths.install_mode()
    if mode == "dev":
        return False, "Mise à jour automatique indisponible depuis le dossier de développement."

    with tempfile.TemporaryDirectory(prefix=f"{paths.APP_SLUG}-update-") as tmp:
        tmp_path = Path(tmp)

        if mode == "appimage":
            image = Path(os.environ.get("APPIMAGE", ""))
            if not image.is_file():
                return False, "Fichier AppImage introuvable."
            url = ""
            for name, candidate in info.assets.items():
                if name.endswith(".AppImage"):
                    url = candidate
                    break
            if not url:
                return False, "Aucune AppImage dans la version publiée."
            say(f"Téléchargement de la version {info.version}…")
            new_image = tmp_path / image.name
            net.download(url, new_image, progress=progress, resume=False)
            staged = image.with_name(image.name + ".new")
            shutil.copy2(new_image, staged)
            os.chmod(staged, 0o755)
            os.replace(staged, image)
            return True, f"Version {info.version} installée."

        if mode == "rpm":
            url = ""
            for name, candidate in info.assets.items():
                if name.endswith(".rpm"):
                    url = candidate
                    break
            if not url:
                return False, "Aucun paquet RPM dans la version publiée."
            say(f"Téléchargement de la version {info.version}…")
            package = tmp_path / f"{paths.APP_SLUG}.rpm"
            net.download(url, package, progress=progress, resume=False)
            command = ["dnf", "install", "-y", str(package)]
            if os.geteuid() != 0:
                pkexec = shutil.which("pkexec")
                if not pkexec:
                    return False, "Mot de passe admin requis : lance sudo dnf install " + str(package)
                command = [pkexec, *command]
            if _run_stream(command, say) != 0:
                return False, "L'installation du paquet RPM a échoué."
            return True, f"Version {info.version} installée."

        # Installation utilisateur (~/.local) : archive tar.gz.
        url = info.url or _release_url(info.version, f"{paths.APP_SLUG}-latest.tar.gz")
        archive = tmp_path / "update.tar.gz"
        say(f"Téléchargement de la version {info.version}…")
        try:
            net.download(url, archive, progress=progress, resume=False)
        except net.NetError as exc:
            return False, f"Téléchargement impossible : {exc}"
        extracted = tmp_path / "x"
        try:
            _extract(archive, extracted)
        except (OSError, ValueError, tarfile.TarError) as exc:
            return False, f"Archive invalide : {exc}"
        app_source = _find_app_source(extracted)
        if app_source is None:
            return False, "Archive invalide : code de l'application absent."
        target = paths.APP_DIR
        for name in _UPDATE_DIRS:
            source = app_source / name
            if not source.is_dir():
                continue
            destination = target / name
            if destination.exists():
                shutil.rmtree(destination)
            shutil.copytree(source, destination)
        for name in _UPDATE_FILES:
            source = app_source / name
            if source.is_file():
                shutil.copy2(source, target / name)
        launcher = target / paths.APP_SLUG
        if launcher.is_file():
            os.chmod(launcher, 0o755)
        return True, f"Version {info.version} installée."
