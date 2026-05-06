#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT_DIR"

if [ -f "$HOME/.reviewflow/.env.local" ]; then
  set -a
  # shellcheck disable=SC1090
  source "$HOME/.reviewflow/.env.local"
  set +a
fi

QUEUE_ROOT="${REVIEWFLOW_PLAN_QUEUE_DIR:-runs/library_ops_queue}"
LIMIT="${REVIEWFLOW_LIBRARY_OPS_LIMIT:-10}"
INTERVAL="${REVIEWFLOW_LIBRARY_OPS_INTERVAL:-5}"
TARGET_COLLECTION="${REVIEWFLOW_TARGET_COLLECTION:-${REVIEWFLOW_ZOTERO_COLLECTION:-}}"
IGNORE_EXISTING="${REVIEWFLOW_LIBRARY_OPS_IGNORE_EXISTING:-0}"

if [ -d ".venv" ]; then
  # shellcheck disable=SC1091
  source .venv/bin/activate
fi

export PYTHONPATH="${ROOT_DIR}/src:${PYTHONPATH:-}"

PYTHON_BIN="${ROOT_DIR}/reviewflow-python/bin/python3"
if [ ! -x "$PYTHON_BIN" ]; then
  PYTHON_BIN="python"
fi

cmd=("$PYTHON_BIN" -m reviewflow.library_ops.cli watch
  --queue-root "$QUEUE_ROOT"
  --limit "$LIMIT"
  --interval "$INTERVAL"
  --auto-apply-zotero)

case "$(printf '%s' "$IGNORE_EXISTING" | tr '[:upper:]' '[:lower:]')" in
  1|true|yes|y|on)
    cmd+=(--ignore-existing)
    ;;
esac

if [ -n "$TARGET_COLLECTION" ]; then
  cmd+=(--require-target-collection "$TARGET_COLLECTION")
else
  cmd+=(--allow-missing-target-collection)
fi

exec "${cmd[@]}" "$@"
