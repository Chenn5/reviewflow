# Zotero 7 里找不到“API”设置怎么办

Zotero 7 的界面在不同系统/语言包里不一定直接显示为“API”。你要找的不是 Zotero Web API Key，而是本机通信开关。

## 1. 本地读取 / MCP 需要的开关

常见位置之一：

```text
Zotero → Settings / Preferences → Advanced
```

勾选类似下面这一项：

```text
Allow other applications on this computer to communicate with Zotero
```

有些界面会把它放在：

```text
Advanced → API
Enable Local API
```

如果你找不到 “API” 字样，只要能找到 “Allow other applications...” 这句话即可。

## 2. 仍然找不到时：Config Editor 检查

在 Zotero 7：

```text
Settings / Preferences → Advanced → Config Editor
```

搜索并确认：

```text
extensions.zotero.httpServer.enabled = true
extensions.zotero.httpServer.port = 23119
```

部分版本还会有：

```text
extensions.zotero.httpServer.localAPI.enabled = true
```

## 3. 测试方式

不要直接用浏览器打开：

```text
http://localhost:23119/api/
```

因为浏览器可能显示 `Request not allowed`，这不一定代表坏了。

用项目命令测试：

```bash
reviewflow-step06 test-local-zotero --out runs/zotero_local_api_status.json
```

或者用 curl：

```bash
curl "http://localhost:23119/api/users/0/items?limit=5&sort=dateAdded"
```

## 4. 插件写回不需要这个设置

ReviewFlow Zotero Connector 插件运行在 Zotero 内部，写回标签/笔记时不依赖 Local API，也不需要 Web API Key。

所以如果你只是要把 `zotero_update_plan.json` 写回 Zotero：

```text
安装 ReviewFlow Zotero Connector.xpi
→ Tools / 工具 → ReviewFlow → 导入写回计划并预览
```

即可。
