# Zotero MCP 公网访问与线上 ChatGPT 接入

## 结论

可以公网访问。线上 ChatGPT 不能直接访问你电脑上的 `localhost` 或 `stdio` MCP，因此需要把本地 MCP Server 通过 HTTPS 暴露成远程 MCP endpoint。

ReviewFlow 支持两种模式：

```text
模式 A：ReviewFlow read-only gateway，推荐
  只暴露 search / fetch / recent，不提供写入、删除、移动 Zotero 条目的工具。

模式 B：直接复用 54yyyu/zotero-mcp
  功能更完整，但公网暴露风险更高，只建议短时间测试。
```

## 准备 Zotero 7

在 Zotero 7 中开启本地 API / 本机通信：

```text
Zotero → Settings / Preferences → Advanced → API
Enable Local API / Allow other applications on this computer to communicate with Zotero
```

测试：

```bash
reviewflow-step10 test-local-zotero --out runs/zotero_local_api_status.json
```

## 推荐模式 A：ReviewFlow 只读 MCP 网关

安装可选依赖：

```bash
pip install -r requirements-mcp.txt
```

终端 1：启动只读 MCP Server。

```bash
./scripts/run_reviewflow_zotero_readonly_public_sse.sh
```

默认端口：

```text
http://localhost:8010/sse/
```

终端 2：打开公网 HTTPS 隧道。

```bash
./scripts/open_ngrok_tunnel.sh 8010
# 或
./scripts/open_cloudflare_tunnel.sh 8010
```

在 ChatGPT 中创建 Connector / App：

```text
Name: ReviewFlow Zotero Read-Only
Description: Search and retrieve papers, abstracts, tags, and notes from my local Zotero 7 library. Read-only.
Connector URL: https://<YOUR_TUNNEL_DOMAIN>/sse/
Authentication: No authentication  # 仅建议开发测试
```

可用工具：

```text
search(query, limit)
fetch(id)
recent(limit)
```

适合问：

```text
只使用 ReviewFlow Zotero Read-Only，搜索我 Zotero 中关于 all-solid-state batteries interface 的论文。
只使用 Zotero 工具，读取 Zotero key 为 ABC12345 的论文摘要和标签。
```

## 模式 B：直接复用 54yyyu/zotero-mcp

终端 1：启动 zotero-mcp。

```bash
./scripts/run_zotero_mcp_public_sse.sh
```

等价命令：

```bash
export ZOTERO_LOCAL=true
zotero-mcp serve --transport sse --host 0.0.0.0 --port 8000
```

终端 2：打开公网隧道。

```bash
./scripts/open_ngrok_tunnel.sh 8000
```

ChatGPT Connector URL 通常为：

```text
https://<YOUR_NGROK_DOMAIN>/sse/?session_id=<UUIDv4>
```

注意事项：

```text
1. /sse/ 后面的斜杠不要省略。
2. session_id 不等于认证，只是会话标识。
3. 连接后关闭所有 Edit / Write 类工具。
4. 只在需要时启动，用完关闭终端和隧道。
```

## 安全边界

不要直接把 Zotero Local API `23119` 端口暴露到公网。

不要长期暴露原始 zotero-mcp 全工具面到公网。

短期开发测试可以使用 ngrok / Cloudflare quick tunnel；长期生产建议：

```text
1. 使用 ReviewFlow read-only gateway。
2. 只暴露 search / fetch / recent。
3. 加 OAuth、Cloudflare Access 或反向代理认证。
4. 记录访问日志。
5. 所有写回仍走 step10_zotero_update_plan.json + Zotero 插件。
```

## 在本项目中的推荐分工

```text
线上 GPT / Deep Research：通过远程 MCP 查询 Zotero。
ReviewFlow 本地程序：生成 promptpack、合并 AI 输出、生成写回计划。
ReviewFlow Zotero Connector：在 Zotero 7 内部写回标签和笔记。
zotero-mcp：作为 AI 查询层，可复用，但不作为默认批量写回器。
```
