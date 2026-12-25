#!/usr/bin/env bash
# Construit l'archive de l'application : ps5-base-<version>.tar.gz + latest.
# Contenu : install.sh, app/ (lanceur, code, langues, icônes, page web),
# CHANGELOG.md, CHANGELOG_en.md, LICENSE. Jamais la documentation ni les captures.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VERSION="$(tr -d '[:space:]' < "$ROOT/app/version.txt")"
OUT="${1:-$ROOT/dist}"
SLUG="ps5-base"
STAGE_ROOT="$(mktemp -d)"
STAGE="$STAGE_ROOT/$SLUG-$VERSION"

mkdir -p "$OUT" "$STAGE/app"
install -m 0755 "$ROOT/install.sh" "$STAGE/install.sh"
cp -a "$ROOT/app/." "$STAGE/app/"
for name in CHANGELOG.md CHANGELOG_en.md LICENSE; do
    if [ -f "$ROOT/$name" ]; then
        install -m 0644 "$ROOT/$name" "$STAGE/$name"
    fi
done
find "$STAGE" -name "__pycache__" -type d -prune -exec rm -rf {} + 2>/dev/null || true
find "$STAGE" -name "*.pyc" -delete 2>/dev/null || true

ARCHIVE="$OUT/$SLUG-$VERSION.tar.gz"
tar -C "$STAGE_ROOT" -czf "$ARCHIVE" "$SLUG-$VERSION"
cp "$ARCHIVE" "$OUT/$SLUG-latest.tar.gz"
rm -rf "$STAGE_ROOT"
echo "Archive : $ARCHIVE"
