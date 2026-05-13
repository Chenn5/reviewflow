#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PLUGIN_DIR="$ROOT_DIR/zotero_plugin/reviewflow-connector"
DIST_DIR="$ROOT_DIR/dist"
OUT="$DIST_DIR/reviewflow-zotero-connector.xpi"

mkdir -p "$DIST_DIR"
rm -f "$OUT"

(
  cd "$PLUGIN_DIR"
  zip -qr "$OUT" manifest.json bootstrap.js prefs.js README.md
)

echo "Built: $OUT"
