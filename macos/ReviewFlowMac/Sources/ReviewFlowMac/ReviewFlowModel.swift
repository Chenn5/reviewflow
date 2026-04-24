import Foundation
import SwiftUI
import AppKit

struct SectionClassificationSettings {
    var projectRoot: String = FileManager.default.currentDirectoryPath
    var outlinePath: String = "runs/demo_step10/outline.md"
    var libraryPath: String = ""
    var sheetName: String = ""
    var batchSize: String = "50"
    var outDir: String = "runs/section_classification"
    var outputsDir: String = "runs/section_classification/outputs"
    var mergedTable: String = "runs/section_classification/step06_ai_classification_merged.csv"
    var configPath: String = "config.yaml"
    var zoteroPlan: String = "runs/section_classification/zotero_plan/zotero_update_plan.json"
    var zoteroLocalJS: String = "runs/section_classification/zotero_plan/zotero_update_plan_local_apply.js"
}

struct SectionMaterialSettings {
    var outlinePath: String = "runs/demo_step10/outline.md"
    var libraryPath: String = ""
    var classificationTable: String = "runs/section_classification/step06_ai_classification_merged.csv"
    var targetSection: String = "2.1"
    var sheetName: String = ""
    var outDir: String = "runs/section_materials"
    var maxPapers: String = "80"
    var batchSize: String = "50"
    var includeIndirect: Bool = true
    var outputsDir: String = "runs/section_materials/2.1/outputs"
    var mergedAnalysis: String = "runs/section_materials/2.1/SECTION_2.1_analysis_merged.csv"
}

struct MCPSettings {
    var localEnabled: Bool = true
    var remoteEnabled: Bool = false
    var localTransport: String = "sse"
    var localHost: String = "127.0.0.1"
    var localPort: String = "8020"
    var remoteTransport: String = "sse"
    var remoteHost: String = "10.77.0.2"
    var remotePort: String = "8021"
    var remotePublicURL: String = "https://mcp.cayflower.top/sse/"

    static func defaultPath(for transport: String) -> String {
        transport == "streamable-http" ? "/mcp" : "/sse/"
    }

    static func normalizedPublicURL(_ value: String, transport: String) -> String {
        let rawInput = value.trimmingCharacters(in: .whitespacesAndNewlines)
        let base = rawInput.isEmpty ? "https://mcp.cayflower.top" : rawInput
        let path = defaultPath(for: transport)
        let raw = base.contains("://") ? base : "https://\(base)"
        guard var comps = URLComponents(string: raw) else { return raw }
        let existingPath = comps.path
        if existingPath.isEmpty || ["/mcp", "/mcp/", "/sse", "/sse/"].contains(existingPath) {
            comps.path = path
        } else if existingPath.lowercased().hasSuffix("/mcp") || existingPath.lowercased().hasSuffix("/sse") {
            comps.path = String(existingPath.dropLast(existingPath.split(separator: "/").last?.count ?? 0)) + path
        } else {
            comps.path = existingPath.trimmingCharacters(in: CharacterSet(charactersIn: "/"))
            comps.path = "/" + comps.path + path
        }
        comps.query = nil
        comps.fragment = nil
        return comps.string ?? raw
    }
}

struct LibraryOpsWatcherSettings {
    var queueRoot: String = "runs/library_ops_queue"
    var targetCollection: String = "APRreview"
    var interval: String = "5"
    var limit: String = "10"
    var autoApplyZotero: Bool = true
    var ignoreExisting: Bool = true
    var allowBrowserFallback: Bool = true
    var allowMissingTargetCollection: Bool = false
}

struct FulltextBrowserSettings {
    var doi: String = ""
    var title: String = ""
    var publisherHint: String = "auto"
    var itemKey: String = ""
    var targetCollection: String = "APRreview"
    var targetTags: String = ""
    var queueRoot: String = "runs/library_ops_queue"
    var browserProfileDir: String = "\(NSHomeDirectory())/.reviewflow-playwright"
    var browserSessionEnabled: Bool = true
    var browserCdpUrl: String = ProcessInfo.processInfo.environment["REVIEWFLOW_BROWSER_CDP_URL"] ?? "http://127.0.0.1:9224"
    var latestPlan: String = ""
    var resultSummary: String = "等待解析或执行。"
}

@MainActor
final class ReviewFlowModel: ObservableObject {
    @Published var steps: [WorkflowStep] = reviewWorkflowSteps
    @Published var selectedStepID: String? = "06"
    @Published var section = SectionClassificationSettings()
    @Published var material = SectionMaterialSettings()
    @Published var mcp = MCPSettings()
    @Published var watcher = LibraryOpsWatcherSettings()
    @Published var fulltext = FulltextBrowserSettings()
    @Published var commandLog: String = ""
    @Published var isRunning: Bool = false
    @Published var showInspector: Bool = true
    @Published var isWatcherRunning: Bool = false
    @Published var watcherStatus: String = "未启动"

    private var watcherProcess: Process?
    private var watcherStdout: Pipe?
    private var watcherStderr: Pipe?

    init() {
        section.projectRoot = Self.detectProjectRoot()
    }

    var selectedStep: WorkflowStep {
        steps.first { $0.id == (selectedStepID ?? "06") } ?? steps[5]
    }

    func bootstrapDefaults() {
        let root = inferProjectRoot()
        section.projectRoot = root
        let demoOutline = URL(fileURLWithPath: root).appendingPathComponent("runs/demo_step10/outline.md").path
        if FileManager.default.fileExists(atPath: demoOutline) {
            section.outlinePath = "runs/demo_step10/outline.md"
            material.outlinePath = "runs/demo_step10/outline.md"
        }
        mcp.remotePublicURL = MCPSettings.normalizedPublicURL(mcp.remotePublicURL, transport: mcp.remoteTransport)
        if fulltext.targetCollection.isEmpty {
            fulltext.targetCollection = ProcessInfo.processInfo.environment["REVIEWFLOW_TARGET_COLLECTION"] ?? ProcessInfo.processInfo.environment["REVIEWFLOW_ZOTERO_COLLECTION"] ?? ""
        }
        appendLog("ReviewFlow Mac 已启动。项目目录：\(root)")
        appendLog("Research MCP 默认：local=\(mcp.localHost):\(mcp.localPort)，remote=\(mcp.remoteHost):\(mcp.remotePort)")
    }

    func chooseProjectRoot() {
        if let url = NativeFilePicker.openDirectory() {
            section.projectRoot = url.path
            appendLog("项目目录已切换：\(url.path)")
        }
    }

    func makePromptPack() {
        guard !section.outlinePath.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty else {
            appendLog("ERROR: 请先选择 outline 文件。")
            return
        }
        guard !section.libraryPath.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty else {
            appendLog("ERROR: 请先选择文献库 Excel/CSV 文件。")
            return
        }
        var args = [
            "make-promptpack",
            "--outline", section.outlinePath,
            "--library", section.libraryPath,
            "--outdir", section.outDir,
            "--batch-size", section.batchSize
        ]
        let sheet = section.sheetName.trimmingCharacters(in: .whitespacesAndNewlines)
        if !sheet.isEmpty {
            args.append(contentsOf: ["--sheet", sheet])
        }
        runReviewFlowCLI(args, label: "生成 GPT Pro 单次上传包") { [weak self] in
            guard let self else { return }
            self.section.outputsDir = self.pathJoin(self.section.outDir, "outputs")
            self.section.mergedTable = self.pathJoin(self.section.outDir, "step06_ai_classification_merged.csv")
            self.section.zoteroPlan = self.pathJoin(self.pathJoin(self.section.outDir, "zotero_plan"), "zotero_update_plan.json")
            self.section.zoteroLocalJS = self.pathJoin(self.pathJoin(self.section.outDir, "zotero_plan"), "zotero_update_plan_local_apply.js")
        }
    }

    func scanAIOutputs() {
        let urls = aiOutputFiles()
        if urls.isEmpty {
            appendLog("未发现 STEP06_FULL_RESULT.csv，也未发现 batch_*_result.csv / .md：\(section.outputsDir)")
        } else {
            appendLog("发现 \(urls.count) 个 AI 输出文件：")
            urls.forEach { appendLog("- \($0.path)") }
        }
    }

    func mergeAIOutputs() {
        let urls = aiOutputFiles()
        guard !urls.isEmpty else {
            appendLog("ERROR: outputs 目录没有 STEP06_FULL_RESULT.csv，也没有 batch_*_result.csv 或 .md。")
            return
        }
        var args = ["merge-ai", "--inputs"]
        args.append(contentsOf: urls.map(\.path))
        args.append(contentsOf: ["--out", section.mergedTable])
        runReviewFlowCLI(args, label: "合并 GPT Pro 输出")
    }

    func validateAITable() {
        guard FileManager.default.fileExists(atPath: absolutePath(section.mergedTable)) else {
            appendLog("ERROR: 找不到 AI 分类表：\(section.mergedTable)")
            return
        }
        var args = ["validate-ai", "--ai-table", section.mergedTable, "--outline", section.outlinePath]
        let manifest = pathJoin(section.outDir, "step06_manifest.json")
        if FileManager.default.fileExists(atPath: absolutePath(manifest)) {
            args.append(contentsOf: ["--manifest", manifest])
        }
        runReviewFlowCLI(args, label: "校验 AI 分类表")
    }

    func writeConfig() {
        let text = """
# ReviewFlow Step 06 local-plugin configuration
# 本文件只控制标签、笔记和列名映射；不需要 Zotero API Key 或 library_id。

sync:
  direct_tag_prefix: "#"
  indirect_tag_prefix: "##"
  add_ref_id_tag: true
  write_note: true
  note_title: "AI章节分类记录"
  review_tag: "AI分类待复核"
  unrelated_tag: "无关"
  unclassified_tag: "未分类"
  low_confidence_threshold: 0.65
  replace_existing_classification_tags: true
  remove_tag_patterns:
    - "^RE\\d+"
    - "^#{1,2}\\d+(?:\\.\\d+)*$"
    - "^AI分类待复核$"
    - "^无关$"
    - "^未分类$"

columns:
  ref_id: ["编号", "RE编号", "ref_id", "Reference ID"]
  zotero_key: ["ZoteroKey", "Zotero Key", "Key", "item_key", "zotero_item_key"]
  direct: ["最直接相关章节", "直接相关章节", "direct_section", "primary_section"]
  indirect: ["间接相关章节", "次要相关章节", "indirect_section", "secondary_section"]
  contribution: ["核心贡献与应用点", "核心贡献", "contribution"]
  confidence: ["置信度", "confidence", "score"]
  reason: ["分类理由", "判断依据", "reason", "evidence"]
"""
        let path = absolutePath(section.configPath)
        let url = URL(fileURLWithPath: path)
        do {
            try FileManager.default.createDirectory(at: url.deletingLastPathComponent(), withIntermediateDirectories: true, attributes: nil)
            try text.write(to: url, atomically: true, encoding: .utf8)
            appendLog("已写入本地同步配置：\(path)")
        } catch {
            appendLog("ERROR: 写入 config.yaml 失败：\(error.localizedDescription)")
        }
    }
    func syncZotero(autoApply: Bool = false) {
        guard FileManager.default.fileExists(atPath: absolutePath(section.mergedTable)) else {
            appendLog("ERROR: 找不到 AI 分类表：\(section.mergedTable)")
            return
        }
        let planURL = URL(fileURLWithPath: absolutePath(section.zoteroPlan))
        let jsPath = planURL.deletingPathExtension().path + "_local_apply.js"
        section.zoteroLocalJS = jsPath
        var args = [
            "sync-zotero",
            "--mode", "local-api",
            "--ai-table", section.mergedTable,
            "--out", section.zoteroPlan
        ]
        if FileManager.default.fileExists(atPath: absolutePath(section.configPath)) {
            args.append(contentsOf: ["--config", section.configPath])
        }
        runReviewFlowCLI(args, label: autoApply ? "生成写回包并准备自动同步" : "生成 Zotero 本地写回包") { [weak self] in
            guard let self else { return }
            self.section.zoteroLocalJS = jsPath
            if autoApply {
                self.applyGeneratedZoteroJS()
            }
        }
    }

    func applyGeneratedZoteroJS() {
        guard FileManager.default.fileExists(atPath: absolutePath(section.zoteroLocalJS)) else {
            appendLog("ERROR: 找不到生成的本地 apply 脚本：\(section.zoteroLocalJS)")
            return
        }
        runReviewFlowCLI(["--js", section.zoteroLocalJS], label: "自动同步回 Zotero", module: "reviewflow.zotero.macos_auto_apply")
    }

    func copyGPTInstructions() {
        let uploadPath = pathJoin(pathJoin(section.outDir, "upload_to_gpt"), "STEP06_FULL_UPLOAD_TO_GPT_PRO.md")
        let resultPath = pathJoin(pathJoin(section.outDir, "outputs"), "STEP06_FULL_RESULT.csv")
        let text = """
请读取我刚上传的 `STEP06_FULL_UPLOAD_TO_GPT_PRO.md`，并严格执行其中的 ReviewFlow Step 06 文献智能分类任务。

本次我希望只上传一次、下载一次。请完成文件中的全部论文分类后，生成一个可下载的 CSV 文件，文件名必须为：

STEP06_FULL_RESULT.csv

请严格遵守以下要求：

1. 不要联网补充事实；只根据上传文件中的大纲、标题、摘要和相关性等级判断。
2. 不要要求读取任何本地路径；你能使用的全部材料都已经在上传文件中。
3. 输出 CSV 表头必须完全等于上传文件中规定的表头。
4. 必须处理全部论文，不得遗漏、不得合并、不得改动行顺序。
5. 每行的任务ID、总序号、编号、ZoteroKey 必须逐字照抄上传文件。
6. 最直接相关章节只能从上传文件的“可用章节号”中选择；D 级或明显无关文献填“无”。
7. 输出前请自检：行数、RE编号、ZoteroKey、章节号、置信度格式是否正确。
8. 如果当前界面能生成下载文件，请只提供 `STEP06_FULL_RESULT.csv` 的下载链接和一句“已生成”。不要额外解释。
9. 如果当前界面不能生成下载文件，请只输出一个完整 CSV 代码块，不要输出 Markdown 表格，不要输出解释。

我本地会把结果保存到：
\(resultPath)

本地上传文件路径仅供我定位文件，不需要你读取：
\(uploadPath)
"""
        NSPasteboard.general.clearContents()
        NSPasteboard.general.setString(text, forType: .string)
        appendLog("GPT Pro 单次上传操作说明已复制到剪贴板。")
    }

    func makeSectionMaterialPack() {
        guard !material.outlinePath.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty else { appendLog("ERROR: 请先选择 outline 文件。"); return }
        guard !material.libraryPath.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty else { appendLog("ERROR: 请先选择文献库 Excel/CSV 文件。"); return }
        guard !material.classificationTable.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty else { appendLog("ERROR: 请先选择 06 合并分类表。"); return }
        var args = [
            "make-section-pack",
            "--outline", material.outlinePath,
            "--library", material.libraryPath,
            "--classification", material.classificationTable,
            "--section", material.targetSection,
            "--outdir", material.outDir,
            "--max-papers", material.maxPapers,
            "--batch-size", material.batchSize
        ]
        let sheet = material.sheetName.trimmingCharacters(in: .whitespacesAndNewlines)
        if !sheet.isEmpty { args.append(contentsOf: ["--sheet", sheet]) }
        if !material.includeIndirect { args.append("--direct-only") }
        runReviewFlowCLI(args, label: "生成 Step 07 章节材料包", module: "reviewflow.step07.cli") { [weak self] in
            guard let self else { return }
            let prefix = self.step07Prefix(self.material.targetSection)
            self.material.outputsDir = self.pathJoin(self.pathJoin(self.material.outDir, self.material.targetSection), "outputs")
            self.material.mergedAnalysis = self.pathJoin(self.pathJoin(self.material.outDir, self.material.targetSection), "\(prefix)_analysis_merged.csv")
        }
    }

    func scanSectionOutputs() {
        let urls = sectionOutputFiles()
        if urls.isEmpty { appendLog("未发现 Step07 GPT Pro 输出文件：\(material.outputsDir)") }
        else {
            appendLog("发现 \(urls.count) 个 Step07 输出文件：")
            urls.forEach { appendLog("- \($0.path)") }
        }
    }

    func mergeSectionAnalysis() {
        let urls = sectionOutputFiles()
        guard !urls.isEmpty else { appendLog("ERROR: outputs 目录没有 Step07 GPT Pro 结果文件。"); return }
        var args = ["merge-section-ai", "--inputs"]
        args.append(contentsOf: urls.map(\.path))
        args.append(contentsOf: ["--out", material.mergedAnalysis])
        runReviewFlowCLI(args, label: "合并 Step 07 章节分析结果", module: "reviewflow.step07.cli")
    }

    func validateSectionAnalysis() {
        guard FileManager.default.fileExists(atPath: absolutePath(material.mergedAnalysis)) else {
            appendLog("ERROR: 找不到 Step07 合并分析表：\(material.mergedAnalysis)")
            return
        }
        let prefix = step07Prefix(material.targetSection)
        let manifest = pathJoin(pathJoin(material.outDir, material.targetSection), "\(prefix)_manifest.json")
        var args = ["validate-section-ai", "--analysis-table", material.mergedAnalysis]
        if FileManager.default.fileExists(atPath: absolutePath(manifest)) { args.append(contentsOf: ["--manifest", manifest]) }
        runReviewFlowCLI(args, label: "校验 Step 07 章节分析表", module: "reviewflow.step07.cli")
    }

    func copyStep07GPTInstructions() {
        let prefix = step07Prefix(material.targetSection)
        let uploadName = "\(prefix)_UPLOAD_TO_GPT_PRO.md"
        let resultName = "\(prefix)_ANALYSIS_RESULT.csv"
        let sectionDir = pathJoin(material.outDir, material.targetSection)
        let text = """
请读取我刚上传的 `\(uploadName)`，并严格执行其中的 ReviewFlow Step 07 单章节文献素材分析任务。

本次我希望只上传一次、下载一次。请完成文件中的全部文献分析后，生成一个可下载的 CSV 文件，文件名必须为：

\(resultName)

请严格遵守以下要求：

1. 不要联网补充事实；只根据上传文件中的完整大纲、目标章节、标题、摘要和 Step06 分类信息判断。
2. 不要要求读取任何本地路径；你能使用的全部材料都已经在上传文件中。
3. 这一步不是写正式正文，也不是生成段落大纲；只做逐篇文献的素材分析。
4. 输出 CSV 表头必须完全等于上传文件中规定的表头。
5. 必须处理全部文献，不得遗漏、不得合并、不得改动行顺序。
6. 每行的任务ID、章节号、总序号、编号、ZoteroKey、关联类型必须逐字照抄上传文件。
7. “可引用的关键论据或数据”必须来自标题、摘要或 Step06 分类信息；摘要不足时写明“建议人工读全文核对”，不要编造。
8. 如果当前界面能生成下载文件，请只提供 `\(resultName)` 的下载链接和一句“已生成”。不要额外解释。
9. 如果当前界面不能生成下载文件，请只输出一个完整 CSV 代码块，不要输出 Markdown 表格，不要输出解释。

我本地会把结果保存到：
\(pathJoin(pathJoin(sectionDir, "outputs"), resultName))

本地上传文件路径仅供我定位文件，不需要你读取：
\(pathJoin(sectionDir, uploadName))
"""
        NSPasteboard.general.clearContents()
        NSPasteboard.general.setString(text, forType: .string)
        appendLog("Step07 GPT Pro 操作说明已复制到剪贴板。")
    }

    func copyLocalMCPCommand() {
        let text = "cd \(section.projectRoot)\nsource .venv/bin/activate\nsource .env.local\nreviewflow-research-mcp --profile local --transport \(mcp.localTransport) --host \(mcp.localHost) --port \(mcp.localPort)"
        NSPasteboard.general.clearContents()
        NSPasteboard.general.setString(text, forType: .string)
        appendLog("本地 MCP 启动命令已复制到剪贴板。")
    }

    func copyRemoteMCPCommand() {
        let text = "cd \(section.projectRoot)\nsource .venv/bin/activate\nsource .env.local\nreviewflow-research-mcp --profile public --transport \(mcp.remoteTransport) --host \(mcp.remoteHost) --port \(mcp.remotePort)"
        NSPasteboard.general.clearContents()
        NSPasteboard.general.setString(text, forType: .string)
        appendLog("远程 MCP 启动命令已复制到剪贴板。")
    }

    func copyRemoteMCPURL() {
        mcp.remotePublicURL = MCPSettings.normalizedPublicURL(mcp.remotePublicURL, transport: mcp.remoteTransport)
        NSPasteboard.general.clearContents()
        NSPasteboard.general.setString(mcp.remotePublicURL, forType: .string)
        appendLog("远程 MCP / ChatGPT Connector URL 已复制到剪贴板。")
    }

    func resolveFulltextDOI() {
        guard !fulltext.doi.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty else {
            appendLog("ERROR: 请先填写 DOI。")
            return
        }
        let out = pathJoin(fulltext.queueRoot, "last_resolve.json")
        var args = ["resolve-doi", "--doi", fulltext.doi, "--publisher-hint", fulltext.publisherHint, "--out", out]
        if !fulltext.title.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty {
            args.append(contentsOf: ["--title", fulltext.title])
        }
        runReviewFlowCLI(args, label: "解析 DOI 全文路径", module: "reviewflow.library_ops.cli") { [weak self] in
            guard let self else { return }
            self.fulltext.resultSummary = self.readResolveSummary(path: out)
        }
    }

    func proposeFulltextPlan() {
        guard !fulltext.doi.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty else {
            appendLog("ERROR: 请先填写 DOI。")
            return
        }
        var args = [
            "propose-fulltext",
            "--doi", fulltext.doi,
            "--publisher-hint", fulltext.publisherHint,
            "--queue-root", fulltext.queueRoot
        ]
        if !fulltext.itemKey.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty { args.append(contentsOf: ["--item-key", fulltext.itemKey]) }
        if !fulltext.title.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty { args.append(contentsOf: ["--title", fulltext.title]) }
        if !fulltext.targetCollection.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty { args.append(contentsOf: ["--target-collection", fulltext.targetCollection]) }
        if !fulltext.targetTags.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty { args.append(contentsOf: ["--target-tags", fulltext.targetTags]) }
        runReviewFlowCLI(args, label: "生成补全文计划", module: "reviewflow.library_ops.cli") { [weak self] in
            guard let self else { return }
            self.fulltext.latestPlan = self.latestPlanPath(queueRoot: self.fulltext.queueRoot) ?? self.fulltext.latestPlan
            self.fulltext.resultSummary = "已生成 plan：\(self.fulltext.latestPlan)"
        }
    }

    func proposeIngestPlan() {
        guard !fulltext.doi.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty || !fulltext.title.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty else {
            appendLog("ERROR: 请至少填写标题或 DOI。")
            return
        }
        var args = [
            "propose-ingest",
            "--title", fulltext.title.isEmpty ? fulltext.doi : fulltext.title,
            "--doi", fulltext.doi,
            "--publisher-hint", fulltext.publisherHint,
            "--queue-root", fulltext.queueRoot
        ]
        if !fulltext.targetCollection.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty { args.append(contentsOf: ["--target-collection", fulltext.targetCollection]) }
        if !fulltext.targetTags.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty { args.append(contentsOf: ["--target-tags", fulltext.targetTags]) }
        runReviewFlowCLI(args, label: "生成补文献入库计划", module: "reviewflow.library_ops.cli") { [weak self] in
            guard let self else { return }
            self.fulltext.latestPlan = self.latestPlanPath(queueRoot: self.fulltext.queueRoot) ?? self.fulltext.latestPlan
            self.fulltext.resultSummary = "已生成 ingest plan：\(self.fulltext.latestPlan)"
        }
    }

    func executeFulltextPlan(autoApply: Bool) {
        guard !fulltext.latestPlan.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty else {
            appendLog("ERROR: 请先生成或选择 plan。")
            return
        }
        var args = [
            "execute",
            "--plan", fulltext.latestPlan,
            "--queue-root", fulltext.queueRoot,
            "--prefer-browser",
            "--browser-profile-dir", fulltext.browserProfileDir,
            "--no-interactive-login"
        ]
        if fulltext.browserSessionEnabled {
            args.append(contentsOf: ["--browser-cdp-url", fulltext.browserCdpUrl])
        }
        if autoApply { args.append("--auto-apply-zotero") }
        runReviewFlowCLI(args, label: autoApply ? "执行并自动挂回 Zotero" : "执行全文下载计划", module: "reviewflow.library_ops.cli") { [weak self] in
            guard let self else { return }
            let planID = URL(fileURLWithPath: self.fulltext.latestPlan).deletingPathExtension().lastPathComponent
            let report = self.pathJoin(self.pathJoin(self.pathJoin(self.fulltext.queueRoot, "executions"), planID), "execution_report.json")
            self.fulltext.resultSummary = self.readExecutionSummary(path: report)
        }
    }

    func openFulltextBrowserLogin() {
        let publisher = fulltext.publisherHint == "auto" ? "generic" : fulltext.publisherHint
        let command = [
            "export PYTHONPATH=src${PYTHONPATH:+:$PYTHONPATH}",
            "python3 -m reviewflow.library_ops.cli browser-login --publisher \(shellQuote(publisher)) --browser-profile-dir \(shellQuote(fulltext.browserProfileDir))"
        ].joined(separator: " && ")
        let process = Process()
        process.executableURL = URL(fileURLWithPath: "/bin/zsh")
        process.arguments = ["-lc", command]
        process.currentDirectoryURL = URL(fileURLWithPath: section.projectRoot)
        do {
            try process.run()
            appendLog("已打开机构登录浏览器：publisher=\(publisher), profile=\(fulltext.browserProfileDir)")
        } catch {
            appendLog("ERROR: 打开机构登录浏览器失败：\(error.localizedDescription)")
        }
        fulltext.resultSummary = "请在打开的浏览器中完成机构登录，然后回到 ReviewFlow 点击执行计划。"
    }

    func browserSessionStatus() {
        let args = ["browser-session", "status", "--cdp-url", fulltext.browserCdpUrl, "--browser-profile-dir", fulltext.browserProfileDir]
        runReviewFlowCLI(args, label: "检查浏览器会话", module: "reviewflow.library_ops.cli") { [weak self] in
            self?.fulltext.resultSummary = "已检查浏览器会话：\(self?.fulltext.browserCdpUrl ?? "")"
        }
    }

    func startBrowserSession(openLogins: Bool) {
        var args = ["browser-session", "start", "--cdp-url", fulltext.browserCdpUrl, "--browser-profile-dir", fulltext.browserProfileDir]
        if let port = URL(string: fulltext.browserCdpUrl)?.port {
            args.append(contentsOf: ["--cdp-port", String(port)])
        }
        if openLogins {
            args.append("--open-logins")
        }
        runReviewFlowCLI(args, label: openLogins ? "启动浏览器会话并打开登录页组" : "启动浏览器会话", module: "reviewflow.library_ops.cli") { [weak self] in
            self?.fulltext.resultSummary = "浏览器会话已启动。请在该窗口中完成机构/出版社登录。"
        }
    }

    func openCurrentDOIInBrowserSession() {
        guard !fulltext.doi.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty else {
            appendLog("ERROR: 请先输入 DOI。")
            return
        }
        var args = ["browser-session", "open-doi", "--doi", fulltext.doi, "--publisher", fulltext.publisherHint == "auto" ? "" : fulltext.publisherHint, "--cdp-url", fulltext.browserCdpUrl, "--browser-profile-dir", fulltext.browserProfileDir]
        if let port = URL(string: fulltext.browserCdpUrl)?.port {
            args.append(contentsOf: ["--cdp-port", String(port)])
        }
        runReviewFlowCLI(args, label: "在浏览器会话打开 DOI", module: "reviewflow.library_ops.cli") { [weak self] in
            self?.fulltext.resultSummary = "已在 ReviewFlow 浏览器会话打开当前 DOI。"
        }
    }

    func startLibraryOpsWatcher() {
        guard !isWatcherRunning else {
            appendLog("library-ops watcher 已在运行。")
            return
        }
        if !watcher.allowMissingTargetCollection && watcher.targetCollection.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty {
            appendLog("ERROR: 自动同步 watcher 需要目标 Collection，例如 APRreview。")
            return
        }

        let args = watcherArguments()
        let command = watcherShellCommand(arguments: args)
        let display = "reviewflow-library-ops " + args.map(shellQuote).joined(separator: " ")
        appendLog("▶︎ 启动自动同步 watcher")
        appendLog(display)

        let process = Process()
        let stdout = Pipe()
        let stderr = Pipe()
        process.executableURL = URL(fileURLWithPath: "/bin/zsh")
        process.arguments = ["-lc", command]
        process.currentDirectoryURL = URL(fileURLWithPath: section.projectRoot)
        var env = ProcessInfo.processInfo.environment
        env["PYTHONPATH"] = "src"
        if !watcher.targetCollection.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty {
            env["REVIEWFLOW_TARGET_COLLECTION"] = watcher.targetCollection.trimmingCharacters(in: .whitespacesAndNewlines)
        }
        if fulltext.browserSessionEnabled {
            env["REVIEWFLOW_BROWSER_SESSION_ENABLED"] = "1"
            env["REVIEWFLOW_BROWSER_CDP_URL"] = fulltext.browserCdpUrl.trimmingCharacters(in: .whitespacesAndNewlines)
            env["REVIEWFLOW_BROWSER_PROFILE_DIR"] = fulltext.browserProfileDir.trimmingCharacters(in: .whitespacesAndNewlines)
        }
        process.environment = env
        process.standardOutput = stdout
        process.standardError = stderr

        stdout.fileHandleForReading.readabilityHandler = { [weak self] handle in
            let data = handle.availableData
            guard !data.isEmpty, let text = String(data: data, encoding: .utf8) else { return }
            Task { @MainActor in self?.appendWatcherOutput(text) }
        }
        stderr.fileHandleForReading.readabilityHandler = { [weak self] handle in
            let data = handle.availableData
            guard !data.isEmpty, let text = String(data: data, encoding: .utf8) else { return }
            Task { @MainActor in self?.appendWatcherOutput(text) }
        }

        process.terminationHandler = { [weak self, weak process] finished in
            Task { @MainActor in
                guard let self else { return }
                if let process, self.watcherProcess === process {
                    self.watcherStdout?.fileHandleForReading.readabilityHandler = nil
                    self.watcherStderr?.fileHandleForReading.readabilityHandler = nil
                    self.watcherProcess = nil
                    self.watcherStdout = nil
                    self.watcherStderr = nil
                    self.isWatcherRunning = false
                    self.watcherStatus = finished.terminationStatus == 0 ? "已停止" : "已退出（\(finished.terminationStatus)）"
                    self.appendLog("■ library-ops watcher 退出码：\(finished.terminationStatus)")
                }
            }
        }

        do {
            try process.run()
            watcherProcess = process
            watcherStdout = stdout
            watcherStderr = stderr
            isWatcherRunning = true
            watcherStatus = "运行中"
            appendLog("library-ops watcher 已启动。")
        } catch {
            watcherStatus = "启动失败"
            appendLog("ERROR: watcher 启动失败：\(error.localizedDescription)")
        }
    }

    func stopLibraryOpsWatcher() {
        guard let process = watcherProcess else {
            watcherStatus = "未启动"
            return
        }
        appendLog("停止 library-ops watcher。")
        process.terminate()
        watcherStatus = "正在停止"
    }

    func copyLibraryOpsWatcherCommand() {
        let args = watcherArguments()
        let text = """
        cd \(shellQuote(section.projectRoot))
        source .venv/bin/activate
        [ -f .env.local ] && source .env.local
        export REVIEWFLOW_TARGET_COLLECTION=\(shellQuote(watcher.targetCollection.trimmingCharacters(in: .whitespacesAndNewlines)))
        reviewflow-library-ops \(args.map(shellQuote).joined(separator: " "))
        """
        NSPasteboard.general.clearContents()
        NSPasteboard.general.setString(text, forType: .string)
        appendLog("自动同步 watcher 启动命令已复制到剪贴板。")
    }

    func openCurrentRunDirectory() {
        if selectedStepID == "06" {
            openURLFromPath(section.outDir)
        } else if selectedStepID == "07" {
            openURLFromPath(pathJoin(material.outDir, material.targetSection))
        } else {
            openURLFromPath(section.projectRoot)
        }
    }

    func openURLFromPath(_ path: String) {
        let absolute = absolutePath(path)
        let url = URL(fileURLWithPath: absolute)
        let target = FileManager.default.fileExists(atPath: absolute) ? url : url.deletingLastPathComponent()
        NSWorkspace.shared.open(target)
    }

    func clearLog() {
        commandLog = ""
    }

    private static func detectProjectRoot() -> String {
        if let envRoot = ProcessInfo.processInfo.environment["REVIEWFLOW_PROJECT_ROOT"], isProjectRoot(envRoot) {
            return URL(fileURLWithPath: envRoot).standardizedFileURL.path
        }
        let starts = [
            URL(fileURLWithPath: FileManager.default.currentDirectoryPath).standardizedFileURL,
            Bundle.main.bundleURL.standardizedFileURL
        ]
        for start in starts {
            var url = start
            for _ in 0..<12 {
                if isProjectRoot(url.path) { return url.path }
                let parent = url.deletingLastPathComponent()
                if parent.path == url.path { break }
                url = parent
            }
        }
        return FileManager.default.currentDirectoryPath
    }

    private static func isProjectRoot(_ path: String) -> Bool {
        let url = URL(fileURLWithPath: path).standardizedFileURL
        let src = url.appendingPathComponent("src/reviewflow").path
        let pyproject = url.appendingPathComponent("pyproject.toml").path
        return FileManager.default.fileExists(atPath: src) && FileManager.default.fileExists(atPath: pyproject)
    }

    private func inferProjectRoot() -> String {
        var url = URL(fileURLWithPath: section.projectRoot).standardizedFileURL
        for _ in 0..<12 {
            let src = url.appendingPathComponent("src/reviewflow").path
            let pyproject = url.appendingPathComponent("pyproject.toml").path
            if FileManager.default.fileExists(atPath: src) && FileManager.default.fileExists(atPath: pyproject) {
                return url.path
            }
            let parent = url.deletingLastPathComponent()
            if parent.path == url.path { break }
            url = parent
        }
        return FileManager.default.currentDirectoryPath
    }

    private func runReviewFlowCLI(_ args: [String], label: String, module: String = "reviewflow.step10.cli", extraEnvironment: [String: String] = [:], afterSuccess: (() -> Void)? = nil) {
        guard !isRunning else { return }
        let root = inferProjectRoot()
        section.projectRoot = root
        let python = pythonExecutable(root: root)
        let env = extraEnvironment
        isRunning = true
        appendLog("▶︎ \(label)")
        appendLog("\(python) -m \(module) \(args.joined(separator: " "))")

        Task.detached {
            let result = ProcessRunner.run(
                executable: python,
                arguments: ["-m", module] + args,
                currentDirectory: root,
                environment: env.merging(["PYTHONPATH": "src"]) { current, _ in current }
            )
            await MainActor.run {
                if !result.stdout.isEmpty { self.appendLog(result.stdout.trimmingCharacters(in: .newlines)) }
                if !result.stderr.isEmpty { self.appendLog(result.stderr.trimmingCharacters(in: .newlines)) }
                self.appendLog("■ 退出码：\(result.exitCode)")
                if result.exitCode == 0 { afterSuccess?() }
                self.isRunning = false
            }
        }
    }

    private func aiOutputFiles() -> [URL] {
        let dir = URL(fileURLWithPath: absolutePath(section.outputsDir))
        guard let urls = try? FileManager.default.contentsOfDirectory(at: dir, includingPropertiesForKeys: nil) else { return [] }
        let full = urls
            .filter { url in
                ["STEP06_FULL_RESULT.csv", "STEP06_FULL_RESULT.md"].contains(url.lastPathComponent)
            }
            .sorted { $0.lastPathComponent < $1.lastPathComponent }
        if !full.isEmpty { return full }
        return urls
            .filter { url in
                let name = url.lastPathComponent
                return name.hasPrefix("batch_") && name.contains("_result") && ["csv", "md"].contains(url.pathExtension.lowercased())
            }
            .sorted { $0.lastPathComponent < $1.lastPathComponent }
    }

    private func sectionOutputFiles() -> [URL] {
        let dir = URL(fileURLWithPath: absolutePath(material.outputsDir))
        guard let urls = try? FileManager.default.contentsOfDirectory(at: dir, includingPropertiesForKeys: nil) else { return [] }
        let prefix = step07Prefix(material.targetSection)
        let full = urls.filter { ["\(prefix)_ANALYSIS_RESULT.csv", "\(prefix)_ANALYSIS_RESULT.md"].contains($0.lastPathComponent) }.sorted { $0.lastPathComponent < $1.lastPathComponent }
        if !full.isEmpty { return full }
        return urls.filter { url in
            let name = url.lastPathComponent
            return name.hasPrefix("\(prefix)_B") && name.contains("ANALYSIS_RESULT") && ["csv", "md"].contains(url.pathExtension.lowercased())
        }.sorted { $0.lastPathComponent < $1.lastPathComponent }
    }

    private func latestPlanPath(queueRoot: String) -> String? {
        let dir = URL(fileURLWithPath: absolutePath(pathJoin(queueRoot, "plans")))
        guard let urls = try? FileManager.default.contentsOfDirectory(at: dir, includingPropertiesForKeys: [.contentModificationDateKey]) else { return nil }
        return urls
            .filter { $0.pathExtension.lowercased() == "json" }
            .sorted {
                let l = (try? $0.resourceValues(forKeys: [.contentModificationDateKey]).contentModificationDate) ?? .distantPast
                let r = (try? $1.resourceValues(forKeys: [.contentModificationDateKey]).contentModificationDate) ?? .distantPast
                return l < r
            }
            .last?
            .path
    }

    private func readResolveSummary(path: String) -> String {
        let p = absolutePath(path)
        guard
            let data = FileManager.default.contents(atPath: p),
            let obj = try? JSONSerialization.jsonObject(with: data) as? [String: Any]
        else { return "解析已完成，详情：\(p)" }
        let route = obj["recommended_route"] as? String ?? ""
        let publisher = (obj["publisher_route"] as? String) ?? (obj["publisher"] as? String) ?? ""
        let landing = (obj["browser_landing_url"] as? String) ?? (obj["landing_url"] as? String) ?? ""
        let candidates = (obj["browser_candidate_urls"] as? [Any])?.count ?? 0
        return "route: \(route)\npublisher: \(publisher)\nbrowser landing: \(landing)\nbrowser candidates: \(candidates)\nreport path: \(p)"
    }

    private func readExecutionSummary(path: String) -> String {
        let p = absolutePath(path)
        guard
            let data = FileManager.default.contents(atPath: p),
            let obj = try? JSONSerialization.jsonObject(with: data) as? [String: Any]
        else { return "执行已完成，请查看日志。预期 report：\(p)" }
        var lines = [
            "route: \(obj["route"] as? String ?? "")",
            "publisher: \(obj["publisher"] as? String ?? "")",
            "downloaded file: \(obj["downloaded_file"] as? String ?? "")",
            "PDF valid: \(String(describing: obj["pdf_valid"] ?? ""))",
            "Zotero apply status: \(String(describing: obj["auto_apply_ok"] ?? ""))",
            "report path: \(p)"
        ]
        if let failure = obj["failure_reason"] as? String, !failure.isEmpty {
            lines.append("failure_reason: \(failure)")
            lines.append("next_step: \(obj["recommended_next_step"] as? String ?? "")")
        }
        return lines.joined(separator: "\n")
    }

    private func step07Prefix(_ section: String) -> String {
        let slug = section.trimmingCharacters(in: .whitespacesAndNewlines).replacingOccurrences(of: "[^0-9A-Za-z_.-]+", with: "_", options: .regularExpression)
        return "SECTION_\(slug.isEmpty ? "section" : slug)"
    }

    private func appendLog(_ text: String) {
        let formatter = DateFormatter()
        formatter.dateFormat = "HH:mm:ss"
        let prefix = "[\(formatter.string(from: Date()))] "
        commandLog.append(prefix + text + "\n")
    }

    private func appendWatcherOutput(_ text: String) {
        let cleaned = text.trimmingCharacters(in: .newlines)
        guard !cleaned.isEmpty else { return }
        appendLog(cleaned)
    }

    private func absolutePath(_ path: String) -> String {
        let trimmed = path.trimmingCharacters(in: .whitespacesAndNewlines)
        guard !trimmed.isEmpty else { return section.projectRoot }
        if trimmed.hasPrefix("/") { return trimmed }
        return URL(fileURLWithPath: section.projectRoot).appendingPathComponent(trimmed).standardizedFileURL.path
    }

    private func pathJoin(_ base: String, _ child: String) -> String {
        URL(fileURLWithPath: base).appendingPathComponent(child).path
    }

    private func watcherArguments() -> [String] {
        var args = [
            "watch",
            "--queue-root", watcher.queueRoot,
            "--limit", watcher.limit,
            "--interval", watcher.interval
        ]
        if watcher.autoApplyZotero {
            args.append("--auto-apply-zotero")
        }
        if watcher.ignoreExisting {
            args.append("--ignore-existing")
        }
        if watcher.allowBrowserFallback {
            args.append("--allow-browser-fallback")
            args.append("--prefer-browser")
            args.append(contentsOf: ["--browser-profile-dir", fulltext.browserProfileDir])
            if fulltext.browserSessionEnabled {
                args.append("--use-browser-session")
                args.append(contentsOf: ["--browser-cdp-url", fulltext.browserCdpUrl])
            }
        }
        if watcher.allowMissingTargetCollection {
            args.append("--allow-missing-target-collection")
        } else {
            args.append(contentsOf: ["--require-target-collection", watcher.targetCollection])
        }
        return args
    }

    private func watcherShellCommand(arguments: [String]) -> String {
        let resolvedRoot = inferProjectRoot()
        section.projectRoot = resolvedRoot
        let root = shellQuote(resolvedRoot)
        let collection = shellQuote(watcher.targetCollection.trimmingCharacters(in: .whitespacesAndNewlines))
        let python = shellQuote(pythonExecutable(root: resolvedRoot))
        let commandArgs = arguments.map(shellQuote).joined(separator: " ")
        return [
            "cd \(root)",
            "test -d src/reviewflow",
            "test -x \(python)",
            "if [ -f .env.local ]; then set -a; source .env.local; set +a; fi",
            "export REVIEWFLOW_TARGET_COLLECTION=\(collection)",
            "export PYTHONPATH=src${PYTHONPATH:+:$PYTHONPATH}",
            "exec \(python) -m reviewflow.library_ops.cli \(commandArgs)"
        ].joined(separator: " && ")
    }

    private func pythonExecutable(root: String) -> String {
        let venvPython = URL(fileURLWithPath: root).appendingPathComponent(".venv/bin/python3").standardizedFileURL.path
        if FileManager.default.isExecutableFile(atPath: venvPython) {
            return venvPython
        }
        return "/usr/bin/python3"
    }

    private func shellQuote(_ value: String) -> String {
        "'" + value.replacingOccurrences(of: "'", with: "'\\''") + "'"
    }
}

struct ProcessResult {
    let stdout: String
    let stderr: String
    let exitCode: Int32
}

enum ProcessRunner {
    static func run(executable: String, arguments: [String], currentDirectory: String, environment: [String: String]) -> ProcessResult {
        let task = Process()
        task.executableURL = URL(fileURLWithPath: executable)
        task.arguments = arguments
        task.currentDirectoryURL = URL(fileURLWithPath: currentDirectory)
        var env = ProcessInfo.processInfo.environment
        for (key, value) in environment { env[key] = value }
        task.environment = env

        let stdout = Pipe()
        let stderr = Pipe()
        task.standardOutput = stdout
        task.standardError = stderr

        do {
            try task.run()
            task.waitUntilExit()
            let outData = stdout.fileHandleForReading.readDataToEndOfFile()
            let errData = stderr.fileHandleForReading.readDataToEndOfFile()
            return ProcessResult(
                stdout: String(data: outData, encoding: .utf8) ?? "",
                stderr: String(data: errData, encoding: .utf8) ?? "",
                exitCode: task.terminationStatus
            )
        } catch {
            return ProcessResult(stdout: "", stderr: "Process 启动失败：\(error.localizedDescription)", exitCode: -1)
        }
    }
}
