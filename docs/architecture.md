# AI综述项目总体架构

`AI_review_workflow_guidance.md` 是 ReviewFlow 后续开发的流程源文档。新增步骤时先参考该文件对应章节，再把其中的 AI 判断、机械处理和人工复核拆分到本架构的三类执行者中。项目初衷和长期边界另见 `docs/project_vision.md`。

## 设计原则

原流程不是“全自动写论文”，而是人机协作：

- AI 负责需要理解、综合、判断和写作的步骤；
- 本地程序负责稳定、重复、可审计的数据处理；
- 人负责选题、结构判断、事实复核、文字内化和最终学术责任。

## 模块分工

| 阶段 | 原流程动作 | GPT Pro / Deep Research | 本地代码 | 人工 |
|---|---|---|---|---|
| 检索式生成 | 生成 Scopus/WoS 检索式 | 生成/优化检索式 | 保存版本、记录检索式 | 判断主题颗粒度 |
| 文献导入 | Scopus/WoS → Zotero | 不负责 | 解析RIS/CSV、去重、导出元数据 | 检查漏检/误检 |
| 文献分级 | A/B/C/D相关性 | 分级、提取关键信息 | 分批、校验、合并 | 抽查D级 |
| 大纲生成 | 基于文献生成大纲 | 生成/优化大纲 | 准备输入、统计支撑数量 | 调整逻辑主线 |
| Step 06 分类 | 文献匹配章节 | 主章节/次章节/核心贡献 | 生成promptpack、验证输出、同步Zotero | 复核低置信度 |
| 章节写作 | 章节/段落初稿 | 分析、聚类、写作指导 | 按标签筛选文献、生成段落材料包 | 修改、事实核查 |
| 精修与核查 | 风格/事实/AIGC | 诊断、核查、给建议 | 管理核查表和版本 | 最终重写 |
| 引文排版 | Word/Zotero | 不负责 | RE占位符替换、CSL格式化 | 定稿确认 |

## 当前已实现

项目 Step 06 / section_classification 当前实现位于 `src/reviewflow/step10`。这个目录名保留历史兼容；用户可见流程统一称 Step 06：

1. `make-promptpack`：根据大纲和文献库生成 GPT Pro 分类任务包；
2. `merge-ai`：合并 GPT Pro 批次输出；
3. `validate-ai`：检查章节号、编号、ZoteroKey；
4. `sync-zotero`：将 AI 分类表写入 Zotero 标签和笔记。

Step 10+ / 全文语言逻辑精修和全文事实核查流程实现位于 `src/reviewflow/stage5`。当前推荐顺序是先做全文级语言与逻辑精修，再基于 `manuscript_language_polished.md` 做逐句事实核查；app/UI 只显示这条全文路线。

全文级语言与逻辑精修通过 `reviewflow-step10` 暴露：

1. `make-language-logic-workspace`：合并 Stage4 root 下已完成的标题、引言、正文和结论，生成 `merged_manuscript_raw.md`、source index、英文语言逻辑精修提示词和审计模板；
2. `language-logic-make-online-pack`：生成线上输入包，要求 AI 只检查段落流、论证链、重复/矛盾、句子通顺度、术语一致性和学术英文自然度；
3. `language-logic-merge-online-output`：合并 `manuscript_language_polished.md`、`language_logic_revision_report.md`、`language_logic_issue_register.csv` 和 `meaning_change_risk_register.csv`；
4. `language-logic-progress`：刷新全文语言逻辑精修进度，并检查精修稿是否仍含中文字符。

该步骤不做正式事实核查，不新增事实；所有可能改变科学含义或需要溯源确认的改写都进入 `meaning_change_risk_register.csv`，供后续逐句 fact-check 使用。

全文事实核查同样通过 `reviewflow-step10` 暴露：

1. `make-factcheck-workspace`：从语言逻辑工作区读取 `03_outputs/manuscript_language_polished.md`，生成 `stage5_manuscript_factcheck/`、逐句 `sentence_inventory.csv`、事实核查提示词和输出模板；
2. 本地 AI 在该工作区填充 `factcheck_plan.csv`、`sentence_evidence_audit.csv`、`manuscript_factchecked.md`、`FACTCHECK_SUMMARY.md`、`claim_issue_register.csv` 和 `fulltext_followup_register.csv`；
3. `factcheck-merge-output`：合并本地 AI 返回的事实核查包；
4. `factcheck-progress`：刷新逐句核查、问题 claim、全文需求和事实核查稿状态。

旧的 section 级事实核查/语言精修 CLI 仍暂时保留作历史 workspace 兼容和调试用途，但不再出现在 app/UI 主流程中。

正式事实核查仍应以 sentence/paragraph 为最小审计单位；全文语言逻辑精修产生的 risk register 用于决定后续核查优先级。
