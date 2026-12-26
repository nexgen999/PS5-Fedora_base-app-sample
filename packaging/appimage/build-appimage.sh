#!/usr/bin/env bash
# Construit l'AppImage légère de PS5 Fedora - Base.
# L'AppImage contient l'application (code, langues, icônes, page web) ; Python 3
# et GTK 4 viennent du système. L'app installe elle-même ce qui manque.
# Outils : gcc (petit lanceur ELF), appimagetool (téléchargé).
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
VERSION="$(tr -d '[:space:]' < "$ROOT/app/version.txt")"
OUT="${1:-$ROOT/dist}"
SLUG="ps5-base"
WORK="$(mktemp -d)"
APPDIR="$WORK/AppDir"

mkdir -p "$OUT" "$APPDIR/usr/bin" "$APPDIR/usr/share/$SLUG"
cp -a "$ROOT/app/." "$APPDIR/usr/share/$SLUG/"
find "$APPDIR/usr/share/$SLUG" -name "__pycache__" -type d -prune -exec rm -rf {} + 2>/dev/null || true
find "$APPDIR/usr/share/$SLUG" -name "*.pyc" -delete 2>/dev/null || true
rm -f "$APPDIR/usr/share/$SLUG/install.sh"
for name in CHANGELOG.md CHANGELOG_en.md LICENSE; do
    if [ -f "$ROOT/$name" ]; then
        install -m 0644 "$ROOT/$name" "$APPDIR/usr/share/$SLUG/$name"
    fi
done

install -m 0755 "$ROOT/packaging/appimage/AppRun" "$APPDIR/AppRun"
install -m 0644 "$ROOT/packaging/appimage/ps5-base.desktop" "$APPDIR/$SLUG.desktop"
install -m 0644 "$ROOT/app/icons/256/$SLUG.png" "$APPDIR/$SLUG.png"
install -m 0644 "$ROOT/app/icons/256/$SLUG.png" "$APPDIR/.DirIcon"

if command -v gcc >/dev/null 2>&1; then
    gcc -O2 -o "$APPDIR/usr/bin/$SLUG-launcher" "$ROOT/packaging/appimage/launcher.c"
else
    echo "gcc absent : copie de /usr/bin/true comme binaire ELF." >&2
    cp /usr/bin/true "$APPDIR/usr/bin/$SLUG-launcher"
fi

TOOL="${APPIMAGETOOL:-}"
if [ -z "$TOOL" ]; then
    TOOL="$WORK/appimagetool"
    echo "Téléchargement de appimagetool…"
    curl -fsSL "https://github.com/AppImage/appimagetool/releases/download/continuous/appimagetool-x86_64.AppImage" -o "$TOOL"
    chmod +x "$TOOL"
fi

TARGET="$OUT/$SLUG-$VERSION-x86_64.AppImage"
rm -f "$TARGET"
if ! ARCH=x86_64 "$TOOL" --no-appstream "$APPDIR" "$TARGET" 2>/dev/null; then
    rm -f "$TARGET"
    ARCH=x86_64 "$TOOL" --appimage-extract-and-run --no-appstream "$APPDIR" "$TARGET"
fi
chmod +x "$TARGET"
cp "$TARGET" "$OUT/$SLUG-latest.AppImage"
rm -rf "$WORK"
echo "AppImage : $TARGET"
