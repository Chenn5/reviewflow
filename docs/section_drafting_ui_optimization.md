# 06 之后的 UI 结构：章节初稿写作

本次 UI 优化的原则是：

```text
01–06 = 整体文献库准备
07-09 = 具体 section 初稿写作
10 = 全文语言与逻辑精修、全文事实核查
11 = 配图策略、素材与版权
12 = 摘要写作
13 = 引用排版与投稿准备（引言和结论与展望作为 07-09 的特殊 section 处理）
```

因此左侧工作流不再把 07、08、09 拆成三个主步骤，而是归并为：

```text
07-09. 章节初稿写作 section_drafting
```

用户进入该页面后，先选择一个具体 section，例如 `2.1`，再在这个 section 内部完成三个子阶段：

| UI 子阶段 | guidance 对应目的 | 本地输出 |
|---|---|---|
| A 文献分析 | 逐篇分析本节 seed 文献，判断可支撑论点、证据类型、摘要/全文是否足够 | `03_outputs/07_section_literature_analysis.md` |
| B 段落大纲 | 按论点聚类，形成段落级大纲，登记证据缺口 | `03_outputs/08_paragraph_outline.md`, `05_audit/evidence_gap_register.csv` |
| C 逐段初稿 | 每段先查证据，再写作，最后合并 section 初稿 | `03_outputs/09_paragraphs/Pxx.md`, `03_outputs/09_section_draft.md` |

文件名保留 07/08/09，是为了兼容原 guidance、旧测试和已有用户习惯；UI 和文档则把它们展示为当前 section 内部的 A/B/C 子阶段。

Research MCP 暴露 `stage4_*` 文件工具后，本地 AI 和远程 AI 都可以在白名单范围内写回 MCP 所绑定的这些 A/B/C 输出、单段落草稿和审计记录，不再必须让用户下载或复制 Markdown 文件。remote_mcp 路线不得在 AI 客户端写项目副本；local_mcp 路线仍通过本地 `stage4_*` 白名单工具；local_directory 路线则只允许直接编辑真实 workspace 的白名单文件并刷新进度。没有 MCP/目录权限时，只能把待写内容返回给用户或线上输出包。

## 线上 AI 无 MCP 往返包

UI 现在支持在当前 section 工作区中生成线上输入包，并把线上 AI 返回的输出包合并回本地。线上 AI 推荐承担 A 文献分析和 B 段落大纲；C 逐段最终写作默认交给本地 AI，因为 C 通常需要 PDF/全文和 Zotero 证据闭环。线上新增文献用 `[ONLINE_SUPP:*]` 标记，合并后由本地 AI/MCP 在 Step 8 检索同步到 Zotero，并写入 `AI章节分类记录`；Step 8 只闭合证据，不写 C 正文。Step 9 才写 C 逐段初稿。待本地处理事项集中在 `05_audit/online_todo_register.csv` 和 `05_audit/LOCAL_AI_TODO.md`。ScienceDirect/Elsevier 全文必须先走 MCP/API，失败后才允许浏览器或人工补充。

## Step 10：全文语言逻辑精修与全文事实核查

新的推荐主线是在标题、引言、正文和结论都已有初稿后，先做全文级语言与逻辑精修，再基于语言精修完成稿做全文逐句事实核查：

```bash
reviewflow-step10 make-language-logic-workspace --stage4-root runs/stage4_sections --title "Your manuscript title"
reviewflow-step10 language-logic-make-online-pack --stage4-root runs/stage4_sections --title "Your manuscript title"
reviewflow-step10 language-logic-merge-online-output --workspace runs/stage5_manuscript_language_logic --input <online-returned.zip>
reviewflow-step10 make-factcheck-workspace --language-workspace runs/stage5_manuscript_language_logic
reviewflow-step10 factcheck-merge-output --workspace runs/stage5_manuscript_factcheck --input <local-ai-returned.zip-or-folder>
```

GUI 也已接入同一流程：Python Tk Step10 页面只保留 `0 全文语言逻辑` 和 `1 全文事实核查` tabs；macOS 原生 app 的 Step10 页面只保留“全文语言与逻辑精修”和“全文事实核查”面板。两端都可选择 Stage4 sections 根目录、全文语言逻辑工作区、标题、目标期刊/范文，并执行“生成全文工作区 / 复制全文精修提示词 / 生成线上精修包 / 合并线上返回包 / 生成事实核查工作区 / 复制事实核查提示词 / 合并核查输出包 / 刷新进度”。

语言逻辑步骤输出 `merged_manuscript_raw.md`、`manuscript_language_polished.md`、`language_logic_revision_report.md`、`language_logic_issue_register.csv` 和 `meaning_change_risk_register.csv`。它检查段落流、论证链、重复/矛盾、句子通顺度、术语一致性和学术英文自然度；不做正式事实核查，不新增事实。事实核查步骤把 `manuscript_language_polished.md` 作为唯一待核查正文，生成 `sentence_inventory.csv`、`factcheck_plan.csv`、`sentence_evidence_audit.csv`、`manuscript_factchecked.md`、`FACTCHECK_SUMMARY.md`、`claim_issue_register.csv` 和 `fulltext_followup_register.csv`。

## Python Tk GUI

左侧只显示一个主入口：

```text
07-09. 章节初稿写作 section_drafting
```

内部页签调整为：

```text
1 选择章节/生成工作区
2 本节写作流程
3 本节进度/审查
```

这三个页签覆盖普通用户从生成工作区到复制提示词、保存输出、查看审计留痕的完整写作过程。

“本节进度/审查”页签现在直接内嵌 `05_audit/evidence_closure_todo_register.csv`，而不是只提供打开 CSV 的按钮。待办表支持只看未完成、打开源表、复制单条待办给本地 AI、人工补 PDF 登记、人工登记文献已同步 Zotero。刷新进度后，本地 AI、人工、watcher 三条路径完成的任务都会在同一张表里核销。

复制 Step 8 闭环提示词和“复制单条待办给本地 AI”都会把 `task_type` 执行手册一并复制给本地 AI：补文献任务走 Zotero/Scopus/ScienceDirect 查重和 `stage4_accept_supplement_for_draft`，研究型核验任务更新 `publication_type/study_type` 或降级/拒绝，全文任务按 Zotero → DOI resolver/Unpaywall/Crossref/direct candidates → ScienceDirect 专用 MCP/API/direct/queue（对 Elsevier/10.1016 必须优先）→ browser/institutional fallback → 人工补 PDF 路线处理，证据缺口任务更新 `evidence_gap_register`，online todo 必须等其真实补文献/全文动作完成后才核销。AI 不能直接编辑总待办表。

## macOS 原生 GUI

macOS 侧边栏同样只保留 `07-09 章节初稿写作 section_drafting`。内部分段选择为：

```text
选择章节/生成工作区
本节写作流程
本节进度/审查
日志
```

## 为什么隐藏兼容工具

无 MCP 或线上 AI 无法访问 Zotero 时，仍可以退回旧的 section_material_pack 上传包流程；旧的 section 级 Step10 CLI 也暂时保留作历史 workspace 兼容和调试用途。它们不再出现在普通写作 UI 中，避免用户误把“旧材料包 / section 级核查路线”当成当前主流程的必经步骤。

### Step 8 copied prompt readability update — 2026-05-05

“复制 Step 8 本地证据闭环提示词”和“复制选中待办给本地 AI”现在都使用更短的执行型说明：本地 AI 先选择 remote_mcp、local_mcp 或 local_directory 并核对 workspace，再以 `evidence_closure_todo_register.csv` 作为主任务清单；按阻塞优先级处理；每种 `task_type` 保留必要动作、MCP 工具或本地目录等价操作和完成标准；最后必须刷新进度并根据 `evidence_closure` 汇报剩余本地 AI / watcher / 人工任务。

### Step 8 evidence TODO execution hardening — 2026-05-05

UI 复制的 Step 8 总提示词和单条待办提示词现在都补齐了执行边界：本地 AI 会识别人工补 PDF 后的 `manual_pdf_attached_needs_ai_read` / `local_ai_read_required`，不会把“PDF 已补”直接当成全文已读；会把 `failed_needs_manual_supply` 保留为人工待办，除非用户已经登记了新的 PDF、Zotero key 或当前 MCP/本地目录可读路径；会先查 `related_plan_id` 的 watcher/library-ops 状态，再决定是否执行 plan。报告写入顺序改成先刷新、基于刷新后状态写 Step 8 报告、再刷新，保证“本节进度/审查”看到的是最新核销结果。
