from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class WorkflowStep:
    code: str
    title: str
    status: str
    purpose: str
    ai_role: str
    local_role: str
    human_role: str
    inputs: tuple[str, ...]
    outputs: tuple[str, ...]


WORKFLOW_STEPS: tuple[WorkflowStep, ...] = (
    WorkflowStep(
        code="01",
        title="检索策略生成",
        status="规划中",
        purpose="把宽泛研究想法转成可执行的 Scopus / WoS / CNKI 检索式。",
        ai_role="根据主题拆解概念、扩展同义词、生成数据库检索式。",
        local_role="保存检索式版本、记录数据库、时间范围、文献类型与检索日期。",
        human_role="判断主题颗粒度是否合适，选择最终检索式。",
        inputs=("研究主题 / 导师给定关键词", "目标数据库", "时间范围与文献类型要求"),
        outputs=("search_strategy_scopus.txt", "search_strategy_wos.txt", "search_strategy_log.yaml"),
    ),
    WorkflowStep(
        code="02",
        title="文献获取与 Zotero 入库",
        status="规划中",
        purpose="从数据库获取包含摘要的文献，并建立 Zotero 文献库。",
        ai_role="可辅助分析误检结果和优化检索式。",
        local_role="导入 RIS / BibTeX / CSV，标准化元数据，记录来源。",
        human_role="执行数据库检索，检查文献类型和摘要是否完整。",
        inputs=("search_strategy_scopus.txt", "search_strategy_wos.txt"),
        outputs=("raw_exports/*.ris", "raw_exports/*.csv", "Zotero 文献库"),
    ),
    WorkflowStep(
        code="03",
        title="领域分析与选题确定",
        status="规划中",
        purpose="从初步综述文献中分析热点、空白和可写方向。",
        ai_role="生成领域现状、研究挑战、潜在综述选题和工作量评估。",
        local_role="生成 AI 输入包，保存报告和选题版本。",
        human_role="结合导师意见和自身能力确定最终综述方向。",
        inputs=("Zotero 导出的综述文献 CSV/TXT", "研究者背景与偏好"),
        outputs=("field_analysis_report.md", "candidate_topics.md", "chosen_topic.md"),
    ),
    WorkflowStep(
        code="04",
        title="精准重检索与核心文献库",
        status="规划中",
        purpose="围绕最终选题构建 100-600 篇高相关核心文献库。",
        ai_role="生成矩阵式检索策略，分析误检文献并提出优化方向。",
        local_role="保存检索批次、合并导出、去重、生成核心文献清单。",
        human_role="控制查全率和查准率，决定是否扩展检索范围。",
        inputs=("chosen_topic.md", "matrix_search_prompts.md"),
        outputs=("core_library.xlsx", "core_library_dedup.csv", "Zotero 核心文献库"),
    ),
    WorkflowStep(
        code="05",
        title="文献分级与可执行大纲",
        status="规划中",
        purpose="把核心文献分级，并生成每个子章节有文献数量支撑的大纲。",
        ai_role="判断 A/B/C/D 相关性，提取关键发现，生成数据驱动大纲。",
        local_role="分批、合并 AI 输出、校验编号与文献数量。",
        human_role="调整大纲主线、合并或拆分支撑不足的章节。",
        inputs=("core_library.xlsx", "chosen_topic.md"),
        outputs=("library_tagged.xlsx", "outline.txt", "outline_check_report.csv"),
    ),
    WorkflowStep(
        code="06",
        title="章节文献分类 section_classification",
        status="已实现",
        purpose="让 AI 把每篇文献匹配到大纲 x.x 子章节，并同步为 Zotero 标签/笔记。",
        ai_role="GPT Pro 判断最直接相关章节、间接相关章节、核心贡献与应用点。",
        local_role="生成单次上传包、导入/合并/校验 AI 表格、在 UI 内通过 Web API 一键同步回 Zotero；本地写回包和插件仅作备用。",
        human_role="复核低置信度、D 级、跨章节争议文献。",
        inputs=("outline.txt / outline.md", "library_tagged.xlsx / csv", "GPT Pro 单次上传结果 STEP06_FULL_RESULT.csv", "config.yaml 可选"),
        outputs=("upload_to_gpt/STEP06_FULL_UPLOAD_TO_GPT_PRO.md", "outputs/STEP06_FULL_RESULT.csv", "step06_ai_classification_merged.csv", "zotero_plan/zotero_web_api_sync_report.csv", "zotero_plan/zotero_update_plan.json（备用）", "Zotero #x.x / ##x.x 标签与笔记"),
    ),
    WorkflowStep(
        code="07-09",
        title="章节初稿写作 section_drafting",
        status="已实现",
        purpose="06 之前完成整体文献库准备；从这里开始按线上/本地 AI 协作主线写具体 section：生成工作区、线上 A/B/C0、合并输出、本地证据闭环、本地 C 逐段初稿、刷新进度与人工审查。引言作为特殊 section 在这里处理。",
        ai_role="线上 AI 默认处理输入包并返回 A 文献分析、B 段落大纲和 C0 待办；本地 AI 执行时先选 remote_mcp、local_mcp 或 local_directory。随后 Step 8 只处理 [ONLINE_SUPP]、补文献入 Zotero、下载/读取全文、补标签和 AI章节分类记录、归一化引用准备；Step 9 才完成 C 逐段初稿。",
        local_role="生成 section workspace、online input/output package、线上/本地提示词、seed 文献清单、outputs/audit/Zotero 写回模板、Stage4 MCP 文件写入白名单、本地目录执行提示、进度刷新和全文章节 index。引言工作区会先检索顶刊综述、分配 RE 编号、生成 Zotero 同步计划，并打包合并后的全量文献库、两篇范文引言和正文合并稿。MCP 路线必须经 stage4_*；本地目录路线只能改真实 workspace 白名单文件；ScienceDirect/Elsevier 全文优先 MCP/API，浏览器只是失败后的 fallback。",
        human_role="上传线上输入包、合并线上输出包，最后审查具体事实是否都使用正式 [REXXX]、是否没有遗留 [SUPP:DOI]/[ONLINE_SUPP]、证据缺口/全文请求是否已处理、线上补文献是否同步或拒绝、段落是否是论点整合。",
        inputs=("outline.txt / outline.md", "library_tagged.xlsx / csv", "step06_ai_classification_merged.csv", "Research MCP + Zotero 文献库"),
        outputs=("runs/stage4_sections/x.x/02_ai_prompts/SECTION_x.x_AI_MASTER_PROMPT.md", "02_ai_prompts/*ONLINE_ROUNDTRIP_PROMPT.md", "02_ai_prompts/*LOCAL_MCP_EXECUTION_PROMPT.md", "02_ai_prompts/*LOCAL_DIRECTORY_EXECUTION_PROMPT.md", "07_online_roundtrip/*.zip", "01_inputs/INTRO_combined_library.md", "01_inputs/INTRO_combined_library_part_*.md", "01_inputs/INTRO_exemplar_introductions/*.md", "01_inputs/INTRO_merged_body_sections.md", "03_outputs/07_section_literature_analysis.md", "03_outputs/08_paragraph_outline.md", "03_outputs/09_section_draft.md", "05_audit/*.csv", "05_audit/LOCAL_AI_TODO.md", "06_zotero_writeback/*.jsonl", "stage4_sections_index.csv"),
    ),
    WorkflowStep(
        code="07-09",
        title="结论与展望写作 conclusion_outlook_drafting",
        status="已实现",
        purpose="把结论与展望作为 Stage4 特殊 section：合并已完成正文和 Step10 精修/事实核查稿，由 AI 从现有 Zotero 综述文献中选择结论范文，线上生成 A 结构分析和 B 模块化大纲，本地做正文溯源闭环后写 C 结论初稿。",
        ai_role="本地 AI/MCP 先从现有 Zotero review 候选中挑选两篇结论/展望范文来源；线上 AI 分析范文结论结构和合并正文，生成结论/展望模块化大纲；本地 AI/MCP 验证每个总结句和展望句都能回到正文依据。",
        local_role="生成 conclusion workspace、CONCLUSION_merged_body_sections、CONCLUSION_body_source_index、CONCLUSION_review_library、CONCLUSION_EXEMPLAR_SELECTION、CONCLUSION_exemplar_conclusions、线上输入包，并复用 Stage4 审计/进度白名单。",
        human_role="确认 AI 选择的范文是否适合目标期刊风格，必要时手动替换范文；确认展望方向确实来自正文挑战和局限，删除无正文铺垫的新事实或新方向。",
        inputs=("outline.txt / outline.md", "已完成 Stage4/Step10 正文 section", "AI 选择或人工提供的范文结论与展望 .md/.txt"),
        outputs=("01_inputs/CONCLUSION_merged_body_sections.md", "01_inputs/CONCLUSION_body_source_index.csv", "01_inputs/CONCLUSION_review_library.csv", "01_inputs/CONCLUSION_EXEMPLAR_SELECTION.json", "01_inputs/CONCLUSION_exemplar_conclusions/*.md", "03_outputs/07_section_literature_analysis.md", "03_outputs/08_paragraph_outline.md", "03_outputs/09_section_draft.md", "05_audit/STEP8_EVIDENCE_RESOLUTION_REPORT.md"),
    ),
    WorkflowStep(
        code="10",
        title="事实核查与语言精修",
        status="已实现",
        purpose="接在 07-09 section 初稿之后，按 section/paragraph 逐句验证事实与引用，再把本地事实核查后的保守交接稿交给线上 AI 做范文对标式语言精修；整篇合并后只做全局一致性扫尾。",
        ai_role="本地 AI 负责事实核查、claim issue 和 section_factchecked_for_polish.md；线上 AI 只负责语言精修、revision register、style issue 和精修建议稿。",
        local_role="在每个 Stage4 section 下创建 `10_factcheck_polish/`，生成本地事实核查提示词、线上语言精修输入包、输出模板，合并线上精修输出并刷新 progress。",
        human_role="核对原文献，完成最终学术判断和原创性表达。",
        inputs=("runs/stage4_sections/x.x/03_outputs/09_section_draft.md", "03_outputs/09_paragraphs/Pxx.md", "05_audit/STEP8_EVIDENCE_RESOLUTION_REPORT.md", "target_style_examples.md"),
        outputs=("10_factcheck_polish/02_ai_prompts/*LOCAL_FACTCHECK_PROMPT.md", "10_factcheck_polish/02_ai_prompts/*ONLINE_POLISH_PROMPT.md", "10_factcheck_polish/07_online_roundtrip/*.zip", "10_factcheck_polish/03_outputs/fact_checks/*.csv", "10_factcheck_polish/03_outputs/fact_checks/section_factchecked_for_polish.md", "10_factcheck_polish/03_outputs/revised_sections/*.md", "10_factcheck_polish/05_audit/*.csv"),
    ),
    WorkflowStep(
        code="11",
        title="摘要 / 配图",
        status="规划中",
        purpose="用正文、结论和范文反向构建论文摘要与配图方案。",
        ai_role="分析范文结构，生成摘要指导稿和配图路线图。",
        local_role="整理范文、正文、图表候选文献和版权记录。",
        human_role="完成最终叙事、图文对应和版权判断。",
        inputs=("revised_sections/*.md", "example_abstracts.txt", "figure_examples.txt"),
        outputs=("abstract.md", "figure_plan.md", "figures/"),
    ),
    WorkflowStep(
        code="12",
        title="引用排版与投稿准备",
        status="规划中",
        purpose="把 RE 占位符转成目标期刊格式引用，准备最终提交文件。",
        ai_role="辅助 cover letter、highlights、投稿信检查。",
        local_role="读取 CSV/BIB/CSL/Word，自动替换引用并生成参考文献。",
        human_role="确认目标期刊格式、最终通读全文、决定投稿版本。",
        inputs=("Word 母版文件.docx", "Zotero CSV", "Better BibTeX .bib", "CSL 样式文件"),
        outputs=("final_manuscript.docx", "cover_letter.docx", "submission_checklist.md"),
    ),
)
