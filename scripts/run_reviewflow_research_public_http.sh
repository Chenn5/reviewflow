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
export REVIEWFLOW_MCP_PROFILE="${REVIEWFLOW_MCP_PROFILE:-public}"
export REVIEWFLOW_MCP_HOST="${REVIEWFLOW_MCP_HOST:-10.77.0.2}"
export REVIEWFLOW_MCP_PORT="${REVIEWFLOW_MCP_PORT:-8021}"
export REVIEWFLOW_MCP_TRANSPORT="${REVIEWFLOW_MCP_TRANSPORT:-streamable-http}"
echo "Starting ReviewFlow Research MCP. Stage4 root: ${REVIEWFLOW_STAGE4_ROOT}. Set REVIEWFLOW_STAGE4_WRITE_TOKEN to require a token for stage4 write tools."
reviewflow-research-mcp --profile "$REVIEWFLOW_MCP_PROFILE" --transport "$REVIEWFLOW_MCP_TRANSPORT" --host "$REVIEWFLOW_MCP_HOST" --port "$REVIEWFLOW_MCP_PORT"
