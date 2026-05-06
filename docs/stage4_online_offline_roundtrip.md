# Stage4：线上 / 本地 AI 双轨章节写作

## 核心结论

Stage4 现在按 section 支持四条路线并行：

```text
路线 1：远程 MCP
  UI 生成 section workspace
  → AI 复制总控提示词
  → AI 调用远端 MCP 读取 Zotero / PDF / Scopus / ScienceDirect
  → 直接写回 A/B/C 输出、audit、Zotero queue
  → 刷新本节和整篇进度

路线 2：本地 MCP
  UI 生成 section workspace
  → 本地 AI 复制 LOCAL_MCP_EXECUTION_PROMPT
  → AI 通过本地 stage4_* MCP 白名单工具写回
  → Step 8 证据闭环后再 Step 9 C 初稿

路线 3：本地目录执行
  UI 生成 section workspace
  → 本地 AI 复制 LOCAL_DIRECTORY_EXECUTION_PROMPT
  → AI 直接编辑真实 workspace 白名单文件
  → reviewflow-step07 stage4-progress 刷新核销

路线 4：线上 AI 无 MCP 往返包
  UI 生成 section workspace
  → 一键生成线上输入包
  → 上传给线上 AI
  → 线上 AI 返回完整输出包
  → 本地合并到同一 section workspace
  → UI 刷新进度
  → 本地 AI/MCP 或本地目录执行处理全文、补文献入 Zotero、[ONLINE_SUPP] 归一化和 C 最终写作
```

两条路线最后都落到同一个目录：

```text
runs/stage4_sections/<section>/
```

因此线上或本地完成的 A/B/C、证据缺口、补文献、全文请求和 Zotero 同步计划都能汇总到同一个 `stage4_progress.json` 和 `stage4_sections_index.csv`。

## 推荐分工

推荐默认采用：

```text
线上 AI：A 文献分析 + B 段落大纲 + C0 写作骨架/待办
本地 AI：证据闭环 + PDF/全文 + Zotero 同步 + C 最终逐段初稿，可走 remote_mcp、local_mcp 或 local_directory
```

理由：

- A 文献分析通常基于摘要、Step06 分类、标题和已有 notes 即可完成，补全文概率较低。
- B 段落大纲主要是论点聚类和叙事设计，补全文概率也较低。
- C 逐段初稿最容易涉及具体机制、性能数据、材料体系、实验条件、争议细节。若没有 PDF/全文，很容易写出“看似正确但无法溯源”的句子，所以默认由本地 AI 在 Zotero/PDF/MCP 支撑下完成。

例外情况：如果线上输入包已经包含该段所有必要 PDF 片段或全文摘录，或该段只使用摘要级事实，线上 AI 可以先写 C 草稿；本地仍要做引用归一化和 Zotero 闭环。

## 线上引用规范

线上 AI 可以根据自身可访问数据库补充文献，但必须遵守：

```text
本地 seed 文献：继续使用 [RE001]、[RE002] 等编号。
线上补充且有 DOI：[ONLINE_SUPP:10.xxxx/yyyy]
线上补充但无 DOI：[ONLINE_SUPP:NO_DOI:短标题]
```

线上 AI 不得把 `[ONLINE_SUPP:*]` 伪装成 `[REXXX]`，也不得声称这些文献已经有 Zotero 标签或 `AI章节分类记录`。合并到本地后，本地 AI/MCP 会：

```text
检索候选 → 查重 → 决定 adopted / rejected / deferred
  → adopted 时调用 stage4_accept_supplement_for_draft
  → 自动生成 library-ops Zotero 同步 plan
  → 打标签：直接相关 / core 用 `#{section}`，间接相关 / context 用 `##{section}`，并可补 `stage4:{section}`、`AI补充`、`AI章节分类记录`
  → 写 AI章节分类记录 note
```


## 线上补充文献采用策略

线上 AI 补充文献采用 `local-library-first + research-article-prioritized controlled supplementation`：先基于本地 seed 文献做 A/B，只有发现明确缺口时才补少量 `[ONLINE_SUPP:*]`。补充文献应以研究型论文为主：original research article、methods paper、benchmark paper、dataset/resource paper、data descriptor 或高质量研究型 preprint。review/meta-analysis 只能作为背景或边界线索，默认不作为 core/direct evidence；perspective/editorial/comment/news/blog/company white paper/patent/book chapter/protocol-only/supplement-only 不应作为 core 直接证据。

每条线上补充文献必须写：

```text
publication_type
study_type
research_article_priority
non_research_justification  # 仅非研究型但仍建议采用时填写
```

线上 AI 补充的文献分三类处理：

```text
core_direct_adopt：直接支撑本节核心论点或某段 core_claim，本轮确定采用。
supporting_or_context_adopt：用于背景、对比、边界或次级支撑，本轮可采用。
candidate_deferred：可能相关但证据不足、重复或暂不采用。
```

只要线上 AI 判断“采用”，必须同时进入：

```text
03_outputs/07_section_literature_analysis.md 的 Online supplemental literature 表
05_audit/supplement_candidate_register.csv
05_audit/online_todo_register.csv
```

如果是 `core_direct_adopt`，或者 `core_relevance=core`、`directness=direct`、`fulltext_requirement=required_before_step9`、`blocking_level=blocks_step9`，还必须进入：

```text
05_audit/fulltext_request_register.csv
priority=blocking
blocking_level=blocks_step9
must_fetch_before_step9=yes
```

合并线上输出包时，系统会做一次 post-merge guard 审计：如果线上 AI 漏把采用文献写回 A 分析，系统会自动在 `07_section_literature_analysis.md` 追加 “Post-merge online supplement guard”；如果 core/direct 采用文献漏建全文请求，系统会自动补 `fulltext_request_register.csv` 和 `LOCAL_AI_TODO.md`。这不是把文献当作已验证证据，而是保证 Step 8 一定能看到并处理这些缺口。

ScienceDirect / Elsevier 全文策略固定为：

```text
先查 Zotero 既有附件
→ MCP/API 或 library-ops direct resolver（sciencedirect_fulltext_by_doi / Elsevier direct candidate）
→ 浏览器/机构登录 fallback
→ failed_needs_manual_supply，并在 UI 进度中显示人工补充说明
```

不要把浏览器作为 ScienceDirect 的第一选择。

## Step 8 / Step 9 边界

Step 8 是“本地证据闭环”，只做证据建设，不写 C 正式段落：

```text
处理 [ONLINE_SUPP]
补文献入 Zotero（远程或本地，以当前路线为准）
下载/读取全文并挂 Zotero
补章节标签和 AI章节分类记录
归一化引用准备
更新 audit registers / LOCAL_AI_TODO / STEP8_EVIDENCE_RESOLUTION_REPORT.md
刷新本节进度
```

Step 9 才写：

```text
03_outputs/09_paragraphs/Pxx.md
03_outputs/09_section_draft.md
03_outputs/09_section_completion_report.md
```

如果 Step 8 自动拿不到 required/core/direct 全文，必须把对应行标成 `failed_needs_manual_supply`，并写明：用户应在当前项目 Zotero 对应条目手动添加 PDF，或把 PDF 放到当前 MCP/本地目录可读位置后重跑 Step 8；remote_mcp 模式不要放到 AI 客户端的影子副本。

## 线上待办文件

线上输出包可以写入：

```text
05_audit/online_todo_register.csv
05_audit/LOCAL_AI_TODO.md
```

`online_todo_register.csv` 建议列：

```text
todo_id,paragraph_id,todo_type,target_ref_or_doi,title,reason,required_local_tool,blocking_level,status
```

常见 `todo_type`：

```text
online_supp_sync      # 线上补文献待本地检索、入库、打标签
fulltext_fetch        # 需要本地下载/读取 PDF 或全文
citation_normalize    # [ONLINE_SUPP] 待转为 [RE]/[SUPP:DOI]
paragraph_rewrite     # 证据补齐后本地重写段落
```

常见 `status`：

```text
needs_local_mcp_sync
online_todo_need_local_fulltext
open
resolved
rejected
deferred
```

UI 刷新进度后，会把这些事项计入“线上待本地处理”，并汇入新的总表：

```text
05_audit/evidence_closure_todo_register.csv
```

该表是 Step 8 的 canonical 证据闭环待办表，由 `evidence_gap_register.csv`、`supplement_candidate_register.csv`、`fulltext_request_register.csv`、`online_todo_register.csv` 和 Zotero writeback plans 自动汇总。三条路径都可以关闭同一类待办：

```text
本地 AI/MCP：检索、去重、读取全文、调用 stage4_mark_fulltext_used / stage4_upsert_audit_row。
本地目录执行：直接更新真实 workspace 的 source registers / Step 8 报告，再运行 stage4-progress 刷新。
人工：把 PDF 补到当前项目 Zotero，或手动同步补文献并登记。
watcher：自动执行 library-ops plan，完成后刷新本节进度自动核销。
```

`evidence_closure_todo_register.csv` 现在还带 UI 动作列：

```text
ui_primary_action
ui_manual_pdf_enabled
ui_manual_supp_sync_enabled
ui_copy_ai_enabled
```

因此“本节进度/审查”页签可以直接把这张表渲染出来：选中全文任务可点“人工补PDF并登记”；选中补文献/Zotero 同步任务可点“登记文献已同步Zotero”；任意任务可复制给本地 AI 或打开源表。完成后必须刷新本节进度；刷新时系统会根据 source registers、人工登记和 watcher 状态重建并核销 `evidence_closure_todo_register.csv`。

复制 Step 8 闭环提示词或复制单条待办给本地 AI 时，提示词会内置 `task_type` 操作手册：每类任务先读哪些文件、用哪些 MCP 工具或本地目录等价操作、何时算完成、何时只能进入人工/watcher pending。尤其要注意，总待办表是自动合成视图，AI 不应直接修改它；`fulltext_fetch_or_read` 必须先查 Zotero，再用 `resolve_fulltext_path` 检查 DOI resolver、Unpaywall、Crossref links、direct candidates、browser landing 和 plan；ScienceDirect/Elsevier 仍必须 API/direct/queue 优先。该任务只有在本地 AI 实际读取正文 PDF/fulltext 并调用 `stage4_mark_fulltext_used` 或在 local_directory 路线写入等价的已读 source register 状态后才算关闭；`supplement_zotero_sync_or_decision` 只有在文献已同步/人工同步并带章节标签和 `AI章节分类记录` 后才算证据闭环完成。

## CLI 使用

生成 section workspace：

```bash
reviewflow-step07 make-stage4-workspace \
  --outline inputs/outline.md \
  --library inputs/library_tagged.xlsx \
  --classification runs/section_classification/step06_ai_classification_merged.csv \
  --section 2.1 \
  --outdir runs/stage4_sections \
  --writing-language English \
  --min-paragraph-refs 4
```

生成线上输入包，推荐先做 A/B：

```bash
reviewflow-step07 stage4-make-online-pack \
  --workspace runs/stage4_sections/2.1 \
  --phase AB
```

输出示例：

```text
runs/stage4_sections/2.1/07_online_roundtrip/ONLINE_INPUT_SECTION_2.1_AB_YYYYMMDD_HHMMSS.zip
```

上传这个 zip 给线上 AI。线上 AI 返回输出包后，合并：

```bash
reviewflow-step07 stage4-merge-online-output \
  --workspace runs/stage4_sections/2.1 \
  --input ~/Downloads/ONLINE_OUTPUT_SECTION_2.1_AB.zip
```

刷新进度：

```bash
reviewflow-step07 stage4-progress --workspace runs/stage4_sections/2.1
```

人工已经在远端 Zotero 同步某条线上补文献后，可登记并刷新核销：

```bash
reviewflow-step07 stage4-register-manual-supplement-sync \
  --workspace runs/stage4_sections/2.1 \
  --doi 10.xxxx/yyyy \
  --zotero-key ABC123 \
  --title "Paper title" \
  --paragraph-id P03 \
  --sync-note "已在远端 Zotero 加入条目、章节标签和 AI章节分类记录"
```

## UI 使用

在 `07-09 章节初稿写作 section_drafting` 中：

1. 生成当前章节工作区。
2. 本地 AI 路线：复制“总控提示词”，让本地 AI 调用 MCP 完成。
3. 线上 AI 路线：在“本节写作流程”中选择 phase，点击“生成线上输入包”。
4. 上传 zip 给线上 AI，让它按 `ONLINE_ROUNDTRIP_PROMPT` 返回输出包。
5. 点击“合并线上输出包”。
6. 刷新本节进度，优先查看 `证据闭环待办表`。该表已汇总本地 AI 待处理、人工可补充、watcher 自动同步待完成。必要时再查看源表：`证据缺口`、`补文献记录`、`全文请求记录`、`线上待本地处理`、`本地AI待办`。
7. 让本地 AI 用 `LOCAL_EVIDENCE_RESOLVER_PROMPT` 完成证据闭环；人工补全文/补文献和 watcher 自动同步完成后，也通过刷新进度核销同一张总表。
8. `evidence_closure.status=evidence_closed` 后，再进入 C 最终逐段写作。

## 何时把 C 交给线上 AI

默认不建议线上 AI 直接完成最终 C。可以交给线上 AI 的情况：

```text
1. B 已经稳定；
2. 每段需要的 seed 文献明确；
3. 每段的 PDF/全文片段已经通过本地打包提供；
4. 线上 AI 被要求只基于上传材料写作；
5. 输出仍要回本地做引用归一化和 Zotero 审计。
```

否则建议：

```text
线上 AI 产出 C0 段落写作 brief
→ 本地 AI 下载/读取全文
→ 本地 AI 写 P01/P02/...
→ 合并 09_section_draft.md
```
