# 54yyyu/zotero-mcp 复用决策

结论：**复用，但不把它作为 ReviewFlow Step 10 的默认写回器。**

ReviewFlow 复用 `zotero-mcp-server` 作为 AI 查询层：

```text
AI Assistant / Claude / ChatGPT Developer Mode / Cherry Studio
        ↓ MCP
54yyyu/zotero-mcp
        ↓ Local API or Web API
Zotero 7 文献库
```

默认配置：

```json
{
  "mcpServers": {
    "zotero": {
      "command": "zotero-mcp",
      "env": { "ZOTERO_LOCAL": "true" }
    }
  }
}
```

Step 10 的批量写回使用 `zotero_update_plan.json + ReviewFlow Zotero Connector`，MCP 用于 AI 查询和后续 agent/codex skill 扩展。
