#!/usr/bin/env bash
set -euo pipefail
cat <<'TXT'
ReviewFlow Zotero MCP local setup
This installs 54yyyu/zotero-mcp as an MCP query layer for Zotero 7 local mode.
Before running AI clients, keep Zotero 7 open and enable Local API / local communication.
TXT
if command -v uv >/dev/null 2>&1; then
  uv tool install zotero-mcp-server || uv tool upgrade zotero-mcp-server
elif command -v pipx >/dev/null 2>&1; then
  pipx install zotero-mcp-server || pipx upgrade zotero-mcp-server
else
  python3 -m pip install --upgrade zotero-mcp-server
fi
zotero-mcp version || true
cat <<'TXT'
Next:
1. In Zotero 7: Settings/Preferences → Advanced → API → enable local API/local communication.
2. Test: reviewflow-step10 test-local-zotero --out runs/zotero_local_api_status.json
3. Add configs/mcp/claude_desktop_zotero_local.json to your MCP client.
4. Restart your MCP client.
TXT
