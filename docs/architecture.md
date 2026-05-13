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

Step 10 / 事实核查与语言精修实现位于 `src/reviewflow/stage5`，但执行上拆成两段：本地 AI 负责事实核查，线上 AI 负责语言精修。通过 `reviewflow-step10` 兼容入口暴露：

1. `make-stage5-workspace`：在单个 Stage4 section 下创建 `10_factcheck_polish/`，生成本地 AI 可复制执行的事实核查提示词；
2. 本地 AI 写入 `section_fact_check.csv`、`FACT_CHECK_SUMMARY.md`、`claim_issue_register.csv` 和 `section_factchecked_for_polish.md`；
3. `stage5-make-online-pack`：基于本地事实核查结果生成 section 级线上语言精修输入包，结构与 07-09 的线上往返包一致；
4. `stage5-merge-online-output`：把线上 AI 返回的语言精修输出包合并回本地 `10_factcheck_polish/`；
5. `stage5-progress`：刷新 fact-check rows、claim issues、revision decisions 和 polished draft 状态。

Step 10 以 section/paragraph 为最小核查单位；整篇合并后只做术语、重复、前后逻辑和引用格式的一致性扫尾。
