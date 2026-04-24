#!/usr/bin/env bash
set -euo pipefail
cat <<'TXT'
Starting 54yyyu/zotero-mcp in public-SSE mode.
Security note: this exposes the raw zotero-mcp tool surface on your machine.
Use only for short testing sessions, preferably behind a tunnel, and disable write/edit tools in ChatGPT.
TXT
export ZOTERO_LOCAL="${ZOTERO_LOCAL:-true}"
HOST="${HOST:-0.0.0.0}"
PORT="${PORT:-8000}"
zotero-mcp serve --transport sse --host "$HOST" --port "$PORT"
