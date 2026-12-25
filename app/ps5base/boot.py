"""Démarrage : options de ligne de commande (sans GTK) puis lancement de l'interface."""

from __future__ import annotations

import argparse
import os
import sys

from . import deps, i18n, paths

_BILINGUAL_DEP_ERROR = (
    "Des paquets manquent pour démarrer l'application / Packages are missing to start the app:\n"
    "{packages}\n\n"
    "Installe-les avec : sudo dnf install {packages}"
)


def _print_version() -> int:
    print(paths.APP_VERSION)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog=paths.APP_SLUG,
        description="Base commune des applications PS5 Fedora (application de démonstration).",
    )
    parser.add_argument("--version", action="store_true", help="affiche la version et quitte")
    parser.add_argument("--page", default=os.environ.get("PS5BASE_PAGE", ""), help="page à ouvrir")
    parser.add_argument(
        "--install-deps",
        action="store_true",
        help="installe les dépendances manquantes (GTK 4, Libadwaita, PyGObject) et quitte",
    )
    parser.add_argument(
        "--deps",
        action="store_true",
        help="affiche les dépendances manquantes et quitte",
    )
    args, remaining = parser.parse_known_args(argv)

    if args.version:
        return _print_version()

    if args.deps:
        missing = deps.missing_gui_packages()
        print(", ".join(missing) if missing else "ok")
        return 1 if missing else 0

    if args.install_deps:
        ok, remaining_packages = deps.ensure_gui_dependencies(log=print)
        if not ok:
            print("Paquets encore manquants : " + ", ".join(remaining_packages), file=sys.stderr)
            return 1
        return 0

    if os.environ.get("PS5BASE_SKIP_DEPS") != "1":
        ok, remaining_packages = deps.ensure_gui_dependencies()
        if not ok:
            names = " ".join(remaining_packages)
            deps.show_error(
                paths.APP_NAME,
                _BILINGUAL_DEP_ERROR.format(packages=names),
            )
            return 1

    try:
        from . import app as gui_app
    except Exception as exc:  # noqa: BLE001 - interface indisponible
        deps.show_error(
            paths.APP_NAME,
            "Impossible de démarrer l'interface / Cannot start the interface:\n" + str(exc),
        )
        return 1
    return gui_app.main(args.page or None, remaining)


if __name__ == "__main__":
    raise SystemExit(main())
