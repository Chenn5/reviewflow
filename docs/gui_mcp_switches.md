# GUI MCP 开关

新版 GUI 增加了两个 Research MCP 开关区域：

- 本地 MCP：本机 GUI / Cursor / Claude Desktop / Codex 使用
- 远程 MCP：给 ChatGPT / 远程客户端使用

每个区域都可以填写 transport / host / port，远程区域额外记录 public URL。

GUI 当前会帮助你：

- 复制本地启动命令
- 复制远程启动命令
- 复制 ChatGPT Connector URL

默认建议：

- 本地：`127.0.0.1:8020`
- 远程：`10.77.0.2:8021`（通过 VPS HTTPS 入口对外）
