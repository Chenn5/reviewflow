#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT_DIR"

QUEUE_ROOT="${REVIEWFLOW_PLAN_QUEUE_DIR:-runs/library_ops_queue}"
LIMIT="${REVIEWFLOW_LIBRARY_OPS_LIMIT:-10}"

if [ -d ".venv" ]; then
  # shellcheck disable=SC1091
  source .venv/bin/activate
fi

export PYTHONPATH="${ROOT_DIR}/src:${PYTHONPATH:-}"
python -m reviewflow.library_ops.cli execute-pending --queue-root "$QUEUE_ROOT" --limit "$LIMIT" "$@"
