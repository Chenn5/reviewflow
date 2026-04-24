# ReviewFlow 智能体接手启动提示词

你正在接手 ReviewFlow 项目。请先阅读 `reviewflow_project_handoff.md`，再查看项目包 `reviewflow_ai_review_project_bugfixes_autosync.zip`。

## 项目一句话

ReviewFlow 是一个 AI 辅助综述写作系统，核心边界是：

```text
AI 做分类、分析、写作判断和事实核查；
本地代码做文件交接、校验、同步、下载、MCP 编排；
人工做最终学术判断和授权确认。
```

## 当前最新包

```text
reviewflow_ai_review_project_bugfixes_autosync.zip
```

## 当前重点模块

```text
src/reviewflow/step10/        # 06 文献章节分类
src/reviewflow/step07/        # 07 章节材料包
src/reviewflow/elsevier/      # Scopus / ScienceDirect
src/reviewflow/fulltext/      # DOI fulltext resolver
src/reviewflow/library_ops/   # proposal queue / execute / Zotero bundle
src/reviewflow/mcp/           # Research MCP
src/reviewflow/zotero/        # Local API read / JS write / auto apply
src/reviewflow/gui/           # Python GUI
macos/ReviewFlowMac/          # SwiftUI GUI
```

## 不要做

```text
不要把 AI 分类改成本地算法分类。
不要直接写 zotero.sqlite。
不要把 Zotero Local API 23119 暴露到公网。
不要把公网 MCP 默认赋予真实写 Zotero 权限。
不要把 .env.local、Elsevier API key、Institutional Token、学校 cookies 打包或暴露。
不要默认把 ScienceDirect / 商业全文整篇发送给远程模型。
```

## 当前最优先任务

```text
1. 验证最新版 bugfix 包是否能正确下载 Elsevier main.pdf。
2. 验证 GUI / CLI 是否能自动挂 PDF 到 Zotero 条目 C5RKRJZR。
3. 验证 Zotero MCP 是否能读取该附件文本。
4. 验证远程 ChatGPT Connector 是否能调用 zotero_search / status。
```

## 当前测试命令

```bash
reviewflow-library-ops resolve-doi \
  --doi "10.1016/j.ensm.2024.103842" \
  --out runs/library_ops_queue/test_resolve_elsevier.json

reviewflow-library-ops propose-fulltext \
  --item-key C5RKRJZR \
  --doi "10.1016/j.ensm.2024.103842" \
  --publisher-hint elsevier \
  --target-tags "全文已补,候选补文献" \
  --queue-root runs/library_ops_queue

reviewflow-library-ops execute \
  --plan runs/library_ops_queue/plans/fulltext_fetch_*.json \
  --queue-root runs/library_ops_queue \
  --auto-apply-zotero
```

## 当前 MCP URL 规则

```text
transport=sse             -> /sse/
transport=streamable-http -> /mcp
```

远程示例：

```text
https://mcp.cayflower.top/sse/
https://mcp.cayflower.top/mcp
```

