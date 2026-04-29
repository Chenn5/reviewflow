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
if [ -f ".env.local" ]; then
  set -a
  # shellcheck disable=SC1091
  source ".env.local"
  set +a
fi

QUEUE_ROOT="${REVIEWFLOW_PLAN_QUEUE_DIR:-runs/library_ops_queue}"
LIMIT="${REVIEWFLOW_LIBRARY_OPS_LIMIT:-10}"
INTERVAL="${REVIEWFLOW_LIBRARY_OPS_INTERVAL:-5}"
TARGET_COLLECTION="${REVIEWFLOW_TARGET_COLLECTION:-${REVIEWFLOW_ZOTERO_COLLECTION:-}}"

if [ -d ".venv" ]; then
  # shellcheck disable=SC1091
  source .venv/bin/activate
fi

export PYTHONPATH="${ROOT_DIR}/src:${PYTHONPATH:-}"

cmd=(python -m reviewflow.library_ops.cli watch
  --queue-root "$QUEUE_ROOT"
  --limit "$LIMIT"
  --interval "$INTERVAL"
  --auto-apply-zotero
  --ignore-existing)

if [ -n "$TARGET_COLLECTION" ]; then
  cmd+=(--require-target-collection "$TARGET_COLLECTION")
else
  cmd+=(--allow-missing-target-collection)
fi

exec "${cmd[@]}" "$@"
