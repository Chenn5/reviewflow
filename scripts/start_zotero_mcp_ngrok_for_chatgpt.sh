#!/usr/bin/env bash
set -euo pipefail

PORT="${PORT:-8000}"
HOST="${HOST:-127.0.0.1}"
LOG_DIR="${LOG_DIR:-runs/zotero_mcp_public}"
mkdir -p "$LOG_DIR"

if ! command -v zotero-mcp >/dev/null 2>&1; then
  echo "zotero-mcp not found. Run: ./scripts/setup_zotero_mcp_local.sh" >&2
  exit 1
fi

if ! command -v ngrok >/dev/null 2>&1; then
  echo "ngrok not found. Install it first, e.g. on macOS: brew install ngrok/ngrok/ngrok" >&2
  exit 1
fi

export ZOTERO_LOCAL="${ZOTERO_LOCAL:-true}"

SESSION_ID="${SESSION_ID:-$(python3 - <<'PY'
import uuid
print(uuid.uuid4())
PY
)}"

cleanup() {
  echo "\nStopping zotero-mcp/ngrok..."
  if [[ -n "${MCP_PID:-}" ]]; then kill "$MCP_PID" >/dev/null 2>&1 || true; fi
  if [[ -n "${NGROK_PID:-}" ]]; then kill "$NGROK_PID" >/dev/null 2>&1 || true; fi
}
trap cleanup EXIT INT TERM

echo "Starting zotero-mcp SSE on ${HOST}:${PORT} ..."
zotero-mcp serve --transport sse --host "$HOST" --port "$PORT" >"$LOG_DIR/zotero-mcp.log" 2>&1 &
MCP_PID=$!
sleep 2

if ! kill -0 "$MCP_PID" >/dev/null 2>&1; then
  echo "zotero-mcp failed to start. See $LOG_DIR/zotero-mcp.log" >&2
  exit 1
fi

echo "Starting ngrok tunnel to http://${HOST}:${PORT} ..."
ngrok http "http://${HOST}:${PORT}" >"$LOG_DIR/ngrok.log" 2>&1 &
NGROK_PID=$!

PUBLIC_URL=""
for i in {1..30}; do
  PUBLIC_URL=$(python3 - <<'PY' || true
import json, urllib.request
try:
    with urllib.request.urlopen('http://127.0.0.1:4040/api/tunnels', timeout=1) as r:
        data = json.load(r)
    https = [t.get('public_url') for t in data.get('tunnels', []) if t.get('public_url', '').startswith('https://')]
    print(https[0] if https else '')
except Exception:
    print('')
PY
)
  if [[ -n "$PUBLIC_URL" ]]; then break; fi
  sleep 1
done

if [[ -z "$PUBLIC_URL" ]]; then
  echo "Could not read ngrok public URL. Open http://127.0.0.1:4040 or see $LOG_DIR/ngrok.log" >&2
else
  echo ""
  echo "ChatGPT MCP URL:"
  echo "${PUBLIC_URL}/sse/?session_id=${SESSION_ID}"
  echo ""
  echo "Use this in ChatGPT Developer Mode / Connectors."
  echo "Recommended: disable edit/update/create/delete tools in ChatGPT tool list."
  echo "Logs: $LOG_DIR/zotero-mcp.log and $LOG_DIR/ngrok.log"
  echo ""
fi

echo "Keep this terminal open. Press Ctrl+C to stop."
wait "$MCP_PID"
