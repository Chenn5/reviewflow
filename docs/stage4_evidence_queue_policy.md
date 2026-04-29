# Stage4 证据、全文、补文献与 Zotero 自动同步规则

阶段四的核心原则已经改为：**AI 在 A/B/C 工作过程中决定是否采用补充文献或全文证据**。用户不需要把每个补文献候选都手动确认一遍；只有 AI 标记为失败、重复、低置信度或 `human_review=required` 的条目才需要人工介入。

## 1. 谁决定是否采用

由正在写当前 section 的 AI 决定。

AI 的责任是：

```text
发现证据缺口
  → 检索候选
  → 读取摘要 / Zotero notes / PDF text / fulltext
  → 判断是否能支撑当前 paragraph 的 core_claim
  → 立即给出 adopted / rejected / deferred 结论
```

不能把“是否采用”作为常规任务丢给用户。用户后期只做抽查和审稿式复核。

## 2. 状态含义

| 状态 | 含义 | 当前初稿能否引用 |
|---|---|---|
| `proposed` / `pending` | 刚发现的候选或待办，还没有被 AI 判定采用 | 不能作为正文证据 |
| `queued_for_watcher` | 已创建 library-ops queue，等待本地 watcher 下载/入库/同步 | 不能因此自动引用全文信息；补充文献只有同时 `used_in_current_draft=yes` 才能作为本轮证据 |
| `fetched` / `available` | 已拿到摘要、PDF text、全文或可靠 metadata | 可以分析，但 AI 还要明确是否用于本轮 |
| `adopted_by_ai` / `accepted_for_draft` / `used_in_current_draft` | AI 已读取足够内容，并决定本轮采用 | 可以引用；若是补充文献，会自动进入 Zotero 同步队列 |
| `synced` / `applied` | Zotero 入库、标签、`AI章节分类记录` 已由 watcher/本地工具写回 | 完成闭环 |
| `rejected` / `duplicate` / `deferred` | AI 不采用、重复，或留到以后 | 不能作为本轮证据 |

核心规则：**proposed/pending 不是证据；AI 采用后才是本轮证据；采用的补充文献会自动排队同步回 Zotero。**

## 3. AI 采用补充文献时会发生什么

AI 应优先调用：

```text
stage4_accept_supplement_for_draft(...)
```

这个工具会一次性完成：

```text
1. 在 supplement_candidate_register.csv 中登记 adopted_by_ai / used_in_current_draft
2. 创建 runs/library_ops_queue/plans/ingest_candidate_*.json
3. 在 zotero_stage4_writeback_plan.jsonl 写入本 section 的同步账本
4. 自动附加标签：section、stage4:section、AI补充、AI章节分类记录
5. 自动生成 AI章节分类记录 note
6. 刷新本节进度
```

如果本地 watcher 已经启动：

```bash
reviewflow-library-ops watch \
  --queue-root runs/library_ops_queue \
  --auto-apply-zotero \
  --require-target-collection "APRreview" \
  --ignore-existing
```

那么这些被 AI 采用的补充文献会自动入库、打标签、写 note。用户不需要再手动确认。

## 4. AI 请求全文时会发生什么

AI 需要全文但还没读到时，应调用：

```text
stage4_request_fulltext_for_draft(ref_or_doi=<DOI>, ...)
```

如果 AI 只有 RE 编号或 ZoteroKey，应先读取 Zotero metadata 获得 DOI。该工具会创建：

```text
runs/library_ops_queue/plans/fulltext_fetch_*.json
```

并在：

```text
05_audit/fulltext_request_register.csv
```

中记录：

```text
status=queued_for_watcher
used_in_current_draft=no
```

注意：**全文排队下载不等于 AI 已经读取全文。**

只有当 AI 实际通过 Zotero PDF text、ScienceDirect fulltext 或其他 MCP 工具读到了足够内容，并调用：

```text
stage4_mark_fulltext_used(...)
```

该全文内容才可以支撑本轮 A/B/C。

## 5. UI 如何提示

点击“刷新本节进度”后，UI 会读取：

```text
stage4_progress.json
00_overview/STAGE4_PROGRESS.md
```

并显示类似：

```text
待处理：证据缺口 1；补文献AI未决/待查 0；补文献已采用同步中 2；全文请求/获取中 1；Zotero同步队列中 2。
```

含义：

- `补文献AI未决/待查`：AI 还没有最终 adopt/reject/defer，通常应让 AI 继续判断。
- `补文献已采用同步中`：AI 已经把这些文献用于本轮初稿，并创建了 Zotero 同步 queue。
- `全文请求/获取中`：AI 认为需要全文，但不代表全文细节已经可引用。
- `Zotero同步队列中`：library-ops watcher 会处理；失败时才需要人工看错误报告。

## 6. 本地 AI 与远程 AI

本地 AI 和远程 AI 的规则一样：都应该通过 MCP 工具做 adoption decision。

区别只在于：

```text
本地 AI + local MCP：可能直接读取 Zotero PDF、执行更多本地操作。
远程 AI + public MCP：也可以调用 stage4_accept_supplement_for_draft 创建本地 queue，但下载/写 Zotero 由本地 watcher 执行。
```

只要 watcher 打开，远程 AI 也可以做到：

```text
发现缺口 → 检索 → AI采用 → 创建 queue → watcher 自动同步 Zotero
```

## 7. 人工审查重点

人工审查不再逐条批准补文献，而是检查：

```text
1. AI 是否把 proposed 候选最终判定为 adopted/rejected/deferred。
2. 正文引用的补充文献是否都有 used_in_current_draft=yes。
3. 被采用的补充文献是否生成了 library_ops_plan_id。
4. watcher 是否处理成功；失败项再人工干预。
5. 全文请求是否真的被读取后才用于正文。
```
