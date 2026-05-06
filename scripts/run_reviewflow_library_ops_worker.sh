#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT_DIR"

QUEUE_ROOT="${REVIEWFLOW_PLAN_QUEUE_DIR:-runs/library_ops_queue}"
LIMIT="${REVIEWFLOW_LIBRARY_OPS_LIMIT:-10}"
AUTO_APPLY="${REVIEWFLOW_LIBRARY_OPS_AUTO_APPLY:-1}"

if [ -d ".venv" ]; then
  # shellcheck disable=SC1091
  source .venv/bin/activate
fi

export PYTHONPATH="${ROOT_DIR}/src:${PYTHONPATH:-}"
PYTHON_BIN="${ROOT_DIR}/reviewflow-python/bin/python3"
if [ ! -x "$PYTHON_BIN" ]; then
  PYTHON_BIN="python"
fi

cmd=("$PYTHON_BIN" -m reviewflow.library_ops.cli execute-pending --queue-root "$QUEUE_ROOT" --limit "$LIMIT")

case "$(printf '%s' "$AUTO_APPLY" | tr '[:upper:]' '[:lower:]')" in
  1|true|yes|y|on)
    cmd+=(--auto-apply-zotero)
    ;;
esac

exec "${cmd[@]}" "$@"
