#!/usr/bin/env bash
set -euo pipefail
PORT="${1:-${PORT:-8010}}"
if ! command -v ngrok >/dev/null 2>&1; then
  echo "ngrok not found. Install it first, for example: brew install ngrok/ngrok/ngrok" >&2
  exit 1
fi
cat <<TXT
Opening ngrok tunnel to localhost:${PORT}
Use the Forwarding HTTPS URL in ChatGPT.
For SSE transport, connector URL usually ends with: /sse/
For 54yyyu/zotero-mcp direct mode, docs recommend: /sse/?session_id=<UUIDv4>
TXT
ngrok http "$PORT"
