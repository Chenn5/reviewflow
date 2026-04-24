# Zotero MCP 公网访问方案：让线上 ChatGPT / Deep Research 使用本地 Zotero 7

> 结论：可以公网访问，但不建议把 `zotero-mcp` 长期开成无认证公网服务。本项目采用“本地优先 + 临时公网隧道 + 生产级 OAuth 网关预留”的分层方案。

## 一、适用场景

你希望线上 ChatGPT / Deep Research 能读取本机 Zotero 7 文献库时，需要把本机运行的 MCP Server 暴露成一个公网 HTTPS URL。

典型链路：

```text
Zotero 7 本地软件
  ↓ Local API
zotero-mcp server，本机运行
  ↓ SSE / streamable-http
ngrok / Cloudflare Tunnel / 生产级反向代理
  ↓ HTTPS 公网 URL
ChatGPT / Deep Research / OpenAI API Remote MCP
```

## 二、推荐等级

### 方案 A：临时公网隧道，推荐用于个人测试

适合：你在写综述时临时打开几个小时，让线上 GPT 查询本机 Zotero。

优点：配置快，不需要 VPS，不需要域名。

缺点：公网 URL 每次可能变化；默认无认证；必须人工开启和关闭。

默认命令：

```bash
./scripts/start_zotero_mcp_ngrok_for_chatgpt.sh
```

或：

```bash
./scripts/start_zotero_mcp_cloudflare_quick_tunnel.sh
```

### 方案 B：远程 Web API MCP，适合长期公网访问

适合：你愿意把 Zotero 同步到云端，并用 Zotero Web API Key 读取库。

链路：

```text
ChatGPT
  ↓ HTTPS Remote MCP
VPS / 云服务器上运行 zotero-mcp
  ↓ Zotero Web API
Zotero 云端库
```

优点：不需要本机 Zotero 一直开着；适合团队和长期使用。

缺点：不完全是“本地 Zotero”；需要 Zotero API Key；如果要写入，应使用最小权限。

### 方案 C：生产级 ReviewFlow MCP Gateway，后续开发目标

适合：团队/机构场景，需要稳定、可审计、可控权限。

要求：

```text
- OAuth / Dynamic Client Registration
- HTTPS
- 只读工具默认开启
- 写入工具默认关闭
- 所有 tool call 日志审计
- 大文件/PDF 访问限制
- allowlist 限制工具列表
- 支持一键撤销 token
```

本项目暂不把 `zotero-mcp` 裸露公网作为生产方案。

## 三、ChatGPT Developer Mode 临时接入

### 1. Zotero 7 准备

打开 Zotero 7：

```text
Zotero → Settings / Preferences → Advanced → API
勾选 Enable Local API / Allow other applications on this computer to communicate with Zotero
```

保持 Zotero 运行。

### 2. 安装 zotero-mcp

```bash
./scripts/setup_zotero_mcp_local.sh
```

### 3. 启动 ngrok 隧道

```bash
./scripts/start_zotero_mcp_ngrok_for_chatgpt.sh
```

脚本会输出类似：

```text
ChatGPT MCP URL:
https://xxxxx.ngrok-free.app/sse/?session_id=xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx
```

### 4. ChatGPT 中创建连接器

在 ChatGPT：

```text
Settings → Connectors / Apps → Developer Mode → Create
```

填写：

```text
Name: Zotero MCP
Description: Search and retrieve documents from my Zotero 7 local library.
MCP Server URL: 粘贴脚本输出的 URL
Authentication: No authentication
```

为了安全，建议在工具列表中关闭所有写入/编辑类工具，只保留搜索、读取、标签列表、全文读取等只读工具。

## 四、Cloudflare Quick Tunnel 临时接入

如果你不想用 ngrok，可以使用：

```bash
./scripts/start_zotero_mcp_cloudflare_quick_tunnel.sh
```

脚本会运行：

```bash
cloudflared tunnel --url http://127.0.0.1:8000
```

终端中会出现一个 `trycloudflare.com` 公网地址。把它拼成：

```text
https://你的地址.trycloudflare.com/sse/?session_id=UUIDv4
```

## 五、安全边界

必须避免：

```text
- 不要把 zotero-mcp 直接绑定到 0.0.0.0 后再做端口映射长期暴露
- 不要把本机 23119 Zotero Local API 暴露公网
- 不要使用含写权限的 Zotero Web API Key 做公开服务
- 不要把固定 ngrok URL 发给不可信的人
- 不要在公开 MCP 中开启批量写入、删除、合并、collection 管理等工具
```

推荐：

```text
- 临时使用，用完 Ctrl+C 关闭
- 默认只读
- 如果 ChatGPT 工具列表中出现 edit / update / create / delete / merge 类工具，先关闭
- Step 06 批量写回仍走 ReviewFlow Zotero Connector 插件，不走公网 MCP
- 公网 MCP 只作为 AI 查询层
```

## 六、ReviewFlow 中的职责分工

```text
GPT Pro / Deep Research:
  - 判断章节分类
  - 综合文献
  - 生成写作指导

zotero-mcp:
  - 让 AI 查询 Zotero
  - 读 metadata / tags / notes / annotations / fulltext
  - 可选语义检索

ReviewFlow 本地程序:
  - 生成 promptpack
  - 合并 AI 输出
  - 校验 CSV
  - 生成 zotero_update_plan.json

ReviewFlow Zotero Connector 插件:
  - 本地写回标签、RE 编号和 AI 分类笔记
```

## 七、后续开发计划

ReviewFlow 后续会把公网 MCP 做成两层：

```text
临时层：ngrok / cloudflared 个人测试
生产层：ReviewFlow MCP Gateway + OAuth + tool allowlist + audit log
```

在生产层完成前，不建议把个人 Zotero 文献库作为长期、无认证公网 MCP 服务。
