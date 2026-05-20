import SwiftUI

struct WorkflowStep: Identifiable, Hashable {
    let id: String
    let code: String
    let title: String
    let status: StepStatus
    let purpose: String
    let aiRole: String
    let localRole: String
    let humanRole: String
    let inputs: [String]
    let outputs: [String]
    let icon: String
}

enum StepStatus: String, Hashable {
    case planned = "规划中"
    case implemented = "已实现"
    case recommended = "下一步建议"
    case merged = "已归并"

    var tint: Color {
        switch self {
        case .implemented: return .green
        case .recommended: return .orange
        case .merged: return .blue
        case .planned: return .secondary
        }
    }
}

let reviewWorkflowSteps: [WorkflowStep] = [
    WorkflowStep(
        id: "01",
        code: "01",
        title: "检索策略生成",
        status: .planned,
        purpose: "把宽泛研究想法转成可执行的 Scopus / WoS / CNKI 检索式。",
        aiRole: "根据主题拆解概念、扩展同义词、生成数据库检索式。",
        localRole: "保存检索式版本、记录数据库、时间范围、文献类型与检索日期。",
        humanRole: "判断主题颗粒度是否合适，选择最终检索式。",
        inputs: ["研究主题 / 导师给定关键词", "目标数据库", "时间范围与文献类型要求"],
        outputs: ["search_strategy_scopus.txt", "search_strategy_wos.txt", "search_strategy_log.yaml"],
        icon: "magnifyingglass"
    ),
    WorkflowStep(
        id: "02",
        code: "02",
        title: "文献获取与 Zotero 入库",
        status: .planned,
        purpose: "从数据库获取包含摘要的文献，并建立 Zotero 文献库。",
        aiRole: "可辅助分析误检结果和优化检索式。",
        localRole: "导入 RIS / BibTeX / CSV，标准化元数据，记录来源。",
        humanRole: "执行数据库检索，检查文献类型和摘要是否完整。",
        inputs: ["search_strategy_scopus.txt", "search_strategy_wos.txt"],
        outputs: ["raw_exports/*.ris", "raw_exports/*.csv", "Zotero 文献库"],
        icon: "books.vertical"
    ),
    WorkflowStep(
        id: "03",
        code: "03",
        title: "领域分析与选题确定",
        status: .planned,
        purpose: "从初步综述文献中分析热点、空白和可写方向。",
        aiRole: "生成领域现状、研究挑战、潜在综述选题和工作量评估。",
        localRole: "生成 AI 输入包，保存报告和选题版本。",
        humanRole: "结合导师意见和自身能力确定最终综述方向。",
        inputs: ["Zotero 导出的综述文献 CSV/TXT", "研究者背景与偏好"],
        outputs: ["field_analysis_report.md", "candidate_topics.md", "chosen_topic.md"],
        icon: "chart.xyaxis.line"
    ),
    WorkflowStep(
        id: "04",
        code: "04",
        title: "精准重检索与核心文献库",
        status: .planned,
        purpose: "围绕最终选题构建 100-600 篇高相关核心文献库。",
        aiRole: "生成矩阵式检索策略，分析误检文献并提出优化方向。",
        localRole: "保存检索批次、合并导出、去重、生成核心文献清单。",
        humanRole: "控制查全率和查准率，决定是否扩展检索范围。",
        inputs: ["chosen_topic.md", "matrix_search_prompts.md"],
        outputs: ["core_library.xlsx", "core_library_dedup.csv", "Zotero 核心文献库"],
        icon: "rectangle.stack"
    ),
    WorkflowStep(
        id: "05",
        code: "05",
        title: "文献分级与可执行大纲",
        status: .planned,
        purpose: "把核心文献分级，并生成每个子章节有文献数量支撑的大纲。",
        aiRole: "判断 A/B/C/D 相关性，提取关键发现，生成数据驱动大纲。",
        localRole: "分批、合并 AI 输出、校验编号与文献数量。",
        humanRole: "调整大纲主线、合并或拆分支撑不足的章节。",
        inputs: ["core_library.xlsx", "chosen_topic.md"],
        outputs: ["library_tagged.xlsx", "outline.txt", "outline_check_report.csv"],
        icon: "list.bullet.rectangle"
    ),
    WorkflowStep(
        id: "06",
        code: "06",
        title: "章节文献分类 section_classification",
        status: .implemented,
        purpose: "让 AI 把每篇文献匹配到大纲 x.x 子章节，并同步为 Zotero 标签/笔记。",
        aiRole: "GPT Pro 判断最直接相关章节、间接相关章节、核心贡献与应用点。",
        localRole: "生成单次上传包、导入/合并/校验 AI 表格、在 UI 内通过 Web API 一键同步回 Zotero；本地写回包和插件仅作备用。",
        humanRole: "复核低置信度、D 级、跨章节争议文献。",
        inputs: ["outline.txt / outline.md", "library_tagged.xlsx / csv", "GPT Pro 单次上传结果 STEP06_FULL_RESULT.csv", "config.yaml 可选"],
        outputs: ["upload_to_gpt/STEP06_FULL_UPLOAD_TO_GPT_PRO.md", "outputs/STEP06_FULL_RESULT.csv", "step06_ai_classification_merged.csv", "zotero_plan/zotero_web_api_sync_report.csv", "zotero_plan/zotero_update_plan.json（备用）", "Zotero #x.x / ##x.x 标签与笔记"],
        icon: "tag"
    ),
    WorkflowStep(
        id: "07",
        code: "07-09",
        title: "章节初稿写作 section_drafting",
        status: .implemented,
        purpose: "06 之前完成整体文献库准备；从这里开始按线上/本地 AI 协作主线写正文 section：生成工作区、线上 A/B/C0、合并输出、本地证据闭环、本地 C 逐段初稿、刷新进度与人工审查。",
        aiRole: "线上 AI 默认处理输入包并返回 A 文献分析、B 段落大纲和 C0 待办；本地 AI/MCP 随后处理 [ONLINE_SUPP]、补文献入 Zotero、下载/读取全文、补标签和 AI章节分类记录、归一化引用编号，并完成 C 逐段初稿。",
        localRole: "生成 section workspace、online input/output package、线上/本地提示词、seed 文献清单、outputs/audit/Zotero 写回模板、Stage4 MCP 文件写入白名单、进度刷新和全文章节 index。本地 MCP 直写 A/B/C 是辅助路线。",
        humanRole: "上传线上输入包、合并线上输出包，最后审查具体事实是否都使用正式 [REXXX]、是否没有遗留 [SUPP:DOI]/[ONLINE_SUPP]、证据缺口/全文请求是否已处理、线上补文献是否同步或拒绝、段落是否是论点整合。",
        inputs: ["outline.txt / outline.md", "library_tagged.xlsx / csv", "step06_ai_classification_merged.csv", "Research MCP + Zotero 文献库"],
        outputs: ["runs/stage4_sections/x.x/02_ai_prompts/SECTION_x.x_AI_MASTER_PROMPT.md", "02_ai_prompts/*ONLINE_ROUNDTRIP_PROMPT.md", "02_ai_prompts/*LOCAL_MCP_EXECUTION_PROMPT.md", "02_ai_prompts/*LOCAL_DIRECTORY_EXECUTION_PROMPT.md", "07_online_roundtrip/*.zip", "03_outputs/07_section_literature_analysis.md", "03_outputs/08_paragraph_outline.md", "03_outputs/09_section_draft.md", "05_audit/*.csv", "05_audit/LOCAL_AI_TODO.md", "06_zotero_writeback/*.jsonl", "stage4_sections_index.csv"],
        icon: "square.stack.3d.up"
    ),
    WorkflowStep(
        id: "07I",
        code: "07-09",
        title: "引言写作 introduction_drafting",
        status: .implemented,
        purpose: "把引言作为 07-09 的特殊 Stage4 section 单独操作：AI 先检索顶刊综述并排队 Zotero 同步，再从已有综述库中选择两篇引言范文，最后打包合并后的全量文献库、两篇范文引言和正文合并稿。",
        aiRole: "本地 AI/MCP 负责生成 Scopus 检索式、调用 review queue 工具写入同步队列、从已有综述库中选择两篇最相关范文；线上 AI 基于范文蓝图、合并文献库和正文合并稿完成引言文献分析与段落大纲。",
        localRole: "生成引言工作区、刷新 Zotero 文献库表格、准备 INTRO_review_library、INTRO_EXEMPLAR_SELECTION、INTRO_combined_library_part_*.md、INTRO_exemplar_introductions、INTRO_merged_body_sections 和线上输入包。",
        humanRole: "确认是否需要重新检索或只重选范文，等待 watcher 同步后点击准备材料，上传线上输入包并复核引言大纲与正文衔接。",
        inputs: ["outline.txt / outline.md", "最新 Zotero 文献库表格", "Research MCP + Scopus", "Zotero 文献库", "已完成或进行中的正文 section"],
        outputs: ["01_inputs/INTRO_review_library.*", "01_inputs/INTRO_EXEMPLAR_SELECTION.json", "01_inputs/INTRO_combined_library.md", "01_inputs/INTRO_combined_library_part_*.md", "01_inputs/INTRO_exemplar_introductions/*.md", "01_inputs/INTRO_merged_body_sections.md", "07_online_roundtrip/*.zip", "03_outputs/07_section_literature_analysis.md", "03_outputs/08_paragraph_outline.md"],
        icon: "text.book.closed"
    ),
    WorkflowStep(
        id: "07C",
        code: "07-09",
        title: "结论与展望写作 conclusion_outlook_drafting",
        status: .implemented,
        purpose: "把结论与展望作为 07-09 的特殊 Stage4 section 单独操作：先合并已完成正文和 Step10 精修/事实核查稿，再基于范文结论结构生成 A 材料分析、B 模块化大纲、本地正文溯源闭环和 C 结论初稿。",
        aiRole: "线上 AI 基于范文结论/展望蓝图和合并正文完成结构分析与模块化大纲；本地 AI/MCP 负责逐句正文溯源，确认总结句和展望句都有正文依据，再完成结论与展望段落。",
        localRole: "生成结论与展望工作区、准备 CONCLUSION_merged_body_sections、CONCLUSION_body_source_index、CONCLUSION_exemplar_conclusions 和线上输入包；复用 Stage4 outputs/audit/MCP 白名单和进度刷新。",
        humanRole: "提供或确认 1-2 篇范文结论/展望，复核展望是否确实来自正文局限和挑战，删除没有正文铺垫的新方向。",
        inputs: ["outline.txt / outline.md", "已完成 Stage4/Step10 正文 section", "范文结论与展望 .md/.txt"],
        outputs: ["01_inputs/CONCLUSION_merged_body_sections.md", "01_inputs/CONCLUSION_body_source_index.csv", "01_inputs/CONCLUSION_exemplar_conclusions/*.md", "07_online_roundtrip/*.zip", "03_outputs/07_section_literature_analysis.md", "03_outputs/08_paragraph_outline.md", "03_outputs/09_section_draft.md", "05_audit/STEP8_EVIDENCE_RESOLUTION_REPORT.md"],
        icon: "flag.checkered"
    ),
    WorkflowStep(
        id: "10",
        code: "10",
        title: "全文语言逻辑精修 / 全文事实核查",
        status: .implemented,
        purpose: "推荐先把标题、引言、正文和结论合并为完整英文 manuscript，执行全文级语言与逻辑精修，再基于语言精修完成稿做全文逐句事实核查；界面只保留全文路线。",
        aiRole: "线上 AI 在全文级路线中只检查段落流、论证链、重复/矛盾、句子通顺、术语一致和学术英文自然度，并把具体改动写入 language_logic_change_log.csv；本地 AI 随后基于 manuscript_language_polished.md 执行逐句事实核查。",
        localRole: "生成 stage5_manuscript_language_logic/、stage5_manuscript_factcheck/、全文合并稿、语言逻辑精修提示词、事实核查提示词、逐句 inventory、输出模板和 progress。",
        humanRole: "确认语言精修没有新增事实或改偏论断，并复核事实核查中标记为 unsupported、partial match、需全文或需人工判断的句子。",
        inputs: ["runs/stage4_sections/*/03_outputs/09_section_draft.md", "title / introduction / body / conclusion drafts", "target_style_examples.md"],
        outputs: ["stage5_manuscript_language_logic/03_outputs/manuscript_language_polished.md", "stage5_manuscript_language_logic/05_audit/language_logic_change_log.csv", "stage5_manuscript_factcheck/03_outputs/sentence_evidence_audit.csv", "stage5_manuscript_factcheck/03_outputs/manuscript_factchecked.md"],
        icon: "checkmark.shield"
    ),
    WorkflowStep(
        id: "11",
        code: "11",
        title: "配图策略、素材与版权",
        status: .planned,
        purpose: "在正文主线和引用池稳定后，为综述建立系统化配图策略，完成原创图/引用图的素材溯源、排版、图注和版权授权。",
        aiRole: "先把范文 PDF/截图/caption 整理成配图范文包，再分析高质量配图范文的视觉叙事逻辑，基于论文全文生成逐图执行路线图，并为引用图提供首选、备选和兜底方案。",
        localRole: "整理 figure_examples、参考文献编号表、候选原图、复合图排版稿、图注和版权授权记录。",
        humanRole: "决定每张图的原创/引用策略，确认图文一致、科学表达准确，并完成版权申请和最终排版判断。",
        inputs: ["范文 PDF/截图/caption", "manuscript_factchecked.md / revised manuscript", "figure_examples.md", "reference_id_map.csv", "目标期刊图表要求"],
        outputs: ["11_figures/figure_strategy_report.md", "11_figures/figure_execution_roadmap.md", "11_figures/figure_inventory.csv", "11_figures/figure_captions.md", "11_figures/permissions/"],
        icon: "photo.on.rectangle"
    ),
    WorkflowStep(
        id: "12",
        code: "12",
        title: "摘要写作",
        status: .planned,
        purpose: "在正文、结论和配图方案稳定后，生成符合目标期刊风格的摘要，并逐句回到正文溯源核查。",
        aiRole: "分析目标期刊范文摘要结构，基于论文核心内容生成摘要初稿和关键词，并执行逐句正文溯源审计。",
        localRole: "整理范文摘要、稳定版正文、结论、配图信息、摘要审计表和关键词记录。",
        humanRole: "删除无正文依据的表述，控制字数、人称和术语一致性，并完成作者原创重写。",
        inputs: ["manuscript_factchecked.md / final_body.md", "conclusion.md", "figure_execution_roadmap.md", "example_abstracts.txt"],
        outputs: ["12_abstract/abstract_draft.md", "12_abstract/abstract_traceability_audit.md", "12_abstract/abstract_final.md", "12_abstract/keywords.md"],
        icon: "text.alignleft"
    ),
    WorkflowStep(
        id: "13",
        code: "13",
        title: "引用排版与投稿准备",
        status: .planned,
        purpose: "把 RE 占位符转成目标期刊格式引用，准备最终提交文件。",
        aiRole: "辅助 cover letter、highlights、投稿信检查。",
        localRole: "读取 CSV/BIB/CSL/Word，自动替换引用并生成参考文献，整理终稿排版和投稿材料。",
        humanRole: "确认目标期刊格式、最终通读全文、决定投稿版本，并核对作者声明、AI 使用声明和版权材料。",
        inputs: ["Word 母版文件.docx", "Zotero CSV", "Better BibTeX .bib", "CSL 样式文件"],
        outputs: ["13_references_layout_submission/final_manuscript.docx", "13_references_layout_submission/cover_letter.docx", "13_references_layout_submission/submission_checklist.md"],
        icon: "doc.richtext"
    )
]
