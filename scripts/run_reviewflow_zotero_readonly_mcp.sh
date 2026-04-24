#!/usr/bin/env bash
set -euo pipefail
cat <<'TXT'
Starting ReviewFlow Zotero read-only MCP gateway.
This exposes only search/fetch/recent tools and does not modify Zotero.
TXT
export ZOTERO_LOCAL_API="${ZOTERO_LOCAL_API:-http://localhost:23119/api}"
HOST="${HOST:-127.0.0.1}"
PORT="${PORT:-8010}"
TRANSPORT="${TRANSPORT:-sse}"
PYTHONPATH="${PYTHONPATH:-src}" python -m reviewflow.mcp.zotero_readonly_gateway --transport "$TRANSPORT" --host "$HOST" --port "$PORT"
