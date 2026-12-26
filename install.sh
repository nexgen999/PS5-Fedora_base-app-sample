#!/usr/bin/env bash
# Installation de PS5 Fedora - Base (Fedora, GTK 4 / Libadwaita).
#
# Une ligne :
#   curl -fsSL https://raw.githubusercontent.com/nexgen999/PS5-Fedora_base-app-sample/main/install.sh | bash
#
# Options : --source DIR | --uninstall | --no-deps | -h
# Seuls les fichiers de l'application sont copiés (pas la documentation).
set -euo pipefail

SLUG="ps5-base"
MODULE="ps5base"
REPO="nexgen999/PS5-Fedora_base-app-sample"
BRANCH="main"
SIZES="48 64 128 256 512"

PREFIX="${PS5BASE_PREFIX:-$HOME/.local/share/$SLUG}"
BIN_DIR="${PS5BASE_BIN_DIR:-$HOME/.local/bin}"
BIN="$BIN_DIR/$SLUG"
DESKTOP="${PS5BASE_DESKTOP:-$HOME/.local/share/applications/$SLUG.desktop}"
ICON_ROOT="${PS5BASE_ICON_ROOT:-$HOME/.local/share/icons/hicolor}"

SELF="${BASH_SOURCE[0]:-}"
SELF_DIR=""
if [ -n "$SELF" ] && [ -f "$SELF" ]; then
    SELF_DIR="$(cd "$(dirname "$SELF")" && pwd)"
fi

SOURCE="${PS5BASE_SOURCE:-}"
MODE="install"
INSTALL_DEPS=1
TMP_DIR=""

usage() {
    cat <<'EOF'
Usage : install.sh [options]

  --source DIR   dossier app/ à installer (défaut : dossier local ou dernière release)
  --uninstall    supprime l'application (garde les réglages)
  --no-deps      n'installe pas les paquets manquants (GTK 4, Libadwaita, PyGObject)
  -h, --help     affiche cette aide
EOF
}

cleanup() {
    if [ -n "$TMP_DIR" ] && [ -d "$TMP_DIR" ]; then
        rm -rf "$TMP_DIR"
    fi
}
trap cleanup EXIT

while [ $# -gt 0 ]; do
    case "$1" in
        --source)
            SOURCE="$(cd "$2" && pwd)"
            shift 2
            ;;
        --uninstall)
            MODE="uninstall"
            shift
            ;;
        --no-deps)
            INSTALL_DEPS=0
            shift
            ;;
        -h|--help)
            usage
            exit 0
            ;;
        *)
            echo "Option inconnue : $1" >&2
            usage >&2
            exit 2
            ;;
    esac
done

# ------------------------------------------------------------ désinstallation
if [ "$MODE" = "uninstall" ]; then
    rm -rf "$PREFIX"
    rm -f "$BIN" "$DESKTOP"
    for size in $SIZES; do
        rm -f "$ICON_ROOT/${size}x${size}/apps/$SLUG.png"
    done
    rm -f "$ICON_ROOT/scalable/apps/$SLUG.svg"
    rm -f "$HOME/.config/autostart/$SLUG.desktop"
    gtk-update-icon-cache -f -t "$ICON_ROOT" >/dev/null 2>&1 || true
    update-desktop-database "$(dirname "$DESKTOP")" >/dev/null 2>&1 || true
    echo "PS5 Fedora - Base désinstallé."
    echo "Les réglages (~/.config/$SLUG) et les téléchargements (~/Downloads/$SLUG) sont conservés."
    exit 0
fi

# --------------------------------------------------------------- source
if [ -z "$SOURCE" ]; then
    for candidate in "$SELF_DIR/app" "$SELF_DIR" "$PWD/app"; do
        if [ -n "$candidate" ] && [ -f "$candidate/$SLUG" ] && [ -d "$candidate/$MODULE" ]; then
            SOURCE="$candidate"
            break
        fi
    done
fi

if [ -z "$SOURCE" ]; then
    if ! command -v curl >/dev/null 2>&1; then
        echo "curl est nécessaire pour l'installation en ligne." >&2
        exit 1
    fi
    TMP_DIR="$(mktemp -d)"
    echo "Téléchargement de la dernière version…"
    if curl -fsSL "https://github.com/$REPO/releases/latest/download/$SLUG-latest.tar.gz" -o "$TMP_DIR/$SLUG.tar.gz" 2>/dev/null; then
        tar -xzf "$TMP_DIR/$SLUG.tar.gz" -C "$TMP_DIR"
    else
        echo "Release introuvable : téléchargement de la branche $BRANCH…"
        curl -fsSL "https://github.com/$REPO/archive/refs/heads/$BRANCH.tar.gz" -o "$TMP_DIR/src.tar.gz"
        tar -xzf "$TMP_DIR/src.tar.gz" -C "$TMP_DIR"
    fi
    FOUND="$(find "$TMP_DIR" -maxdepth 4 -type f -path "*/app/$SLUG" -print -quit)"
    if [ -n "$FOUND" ]; then
        SOURCE="$(dirname "$FOUND")"
    fi
fi

if [ -z "$SOURCE" ] || [ ! -f "$SOURCE/$SLUG" ] || [ ! -d "$SOURCE/$MODULE" ]; then
    echo "Source invalide : dossier app/ introuvable." >&2
    exit 1
fi

# --------------------------------------------------------------- Python 3
if ! command -v python3 >/dev/null 2>&1; then
    echo "Installation de Python 3…"
    if [ "$(id -u)" -eq 0 ]; then
        dnf install -y python3
    elif command -v pkexec >/dev/null 2>&1; then
        pkexec dnf install -y python3
    else
        echo "Python 3 est nécessaire. Installe-le puis relance." >&2
        exit 1
    fi
fi

# --------------------------------------------------------------- copie
echo "Installation dans $PREFIX…"

# Arrête une ancienne instance encore ouverte avant de remplacer les fichiers.
# On regarde le script lancé par chaque processus (chemin résolu) pour ne
# jamais tuer un autre programme.
stop_running_instances() {
    local target dir pid arg real
    target="$(readlink -f "$PREFIX/$SLUG" 2>/dev/null || printf '%s' "$PREFIX/$SLUG")"
    for dir in /proc/[0-9]*; do
        pid="${dir#/proc/}"
        [ "$pid" = "$$" ] && continue
        [ -r "$dir/cmdline" ] || continue
        [ "$(stat -c %u "$dir" 2>/dev/null || echo 1)" = "$(id -u)" ] || continue
        while IFS= read -r -d '' arg; do
            case "$arg" in
                *"$SLUG"*)
                    case "$arg" in
                        /*) real="$(readlink -f "$arg" 2>/dev/null || true)" ;;
                        *) real="$(readlink -f "$dir/cwd/$arg" 2>/dev/null || true)" ;;
                    esac
                    if [ "$real" = "$target" ]; then
                        kill "$pid" 2>/dev/null || true
                        break
                    fi
                    ;;
            esac
        done < "$dir/cmdline" 2>/dev/null || true
    done
}
stop_running_instances
sleep 0.3

NEW="$PREFIX.new.$$"
rm -rf "$NEW"
install -d -m 0755 "$NEW"
install -m 0755 "$SOURCE/$SLUG" "$NEW/$SLUG"
cp -a "$SOURCE/$MODULE" "$NEW/$MODULE"
for name in langs icons web assets; do
    if [ -d "$SOURCE/$name" ]; then
        cp -a "$SOURCE/$name" "$NEW/$name"
    fi
done
for name in version.txt "$SLUG.desktop"; do
    if [ -f "$SOURCE/$name" ]; then
        install -m 0644 "$SOURCE/$name" "$NEW/$name"
    fi
done
REPO_ROOT="$(cd "$SOURCE/.." && pwd)"
for name in CHANGELOG.md CHANGELOG_en.md LICENSE; do
    if [ -f "$REPO_ROOT/$name" ]; then
        install -m 0644 "$REPO_ROOT/$name" "$NEW/$name"
    fi
done
# Script d'installation conservé dans le dossier : sert à --uninstall.
if [ -n "$SELF" ] && [ -f "$SELF" ]; then
    install -m 0755 "$SELF" "$NEW/install.sh"
elif [ -f "$REPO_ROOT/install.sh" ]; then
    install -m 0755 "$REPO_ROOT/install.sh" "$NEW/install.sh"
fi
find "$NEW" -name "__pycache__" -type d -prune -exec rm -rf {} + 2>/dev/null || true
rm -rf "$PREFIX"
install -d -m 0755 "$(dirname "$PREFIX")"
mv "$NEW" "$PREFIX"

# --------------------------------------------------------------- lanceur, menu, icônes
install -d -m 0755 "$BIN_DIR"
ln -sf "$PREFIX/$SLUG" "$BIN"

install -d -m 0755 "$(dirname "$DESKTOP")"
sed "s|^Exec=.*|Exec=$BIN %U|" "$PREFIX/$SLUG.desktop" > "$DESKTOP"
chmod 0644 "$DESKTOP"

for size in $SIZES; do
    if [ -f "$PREFIX/icons/$size/$SLUG.png" ]; then
        install -Dm0644 "$PREFIX/icons/$size/$SLUG.png" "$ICON_ROOT/${size}x${size}/apps/$SLUG.png"
    fi
done
if [ -f "$PREFIX/icons/$SLUG.svg" ]; then
    install -Dm0644 "$PREFIX/icons/$SLUG.svg" "$ICON_ROOT/scalable/apps/$SLUG.svg"
fi
gtk-update-icon-cache -f -t "$ICON_ROOT" >/dev/null 2>&1 || true
update-desktop-database "$(dirname "$DESKTOP")" >/dev/null 2>&1 || true

# --------------------------------------------------------------- dépendances
if [ "$INSTALL_DEPS" = "1" ]; then
    if ! python3 "$PREFIX/$SLUG" --install-deps; then
        echo "Attention : certaines dépendances manquent encore." >&2
        echo "Elles seront redemandées au lancement de l'application." >&2
    fi
fi

VERSION="$(cat "$PREFIX/version.txt" 2>/dev/null | tr -d '[:space:]')"
echo ""
echo "PS5 Fedora - Base $VERSION est installé."
echo "Lance l'application : $BIN"
echo "Ou depuis le menu des applications : PS5 Fedora - Base"
echo "Désinstallation : $PREFIX/install.sh --uninstall"
