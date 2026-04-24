# ChatGPT 线上连接 Zotero MCP 配置模板

## 推荐：ReviewFlow read-only gateway

先启动只读 MCP：

```bash
./scripts/run_reviewflow_zotero_readonly_public_sse.sh
```

再启动隧道：

```bash
./scripts/open_ngrok_tunnel.sh 8010
# 或
./scripts/open_cloudflare_tunnel.sh 8010
```

ChatGPT → Settings → Apps / Connectors → Create：

```text
Name: ReviewFlow Zotero Read-Only
Description: Search and retrieve papers, abstracts, tags, and notes from my local Zotero 7 library. Read-only. Use this when I ask about papers in Zotero.
Connector URL: https://<YOUR_TUNNEL_DOMAIN>/sse/
Authentication: No authentication  # 开发测试用；生产环境建议换 OAuth / Access 控制
```

暴露工具：

```text
search
fetch
recent
```

## 直接复用 54yyyu/zotero-mcp

先启动：

```bash
./scripts/run_zotero_mcp_public_sse.sh
```

再启动隧道：

```bash
./scripts/open_ngrok_tunnel.sh 8000
```

ChatGPT Connector URL：

```text
https://<YOUR_NGROK_DOMAIN>/sse/?session_id=<UUIDv4>
```

注意：这是原始 zotero-mcp 工具面，可能包含写入或编辑能力。只建议短时间测试。连接后请在 ChatGPT 工具列表里关闭所有 Edit / Write 类工具。

## OpenAI API / Prompt Builder 示例

```json
{
  "type": "mcp",
  "server_label": "zotero",
  "server_url": "https://<YOUR_TUNNEL_DOMAIN>/sse/",
  "allowed_tools": ["search", "fetch", "recent"],
  "require_approval": "never"
}
```
