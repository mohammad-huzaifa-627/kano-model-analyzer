#!/usr/bin/env bash
set -euo pipefail

SCRIPT_PATH="$(readlink -f -- "${BASH_SOURCE[0]}")"
SCRIPT_DIR="$(cd -- "$(dirname -- "$SCRIPT_PATH")" && pwd)"

if [[ ! -t 0 ]]; then
    for terminal in x-terminal-emulator gnome-terminal konsole xfce4-terminal xterm; do
        if command -v "$terminal" >/dev/null 2>&1; then
            case "$terminal" in
                gnome-terminal)
                    exec "$terminal" -- "$SCRIPT_PATH" "$@"
                    ;;
                xfce4-terminal)
                    exec "$terminal" --execute "$SCRIPT_PATH" "$@"
                    ;;
                *)
                    exec "$terminal" -e "$SCRIPT_PATH" "$@"
                    ;;
            esac
        fi
    done
    printf 'No supported terminal emulator found. Run this launcher from a terminal.\n' >&2
    exit 1
fi

export PATH="$SCRIPT_DIR:$PATH"
echo "Welcome to Kano Analyzer."
echo "Examples:"
echo "  kano analyze survey.csv"
echo "  kano suggest <url>"
echo "  kano serve"
echo "  kano --help"
echo

if [[ $# -gt 0 ]]; then
    if ! kano analyze "$1"; then
        printf 'Automatic analysis failed; the command window will remain open.\n' >&2
    fi
    echo
fi

exec "${SHELL:-bash}"
