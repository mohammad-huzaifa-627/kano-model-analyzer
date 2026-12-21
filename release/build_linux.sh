#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

python3 -m venv .venv
.venv/bin/python -m pip install -e '.[dev]'
.venv/bin/python build_exe.py
chmod +x dist/kano release/build_linux.sh release/linux/kano-launcher.sh release/linux/install-menu-entry.sh

printf 'Linux executable created at: %s\n' "$ROOT_DIR/dist/kano"
