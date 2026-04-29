"""Zotero integration layer for ReviewFlow.

Design principle for Zotero 7 users:
- Local HTTP API: read/test/export only.
- ReviewFlow Zotero Connector plugin: local write-back for tags and notes.
- Zotero Web API: optional cloud write-back fallback.
- zotero-mcp-server: AI/MCP query layer, not the default bulk writer.
"""

__all__ = ["index", "local_api", "update_plan"]
