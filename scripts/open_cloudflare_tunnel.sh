#!/usr/bin/env bash
set -euo pipefail
PORT="${1:-${PORT:-8010}}"
if ! command -v cloudflared >/dev/null 2>&1; then
  echo "cloudflared not found. Install it first, for example: brew install cloudflared" >&2
  exit 1
fi
cat <<TXT
Opening Cloudflare quick tunnel to localhost:${PORT}
Use the public HTTPS URL in ChatGPT.
For SSE transport, connector URL usually ends with: /sse/
TXT
cloudflared tunnel --url "http://localhost:${PORT}"
