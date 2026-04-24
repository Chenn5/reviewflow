# Zotero 7 本地优先集成：Local API + ReviewFlow 插件 + zotero-mcp

本项目对 Zotero 7 用户采用 **Local-first** 架构：

```text
Zotero 7 本地桌面端
  ├─ Local HTTP API：读取 / 连通性测试 / 导出元数据
  ├─ ReviewFlow Zotero Connector：本地写回标签与子笔记
  ├─ 54yyyu/zotero-mcp：给 AI 助手查询 Zotero 文献库
  └─ Web API：可选云端写回兜底
```

## 为什么这样分工

Zotero 7 的本地 HTTP API 很适合本地读取，但不把它作为 Step 06 批量写标签的默认路径。ReviewFlow 的批量写回需要可审计、可预览、可重试，因此默认先生成 `zotero_update_plan.json`，再由运行在 Zotero 内部的插件执行本地写回。

## 54yyyu/zotero-mcp 是否复用

可以复用，但定位是 **AI 查询层**，不是 ReviewFlow 的默认批量写入器。

适合交给 zotero-mcp：AI 查询本地 Zotero 文献库、根据标题/标签/collection 搜索文献、读取元数据/笔记/注释/PDF 文本、做语义检索。

不建议默认交给 zotero-mcp：Step 06 的 100-600 篇文献批量写标签、大规模修改 tags/notes、删除/移动/合并条目。

## Zotero 7 准备

在 Zotero 7 中开启本地通信 / Local API：

```text
Zotero → Settings / Preferences → Advanced → API
勾选 Enable Local API / Allow other applications on this computer to communicate with Zotero
```

测试：

```bash
reviewflow-step06 test-local-zotero --out runs/zotero_local_api_status.json
```


## 找不到 “API” 设置时

Zotero 7 的不同系统/语言界面不一定把本地通信入口直接叫 “API”。请优先找：

```text
Settings / Preferences → Advanced
Allow other applications on this computer to communicate with Zotero
```

如果仍然找不到，可进入：

```text
Settings / Preferences → Advanced → Config Editor
```

确认：

```text
extensions.zotero.httpServer.enabled = true
extensions.zotero.httpServer.port = 23119
```

注意：ReviewFlow Zotero Connector 插件写回标签/笔记时不依赖 Local API；Local API 主要给 MCP 或 ReviewFlow 本地读取 Zotero 元数据用。

## 安装 MCP

```bash
./scripts/setup_zotero_mcp_local.sh
```

配置文件：

```text
configs/mcp/claude_desktop_zotero_local.json
configs/mcp/cherry_studio_zotero_local.json
```

## 安装 ReviewFlow Zotero Connector 插件

```bash
./scripts/build_reviewflow_zotero_connector.sh
```

Zotero 7 中安装 `dist/reviewflow-zotero-connector.xpi`。

## Step 06 写回流程

```bash
reviewflow-step06 sync-zotero \
  --mode local-api \
  --config config.yaml \
  --ai-table runs/section_classification/step06_ai_classification_merged.csv \
  --out runs/section_classification/zotero_update_plan.json
```

打开 `zotero_update_plan_preview.html` 检查，然后在 Zotero 7 中运行同目录生成的 `zotero_update_plan_local_apply.js`：

```text
Tools / 工具 → Developer → Run JavaScript
```

ReviewFlow Connector 插件仍可作为备用入口导入 `zotero_update_plan.json`。

## 备用方案：Run JavaScript

如果需要使用旧的插件导入脚本：

```text
Tools → Developer → Run JavaScript
```

复制 `zotero_plugin/run_js_fallback/reviewflow_import_plan_run_js.js`，修改 `PLAN_PATH` 后运行。

## 可选：让线上 ChatGPT / Deep Research 访问本地 Zotero MCP

如果需要让线上 GPT 使用本机 Zotero 7 文献库，请查看：

```text
docs/zotero_mcp_public_access.md
```

默认建议使用临时隧道：

```bash
./scripts/start_zotero_mcp_ngrok_for_chatgpt.sh
```

不要把 Zotero Local API 或无认证的 zotero-mcp 长期裸露在公网。
