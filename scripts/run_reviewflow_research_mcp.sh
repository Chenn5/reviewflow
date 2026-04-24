#!/usr/bin/env bash
set -euo pipefail
PORT="${REVIEWFLOW_MCP_PORT:-8020}"
HOST="${REVIEWFLOW_MCP_HOST:-127.0.0.1}"
PROFILE="${REVIEWFLOW_MCP_PROFILE:-local}"
TRANSPORT="${REVIEWFLOW_MCP_TRANSPORT:-sse}"
reviewflow-research-mcp --profile "$PROFILE" --transport "$TRANSPORT" --host "$HOST" --port "$PORT"
