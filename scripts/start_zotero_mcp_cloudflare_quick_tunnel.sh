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

if ! command -v cloudflared >/dev/null 2>&1; then
  echo "cloudflared not found. Install it first, e.g. on macOS: brew install cloudflared" >&2
  exit 1
fi

export ZOTERO_LOCAL="${ZOTERO_LOCAL:-true}"

SESSION_ID="${SESSION_ID:-$(python3 - <<'PY'
import uuid
print(uuid.uuid4())
PY
)}"

cleanup() {
  echo "\nStopping zotero-mcp/cloudflared..."
  if [[ -n "${MCP_PID:-}" ]]; then kill "$MCP_PID" >/dev/null 2>&1 || true; fi
  if [[ -n "${TUNNEL_PID:-}" ]]; then kill "$TUNNEL_PID" >/dev/null 2>&1 || true; fi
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

echo "Starting Cloudflare Quick Tunnel to http://${HOST}:${PORT} ..."
echo "When cloudflared prints a https://*.trycloudflare.com URL, use:"
echo "https://<that-host>/sse/?session_id=${SESSION_ID}"
echo ""
cloudflared tunnel --url "http://${HOST}:${PORT}" 2>&1 | tee "$LOG_DIR/cloudflared.log" &
TUNNEL_PID=$!

echo "Keep this terminal open. Press Ctrl+C to stop."
wait "$MCP_PID"
