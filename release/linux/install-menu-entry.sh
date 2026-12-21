#!/usr/bin/env bash
set -euo pipefail

APPLICATIONS_DIR="${XDG_DATA_HOME:-"$HOME/.local/share"}/applications"
DESKTOP_FILE="$APPLICATIONS_DIR/kano-analyzer.desktop"

if [[ "${1:-}" == "--uninstall" ]]; then
    rm -f -- "$DESKTOP_FILE"
    if command -v update-desktop-database >/dev/null 2>&1; then
        update-desktop-database "$APPLICATIONS_DIR"
    fi
    printf 'Removed Kano Analyzer from the application menu.\n'
    exit 0
fi

if [[ $# -gt 0 ]]; then
    printf 'Usage: %s [--uninstall]\n' "$0" >&2
    exit 2
fi

SCRIPT_PATH="$(readlink -f -- "${BASH_SOURCE[0]}")"
RELEASE_DIR="$(cd -- "$(dirname -- "$SCRIPT_PATH")" && pwd)"
mkdir -p -- "$APPLICATIONS_DIR"
cat > "$DESKTOP_FILE" <<EOF
[Desktop Entry]
Type=Application
Name=Kano Analyzer
Exec="$RELEASE_DIR/kano-launcher.sh"
Terminal=true
EOF

if command -v update-desktop-database >/dev/null 2>&1; then
    update-desktop-database "$APPLICATIONS_DIR"
fi
printf 'Installed Kano Analyzer in the application menu.\n'
