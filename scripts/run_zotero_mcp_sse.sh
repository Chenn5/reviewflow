#!/usr/bin/env bash
set -euo pipefail
export ZOTERO_LOCAL="${ZOTERO_LOCAL:-true}"
zotero-mcp serve --transport sse --host 127.0.0.1 --port 8000
