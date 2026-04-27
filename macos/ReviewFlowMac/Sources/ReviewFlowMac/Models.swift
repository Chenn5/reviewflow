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

    var tint: Color {
        switch self {
        case .implemented: return .green
        case .recommended: return .orange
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
        code: "07",
        title: "章节材料包生成 section_material_pack",
        status: .implemented,
        purpose: "按 06 分类表为目标章节筛选直接/间接文献，并生成 GPT Pro 单章节素材分析包。",
        aiRole: "GPT Pro 逐篇分析文献如何支撑目标子章节，提炼可引用论据或数据。",
        localRole: "读取分类表和文献库，按章节筛选、排序、限量、生成上传包、合并并校验 GPT 输出。",
        humanRole: "决定目标章节、是否纳入间接文献、max_papers；复核摘要不足或关键数据。",
        inputs: ["outline.txt / outline.md", "library_tagged.xlsx / csv", "step06_ai_classification_merged.csv"],
        outputs: ["section_materials_index.csv", "SECTION_x.x_UPLOAD_TO_GPT_PRO.md", "SECTION_x.x_ANALYSIS_RESULT.csv", "SECTION_x.x_analysis_merged.csv"],
        icon: "shippingbox"
    ),
    WorkflowStep(
        id: "08",
        code: "08",
        title: "段落大纲与论点聚类",
        status: .planned,
        purpose: "将章节材料进一步聚类成段落级写作大纲。",
        aiRole: "从章节文献中萃取论点、聚类、生成段落主题和支撑材料。",
        localRole: "按段落大纲提取 RE 文献包，校验支撑材料编号。",
        humanRole: "调整段落逻辑、合并重复论点、控制文献数量。",
        inputs: ["section_materials/2.1/*.txt", "outline.txt"],
        outputs: ["paragraph_outlines/2.1.md", "paragraph_packs/2.1/P01.txt"],
        icon: "text.alignleft"
    ),
    WorkflowStep(
        id: "09",
        code: "09",
        title: "正文初稿写作",
        status: .planned,
        purpose: "基于段落包生成正文初稿，但最终由人类作者改写和整合。",
        aiRole: "按单个段落任务生成高密度学术段落草稿。",
        localRole: "组织段落输入包，追踪 RE 占位符和版本。",
        humanRole: "重写、删改、决定最终论证顺序和表达。",
        inputs: ["paragraph_packs/*.txt", "paragraph_outlines/*.md"],
        outputs: ["drafts/sections/*.md", "drafts/manuscript_body.md"],
        icon: "pencil.and.outline"
    ),
    WorkflowStep(
        id: "10",
        code: "10",
        title: "事实核查与语言精修",
        status: .planned,
        purpose: "逐句验证事实与引用，并进行范文对标式精修。",
        aiRole: "生成事实核查表、诊断语言问题、给出改写方向。",
        localRole: "保存核查表，追踪每个句子的证据和修改状态。",
        humanRole: "核对原文献，完成最终学术判断和原创性表达。",
        inputs: ["drafts/sections/*.md", "paragraph_packs/*.txt", "target_style_examples.txt"],
        outputs: ["fact_checks/*.csv", "revised_sections/*.md"],
        icon: "checkmark.shield"
    ),
    WorkflowStep(
        id: "11",
        code: "11",
        title: "引言 / 结论 / 摘要 / 配图",
        status: .planned,
        purpose: "用正文和范文反向构建论文门面与收尾材料。",
        aiRole: "分析范文结构，生成引言/结论/摘要指导稿和配图路线图。",
        localRole: "整理范文、正文、图表候选文献和版权记录。",
        humanRole: "完成最终叙事、图文对应和版权判断。",
        inputs: ["revised_sections/*.md", "example_intros.txt", "example_abstracts.txt", "figure_examples.txt"],
        outputs: ["intro.md", "conclusion.md", "abstract.md", "figure_plan.md", "figures/"],
        icon: "photo.on.rectangle"
    ),
    WorkflowStep(
        id: "12",
        code: "12",
        title: "引用排版与投稿准备",
        status: .planned,
        purpose: "把 RE 占位符转成目标期刊格式引用，准备最终提交文件。",
        aiRole: "辅助 cover letter、highlights、投稿信检查。",
        localRole: "读取 CSV/BIB/CSL/Word，自动替换引用并生成参考文献。",
        humanRole: "确认目标期刊格式、最终通读全文、决定投稿版本。",
        inputs: ["Word 母版文件.docx", "Zotero CSV", "Better BibTeX .bib", "CSL 样式文件"],
        outputs: ["final_manuscript.docx", "cover_letter.docx", "submission_checklist.md"],
        icon: "doc.richtext"
    )
]
