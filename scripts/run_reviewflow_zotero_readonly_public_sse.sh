#!/usr/bin/env bash
set -euo pipefail
cat <<'TXT'
Starting ReviewFlow Zotero read-only MCP gateway in public-bind mode.
Pair this with ngrok or Cloudflare Tunnel. The MCP endpoint will be /sse/ for SSE transport.
TXT
export ZOTERO_LOCAL_API="${ZOTERO_LOCAL_API:-http://localhost:23119/api}"
HOST="${HOST:-0.0.0.0}"
PORT="${PORT:-8010}"
TRANSPORT="${TRANSPORT:-sse}"
PYTHONPATH="${PYTHONPATH:-src}" python -m reviewflow.mcp.zotero_readonly_gateway --transport "$TRANSPORT" --host "$HOST" --port "$PORT"
