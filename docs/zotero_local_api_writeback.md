# Zotero 本地同步：默认改为 local-first

## 当前默认路径

1. `reviewflow-step10 sync-zotero --mode local-api`
2. 生成 `zotero_update_plan.json`、`*_preview.html`、`*_report.csv`
3. 生成 `*_local_apply.js`
4. 在 Zotero 7 中打开 `Tools → Developer → Run JavaScript`
5. 运行 `*_local_apply.js`，由 Zotero 本地 JavaScript API 完成标签 / 笔记写回

## 备用路径

如果你仍更习惯插件导入，继续使用 ReviewFlow Zotero Connector 即可。

## 为什么不默认直接用 Local HTTP API 写

因为公开资料里，Zotero 7 的本地 HTTP API 仍主要定位为 read-only。项目因此改为：

- Local HTTP API：读取 / 检查 / 检索
- Local JavaScript API：本地写入
- Plugin：备用写入入口
