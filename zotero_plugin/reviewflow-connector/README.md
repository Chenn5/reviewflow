# ReviewFlow Zotero Connector

适用：Zotero 7。

用途：导入 ReviewFlow 生成的 `zotero_update_plan.json`，在**本地 Zotero** 中批量写入：

- `RE001` 这类文献编号标签
- `#2.1` 这类主章节标签
- `##3.1` 这类间接章节标签
- `AI分类待复核`、`无关` 等辅助标签
- `AI章节分类记录` 子笔记

## 重要边界

本插件不是 MCP Server，也不会连接 ChatGPT。它只读取你手动选择的 `zotero_update_plan.json`，然后在 Zotero 内部写回标签和笔记。

因此：

- 不需要 Zotero Web API Key
- 不需要把 Zotero 暴露到公网
- 不直接修改 `zotero.sqlite`
- 不删除、移动、合并条目
- 写入前会先预览
- 写入后会在同目录生成 `*_zotero_plugin_report.json`

## 构建

在项目根目录运行：

```bash
./scripts/build_reviewflow_zotero_connector.sh
```

构建后得到：

```text
dist/reviewflow-zotero-connector.xpi
```

## 安装

在 Zotero 7 中：

```text
Tools / 工具 → Plugins / 插件
```

把 `dist/reviewflow-zotero-connector.xpi` 拖进去，或点击齿轮菜单选择：

```text
Install Add-on From File...
```

安装后重启 Zotero。

## 使用

```text
Tools / 工具 → ReviewFlow → 导入写回计划并预览…
```

选择 ReviewFlow 生成的：

```text
step10_zotero_update_plan.json
```

先看预览摘要，确认后写入。

## 如果菜单没有出现

可使用 fallback：

```text
Tools → Developer → Run JavaScript
```

复制：

```text
zotero_plugin/run_js_fallback/reviewflow_import_plan_run_js.js
```

将文件顶部的 `PLAN_PATH` 改成你的 `zotero_update_plan.json` 绝对路径，然后运行。

## 与 Zotero Local API 的关系

插件写回不依赖 Zotero Local API。Local API 只是给 ReviewFlow / MCP 读取本地文献库使用。
