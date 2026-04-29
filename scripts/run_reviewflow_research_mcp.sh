#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"
if [ -f "$HOME/.reviewflow/.env.local" ]; then
  set -a
  # shellcheck disable=SC1090
  source "$HOME/.reviewflow/.env.local"
  set +a
fi
if [ -f ".env.local" ]; then
  set -a
  # shellcheck disable=SC1091
  source ".env.local"
  set +a
fi
export REVIEWFLOW_STAGE4_ROOT="${REVIEWFLOW_STAGE4_ROOT:-runs/stage4_sections}"
PORT="${REVIEWFLOW_MCP_PORT:-8020}"
HOST="${REVIEWFLOW_MCP_HOST:-127.0.0.1}"
PROFILE="${REVIEWFLOW_MCP_PROFILE:-local}"
TRANSPORT="${REVIEWFLOW_MCP_TRANSPORT:-sse}"
echo "Starting ReviewFlow Research MCP. Stage4 root: ${REVIEWFLOW_STAGE4_ROOT}. Set REVIEWFLOW_STAGE4_WRITE_TOKEN to require a token for stage4 write tools."
reviewflow-research-mcp --profile "$PROFILE" --transport "$TRANSPORT" --host "$HOST" --port "$PORT"
