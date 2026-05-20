import Foundation
import SwiftUI
import AppKit
import UniformTypeIdentifiers

struct SectionClassificationSettings: Codable {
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

struct SectionMaterialSettings: Codable {
    var outlinePath: String = "runs/demo_step10/outline.md"
    var libraryPath: String = ""
    var classificationTable: String = "runs/section_classification/step06_ai_classification_merged.csv"
    var targetSection: String = "2.1"
    var sheetName: String = ""
    var outDir: String = "runs/section_materials"
    var maxPapers: String = "120"
    var batchSize: String = "50"
    var includeIndirect: Bool = true
    var outputsDir: String = "runs/section_materials/2.1/outputs"
    var mergedAnalysis: String = "runs/section_materials/2.1/SECTION_2.1_analysis_merged.csv"

    var stage4OutDir: String = "runs/stage4_sections"
    var stage4WorkspaceDir: String = "runs/stage4_sections/2.1"
    var stage4Topic: String = ""
    var stage4Language: String = "English"
    var stage4MinParagraphRefs: String = "4"
    var stage4MCPProfile: String = "local_or_public"
    var stage4OnlinePhase: String = "AB"
    var stage4IntroQuery: String = ""
    var stage4IntroMaxReviews: String = "80"
    var stage4ConclusionExemplarDir: String = ""
    var stage4TargetCollection: String = ProcessInfo.processInfo.environment["REVIEWFLOW_TARGET_COLLECTION"] ?? ProcessInfo.processInfo.environment["REVIEWFLOW_ZOTERO_COLLECTION"] ?? ""

    enum CodingKeys: String, CodingKey {
        case outlinePath, libraryPath, classificationTable, targetSection, sheetName, outDir, maxPapers, batchSize, includeIndirect, outputsDir, mergedAnalysis
        case stage4OutDir, stage4WorkspaceDir, stage4Topic, stage4Language, stage4MinParagraphRefs, stage4MCPProfile, stage4OnlinePhase, stage4IntroQuery, stage4IntroMaxReviews, stage4ConclusionExemplarDir, stage4TargetCollection
    }

    init() {}

    init(from decoder: Decoder) throws {
        let defaults = SectionMaterialSettings()
        let c = try decoder.container(keyedBy: CodingKeys.self)
        outlinePath = try c.decodeIfPresent(String.self, forKey: .outlinePath) ?? defaults.outlinePath
        libraryPath = try c.decodeIfPresent(String.self, forKey: .libraryPath) ?? defaults.libraryPath
        classificationTable = try c.decodeIfPresent(String.self, forKey: .classificationTable) ?? defaults.classificationTable
        targetSection = try c.decodeIfPresent(String.self, forKey: .targetSection) ?? defaults.targetSection
        sheetName = try c.decodeIfPresent(String.self, forKey: .sheetName) ?? defaults.sheetName
        outDir = try c.decodeIfPresent(String.self, forKey: .outDir) ?? defaults.outDir
        maxPapers = try c.decodeIfPresent(String.self, forKey: .maxPapers) ?? defaults.maxPapers
        batchSize = try c.decodeIfPresent(String.self, forKey: .batchSize) ?? defaults.batchSize
        includeIndirect = try c.decodeIfPresent(Bool.self, forKey: .includeIndirect) ?? defaults.includeIndirect
        outputsDir = try c.decodeIfPresent(String.self, forKey: .outputsDir) ?? defaults.outputsDir
        mergedAnalysis = try c.decodeIfPresent(String.self, forKey: .mergedAnalysis) ?? defaults.mergedAnalysis
        stage4OutDir = try c.decodeIfPresent(String.self, forKey: .stage4OutDir) ?? defaults.stage4OutDir
        stage4WorkspaceDir = try c.decodeIfPresent(String.self, forKey: .stage4WorkspaceDir) ?? defaults.stage4WorkspaceDir
        stage4Topic = try c.decodeIfPresent(String.self, forKey: .stage4Topic) ?? defaults.stage4Topic
        stage4Language = try c.decodeIfPresent(String.self, forKey: .stage4Language) ?? defaults.stage4Language
        stage4MinParagraphRefs = try c.decodeIfPresent(String.self, forKey: .stage4MinParagraphRefs) ?? defaults.stage4MinParagraphRefs
        stage4MCPProfile = try c.decodeIfPresent(String.self, forKey: .stage4MCPProfile) ?? defaults.stage4MCPProfile
        stage4OnlinePhase = try c.decodeIfPresent(String.self, forKey: .stage4OnlinePhase) ?? defaults.stage4OnlinePhase
        stage4IntroQuery = try c.decodeIfPresent(String.self, forKey: .stage4IntroQuery) ?? defaults.stage4IntroQuery
        stage4IntroMaxReviews = try c.decodeIfPresent(String.self, forKey: .stage4IntroMaxReviews) ?? defaults.stage4IntroMaxReviews
        stage4ConclusionExemplarDir = try c.decodeIfPresent(String.self, forKey: .stage4ConclusionExemplarDir) ?? defaults.stage4ConclusionExemplarDir
        stage4TargetCollection = try c.decodeIfPresent(String.self, forKey: .stage4TargetCollection) ?? defaults.stage4TargetCollection
    }
}

struct Stage5PolishSettings: Codable {
    var targetJournal: String = ""
    var styleExamplesPath: String = ""
    var manuscriptTitle: String = ""
    var manuscriptLanguageWorkspace: String = ""
    var manuscriptFactcheckWorkspace: String = ""
    var preferStage5Manuscript: Bool = false

    enum CodingKeys: String, CodingKey {
        case targetJournal, styleExamplesPath, manuscriptTitle, manuscriptLanguageWorkspace, manuscriptFactcheckWorkspace, preferStage5Manuscript
    }

    init() {}

    init(from decoder: Decoder) throws {
        let c = try decoder.container(keyedBy: CodingKeys.self)
        targetJournal = try c.decodeIfPresent(String.self, forKey: .targetJournal) ?? ""
        styleExamplesPath = try c.decodeIfPresent(String.self, forKey: .styleExamplesPath) ?? ""
        manuscriptTitle = try c.decodeIfPresent(String.self, forKey: .manuscriptTitle) ?? ""
        manuscriptLanguageWorkspace = try c.decodeIfPresent(String.self, forKey: .manuscriptLanguageWorkspace) ?? ""
        manuscriptFactcheckWorkspace = try c.decodeIfPresent(String.self, forKey: .manuscriptFactcheckWorkspace) ?? ""
        preferStage5Manuscript = try c.decodeIfPresent(Bool.self, forKey: .preferStage5Manuscript) ?? false
    }
}

struct FigurePlanningSettings: Codable {
    var workspace: String = "runs/11_figures"
    var manuscriptPath: String = "runs/stage5_manuscript_factcheck/03_outputs/manuscript_factchecked.md"
    var figureExamplesPath: String = ""
    var exampleMaterialsPath: String = ""
    var referenceMapPath: String = "runs/stage4_sections/GLOBAL_RE_REGISTRY.csv"
    var manuscriptTitle: String = ""
    var targetJournal: String = ""
    var figureRequirements: String = ""

    enum CodingKeys: String, CodingKey {
        case workspace, manuscriptPath, figureExamplesPath, exampleMaterialsPath, referenceMapPath, manuscriptTitle, targetJournal, figureRequirements
    }

    init() {}

    init(from decoder: Decoder) throws {
        let defaults = FigurePlanningSettings()
        let c = try decoder.container(keyedBy: CodingKeys.self)
        workspace = try c.decodeIfPresent(String.self, forKey: .workspace) ?? defaults.workspace
        manuscriptPath = try c.decodeIfPresent(String.self, forKey: .manuscriptPath) ?? defaults.manuscriptPath
        figureExamplesPath = try c.decodeIfPresent(String.self, forKey: .figureExamplesPath) ?? defaults.figureExamplesPath
        exampleMaterialsPath = try c.decodeIfPresent(String.self, forKey: .exampleMaterialsPath) ?? defaults.exampleMaterialsPath
        referenceMapPath = try c.decodeIfPresent(String.self, forKey: .referenceMapPath) ?? defaults.referenceMapPath
        manuscriptTitle = try c.decodeIfPresent(String.self, forKey: .manuscriptTitle) ?? defaults.manuscriptTitle
        targetJournal = try c.decodeIfPresent(String.self, forKey: .targetJournal) ?? defaults.targetJournal
        figureRequirements = try c.decodeIfPresent(String.self, forKey: .figureRequirements) ?? defaults.figureRequirements
    }
}

struct MCPSettings: Codable {
    var localEnabled: Bool = true
    var remoteEnabled: Bool = false
    var localTransport: String = "sse"
    var localHost: String = "127.0.0.1"
    var localPort: String = "8020"
    var remoteTransport: String = "streamable-http"
    var remoteHost: String = "127.0.0.1"
    var remotePort: String = "8021"
    var remotePublicURL: String = "https://mcp.cayflower.top/mcp"
    var remoteSSHTunnelEnabled: Bool = true
    var remoteSSHTunnelHost: String = "dmit"
    var remoteSSHTunnelBindHost: String = "127.0.0.1"
    var remoteSSHTunnelBindPort: String = "18021"

    enum CodingKeys: String, CodingKey {
        case localEnabled, remoteEnabled, localTransport, localHost, localPort
        case remoteTransport, remoteHost, remotePort, remotePublicURL
        case remoteSSHTunnelEnabled, remoteSSHTunnelHost, remoteSSHTunnelBindHost, remoteSSHTunnelBindPort
    }

    init() {}

    init(from decoder: Decoder) throws {
        let defaults = MCPSettings()
        let c = try decoder.container(keyedBy: CodingKeys.self)
        localEnabled = try c.decodeIfPresent(Bool.self, forKey: .localEnabled) ?? defaults.localEnabled
        remoteEnabled = try c.decodeIfPresent(Bool.self, forKey: .remoteEnabled) ?? defaults.remoteEnabled
        localTransport = try c.decodeIfPresent(String.self, forKey: .localTransport) ?? defaults.localTransport
        localHost = try c.decodeIfPresent(String.self, forKey: .localHost) ?? defaults.localHost
        localPort = try c.decodeIfPresent(String.self, forKey: .localPort) ?? defaults.localPort
        remoteTransport = try c.decodeIfPresent(String.self, forKey: .remoteTransport) ?? defaults.remoteTransport
        remoteHost = try c.decodeIfPresent(String.self, forKey: .remoteHost) ?? defaults.remoteHost
        remotePort = try c.decodeIfPresent(String.self, forKey: .remotePort) ?? defaults.remotePort
        remotePublicURL = try c.decodeIfPresent(String.self, forKey: .remotePublicURL) ?? defaults.remotePublicURL
        remoteSSHTunnelEnabled = try c.decodeIfPresent(Bool.self, forKey: .remoteSSHTunnelEnabled) ?? defaults.remoteSSHTunnelEnabled
        remoteSSHTunnelHost = try c.decodeIfPresent(String.self, forKey: .remoteSSHTunnelHost) ?? defaults.remoteSSHTunnelHost
        remoteSSHTunnelBindHost = try c.decodeIfPresent(String.self, forKey: .remoteSSHTunnelBindHost) ?? defaults.remoteSSHTunnelBindHost
        remoteSSHTunnelBindPort = try c.decodeIfPresent(String.self, forKey: .remoteSSHTunnelBindPort) ?? defaults.remoteSSHTunnelBindPort
    }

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

struct ZoteroWebAPISettings: Codable {
    var enabled: Bool = true
    var libraryType: String = ProcessInfo.processInfo.environment["ZOTERO_LIBRARY_TYPE"] ?? "user"
    var libraryID: String = ProcessInfo.processInfo.environment["ZOTERO_LIBRARY_ID"] ?? ProcessInfo.processInfo.environment["ZOTERO_USER_ID"] ?? ""
    var apiKey: String = ""
    var apiKeyEnv: String = "ZOTERO_API_KEY"
    var syncReport: String = "runs/section_classification/zotero_plan/zotero_web_api_sync_report.csv"
    var skipSuccessfulReport: Bool = true

    enum CodingKeys: String, CodingKey {
        case enabled
        case libraryType
        case libraryID
        case apiKey
        case apiKeyEnv
        case syncReport
        case skipSuccessfulReport
    }

    init() {}

    init(from decoder: Decoder) throws {
        let defaults = ZoteroWebAPISettings()
        let container = try decoder.container(keyedBy: CodingKeys.self)
        enabled = try container.decodeIfPresent(Bool.self, forKey: .enabled) ?? defaults.enabled
        libraryType = try container.decodeIfPresent(String.self, forKey: .libraryType) ?? defaults.libraryType
        libraryID = try container.decodeIfPresent(String.self, forKey: .libraryID) ?? defaults.libraryID
        apiKey = try container.decodeIfPresent(String.self, forKey: .apiKey) ?? defaults.apiKey
        apiKeyEnv = try container.decodeIfPresent(String.self, forKey: .apiKeyEnv) ?? defaults.apiKeyEnv
        syncReport = try container.decodeIfPresent(String.self, forKey: .syncReport) ?? defaults.syncReport
        skipSuccessfulReport = try container.decodeIfPresent(Bool.self, forKey: .skipSuccessfulReport) ?? defaults.skipSuccessfulReport
    }
}

struct LibraryOpsWatcherSettings: Codable {
    var queueRoot: String = "runs/library_ops_queue"
    var targetCollection: String = "APRreview"
    var interval: String = "5"
    var limit: String = "10"
    var autoApplyZotero: Bool = true
    var ignoreExisting: Bool = false
    var allowBrowserFallback: Bool = true
    var allowMissingTargetCollection: Bool = false
}

struct FulltextBrowserSettings: Codable {
    var doi: String = ""
    var title: String = ""
    var publisherHint: String = "auto"
    var itemKey: String = ""
    var targetCollection: String = "APRreview"
    var targetTags: String = ""
    var queueRoot: String = "runs/library_ops_queue"
    var browserProfileDir: String = FulltextBrowserSettings.defaultBrowserProfileDir()
    var browserSessionEnabled: Bool = true
    var browserCdpUrl: String = ProcessInfo.processInfo.environment["REVIEWFLOW_BROWSER_CDP_URL"] ?? "http://127.0.0.1:9224"
    var latestPlan: String = ""
    var resultSummary: String = "等待解析或执行。"

    static func defaultBrowserProfileDir() -> String {
        URL(fileURLWithPath: NSHomeDirectory())
            .appendingPathComponent(".reviewflow/.reviewflow-playwright")
            .standardizedFileURL
            .path
    }

    static func legacyBrowserProfileDir() -> String {
        URL(fileURLWithPath: NSHomeDirectory())
            .appendingPathComponent(".reviewflow-playwright")
            .standardizedFileURL
            .path
    }

    static func interimBrowserProfileDir() -> String {
        URL(fileURLWithPath: NSHomeDirectory())
            .appendingPathComponent(".reviewflow/playwright")
            .standardizedFileURL
            .path
    }

    mutating func migrateLegacyPaths() {
        let current = URL(fileURLWithPath: browserProfileDir).standardizedFileURL.path
        if current == Self.legacyBrowserProfileDir() || current == Self.interimBrowserProfileDir() {
            browserProfileDir = Self.defaultBrowserProfileDir()
        }
    }
}

struct RemoteProjectSyncSettings: Codable {
    var remoteAlias: String = "remote-mac"
    var remoteProjectDir: String = ""
    var localProjectDir: String = ""
    var mirrorDelete: Bool = false
    var lastStatus: String = "尚未同步。"
}

struct Stage4EvidenceTodo: Identifiable, Equatable {
    enum Kind: String {
        case fulltext = "全文"
        case supplement = "补文献"
        case onlineTodo = "线上待办"
        case evidenceGap = "证据缺口"
        case zoteroWriteback = "Zotero写回"
    }

    var id: String
    var kind: Kind
    var title: String
    var detail: String
    var status: String
    var paragraphID: String
    var refOrDoi: String
    var zoteroKey: String
    var requestID: String
    var planID: String
    var sourceFile: String
    var actionHint: String
    var canAttachPDF: Bool
    var isBlocking: Bool
    var sourceKey: String = ""
    var manualInstruction: String = ""
    var canManualSync: Bool = false
    var primaryAction: String = ""

    var isOpen: Bool {
        let status = Self.normalized(status)
        if status.isEmpty || status == "template" { return false }
        if Self.isOpenStatus(status) { return true }
        if ["resolved", "closed", "done", "synced", "applied", "closed_rejected_or_deferred", "rejected", "duplicate", "deferred", "not_needed"].contains(status) {
            return false
        }
        return !["resolved", "closed", "synced", "applied", "reject", "duplicate", "defer", "not_needed"].contains { status.contains($0) }
    }

    private static func isOpenStatus(_ status: String) -> Bool {
        let openStatuses: Set<String> = [
            "open", "pending", "queued", "queued_for_watcher", "waiting_for_watcher",
            "manual_pdf_attached_needs_ai_read", "local_ai_read_required",
            "browser_login_needed", "waiting_for_human_browser_login",
            "failed_needs_manual_supply", "manual_zotero_sync_needed",
            "manual_zotero_synced_needs_verification", "fetched_needs_ai_read",
            "ai_read_required"
        ]
        if openStatuses.contains(status) { return true }
        return [
            "needs_ai_read",
            "ai_read_required",
            "needs_verification",
            "manual_zotero_sync_needed",
            "failed_needs_manual_supply",
            "browser_login_needed",
            "waiting_for",
            "queued",
            "pending"
        ].contains { status.contains($0) }
    }

    private static func normalized(_ value: String) -> String {
        value.trimmingCharacters(in: .whitespacesAndNewlines)
            .lowercased()
            .replacingOccurrences(of: " ", with: "_")
            .replacingOccurrences(of: "-", with: "_")
    }
}

enum ProjectSyncDirection: Equatable {
    case pull
    case push

    var title: String {
        switch self {
        case .pull: return "拉取"
        case .push: return "推送"
        }
    }

    var logTitle: String {
        switch self {
        case .pull: return "远程项目拉取"
        case .push: return "远程项目推送"
        }
    }
}

struct PersistedReviewFlowSettings: Codable {
    var selectedStepID: String?
    var showInspector: Bool
    var section: SectionClassificationSettings
    var material: SectionMaterialSettings
    var stage5: Stage5PolishSettings
    var figures: FigurePlanningSettings
    var mcp: MCPSettings
    var zoteroWeb: ZoteroWebAPISettings
    var watcher: LibraryOpsWatcherSettings
    var fulltext: FulltextBrowserSettings
    var projectSync: RemoteProjectSyncSettings

    enum CodingKeys: String, CodingKey {
        case selectedStepID, showInspector, section, material, stage5, figures, mcp, zoteroWeb, watcher, fulltext, projectSync
    }

    init(
        selectedStepID: String?,
        showInspector: Bool,
        section: SectionClassificationSettings,
        material: SectionMaterialSettings,
        stage5: Stage5PolishSettings,
        figures: FigurePlanningSettings,
        mcp: MCPSettings,
        zoteroWeb: ZoteroWebAPISettings,
        watcher: LibraryOpsWatcherSettings,
        fulltext: FulltextBrowserSettings,
        projectSync: RemoteProjectSyncSettings
    ) {
        self.selectedStepID = selectedStepID
        self.showInspector = showInspector
        self.section = section
        self.material = material
        self.stage5 = stage5
        self.figures = figures
        self.mcp = mcp
        self.zoteroWeb = zoteroWeb
        self.watcher = watcher
        self.fulltext = fulltext
        self.projectSync = projectSync
    }

    init(from decoder: Decoder) throws {
        let defaults = PersistedReviewFlowSettings(
            selectedStepID: "07",
            showInspector: true,
            section: SectionClassificationSettings(),
            material: SectionMaterialSettings(),
            stage5: Stage5PolishSettings(),
            figures: FigurePlanningSettings(),
            mcp: MCPSettings(),
            zoteroWeb: ZoteroWebAPISettings(),
            watcher: LibraryOpsWatcherSettings(),
            fulltext: FulltextBrowserSettings(),
            projectSync: RemoteProjectSyncSettings()
        )
        let c = try decoder.container(keyedBy: CodingKeys.self)
        selectedStepID = try c.decodeIfPresent(String.self, forKey: .selectedStepID) ?? defaults.selectedStepID
        showInspector = try c.decodeIfPresent(Bool.self, forKey: .showInspector) ?? defaults.showInspector
        section = try c.decodeIfPresent(SectionClassificationSettings.self, forKey: .section) ?? defaults.section
        material = try c.decodeIfPresent(SectionMaterialSettings.self, forKey: .material) ?? defaults.material
        stage5 = try c.decodeIfPresent(Stage5PolishSettings.self, forKey: .stage5) ?? defaults.stage5
        figures = try c.decodeIfPresent(FigurePlanningSettings.self, forKey: .figures) ?? defaults.figures
        mcp = try c.decodeIfPresent(MCPSettings.self, forKey: .mcp) ?? defaults.mcp
        zoteroWeb = try c.decodeIfPresent(ZoteroWebAPISettings.self, forKey: .zoteroWeb) ?? defaults.zoteroWeb
        watcher = try c.decodeIfPresent(LibraryOpsWatcherSettings.self, forKey: .watcher) ?? defaults.watcher
        fulltext = try c.decodeIfPresent(FulltextBrowserSettings.self, forKey: .fulltext) ?? defaults.fulltext
        projectSync = try c.decodeIfPresent(RemoteProjectSyncSettings.self, forKey: .projectSync) ?? defaults.projectSync
    }
}

@MainActor
final class ReviewFlowModel: ObservableObject {
    @Published var steps: [WorkflowStep] = reviewWorkflowSteps
    @Published var selectedStepID: String? = "07"
    @Published var section = SectionClassificationSettings()
    @Published var material = SectionMaterialSettings()
    @Published var stage5 = Stage5PolishSettings()
    @Published var figures = FigurePlanningSettings()
    @Published var mcp = MCPSettings()
    @Published var zoteroWeb = ZoteroWebAPISettings()
    @Published var watcher = LibraryOpsWatcherSettings()
    @Published var fulltext = FulltextBrowserSettings()
    @Published var projectSync = RemoteProjectSyncSettings()
    @Published var commandLog: String = ""
    @Published var isRunning: Bool = false
    @Published var showInspector: Bool = true
    @Published var isProjectSyncRunning: Bool = false
    @Published var isWatcherRunning: Bool = false
    @Published var watcherStatus: String = "未启动"
    @Published var zoteroSyncStatus: String = "尚未运行 Zotero Web API 预演或同步。"
    @Published var stage4QueueStatus: String = "待办摘要：请点击刷新本节进度。"
    @Published var stage4DashboardStatus: String = "Dashboard：请点击刷新本节进度。"
    @Published var stage4EvidenceClosureStatus: String = "证据闭环：请先刷新本节进度。"
    @Published var stage4EvidenceTodos: [Stage4EvidenceTodo] = []
    @Published var stage5Status: String = "Step10：请先生成或刷新事实核查/语言精修工作区。"
    @Published var manuscriptLanguageStatus: String = "全文语言逻辑：请先生成工作区或刷新进度。"
    @Published var manuscriptFactcheckStatus: String = "全文事实核查：请先完成语言逻辑精修并生成事实核查工作区。"
    @Published var figureStatus: String = "配图：请先生成工作区或刷新进度。"
    @Published var stage4ShowOpenTodosOnly: Bool = true {
        didSet {
            guard oldValue != stage4ShowOpenTodosOnly else { return }
            stage4EvidenceTodos = loadStage4EvidenceTodos()
        }
    }
    @Published var localMCPStatus: String = "未启动"
    @Published var remoteMCPStatus: String = "未启动"
    @Published var remoteSSHTunnelStatus: String = "未启动"

    private var localMCPProcess: Process?
    private var localMCPStdout: Pipe?
    private var localMCPStderr: Pipe?
    private var remoteMCPProcess: Process?
    private var remoteMCPStdout: Pipe?
    private var remoteMCPStderr: Pipe?
    private var remoteSSHTunnelProcess: Process?
    private var remoteSSHTunnelStdout: Pipe?
    private var remoteSSHTunnelStderr: Pipe?
    private var watcherProcess: Process?
    private var watcherStdout: Pipe?
    private var watcherStderr: Pipe?
    private var loadedPersistedSettings = false
    private let settingsDefaultsKey = "reviewflow.persistedSettings.v1"

    init() {
        loadedPersistedSettings = loadPersistedSettings()
        mcp.localEnabled = false
        mcp.remoteEnabled = false
        if !loadedPersistedSettings {
            section.projectRoot = Self.detectProjectRoot()
        }
    }

    var selectedStep: WorkflowStep {
        steps.first { $0.id == (selectedStepID ?? "07") } ?? steps[6]
    }

    func bootstrapDefaults() {
        if !loadedPersistedSettings {
            let root = inferProjectRoot()
            section.projectRoot = root
            let demoOutline = URL(fileURLWithPath: root).appendingPathComponent("runs/demo_step10/outline.md").path
            if FileManager.default.fileExists(atPath: demoOutline) {
                section.outlinePath = "runs/demo_step10/outline.md"
                material.outlinePath = "runs/demo_step10/outline.md"
            }
            if fulltext.targetCollection.isEmpty {
                fulltext.targetCollection = ProcessInfo.processInfo.environment["REVIEWFLOW_TARGET_COLLECTION"] ?? ProcessInfo.processInfo.environment["REVIEWFLOW_ZOTERO_COLLECTION"] ?? ""
            }
            if material.stage4TargetCollection.isEmpty {
                material.stage4TargetCollection = ProcessInfo.processInfo.environment["REVIEWFLOW_TARGET_COLLECTION"] ?? ProcessInfo.processInfo.environment["REVIEWFLOW_ZOTERO_COLLECTION"] ?? ""
            }
        }
        let root = inferProjectRoot()
        if section.projectRoot.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty {
            section.projectRoot = root
        }
        if projectSync.localProjectDir.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty {
            projectSync.localProjectDir = section.projectRoot
        }
        if figures.workspace.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty {
            figures.workspace = "runs/11_figures"
        }
        if figures.referenceMapPath.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty {
            figures.referenceMapPath = pathJoin(stage4SectionsRootDir(), "GLOBAL_RE_REGISTRY.csv")
        }
        if figures.manuscriptPath.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty {
            figures.manuscriptPath = "runs/stage5_manuscript_factcheck/03_outputs/manuscript_factchecked.md"
        }
        if !loadedPersistedSettings && FileManager.default.fileExists(atPath: URL(fileURLWithPath: root).appendingPathComponent("runs/demo_step10/outline.md").path) {
            section.outlinePath = "runs/demo_step10/outline.md"
            material.outlinePath = "runs/demo_step10/outline.md"
        }
        fulltext.migrateLegacyPaths()
        let migratedRemoteMCP = migrateRemoteMCPReverseTunnelDefaults()
        mcp.remotePublicURL = MCPSettings.normalizedPublicURL(mcp.remotePublicURL, transport: mcp.remoteTransport)
        appendLog("ReviewFlow Mac 已启动。项目目录：\(root)")
        appendLog("机器级环境文件：\(Self.sharedEnvLocalPath())；浏览器 profile 默认：\(FulltextBrowserSettings.defaultBrowserProfileDir())。")
        appendLog("Research MCP 默认：local=\(mcp.localHost):\(mcp.localPort)，remote=\(mcp.remoteHost):\(mcp.remotePort)，ssh-reverse=\(mcp.remoteSSHTunnelHost) \(mcp.remoteSSHTunnelBindHost):\(mcp.remoteSSHTunnelBindPort)")
        syncSharedEnvLocalForAppSettings(workspaceRoot: root, showLog: false)
        if migratedRemoteMCP {
            appendLog("已将远程 MCP 默认网络从 WireGuard 迁移为 SSH 反向隧道。")
            savePersistedSettings(showLog: false)
        }
    }

    private func migrateRemoteMCPReverseTunnelDefaults() -> Bool {
        var changed = false
        if mcp.remoteHost.trimmingCharacters(in: .whitespacesAndNewlines) == "10.77.0.2" {
            mcp.remoteHost = "127.0.0.1"
            changed = true
        }
        if mcp.remoteTransport == "sse",
           mcp.remotePublicURL.trimmingCharacters(in: .whitespacesAndNewlines) == "https://mcp.cayflower.top/sse/" {
            mcp.remoteTransport = "streamable-http"
            mcp.remotePublicURL = "https://mcp.cayflower.top/mcp"
            changed = true
        }
        return changed
    }

    func savePersistedSettings(showLog: Bool = true) {
        let payload = PersistedReviewFlowSettings(
            selectedStepID: selectedStepID,
            showInspector: showInspector,
            section: section,
            material: material,
            stage5: stage5,
            figures: figures,
            mcp: mcp,
            zoteroWeb: zoteroWeb,
            watcher: watcher,
            fulltext: fulltext,
            projectSync: projectSync
        )
        do {
            let data = try JSONEncoder().encode(payload)
            UserDefaults.standard.set(data, forKey: settingsDefaultsKey)
            syncSharedEnvLocalForAppSettings(showLog: false)
            if showLog {
                appendLog("设置已保存。")
            }
        } catch {
            appendLog("ERROR: 保存设置失败：\(error.localizedDescription)")
        }
    }

    @discardableResult
    private func loadPersistedSettings() -> Bool {
        guard let data = UserDefaults.standard.data(forKey: settingsDefaultsKey) else { return false }
        do {
            let payload = try JSONDecoder().decode(PersistedReviewFlowSettings.self, from: data)
            selectedStepID = payload.selectedStepID
            showInspector = payload.showInspector
            section = payload.section
            material = payload.material
            stage5 = payload.stage5
            figures = payload.figures
            mcp = payload.mcp
            zoteroWeb = payload.zoteroWeb
            watcher = payload.watcher
            fulltext = payload.fulltext
            projectSync = payload.projectSync
            return true
        } catch {
            UserDefaults.standard.removeObject(forKey: settingsDefaultsKey)
            return false
        }
    }

    func chooseProjectRoot() {
        if let url = NativeFilePicker.openDirectory() {
            let oldRoot = section.projectRoot
            section.projectRoot = url.path
            let syncLocal = projectSync.localProjectDir.trimmingCharacters(in: .whitespacesAndNewlines)
            if syncLocal.isEmpty || standardizedPath(syncLocal) == standardizedPath(oldRoot) {
                projectSync.localProjectDir = url.path
            }
            appendLog("项目目录已切换：\(url.path)")
        }
    }

    func syncSectionOutputPaths() {
        let outDir = section.outDir.trimmingCharacters(in: .whitespacesAndNewlines)
        guard !outDir.isEmpty else { return }
        let zoteroDir = pathJoin(outDir, "zotero_plan")
        section.outputsDir = pathJoin(outDir, "outputs")
        section.mergedTable = pathJoin(outDir, "step06_ai_classification_merged.csv")
        section.zoteroPlan = pathJoin(zoteroDir, "zotero_update_plan.json")
        section.zoteroLocalJS = pathJoin(zoteroDir, "zotero_update_plan_local_apply.js")
        zoteroWeb.syncReport = pathJoin(zoteroDir, "zotero_web_api_sync_report.csv")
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
        runReviewFlowCLI(args, label: "生成 GPT Pro 单次上传包", afterSuccess: { [weak self] in
            guard let self else { return }
            self.syncSectionOutputPaths()
        })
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
# ReviewFlow Step 06 sync configuration
# API key 不建议写入本文件；GUI 会通过进程环境变量 ZOTERO_API_KEY 传给 Web API 写回命令。

zotero:
  preferred_mode: web_api
  web_api:
    enabled: true
    library_type: user
    library_id: ""
    api_key_env: ZOTERO_API_KEY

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
    - '^RE\\d+'
    - '^#{1,2}\\d+(?:\\.\\d+)*$'
    - '^AI分类待复核$'
    - '^无关$'
    - '^未分类$'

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
            appendLog("已写入同步配置：\(path)")
        } catch {
            appendLog("ERROR: 写入 config.yaml 失败：\(error.localizedDescription)")
        }
    }
    func syncZotero(autoApply: Bool = false) {
        if autoApply {
            if zoteroWeb.enabled {
                syncZoteroWebAPI(dryRun: false)
            } else {
                syncZoteroLocalAuto()
            }
        } else {
            generateZoteroLocalBundle()
        }
    }

    func syncZoteroWebAPI(dryRun: Bool = false) {
        guard FileManager.default.fileExists(atPath: absolutePath(section.mergedTable)) else {
            appendLog("ERROR: 找不到 AI 分类表：\(section.mergedTable)")
            zoteroSyncStatus = "无法开始：找不到 AI 分类表。"
            return
        }
        let libraryID = zoteroWeb.libraryID.trimmingCharacters(in: .whitespacesAndNewlines)
        guard !libraryID.isEmpty else {
            appendLog("ERROR: 请先在项目设置里填写 Zotero Web API User ID / Library ID。")
            zoteroSyncStatus = "无法开始：缺少 Zotero User/Group ID。"
            return
        }
        var env: [String: String] = [
            "ZOTERO_LIBRARY_ID": libraryID,
            "ZOTERO_LIBRARY_TYPE": zoteroWeb.libraryType
        ]
        let apiKey = zoteroWeb.apiKey.trimmingCharacters(in: .whitespacesAndNewlines)
        if !apiKey.isEmpty {
            env["ZOTERO_API_KEY"] = apiKey
        } else {
            let envKey = zoteroWeb.apiKeyEnv.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty ? "ZOTERO_API_KEY" : zoteroWeb.apiKeyEnv.trimmingCharacters(in: .whitespacesAndNewlines)
            if let inheritedKey = ProcessInfo.processInfo.environment[envKey], !inheritedKey.isEmpty {
                env["ZOTERO_API_KEY"] = inheritedKey
            } else {
                appendLog("ERROR: 请先在项目设置里填写 Zotero API Key，或在环境变量 \(envKey) 中提供。")
                zoteroSyncStatus = "无法开始：缺少 Zotero API Key。"
                return
            }
        }
        let reportPath = zoteroWeb.syncReport.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty
            ? URL(fileURLWithPath: absolutePath(section.zoteroPlan)).deletingPathExtension().path + "_web_api_report.csv"
            : zoteroWeb.syncReport
        var args = [
            "sync-zotero",
            "--mode", "web-api",
            "--ai-table", section.mergedTable,
            "--out", reportPath
        ]
        if zoteroWeb.skipSuccessfulReport {
            args.append(contentsOf: ["--skip-success-report", reportPath])
        }
        if dryRun { args.append("--dry-run") }
        if FileManager.default.fileExists(atPath: absolutePath(section.configPath)) {
            args.append(contentsOf: ["--config", section.configPath])
        }
        let action = dryRun ? "Web API 预演" : "Web API 同步"
        let skipText = zoteroWeb.skipSuccessfulReport ? "，会跳过旧报告中已成功的行" : ""
        zoteroSyncStatus = "\(action)运行中：正在访问 zotero.org 并生成报告\(skipText)。"
        appendLog("提示：Web API 预演不会写入 Zotero，但会逐条读取条目来计算将要增加/删除的标签与笔记。")
        if zoteroWeb.skipSuccessfulReport {
            appendLog("提示：已启用跳过成功报告。旧报告中 status=synced 的行会跳过，status=error 或缺失的行会继续执行。")
        }
        runReviewFlowCLI(
            args,
            label: dryRun ? "Web API 写回预演" : "Web API 同步回 Zotero",
            extraEnvironment: env,
            afterFinish: { [weak self] result in
            guard let self else { return }
            let report = self.absolutePath(reportPath)
            if result.timedOut {
                self.zoteroSyncStatus = "\(action)超时：已停止命令。"
                self.showAlert(
                    title: "\(action)超时",
                    message: "ReviewFlow 已停止该命令。请检查网络、Zotero API Key 权限，或先用较小的分类表测试。",
                    style: .warning
                )
            } else if result.exitCode == 0 {
                let reportSummary = self.syncReportSummary(report)
                let summaryText = reportSummary?.summary ?? "请打开报告查看每行状态。"
                let completedTitle: String
                let alertStyle: NSAlert.Style
                if reportSummary?.hasErrors == true {
                    completedTitle = "\(action)完成，但有条目报错"
                    alertStyle = .warning
                } else {
                    completedTitle = dryRun ? "Web API 预演完成" : "Zotero 同步完成"
                    alertStyle = .informational
                }
                self.zoteroSyncStatus = "\(completedTitle)：\(summaryText)。报告已写入 \(report)。"
                let detail = dryRun
                    ? "预演没有写入 Zotero。请打开同步报告，若 status 主要是 dry_run 且没有 error，就可以点“一键同步回 Zotero”。"
                    : "写回已执行。请打开同步报告，status=synced 表示该行写回成功；status=error 的行需要看 message。"
                self.showAlert(title: completedTitle, message: "\(detail)\n\n\(summaryText)\n报告：\(report)", style: alertStyle)
            } else {
                self.zoteroSyncStatus = "\(action)失败：退出码 \(result.exitCode)。"
                self.showAlert(
                    title: "\(action)失败",
                    message: "命令退出码：\(result.exitCode)。请查看右侧运行日志中的错误信息；常见原因是 API Key 权限不足、User ID 填错、网络访问失败或 AI 分类表里 ZoteroKey 不存在。",
                    style: .critical
                )
            }
            }
        )
    }

    func generateZoteroLocalBundle() {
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
        runReviewFlowCLI(args, label: "生成 Zotero 本地备用写回包", afterSuccess: { [weak self] in
            self?.section.zoteroLocalJS = jsPath
        })
    }

    func syncZoteroLocalAuto() {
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
        runReviewFlowCLI(args, label: "生成本地备用包并自动执行", afterSuccess: { [weak self] in
            guard let self else { return }
            self.section.zoteroLocalJS = jsPath
            self.applyGeneratedZoteroJS()
        })
    }

    func applyGeneratedZoteroJS() {
        guard FileManager.default.fileExists(atPath: absolutePath(section.zoteroLocalJS)) else {
            appendLog("ERROR: 找不到生成的本地 apply 脚本：\(section.zoteroLocalJS)")
            return
        }
        runReviewFlowCLI(["--js", section.zoteroLocalJS], label: "自动同步回 Zotero", module: "reviewflow.zotero.macos_auto_apply")
    }

    func copyGPTInstructions() {
        let text = """
请读取我刚上传的 `STEP06_FULL_UPLOAD_TO_GPT_PRO.zip`，并严格执行其中的 ReviewFlow Step 06 文献智能分类任务。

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
"""
        NSPasteboard.general.clearContents()
        NSPasteboard.general.setString(text, forType: .string)
        appendLog("GPT Pro 单次上传操作说明已复制到剪贴板。")
    }


    func stage4WorkspaceDir() -> String {
        let root = stage4RootForMCP(workspaceRoot: section.projectRoot.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty ? nil : section.projectRoot)
        let section = material.targetSection.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty ? "2.1" : material.targetSection
        return pathJoin(root, stage4SectionSlug(section))
    }

    func stage4IntroductionWorkspaceDir() -> String {
        pathJoin(stage4RootDir(), stage4SectionSlug("1"))
    }

    func stage4ConclusionWorkspaceDir() -> String {
        pathJoin(stage4RootDir(), stage4SectionSlug("conclusion"))
    }

    func ensureIntroductionSectionSelected() {
        material.targetSection = "1"
        material.stage4WorkspaceDir = stage4IntroductionWorkspaceDir()
    }

    func ensureConclusionSectionSelected() {
        material.targetSection = "conclusion"
        material.stage4WorkspaceDir = stage4ConclusionWorkspaceDir()
    }

    func stage4RootDir() -> String {
        stage4RootForMCP(workspaceRoot: section.projectRoot.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty ? nil : section.projectRoot)
    }

    func syncStage4LibraryFromZotero() {
        let formatter = DateFormatter()
        formatter.dateFormat = "yyyyMMdd_HHmmss"
        let outDir = pathJoin(stage4RootDir(), "00_zotero_library_exports")
        let out = pathJoin(outDir, "zotero_library_synced_\(formatter.string(from: Date())).xlsx")
        var args = [
            "stage4-sync-zotero-library",
            "--out", out
        ]
        let collection = material.stage4TargetCollection.trimmingCharacters(in: .whitespacesAndNewlines)
        if !collection.isEmpty { args.append(contentsOf: ["--collection", collection]) }
        runReviewFlowCLI(args, label: "同步 Zotero 文献库表格", module: "reviewflow.step07.cli", afterSuccess: { [weak self] in
            guard let self else { return }
            self.material.libraryPath = out
            self.section.libraryPath = out
            self.material.sheetName = ""
            self.appendLog("已将“文献库表格”更新为：\(out)")
            self.savePersistedSettings(showLog: false)
            self.openURLFromPath(outDir)
            self.showAlert(title: "同步完成", message: "已从 Zotero 导出最新文献库表格，并填入“文献库表格”。\n\n\(out)")
        })
    }

    func makeStage4Workspace(allSections: Bool = false) {
        if material.outlinePath.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty {
            material.outlinePath = section.outlinePath
        }
        if material.libraryPath.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty {
            material.libraryPath = section.libraryPath
        }
        if material.classificationTable.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty {
            material.classificationTable = section.mergedTable
        }
        guard !material.outlinePath.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty else { appendLog("ERROR: 请先选择 outline 文件。"); return }
        guard !material.libraryPath.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty else { appendLog("ERROR: 请先选择文献库 Excel/CSV 文件。"); return }
        guard !material.classificationTable.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty else { appendLog("ERROR: 请先选择 06 合并分类表。"); return }
        let sectionArg = allSections ? "all" : material.targetSection
        let maxPapers = material.maxPapers.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty ? "120" : material.maxPapers
        let writingLanguage = material.stage4Language.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty ? "English" : material.stage4Language
        let minParagraphRefs = material.stage4MinParagraphRefs.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty ? "4" : material.stage4MinParagraphRefs
        let mcpProfile = material.stage4MCPProfile.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty ? "local_or_public" : material.stage4MCPProfile
        var args = [
            "make-stage4-workspace",
            "--outline", material.outlinePath,
            "--library", material.libraryPath,
            "--classification", material.classificationTable,
            "--section", sectionArg,
            "--outdir", material.stage4OutDir,
            "--max-papers", maxPapers,
            "--writing-language", writingLanguage,
            "--min-paragraph-refs", minParagraphRefs,
            "--mcp-profile", mcpProfile
        ]
        let sheet = material.sheetName.trimmingCharacters(in: .whitespacesAndNewlines)
        if !sheet.isEmpty { args.append(contentsOf: ["--sheet", sheet]) }
        if !material.includeIndirect { args.append("--direct-only") }
        let topic = material.stage4Topic.trimmingCharacters(in: .whitespacesAndNewlines)
        if !topic.isEmpty { args.append(contentsOf: ["--topic", topic]) }
        let collection = material.stage4TargetCollection.trimmingCharacters(in: .whitespacesAndNewlines)
        if !collection.isEmpty { args.append(contentsOf: ["--target-collection", collection]) }
        runReviewFlowCLI(args, label: allSections ? "生成全部章节初稿工作区" : "生成当前章节初稿工作区", module: "reviewflow.step07.cli", afterSuccess: { [weak self] in
            guard let self else { return }
            self.material.stage4WorkspaceDir = self.stage4WorkspaceDir()
            self.refreshStage4Progress()
        })
    }

    func makeStage4IntroductionWorkspace() {
        if material.outlinePath.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty {
            material.outlinePath = section.outlinePath
        }
        if material.libraryPath.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty {
            material.libraryPath = section.libraryPath
        }
        guard !material.outlinePath.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty else { appendLog("ERROR: 请先选择 outline 文件。"); return }
        guard !material.libraryPath.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty else { appendLog("ERROR: 请先选择文献库 Excel/CSV 文件。"); return }
        ensureIntroductionSectionSelected()
        let writingLanguage = material.stage4Language.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty ? "English" : material.stage4Language
        let minParagraphRefs = material.stage4MinParagraphRefs.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty ? "5" : material.stage4MinParagraphRefs
        let mcpProfile = material.stage4MCPProfile.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty ? "local_or_public" : material.stage4MCPProfile
        var args = [
            "make-stage4-introduction-workspace",
            "--outline", material.outlinePath,
            "--library", material.libraryPath,
            "--section", material.targetSection,
            "--outdir", material.stage4OutDir,
            "--writing-language", writingLanguage,
            "--min-paragraph-refs", minParagraphRefs,
            "--mcp-profile", mcpProfile
        ]
        let sheet = material.sheetName.trimmingCharacters(in: .whitespacesAndNewlines)
        if !sheet.isEmpty { args.append(contentsOf: ["--sheet", sheet]) }
        let topic = material.stage4Topic.trimmingCharacters(in: .whitespacesAndNewlines)
        if !topic.isEmpty { args.append(contentsOf: ["--topic", topic]) }
        let collection = material.stage4TargetCollection.trimmingCharacters(in: .whitespacesAndNewlines)
        if !collection.isEmpty { args.append(contentsOf: ["--target-collection", collection]) }
        runReviewFlowCLI(args, label: "生成引言特殊章节工作区", module: "reviewflow.step07.cli", afterSuccess: { [weak self] in
            guard let self else { return }
            self.material.stage4WorkspaceDir = self.stage4WorkspaceDir()
            self.refreshStage4Progress()
        })
    }

    func prepareStage4IntroductionInputs() {
        ensureIntroductionSectionSelected()
        let workspace = stage4WorkspaceDir()
        let manifest = pathJoin(workspace, "stage4_manifest.json")
        guard FileManager.default.fileExists(atPath: absolutePath(manifest)) else {
            appendLog("ERROR: 请先生成引言工作区：\(workspace)")
            return
        }
        var args = [
            "stage4-prepare-introduction",
            "--workspace", workspace,
            "--max-reviews", material.stage4IntroMaxReviews.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty ? "80" : material.stage4IntroMaxReviews
        ]
        let query = material.stage4IntroQuery.trimmingCharacters(in: .whitespacesAndNewlines)
        if !query.isEmpty { args.append(contentsOf: ["--query", query]) }
        let collection = material.stage4TargetCollection.trimmingCharacters(in: .whitespacesAndNewlines)
        if !collection.isEmpty { args.append(contentsOf: ["--target-collection", collection]) }
        runReviewFlowCLI(args, label: "准备引言线上输入材料", module: "reviewflow.step07.cli", afterSuccess: { [weak self] in
            guard let self else { return }
            self.openURLFromPath(self.pathJoin(workspace, "01_inputs"))
            self.loadStage4QueueStatus()
        })
    }

    func makeStage4ConclusionWorkspace() {
        if material.outlinePath.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty {
            material.outlinePath = section.outlinePath
        }
        guard !material.outlinePath.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty else { appendLog("ERROR: 请先选择 outline 文件。"); return }
        ensureConclusionSectionSelected()
        let writingLanguage = material.stage4Language.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty ? "English" : material.stage4Language
        let minParagraphRefs = material.stage4MinParagraphRefs.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty ? "0" : material.stage4MinParagraphRefs
        let mcpProfile = material.stage4MCPProfile.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty ? "local_or_public" : material.stage4MCPProfile
        var args = [
            "make-stage4-conclusion-workspace",
            "--outline", material.outlinePath,
            "--section", material.targetSection,
            "--outdir", material.stage4OutDir,
            "--writing-language", writingLanguage,
            "--min-paragraph-refs", minParagraphRefs,
            "--mcp-profile", mcpProfile
        ]
        let topic = material.stage4Topic.trimmingCharacters(in: .whitespacesAndNewlines)
        if !topic.isEmpty { args.append(contentsOf: ["--topic", topic]) }
        let collection = material.stage4TargetCollection.trimmingCharacters(in: .whitespacesAndNewlines)
        if !collection.isEmpty { args.append(contentsOf: ["--target-collection", collection]) }
        runReviewFlowCLI(args, label: "生成结论与展望特殊章节工作区", module: "reviewflow.step07.cli", afterSuccess: { [weak self] in
            guard let self else { return }
            self.material.stage4WorkspaceDir = self.stage4WorkspaceDir()
            self.refreshStage4Progress()
        })
    }

    func prepareStage4ConclusionInputs() {
        ensureConclusionSectionSelected()
        let workspace = stage4WorkspaceDir()
        let manifest = pathJoin(workspace, "stage4_manifest.json")
        guard FileManager.default.fileExists(atPath: absolutePath(manifest)) else {
            appendLog("ERROR: 请先生成结论与展望工作区：\(workspace)")
            return
        }
        var args = ["stage4-prepare-conclusion", "--workspace", workspace]
        let exemplarDir = material.stage4ConclusionExemplarDir.trimmingCharacters(in: .whitespacesAndNewlines)
        if !exemplarDir.isEmpty { args.append(contentsOf: ["--exemplar-dir", exemplarDir]) }
        runReviewFlowCLI(args, label: "准备结论与展望线上输入材料", module: "reviewflow.step07.cli", afterSuccess: { [weak self] in
            guard let self else { return }
            self.openURLFromPath(self.pathJoin(workspace, "01_inputs"))
            self.loadStage4QueueStatus()
        })
    }

    func copyStage4ConclusionPrompt(marker: String, preferredRoute: String? = nil) {
        ensureConclusionSectionSelected()
        copyStage4Prompt(marker: marker, preferredRoute: preferredRoute)
    }

    func copyStage4ConclusionExemplarReselectPrompt() {
        copyStage4ConclusionPrompt(marker: "CONCLUSION_EXEMPLAR_RESELECT_MCP_PROMPT")
    }

    func makeStage4ConclusionOnlinePack() {
        ensureConclusionSectionSelected()
        makeStage4OnlinePack()
    }

    func chooseAndMergeStage4ConclusionOnlineOutput() {
        ensureConclusionSectionSelected()
        chooseAndMergeStage4OnlineOutput()
    }

    func refreshStage4ConclusionProgress() {
        ensureConclusionSectionSelected()
        refreshStage4Progress()
    }

    func refreshStage4ConclusionProgressAndIndex() {
        ensureConclusionSectionSelected()
        refreshStage4ProgressAndIndex()
    }

    func copyStage4IntroductionPrompt(marker: String, preferredRoute: String? = nil) {
        ensureIntroductionSectionSelected()
        copyStage4Prompt(marker: marker, preferredRoute: preferredRoute)
    }

    func copyStage4IntroductionExemplarReselectPrompt() {
        copyStage4IntroductionPrompt(marker: "INTRO_EXEMPLAR_RESELECT_MCP_PROMPT")
    }

    func makeStage4IntroductionOnlinePack() {
        ensureIntroductionSectionSelected()
        makeStage4OnlinePack()
    }

    func chooseAndMergeStage4IntroductionOnlineOutput() {
        ensureIntroductionSectionSelected()
        chooseAndMergeStage4OnlineOutput()
    }

    func refreshStage4IntroductionProgress() {
        ensureIntroductionSectionSelected()
        refreshStage4Progress()
    }

    func refreshStage4IntroductionProgressAndIndex() {
        ensureIntroductionSectionSelected()
        refreshStage4ProgressAndIndex()
    }

    func refreshStage4Progress() {
        let workspace = stage4WorkspaceDir()
        let manifest = pathJoin(workspace, "stage4_manifest.json")
        guard FileManager.default.fileExists(atPath: absolutePath(manifest)) else {
            appendLog("当前章节工作区尚未生成：\(workspace)")
            return
        }
        runReviewFlowCLI(["stage4-progress", "--workspace", workspace], label: "刷新当前章节进度", module: "reviewflow.step07.cli", afterSuccess: { [weak self] in
            self?.loadStage4QueueStatus()
        })
    }

    func refreshStage4ProgressAndIndex() {
        let workspace = stage4WorkspaceDir()
        let manifest = pathJoin(workspace, "stage4_manifest.json")
        guard FileManager.default.fileExists(atPath: absolutePath(manifest)) else {
            appendLog("当前章节工作区尚未生成：\(workspace)")
            return
        }
        runReviewFlowCLI(["stage4-progress", "--workspace", workspace], label: "刷新当前章节进度", module: "reviewflow.step07.cli", afterSuccess: { [weak self] in
            guard let self else { return }
            self.loadStage4QueueStatus()
            self.refreshStage4Index()
        })
    }

    func refreshStage4Index() {
        if material.outlinePath.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty {
            material.outlinePath = section.outlinePath
        }
        if material.libraryPath.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty {
            material.libraryPath = section.libraryPath
        }
        if material.classificationTable.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty {
            material.classificationTable = section.mergedTable
        }
        guard !material.outlinePath.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty else { appendLog("ERROR: 请先选择 outline 文件。"); return }
        guard !material.libraryPath.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty else { appendLog("ERROR: 请先选择文献库 Excel/CSV 文件。"); return }
        guard !material.classificationTable.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty else { appendLog("ERROR: 请先选择 06 合并分类表。"); return }
        var args = [
            "stage4-index",
            "--outline", material.outlinePath,
            "--library", material.libraryPath,
            "--classification", material.classificationTable,
            "--outdir", material.stage4OutDir,
        ]
        let sheet = material.sheetName.trimmingCharacters(in: .whitespacesAndNewlines)
        if !sheet.isEmpty { args.append(contentsOf: ["--sheet", sheet]) }
        if !material.includeIndirect { args.append("--direct-only") }
        runReviewFlowCLI(args, label: "刷新整篇 Stage4 进度表", module: "reviewflow.step07.cli")
    }

    func makeStage4OnlinePack() {
        let workspace = stage4WorkspaceDir()
        let manifest = pathJoin(workspace, "stage4_manifest.json")
        guard FileManager.default.fileExists(atPath: absolutePath(manifest)) else {
            appendLog("ERROR: 请先生成当前章节工作区：\(workspace)")
            return
        }
        let phase = material.stage4OnlinePhase.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty ? "AB" : material.stage4OnlinePhase
        var args = ["stage4-make-online-pack", "--workspace", workspace, "--phase", phase]
        let query = material.stage4IntroQuery.trimmingCharacters(in: .whitespacesAndNewlines)
        if !query.isEmpty { args.append(contentsOf: ["--introduction-query", query]) }
        let maxReviews = material.stage4IntroMaxReviews.trimmingCharacters(in: .whitespacesAndNewlines)
        if !maxReviews.isEmpty { args.append(contentsOf: ["--max-introduction-reviews", maxReviews]) }
        let conclusionExemplarDir = material.stage4ConclusionExemplarDir.trimmingCharacters(in: .whitespacesAndNewlines)
        if !conclusionExemplarDir.isEmpty { args.append(contentsOf: ["--conclusion-exemplar-dir", conclusionExemplarDir]) }
        runReviewFlowCLI(
            args,
            label: "生成 Stage4 线上输入包",
            module: "reviewflow.step07.cli",
            afterSuccess: { [weak self] in
                guard let self else { return }
                self.openURLFromPath(self.pathJoin(workspace, "07_online_roundtrip"))
                self.loadStage4QueueStatus()
            }
        )
    }

    func chooseAndMergeStage4OnlineOutput() {
        let workspace = stage4WorkspaceDir()
        let manifest = pathJoin(workspace, "stage4_manifest.json")
        guard FileManager.default.fileExists(atPath: absolutePath(manifest)) else {
            appendLog("ERROR: 请先生成当前章节工作区：\(workspace)")
            return
        }
        let panel = NSOpenPanel()
        panel.title = "选择线上 AI 返回的输出包 zip 或输出目录"
        panel.canChooseFiles = true
        panel.canChooseDirectories = true
        panel.allowsMultipleSelection = false
        panel.canCreateDirectories = false
        guard panel.runModal() == .OK, let url = panel.url else { return }
        mergeStage4OnlineOutput(url.path)
    }

    func mergeStage4OnlineOutput(_ input: String) {
        let workspace = stage4WorkspaceDir()
        let manifest = pathJoin(workspace, "stage4_manifest.json")
        guard FileManager.default.fileExists(atPath: absolutePath(manifest)) else {
            appendLog("ERROR: 请先生成当前章节工作区：\(workspace)")
            return
        }
        guard FileManager.default.fileExists(atPath: absolutePath(input)) else {
            appendLog("ERROR: 找不到线上输出包：\(input)")
            return
        }
        runReviewFlowCLI(
            ["stage4-merge-online-output", "--workspace", workspace, "--input", input],
            label: "合并 Stage4 线上输出包",
            module: "reviewflow.step07.cli",
            afterSuccess: { [weak self] in
                self?.refreshStage4Progress()
            }
        )
    }

    func stage5Dir() -> String {
        pathJoin(stage4WorkspaceDir(), "10_factcheck_polish")
    }

    func stage4SectionsRootDir() -> String {
        let raw = material.stage4OutDir.trimmingCharacters(in: .whitespacesAndNewlines)
        return raw.isEmpty ? "runs/stage4_sections" : raw
    }

    func manuscriptLanguageWorkspaceDir() -> String {
        let raw = stage5.manuscriptLanguageWorkspace.trimmingCharacters(in: .whitespacesAndNewlines)
        if !raw.isEmpty { return raw }
        let root = URL(fileURLWithPath: absolutePath(stage4SectionsRootDir()))
        return root.deletingLastPathComponent().appendingPathComponent("stage5_manuscript_language_logic").path
    }

    func manuscriptFactcheckWorkspaceDir() -> String {
        let raw = stage5.manuscriptFactcheckWorkspace.trimmingCharacters(in: .whitespacesAndNewlines)
        if !raw.isEmpty { return raw }
        let language = URL(fileURLWithPath: absolutePath(manuscriptLanguageWorkspaceDir()))
        return language.deletingLastPathComponent().appendingPathComponent("stage5_manuscript_factcheck").path
    }

    func makeManuscriptLanguageWorkspace() {
        let root = stage4SectionsRootDir()
        guard FileManager.default.fileExists(atPath: absolutePath(root)) else {
            appendLog("ERROR: 找不到 Stage4 sections 根目录：\(root)")
            return
        }
        let workspace = manuscriptLanguageWorkspaceDir()
        stage5.manuscriptLanguageWorkspace = workspace
        stage5.manuscriptFactcheckWorkspace = manuscriptFactcheckWorkspaceDir()
        var args = ["make-language-logic-workspace", "--stage4-root", root, "--outdir", workspace]
        let title = stage5.manuscriptTitle.trimmingCharacters(in: .whitespacesAndNewlines)
        if !title.isEmpty { args.append(contentsOf: ["--title", title]) }
        let journal = stage5.targetJournal.trimmingCharacters(in: .whitespacesAndNewlines)
        if !journal.isEmpty { args.append(contentsOf: ["--target-journal", journal]) }
        let style = stage5.styleExamplesPath.trimmingCharacters(in: .whitespacesAndNewlines)
        if !style.isEmpty { args.append(contentsOf: ["--style-examples", style]) }
        let language = material.stage4Language.trimmingCharacters(in: .whitespacesAndNewlines)
        if !language.isEmpty { args.append(contentsOf: ["--writing-language", language]) }
        if stage5.preferStage5Manuscript { args.append("--prefer-stage5") }
        runReviewFlowCLI(args, label: "生成全文语言逻辑工作区", module: "reviewflow.step10.cli", afterSuccess: { [weak self] in
            self?.loadManuscriptLanguageStatus()
        })
    }

    func makeManuscriptLanguageOnlinePack() {
        let root = stage4SectionsRootDir()
        guard FileManager.default.fileExists(atPath: absolutePath(root)) else {
            appendLog("ERROR: 找不到 Stage4 sections 根目录：\(root)")
            return
        }
        let workspace = manuscriptLanguageWorkspaceDir()
        stage5.manuscriptLanguageWorkspace = workspace
        stage5.manuscriptFactcheckWorkspace = manuscriptFactcheckWorkspaceDir()
        var args = ["language-logic-make-online-pack", "--stage4-root", root, "--workspace-outdir", workspace]
        let title = stage5.manuscriptTitle.trimmingCharacters(in: .whitespacesAndNewlines)
        if !title.isEmpty { args.append(contentsOf: ["--title", title]) }
        let journal = stage5.targetJournal.trimmingCharacters(in: .whitespacesAndNewlines)
        if !journal.isEmpty { args.append(contentsOf: ["--target-journal", journal]) }
        let style = stage5.styleExamplesPath.trimmingCharacters(in: .whitespacesAndNewlines)
        if !style.isEmpty { args.append(contentsOf: ["--style-examples", style]) }
        let language = material.stage4Language.trimmingCharacters(in: .whitespacesAndNewlines)
        if !language.isEmpty { args.append(contentsOf: ["--writing-language", language]) }
        if stage5.preferStage5Manuscript { args.append("--prefer-stage5") }
        runReviewFlowCLI(args, label: "生成全文语言逻辑线上精修包", module: "reviewflow.step10.cli", afterSuccess: { [weak self] in
            guard let self else { return }
            self.openURLFromPath(self.pathJoin(self.manuscriptLanguageWorkspaceDir(), "07_online_roundtrip"))
            self.loadManuscriptLanguageStatus()
        })
    }

    func refreshManuscriptLanguageProgress() {
        let workspace = manuscriptLanguageWorkspaceDir()
        guard FileManager.default.fileExists(atPath: absolutePath(workspace)) else {
            manuscriptLanguageStatus = "全文语言逻辑：尚未创建工作区。"
            appendLog("ERROR: 请先生成全文语言逻辑工作区：\(workspace)")
            return
        }
        runReviewFlowCLI(["language-logic-progress", "--workspace", workspace], label: "刷新全文语言逻辑进度", module: "reviewflow.step10.cli", afterSuccess: { [weak self] in
            self?.loadManuscriptLanguageStatus()
        })
    }

    func chooseAndMergeManuscriptLanguageOutput() {
        let workspace = manuscriptLanguageWorkspaceDir()
        guard FileManager.default.fileExists(atPath: absolutePath(pathJoin(workspace, "manuscript_language_manifest.json"))) else {
            appendLog("ERROR: 请先生成全文语言逻辑工作区：\(workspace)")
            return
        }
        let panel = NSOpenPanel()
        panel.title = "选择全文语言逻辑线上 AI 返回输出包 zip 或输出目录"
        panel.canChooseFiles = true
        panel.canChooseDirectories = true
        panel.allowsMultipleSelection = false
        panel.canCreateDirectories = false
        guard panel.runModal() == .OK, let url = panel.url else { return }
        mergeManuscriptLanguageOutput(url.path)
    }

    func mergeManuscriptLanguageOutput(_ input: String) {
        let workspace = manuscriptLanguageWorkspaceDir()
        guard FileManager.default.fileExists(atPath: absolutePath(input)) else {
            appendLog("ERROR: 找不到全文语言逻辑输出包：\(input)")
            return
        }
        runReviewFlowCLI(
            ["language-logic-merge-online-output", "--workspace", workspace, "--input", input],
            label: "合并全文语言逻辑输出包",
            module: "reviewflow.step10.cli",
            afterSuccess: { [weak self] in self?.loadManuscriptLanguageStatus() }
        )
    }

    func copyManuscriptLanguagePrompt() {
        let path = pathJoin(pathJoin(manuscriptLanguageWorkspaceDir(), "02_ai_prompts"), "MANUSCRIPT_LANGUAGE_LOGIC_POLISH_PROMPT.md")
        guard FileManager.default.fileExists(atPath: absolutePath(path)) else {
            appendLog("ERROR: 未找到全文语言逻辑提示词，请先生成工作区：\(path)")
            return
        }
        let text = (try? String(contentsOfFile: absolutePath(path), encoding: .utf8)) ?? ""
        guard !text.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty else {
            appendLog("ERROR: 全文语言逻辑提示词为空：\(path)")
            return
        }
        NSPasteboard.general.clearContents()
        NSPasteboard.general.setString(text, forType: .string)
        appendLog("全文语言逻辑提示词已复制到剪贴板：\(path)")
    }

    func loadManuscriptLanguageStatus() {
        let progressPath = absolutePath(pathJoin(manuscriptLanguageWorkspaceDir(), "manuscript_language_progress.json"))
        guard
            let data = FileManager.default.contents(atPath: progressPath),
            let obj = try? JSONSerialization.jsonObject(with: data) as? [String: Any]
        else {
            manuscriptLanguageStatus = "全文语言逻辑：尚未创建或刷新工作区。"
            return
        }
        let next = (obj["next_actions"] as? [String])?.first ?? ""
        manuscriptLanguageStatus = [
            "状态：\(obj["overall_status"] as? String ?? "")",
            "sections=\(obj["section_count"] ?? 0)；source rows=\(obj["source_rows"] ?? 0)",
            "merged=\((obj["merged_manuscript_ready"] as? Bool ?? false) ? "done" : "missing")；polished=\((obj["polished_manuscript_ready"] as? Bool ?? false) ? "done" : "missing")；report=\((obj["revision_report_ready"] as? Bool ?? false) ? "done" : "missing")",
            "change rows=\(obj["language_logic_change_rows"] ?? 0)；logic issues=\(obj["language_logic_issue_rows"] ?? 0)；meaning-change risks=\(obj["meaning_change_risk_rows"] ?? 0)；CJK chars=\(obj["cjk_chars_in_polished_manuscript"] ?? 0)",
            next.isEmpty ? "" : "下一步：\(next)"
        ].filter { !$0.isEmpty }.joined(separator: "\n")
    }

    func makeManuscriptFactcheckWorkspace() {
        let languageWorkspace = manuscriptLanguageWorkspaceDir()
        let polished = pathJoin(pathJoin(languageWorkspace, "03_outputs"), "manuscript_language_polished.md")
        guard FileManager.default.fileExists(atPath: absolutePath(polished)) else {
            appendLog("ERROR: 请先完成全文语言逻辑精修稿：\(polished)")
            return
        }
        let workspace = manuscriptFactcheckWorkspaceDir()
        stage5.manuscriptFactcheckWorkspace = workspace
        runReviewFlowCLI(
            ["make-factcheck-workspace", "--language-workspace", languageWorkspace, "--outdir", workspace],
            label: "生成全文事实核查工作区",
            module: "reviewflow.step10.cli",
            afterSuccess: { [weak self] in self?.loadManuscriptFactcheckStatus() }
        )
    }

    func refreshManuscriptFactcheckProgress() {
        let workspace = manuscriptFactcheckWorkspaceDir()
        guard FileManager.default.fileExists(atPath: absolutePath(workspace)) else {
            manuscriptFactcheckStatus = "全文事实核查：尚未创建工作区。"
            appendLog("ERROR: 请先生成全文事实核查工作区：\(workspace)")
            return
        }
        runReviewFlowCLI(["factcheck-progress", "--workspace", workspace], label: "刷新全文事实核查进度", module: "reviewflow.step10.cli", afterSuccess: { [weak self] in
            self?.loadManuscriptFactcheckStatus()
        })
    }

    func chooseAndMergeManuscriptFactcheckOutput() {
        let workspace = manuscriptFactcheckWorkspaceDir()
        guard FileManager.default.fileExists(atPath: absolutePath(pathJoin(workspace, "manuscript_factcheck_manifest.json"))) else {
            appendLog("ERROR: 请先生成全文事实核查工作区：\(workspace)")
            return
        }
        let panel = NSOpenPanel()
        panel.title = "选择全文事实核查输出包 zip 或输出目录"
        panel.canChooseFiles = true
        panel.canChooseDirectories = true
        panel.allowsMultipleSelection = false
        panel.canCreateDirectories = false
        guard panel.runModal() == .OK, let url = panel.url else { return }
        mergeManuscriptFactcheckOutput(url.path)
    }

    func mergeManuscriptFactcheckOutput(_ input: String) {
        let workspace = manuscriptFactcheckWorkspaceDir()
        guard FileManager.default.fileExists(atPath: absolutePath(input)) else {
            appendLog("ERROR: 找不到全文事实核查输出包：\(input)")
            return
        }
        runReviewFlowCLI(
            ["factcheck-merge-output", "--workspace", workspace, "--input", input],
            label: "合并全文事实核查输出包",
            module: "reviewflow.step10.cli",
            afterSuccess: { [weak self] in self?.loadManuscriptFactcheckStatus() }
        )
    }

    func copyManuscriptFactcheckPrompt() {
        let path = pathJoin(pathJoin(manuscriptFactcheckWorkspaceDir(), "02_ai_prompts"), "MANUSCRIPT_FACTCHECK_PROMPT.md")
        guard FileManager.default.fileExists(atPath: absolutePath(path)) else {
            appendLog("ERROR: 未找到全文事实核查提示词，请先生成工作区：\(path)")
            return
        }
        let text = (try? String(contentsOfFile: absolutePath(path), encoding: .utf8)) ?? ""
        guard !text.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty else {
            appendLog("ERROR: 全文事实核查提示词为空：\(path)")
            return
        }
        NSPasteboard.general.clearContents()
        NSPasteboard.general.setString(text, forType: .string)
        appendLog("全文事实核查提示词已复制到剪贴板：\(path)")
    }

    func loadManuscriptFactcheckStatus() {
        let progressPath = absolutePath(pathJoin(manuscriptFactcheckWorkspaceDir(), "manuscript_factcheck_progress.json"))
        guard
            let data = FileManager.default.contents(atPath: progressPath),
            let obj = try? JSONSerialization.jsonObject(with: data) as? [String: Any]
        else {
            manuscriptFactcheckStatus = "全文事实核查：尚未创建或刷新工作区。"
            return
        }
        let next = (obj["next_actions"] as? [String])?.first ?? ""
        manuscriptFactcheckStatus = [
            "状态：\(obj["overall_status"] as? String ?? "")",
            "sentences=\(obj["sentence_count"] ?? 0)；plan rows=\(obj["plan_rows"] ?? 0)；audit rows=\(obj["audit_rows"] ?? 0)；problem rows=\(obj["problem_audit_rows"] ?? 0)",
            "polished input=\((obj["polished_manuscript_ready"] as? Bool ?? false) ? "done" : "missing")；factchecked manuscript=\((obj["factchecked_manuscript_ready"] as? Bool ?? false) ? "done" : "missing")；summary=\((obj["factcheck_summary_ready"] as? Bool ?? false) ? "done" : "missing")",
            "open claim issues=\(obj["open_claim_issues"] ?? 0)；open fulltext followups=\(obj["open_fulltext_followups"] ?? 0)",
            next.isEmpty ? "" : "下一步：\(next)"
        ].filter { !$0.isEmpty }.joined(separator: "\n")
    }

    func figureWorkspaceDir() -> String {
        let raw = figures.workspace.trimmingCharacters(in: .whitespacesAndNewlines)
        return raw.isEmpty ? "runs/11_figures" : raw
    }

    func makeFigureWorkspace() {
        let workspace = figureWorkspaceDir()
        figures.workspace = workspace
        var args = ["make-figure-workspace", "--outdir", workspace]
        if let manuscript = existingOptionalFigureInput(figures.manuscriptPath, label: "论文全文") {
            args.append(contentsOf: ["--manuscript", manuscript])
        }
        if let examples = existingOptionalFigureInput(figures.figureExamplesPath, label: "配图范文") {
            args.append(contentsOf: ["--figure-examples", examples])
        }
        if let materials = existingOptionalFigureInput(figures.exampleMaterialsPath, label: "范文 PDF/图片材料包") {
            args.append(contentsOf: ["--figure-example-materials", materials])
        }
        if let refMap = existingOptionalFigureInput(figures.referenceMapPath, label: "RE / 文献映射") {
            args.append(contentsOf: ["--reference-map", refMap])
        }
        let title = figures.manuscriptTitle.trimmingCharacters(in: .whitespacesAndNewlines)
        if !title.isEmpty { args.append(contentsOf: ["--title", title]) }
        let journal = figures.targetJournal.trimmingCharacters(in: .whitespacesAndNewlines)
        if !journal.isEmpty { args.append(contentsOf: ["--target-journal", journal]) }
        let requirements = figures.figureRequirements.trimmingCharacters(in: .whitespacesAndNewlines)
        if !requirements.isEmpty { args.append(contentsOf: ["--figure-requirements", requirements]) }
        runReviewFlowCLI(args, label: "生成 Step11 配图工作区", module: "reviewflow.step11.cli", afterSuccess: { [weak self] in
            self?.loadFigureStatus()
        })
    }

    private func existingOptionalFigureInput(_ raw: String, label: String) -> String? {
        let value = raw.trimmingCharacters(in: .whitespacesAndNewlines)
        guard !value.isEmpty else { return nil }
        if FileManager.default.fileExists(atPath: absolutePath(value)) {
            return value
        }
        appendLog("WARNING: \(label) 路径不存在，先生成占位输入：\(value)")
        return nil
    }

    func refreshFigureProgress() {
        let workspace = figureWorkspaceDir()
        guard FileManager.default.fileExists(atPath: absolutePath(workspace)) else {
            figureStatus = "配图：尚未创建工作区。"
            appendLog("ERROR: 请先生成配图工作区：\(workspace)")
            return
        }
        runReviewFlowCLI(["figure-progress", "--workspace", workspace], label: "刷新 Step11 配图进度", module: "reviewflow.step11.cli", afterSuccess: { [weak self] in
            self?.loadFigureStatus()
        })
    }

    func makeFigureStrategyOnlinePack(includeImages: Bool = false) {
        let workspace = figureWorkspaceDir()
        guard FileManager.default.fileExists(atPath: absolutePath(pathJoin(workspace, "figure_workspace_manifest.json"))) else {
            appendLog("ERROR: 请先生成配图工作区：\(workspace)")
            return
        }
        var args = ["make-strategy-online-pack", "--workspace", workspace]
        if includeImages {
            args.append("--include-example-images")
        }
        runReviewFlowCLI(
            args,
            label: includeImages ? "生成 Step11 策略线上往返包（范文+图）" : "生成 Step11 策略线上往返包（范文）",
            module: "reviewflow.step11.cli",
            afterSuccess: { [weak self] in
                guard let self else { return }
                self.openURLFromPath(self.pathJoin(workspace, "07_roundtrip"))
                self.loadFigureStatus()
            }
        )
    }

    func chooseAndMergeFigureOutput() {
        let workspace = figureWorkspaceDir()
        guard FileManager.default.fileExists(atPath: absolutePath(pathJoin(workspace, "figure_workspace_manifest.json"))) else {
            appendLog("ERROR: 请先生成配图工作区：\(workspace)")
            return
        }
        let panel = NSOpenPanel()
        panel.title = "选择配图 AI 返回输出包 zip 或输出目录"
        panel.canChooseFiles = true
        panel.canChooseDirectories = true
        panel.allowsMultipleSelection = false
        panel.canCreateDirectories = false
        guard panel.runModal() == .OK, let url = panel.url else { return }
        mergeFigureOutput(url.path)
    }

    func mergeFigureOutput(_ input: String) {
        let workspace = figureWorkspaceDir()
        guard FileManager.default.fileExists(atPath: absolutePath(input)) else {
            appendLog("ERROR: 找不到配图输出包：\(input)")
            return
        }
        runReviewFlowCLI(
            ["merge-figure-output", "--workspace", workspace, "--input", input],
            label: "合并 Step11 配图输出包",
            module: "reviewflow.step11.cli",
            afterSuccess: { [weak self] in self?.loadFigureStatus() }
        )
    }

    func copyFigurePrompt(kind: String) {
        let names = [
            "example": "FIGURE_EXAMPLE_DIGEST_PROMPT.md",
            "example_digest": "FIGURE_EXAMPLE_DIGEST_PROMPT.md",
            "strategy": "FIGURE_STRATEGY_ANALYSIS_PROMPT.md",
            "roadmap": "FIGURE_EXECUTION_ROADMAP_PROMPT.md",
            "source": "FIGURE_SOURCE_TRACE_AND_PERMISSION_PROMPT.md"
        ]
        guard let name = names[kind] else {
            appendLog("ERROR: 未知配图提示词类型：\(kind)")
            return
        }
        let path = pathJoin(pathJoin(figureWorkspaceDir(), "02_ai_prompts"), name)
        guard FileManager.default.fileExists(atPath: absolutePath(path)) else {
            appendLog("ERROR: 未找到配图提示词，请先生成工作区：\(path)")
            return
        }
        let text = (try? String(contentsOfFile: absolutePath(path), encoding: .utf8)) ?? ""
        guard !text.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty else {
            appendLog("ERROR: 配图提示词为空：\(path)")
            return
        }
        NSPasteboard.general.clearContents()
        NSPasteboard.general.setString(text, forType: .string)
        appendLog("配图提示词已复制到剪贴板：\(path)")
    }

    func loadFigureStatus() {
        let progressPath = absolutePath(pathJoin(figureWorkspaceDir(), "figure_progress.json"))
        guard
            let data = FileManager.default.contents(atPath: progressPath),
            let obj = try? JSONSerialization.jsonObject(with: data) as? [String: Any]
        else {
            figureStatus = "配图：尚未创建或刷新工作区。"
            return
        }
        let next = (obj["next_actions"] as? [String])?.first ?? ""
        let missing = (obj["missing_inputs"] as? [String]) ?? []
        figureStatus = [
            "状态：\(obj["overall_status"] as? String ?? "")",
            "example materials=\(obj["example_material_files"] ?? 0)；figures=\(obj["figure_rows"] ?? 0)；source images=\(obj["source_image_rows"] ?? 0)；permissions=\(obj["permission_rows"] ?? 0)；open permissions=\(obj["open_permissions"] ?? 0)",
            "strategy=\((obj["strategy_report_ready"] as? Bool ?? false) ? "done" : "missing")；roadmap=\((obj["execution_roadmap_ready"] as? Bool ?? false) ? "done" : "missing")；captions=\((obj["captions_ready"] as? Bool ?? false) ? "done" : "missing")",
            missing.isEmpty ? "" : "缺少输入：\(missing.joined(separator: ", "))",
            next.isEmpty ? "" : "下一步：\(next)"
        ].filter { !$0.isEmpty }.joined(separator: "\n")
    }

    func makeStage5Workspace() {
        let workspace = stage4WorkspaceDir()
        let manifest = pathJoin(workspace, "stage4_manifest.json")
        guard FileManager.default.fileExists(atPath: absolutePath(manifest)) else {
            appendLog("ERROR: 请先生成当前 Stage4 section 工作区：\(workspace)")
            return
        }
        var args = ["make-stage5-workspace", "--workspace", workspace]
        let journal = stage5.targetJournal.trimmingCharacters(in: .whitespacesAndNewlines)
        if !journal.isEmpty { args.append(contentsOf: ["--target-journal", journal]) }
        let style = stage5.styleExamplesPath.trimmingCharacters(in: .whitespacesAndNewlines)
        if !style.isEmpty { args.append(contentsOf: ["--style-examples", style]) }
        let language = material.stage4Language.trimmingCharacters(in: .whitespacesAndNewlines)
        if !language.isEmpty { args.append(contentsOf: ["--writing-language", language]) }
        runReviewFlowCLI(args, label: "生成 Step10 本地事实核查工作区", module: "reviewflow.step10.cli", afterSuccess: { [weak self] in
            self?.loadStage5Status()
        })
    }

    func refreshStage5Progress() {
        let workspace = stage4WorkspaceDir()
        let manifest = pathJoin(workspace, "stage4_manifest.json")
        guard FileManager.default.fileExists(atPath: absolutePath(manifest)) else {
            appendLog("ERROR: 请先生成当前 Stage4 section 工作区：\(workspace)")
            return
        }
        runReviewFlowCLI(["stage5-progress", "--workspace", workspace], label: "刷新 Step10 事实核查/语言精修进度", module: "reviewflow.step10.cli", afterSuccess: { [weak self] in
            self?.loadStage5Status()
        })
    }

    func makeStage5OnlinePack() {
        let workspace = stage4WorkspaceDir()
        let manifest = pathJoin(workspace, "stage4_manifest.json")
        guard FileManager.default.fileExists(atPath: absolutePath(manifest)) else {
            appendLog("ERROR: 请先生成当前 Stage4 section 工作区：\(workspace)")
            return
        }
        var args = ["stage5-make-online-pack", "--workspace", workspace]
        let journal = stage5.targetJournal.trimmingCharacters(in: .whitespacesAndNewlines)
        if !journal.isEmpty { args.append(contentsOf: ["--target-journal", journal]) }
        let style = stage5.styleExamplesPath.trimmingCharacters(in: .whitespacesAndNewlines)
        if !style.isEmpty { args.append(contentsOf: ["--style-examples", style]) }
        let language = material.stage4Language.trimmingCharacters(in: .whitespacesAndNewlines)
        if !language.isEmpty { args.append(contentsOf: ["--writing-language", language]) }
        runReviewFlowCLI(args, label: "生成 Step10 线上语言精修输入包", module: "reviewflow.step10.cli", afterSuccess: { [weak self] in
            guard let self else { return }
            self.openURLFromPath(self.pathJoin(self.stage5Dir(), "07_online_roundtrip"))
            self.loadStage5Status()
        })
    }

    func chooseAndMergeStage5OnlineOutput() {
        let workspace = stage4WorkspaceDir()
        let manifest = pathJoin(workspace, "stage4_manifest.json")
        guard FileManager.default.fileExists(atPath: absolutePath(manifest)) else {
            appendLog("ERROR: 请先生成当前 Stage4 section 工作区：\(workspace)")
            return
        }
        let panel = NSOpenPanel()
        panel.title = "选择 Step10 线上 AI 返回的语言精修输出包 zip 或输出目录"
        panel.canChooseFiles = true
        panel.canChooseDirectories = true
        panel.allowsMultipleSelection = false
        panel.canCreateDirectories = false
        guard panel.runModal() == .OK, let url = panel.url else { return }
        mergeStage5OnlineOutput(url.path)
    }

    func mergeStage5OnlineOutput(_ input: String) {
        let workspace = stage4WorkspaceDir()
        let manifest = pathJoin(workspace, "stage4_manifest.json")
        guard FileManager.default.fileExists(atPath: absolutePath(manifest)) else {
            appendLog("ERROR: 请先生成当前 Stage4 section 工作区：\(workspace)")
            return
        }
        guard FileManager.default.fileExists(atPath: absolutePath(input)) else {
            appendLog("ERROR: 找不到 Step10 线上语言精修输出包：\(input)")
            return
        }
        runReviewFlowCLI(
            ["stage5-merge-online-output", "--workspace", workspace, "--input", input],
            label: "合并 Step10 线上语言精修输出包",
            module: "reviewflow.step10.cli",
            afterSuccess: { [weak self] in self?.loadStage5Status() }
        )
    }

    func copyStage5LocalPrompt() {
        let path = stage5LocalPromptPath()
        guard FileManager.default.fileExists(atPath: absolutePath(path)) else {
            appendLog("ERROR: 未找到 Step10 本地事实核查提示词，请先生成工作区：\(path)")
            return
        }
        let text = (try? String(contentsOfFile: absolutePath(path), encoding: .utf8)) ?? ""
        guard !text.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty else {
            appendLog("ERROR: Step10 本地事实核查提示词为空：\(path)")
            return
        }
        NSPasteboard.general.clearContents()
        NSPasteboard.general.setString(text, forType: .string)
        appendLog("Step10 本地事实核查提示词已复制到剪贴板：\(path)")
    }

    func stage5LocalPromptPath() -> String {
        let promptDir = absolutePath(pathJoin(stage5Dir(), "02_ai_prompts"))
        if let urls = try? FileManager.default.contentsOfDirectory(at: URL(fileURLWithPath: promptDir), includingPropertiesForKeys: nil) {
            if let hit = urls.first(where: { $0.lastPathComponent.hasSuffix("LOCAL_FACTCHECK_PROMPT.md") }) {
                return hit.path
            }
            if let hit = urls.first(where: { $0.lastPathComponent.hasSuffix("LOCAL_FACTCHECK_POLISH_PROMPT.md") }) {
                return hit.path
            }
        }
        return pathJoin(pathJoin(stage5Dir(), "02_ai_prompts"), "LOCAL_FACTCHECK_PROMPT.md")
    }

    func loadStage5Status() {
        let progressPath = absolutePath(pathJoin(stage5Dir(), "stage5_progress.json"))
        guard
            let data = FileManager.default.contents(atPath: progressPath),
            let obj = try? JSONSerialization.jsonObject(with: data) as? [String: Any]
        else {
            stage5Status = "Step10：尚未创建或刷新 10_factcheck_polish/。"
            return
        }
        let outputs = obj["outputs"] as? [String: Any] ?? [:]
        let outputText = outputs.keys.sorted().map { "\($0)=\(outputs[$0] ?? "")" }.joined(separator: "；")
        let next = (obj["next_actions"] as? [String])?.first ?? ""
        stage5Status = [
            "Step10 状态：\(obj["overall_status"] as? String ?? "")",
            "paragraphs=\(obj["paragraph_count"] ?? 0)；fact-check rows=\(obj["fact_check_rows"] ?? 0)；problem rows=\(obj["problem_fact_check_rows"] ?? 0)",
            "fact-checked handoff=\((obj["fact_checked_section_ready"] as? Bool ?? false) ? "done" : "missing")；polished section=\((obj["polished_section_ready"] as? Bool ?? false) ? "done" : "missing")",
            "open claim issues=\(obj["open_claim_issues"] ?? 0)；open revision decisions=\(obj["open_revision_decisions"] ?? 0)；open style issues=\(obj["open_style_issues"] ?? 0)",
            outputText.isEmpty ? "" : "outputs: \(outputText)",
            next.isEmpty ? "" : "下一步：\(next)"
        ].filter { !$0.isEmpty }.joined(separator: "\n")
    }

    func loadStage4QueueStatus() {
        let progressPath = absolutePath(pathJoin(stage4WorkspaceDir(), "stage4_progress.json"))
        guard let data = FileManager.default.contents(atPath: progressPath),
              let obj = try? JSONSerialization.jsonObject(with: data) as? [String: Any],
              let queues = obj["queues"] as? [String: Any] else {
            stage4QueueStatus = "待办摘要：暂无 queue 信息；请先刷新本节进度。"
            stage4DashboardStatus = "Dashboard：暂无解析结果；请先刷新本节进度。"
            stage4EvidenceClosureStatus = "证据闭环：暂无解析结果；请先刷新本节进度。"
            stage4EvidenceTodos = []
            return
        }
        let text = (queues["attention_text"] as? String) ?? "暂无待办摘要。"
        var lines = ["待办摘要：\(text)"]
        if let pending = queues["pending_work"] as? [String: Any] {
            let order = [
                "open_evidence_gaps",
                "proposed_supplements",
                "accepted_or_used_supplements_pending_zotero",
                "pending_fulltext_requests",
                "pending_online_local_todos",
                "pending_zotero_writeback_plans"
            ]
            for key in order {
                if let value = pending[key] {
                    lines.append("- \(key): \(value)")
                }
            }
        }
        lines.append("规则：proposed/pending 只是待办；只有 fetched、accepted_for_draft、used_in_current_draft 或 synced/applied 才能作为本轮正文证据。")
        stage4QueueStatus = lines.joined(separator: "\n")
        stage4DashboardStatus = formatStage4Dashboard(obj["dashboard"] as? [String: Any])
        stage4EvidenceClosureStatus = formatStage4EvidenceClosure(obj["evidence_closure"] as? [String: Any])
        stage4EvidenceTodos = loadStage4EvidenceTodos()
    }

    private func formatStage4EvidenceClosure(_ closure: [String: Any]?) -> String {
        guard let closure else {
            return "证据闭环：暂无解析结果；请先刷新本节进度。"
        }
        let status = closure["status"] as? String ?? "unknown"
        let pending = closure["evidence_pending_total"] ?? 0
        let message = closure["message"] as? String ?? ""
        if status == "evidence_closed" {
            return "证据闭环：已关闭 · pending \(pending)。可以进入 Step 9，但仍需人工终审。"
        }
        return "证据闭环：未完成 · pending \(pending)。\(message)"
    }

    private func formatStage4Dashboard(_ dashboard: [String: Any]?) -> String {
        guard let dashboard else {
            return "Dashboard：暂无解析结果；请先刷新本节进度。"
        }
        let bar = dashboard["output_completion_bar"] as? String ?? ""
        let percent = dashboard["output_completion_percent"] ?? 0
        let attention = dashboard["attention_level"] as? String ?? "unknown"
        let pending = dashboard["pending_total"] ?? 0
        var lines = ["Dashboard：\(bar) \(percent)% · \(attention) · pending \(pending)"]
        if let cards = dashboard["phase_cards"] as? [[String: Any]] {
            for card in cards.prefix(4) {
                let key = card["key"] as? String ?? ""
                let label = card["label"] as? String ?? ""
                let status = card["status"] as? String ?? ""
                let summary = card["summary"] as? String ?? ""
                lines.append("- \(key) \(label): \(status) · \(summary)")
            }
        }
        if let risks = dashboard["risk_flags"] as? [[String: Any]], !risks.isEmpty {
            let firstRisks = risks.prefix(2).compactMap { $0["message"] as? String }.joined(separator: "；")
            let extra = max(0, risks.count - 2)
            lines.append("风险：\(firstRisks)" + (extra > 0 ? "；另有 \(extra) 项" : ""))
        } else {
            lines.append("风险：当前没有解析出的阻塞项。")
        }
        if let actions = dashboard["next_actions"] as? [String], let first = actions.first {
            lines.append("下一步：\(first)")
        }
        return lines.joined(separator: "\n")
    }

    private func loadStage4EvidenceTodos() -> [Stage4EvidenceTodo] {
        let workspace = stage4WorkspaceDir()
        let canonicalPath = pathJoin(workspace, "05_audit/evidence_closure_todo_register.csv")
        let hasCanonical = FileManager.default.fileExists(atPath: absolutePath(canonicalPath))
        let canonical = loadStage4CanonicalEvidenceClosureTodos(path: canonicalPath)
        let todos: [Stage4EvidenceTodo]
        if hasCanonical {
            todos = canonical
        } else {
            // Fallback for older workspaces before evidence_closure_todo_register.csv existed.
            var fallback: [Stage4EvidenceTodo] = []
            fallback.append(contentsOf: loadStage4FulltextTodos(workspace: workspace))
            fallback.append(contentsOf: loadStage4OnlineTodos(workspace: workspace))
            fallback.append(contentsOf: loadStage4EvidenceGapTodos(workspace: workspace))
            fallback.append(contentsOf: loadStage4SupplementTodos(workspace: workspace))
            fallback.append(contentsOf: loadStage4ZoteroWritebackTodos(workspace: workspace))
            todos = fallback
        }
        return todos.sorted { lhs, rhs in
            if lhs.isBlocking != rhs.isBlocking { return lhs.isBlocking && !rhs.isBlocking }
            if lhs.kind.rawValue != rhs.kind.rawValue { return lhs.kind.rawValue < rhs.kind.rawValue }
            return lhs.id < rhs.id
        }
    }

    private func loadStage4CanonicalEvidenceClosureTodos(path: String) -> [Stage4EvidenceTodo] {
        let rows = readCSVRows(path)
        return rows.compactMap { row in
            let status = normalizedStatus(row["status"] ?? "")
            if status == "template" { return nil }
            if stage4ShowOpenTodosOnly && isClosedStage4TodoStatus(status) { return nil }
            let taskType = row["task_type"] ?? ""
            let requiredPath = row["required_path"] ?? ""
            let sourceFile = row["source_file"] ?? "05_audit/evidence_closure_todo_register.csv"
            let target = row["target_ref_or_doi"] ?? ""
            let title = row["title"] ?? ""
            let taskID = row["task_id"] ?? (row["source_key"] ?? title + target)
            let combined = normalizedStatus("\(taskType) \(requiredPath) \(sourceFile) \(row["ui_primary_action"] ?? "")")
            let kind = stage4TodoKind(taskType: taskType, sourceFile: sourceFile)
            let canPDF = normalizedStatus(row["ui_manual_pdf_enabled"] ?? "") == "yes" || combined.contains("fulltext") || combined.contains("pdf")
            let canSync = normalizedStatus(row["ui_manual_supp_sync_enabled"] ?? "") == "yes" || combined.contains("supplement") || combined.contains("zotero_writeback") || combined.contains("zotero_sync")
            let isDOI = target.lowercased().hasPrefix("10.") || (target.contains("/") && target.rangeOfCharacter(from: .decimalDigits) != nil)
            return Stage4EvidenceTodo(
                id: taskID,
                kind: kind,
                title: title.isEmpty ? (target.isEmpty ? taskID : target) : title,
                detail: row["manual_instruction"] ?? "",
                status: row["status"] ?? "",
                paragraphID: row["paragraph_id"] ?? "",
                refOrDoi: target,
                zoteroKey: isDOI ? "" : target,
                requestID: row["source_key"] ?? taskID,
                planID: row["related_plan_id"] ?? "",
                sourceFile: sourceFile,
                actionHint: row["next_action"] ?? "",
                canAttachPDF: canPDF,
                isBlocking: normalizedStatus(row["blocking_level"] ?? "").contains("block") || combined.contains("manual_fulltext"),
                sourceKey: row["source_key"] ?? "",
                manualInstruction: row["manual_instruction"] ?? "",
                canManualSync: canSync,
                primaryAction: row["ui_primary_action"] ?? ""
            )
        }
    }

    private func stage4TodoKind(taskType: String, sourceFile: String) -> Stage4EvidenceTodo.Kind {
        let combined = normalizedStatus("\(taskType) \(sourceFile)")
        if combined.contains("fulltext") || combined.contains("pdf") { return .fulltext }
        if combined.contains("supplement") || combined.contains("research_article") { return .supplement }
        if combined.contains("evidence_gap") { return .evidenceGap }
        if combined.contains("zotero") || combined.contains("writeback") { return .zoteroWriteback }
        return .onlineTodo
    }

    private func isClosedStage4TodoStatus(_ status: String) -> Bool {
        if isOpenStage4TodoStatus(status) { return false }
        if ["resolved", "closed", "done", "synced", "applied", "closed_rejected_or_deferred", "rejected", "duplicate", "deferred", "not_needed"].contains(status) {
            return true
        }
        return ["resolved", "closed", "synced", "applied", "reject", "duplicate", "defer", "not_needed"].contains { status.contains($0) }
    }

    private func isOpenStage4TodoStatus(_ status: String) -> Bool {
        let normalized = status.trimmingCharacters(in: .whitespacesAndNewlines)
            .lowercased()
            .replacingOccurrences(of: " ", with: "_")
            .replacingOccurrences(of: "-", with: "_")
        let openStatuses: Set<String> = [
            "open", "pending", "queued", "queued_for_watcher", "waiting_for_watcher",
            "manual_pdf_attached_needs_ai_read", "local_ai_read_required",
            "browser_login_needed", "waiting_for_human_browser_login",
            "failed_needs_manual_supply", "manual_zotero_sync_needed",
            "manual_zotero_synced_needs_verification", "fetched_needs_ai_read",
            "ai_read_required"
        ]
        if openStatuses.contains(normalized) { return true }
        return [
            "needs_ai_read",
            "ai_read_required",
            "needs_verification",
            "manual_zotero_sync_needed",
            "failed_needs_manual_supply",
            "browser_login_needed",
            "waiting_for",
            "queued",
            "pending"
        ].contains { normalized.contains($0) }
    }

    private func loadStage4FulltextTodos(workspace: String) -> [Stage4EvidenceTodo] {
        let rows = readCSVRows(pathJoin(workspace, "05_audit/fulltext_request_register.csv"))
        return rows.compactMap { row in
            let status = normalizedStatus(row["status"] ?? "")
            if status == "template" || status.contains("used") { return nil }
            let used = normalizedStatus(row["used_in_current_draft"] ?? "")
            if ["yes", "true", "used", "已用"].contains(used) { return nil }
            let ref = row["ref_or_doi"] ?? ""
            let title = row["title"] ?? ""
            let rid = row["request_id"] ?? ""
            let key = row["zotero_key"] ?? ""
            if [ref, title, rid, key].allSatisfy({ $0.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty }) { return nil }
            let failed = status.contains("failed") || status.contains("error") || status.contains("manual_supply")
            let attached = status.contains("manual_pdf_attached") || status.contains("fetched") || status.contains("downloaded") || status.contains("available")
            let action = attached
                ? "让本地 AI 读取 Zotero PDF text，确认正文后标记 used。"
                : (failed ? "补正文 PDF 并挂回 Zotero；不能用 Supporting Information 顶替。" : "执行全文队列 / 等 watcher；也可手动补正文 PDF。")
            return Stage4EvidenceTodo(
                id: "fulltext:\(rid.isEmpty ? ref + key + title : rid)",
                kind: .fulltext,
                title: title.isEmpty ? (ref.isEmpty ? rid : ref) : title,
                detail: row["reason"] ?? "",
                status: row["status"] ?? "",
                paragraphID: row["paragraph_id"] ?? "",
                refOrDoi: ref,
                zoteroKey: key,
                requestID: rid,
                planID: (row["library_ops_plan_id"] ?? "").isEmpty ? (row["plan_id"] ?? "") : (row["library_ops_plan_id"] ?? ""),
                sourceFile: "05_audit/fulltext_request_register.csv",
                actionHint: action,
                canAttachPDF: true,
                isBlocking: (row["blocking_level"] ?? "").lowercased().contains("block") || failed || !attached
            )
        }
    }

    private func loadStage4OnlineTodos(workspace: String) -> [Stage4EvidenceTodo] {
        readCSVRows(pathJoin(workspace, "05_audit/online_todo_register.csv")).compactMap { row in
            let status = normalizedStatus(row["status"] ?? "")
            if status == "template" || isResolvedStage4Status(status) || isRejectedStage4Status(status) { return nil }
            let target = row["target_ref_or_doi"] ?? ""
            let title = row["title"] ?? target
            if [target, title, row["todo_id"] ?? ""].allSatisfy({ $0.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty }) { return nil }
            return Stage4EvidenceTodo(
                id: "online:\(row["todo_id"] ?? target + title)",
                kind: .onlineTodo,
                title: title.isEmpty ? target : title,
                detail: row["reason"] ?? "",
                status: row["status"] ?? "",
                paragraphID: row["paragraph_id"] ?? "",
                refOrDoi: target,
                zoteroKey: "",
                requestID: row["todo_id"] ?? "",
                planID: "",
                sourceFile: "05_audit/online_todo_register.csv",
                actionHint: "交给本地 AI/MCP 核销；完成后刷新进度。",
                canAttachPDF: normalizedStatus(row["todo_type"] ?? "").contains("fulltext"),
                isBlocking: (row["blocking_level"] ?? "").lowercased().contains("block")
            )
        }
    }

    private func loadStage4EvidenceGapTodos(workspace: String) -> [Stage4EvidenceTodo] {
        readCSVRows(pathJoin(workspace, "05_audit/evidence_gap_register.csv")).compactMap { row in
            let status = normalizedStatus(row["status"] ?? "")
            if status == "template" || isResolvedStage4Status(status) || isRejectedStage4Status(status) { return nil }
            let claim = row["core_claim"] ?? ""
            if claim.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty { return nil }
            return Stage4EvidenceTodo(
                id: "gap:\(row["paragraph_id"] ?? ""):\(claim)",
                kind: .evidenceGap,
                title: claim,
                detail: row["action_plan"] ?? row["gap_type"] ?? "",
                status: row["status"] ?? "",
                paragraphID: row["paragraph_id"] ?? "",
                refOrDoi: row["current_refs"] ?? "",
                zoteroKey: "",
                requestID: "",
                planID: row["plan_id"] ?? "",
                sourceFile: "05_audit/evidence_gap_register.csv",
                actionHint: "补足证据、补文献或让 AI 明确 reject/defer。",
                canAttachPDF: false,
                isBlocking: true
            )
        }
    }

    private func loadStage4SupplementTodos(workspace: String) -> [Stage4EvidenceTodo] {
        readCSVRows(pathJoin(workspace, "05_audit/supplement_candidate_register.csv")).compactMap { row in
            let status = normalizedStatus(row["status"] ?? "")
            let decision = normalizedStatus(row["decision"] ?? "")
            let sync = normalizedStatus(row["zotero_sync_status"] ?? "")
            let combined = "\(status) \(decision) \(sync)"
            if combined.contains("reject") || combined.contains("duplicate") || combined.contains("defer") || combined.contains("synced") || combined.contains("applied") { return nil }
            let title = row["title"] ?? ""
            let doi = row["doi"] ?? ""
            if [title, doi, row["candidate_id"] ?? ""].allSatisfy({ $0.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty }) { return nil }
            let accepted = combined.contains("accept") || combined.contains("used")
            return Stage4EvidenceTodo(
                id: "supp:\(row["candidate_id"] ?? doi + title)",
                kind: .supplement,
                title: title.isEmpty ? doi : title,
                detail: row["support_claim"] ?? row["why_needed"] ?? "",
                status: row["status"] ?? row["decision"] ?? "",
                paragraphID: row["paragraph_id"] ?? "",
                refOrDoi: doi,
                zoteroKey: "",
                requestID: row["candidate_id"] ?? "",
                planID: (row["library_ops_plan_id"] ?? "").isEmpty ? (row["zotero_plan_id"] ?? "") : (row["library_ops_plan_id"] ?? ""),
                sourceFile: "05_audit/supplement_candidate_register.csv",
                actionHint: accepted ? "已采用，等待/执行 Zotero 同步；启动 watcher 或检查 apply report。" : "让 AI 判定 adopt / reject / defer。",
                canAttachPDF: accepted && normalizedStatus(row["fulltext_requirement"] ?? "").contains("required"),
                isBlocking: normalizedStatus(row["must_fetch_before_step9"] ?? "").contains("yes") || normalizedStatus(row["blocking_level"] ?? "").contains("block")
            )
        }
    }

    private func loadStage4ZoteroWritebackTodos(workspace: String) -> [Stage4EvidenceTodo] {
        let path = absolutePath(pathJoin(workspace, "06_zotero_writeback/zotero_stage4_writeback_plan.jsonl"))
        guard let text = try? String(contentsOfFile: path, encoding: .utf8) else { return [] }
        return text.split(whereSeparator: \.isNewline).compactMap { rawLine in
            guard
                let data = String(rawLine).data(using: .utf8),
                let obj = try? JSONSerialization.jsonObject(with: data) as? [String: Any]
            else { return nil }
            let status = normalizedStatus(String(describing: obj["status"] ?? ""))
            if isResolvedStage4Status(status) || isRejectedStage4Status(status) { return nil }
            let planID = String(describing: obj["library_ops_plan_id"] ?? obj["plan_id"] ?? obj["zotero_plan_id"] ?? "")
            let title = String(describing: obj["title"] ?? obj["doi"] ?? planID)
            if title.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty && planID.isEmpty { return nil }
            return Stage4EvidenceTodo(
                id: "writeback:\(planID.isEmpty ? title : planID)",
                kind: .zoteroWriteback,
                title: title,
                detail: String(describing: obj["action"] ?? obj["reason"] ?? ""),
                status: status,
                paragraphID: String(describing: obj["paragraph_id"] ?? ""),
                refOrDoi: String(describing: obj["doi"] ?? ""),
                zoteroKey: String(describing: obj["zotero_key"] ?? ""),
                requestID: "",
                planID: planID,
                sourceFile: "06_zotero_writeback/zotero_stage4_writeback_plan.jsonl",
                actionHint: "启动 watcher 或重放 apply bundle，直到 Zotero apply report 成功。",
                canAttachPDF: false,
                isBlocking: true
            )
        }
    }

    private func readCSVRows(_ path: String) -> [[String: String]] {
        let absolute = absolutePath(path)
        guard let text = try? String(contentsOfFile: absolute, encoding: .utf8) else { return [] }
        let lines = text.split(whereSeparator: \.isNewline).map(String.init)
        guard let headerLine = lines.first else { return [] }
        let headers = parseCSVLine(headerLine).map { $0.replacingOccurrences(of: "\u{feff}", with: "") }
        return lines.dropFirst().compactMap { line in
            let values = parseCSVLine(line)
            var row: [String: String] = [:]
            for (index, key) in headers.enumerated() {
                row[key] = index < values.count ? values[index] : ""
            }
            return row
        }
    }

    private func normalizedStatus(_ value: String) -> String {
        value.trimmingCharacters(in: .whitespacesAndNewlines)
            .lowercased()
            .replacingOccurrences(of: " ", with: "_")
            .replacingOccurrences(of: "-", with: "_")
    }

    private func isResolvedStage4Status(_ status: String) -> Bool {
        ["resolved", "closed", "done", "fetched", "downloaded", "available", "used", "used_in_current_draft", "accepted_for_draft", "synced", "applied"].contains(status)
            || status.contains("used")
            || status.contains("synced")
            || status.contains("applied")
            || status.contains("resolved")
    }

    private func isRejectedStage4Status(_ status: String) -> Bool {
        ["rejected", "duplicate", "deferred", "failed", "error", "not_needed"].contains(status)
            || status.contains("reject")
            || status.contains("duplicate")
            || status.contains("defer")
            || status.contains("failed")
            || status.contains("error")
    }

    func copyStage4MasterPrompt() { copyStage4Prompt(marker: "AI_MASTER_PROMPT") }

    func copyStage4Prompt(marker: String, preferredRoute: String? = nil) {
        let path = stage4PromptPath(marker: marker)
        guard let text = try? String(contentsOfFile: absolutePath(path), encoding: .utf8) else {
            appendLog("ERROR: 未找到当前章节提示词：\(path)")
            return
        }
        let finalText = applyStage4PreferredRoute(to: text, marker: marker, preferredRoute: preferredRoute)
        NSPasteboard.general.clearContents()
        NSPasteboard.general.setString(finalText, forType: .string)
        if let route = preferredRoute, !route.isEmpty {
            appendLog("已复制当前章节提示词：\(path)；执行路线已固定为 \(route)。")
        } else {
            appendLog("已复制当前章节提示词：\(path)")
        }
    }

    private func applyStage4PreferredRoute(to text: String, marker: String, preferredRoute: String?) -> String {
        guard let route = preferredRoute?.trimmingCharacters(in: .whitespacesAndNewlines), !route.isEmpty else {
            return text
        }
        let section = material.targetSection.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty ? "2.1" : material.targetSection.trimmingCharacters(in: .whitespacesAndNewlines)
        let workspace = stage4WorkspaceDir()
        let root = stage4RootDir()
        let stepLabel = marker.contains("LOCAL_EVIDENCE") ? "Step 8 evidence closure" : marker.contains("09_PARAGRAPH") ? "Step 9 paragraph writing" : "Stage4 collaboration"

        let step8Extra: String
        if marker.contains("LOCAL_EVIDENCE") {
            step8Extra = """
            ## Step 8 hard override for citation normalization and Zotero sync

            If any older base prompt below conflicts with this block, this block wins.

            - Step 8 must close adopted supplemental literature before Step 9: duplicate/adopt/reject/defer, Zotero sync or verified manual sync, section tags, AI章节分类记录, and normalized `[REXXX]` mapping.
            - Step 8 must normalize both `[ONLINE_SUPP:*]` and `[SUPP:DOI]`/raw DOI tokens if they are adopted. `[SUPP:DOI]` is only a temporary unresolved placeholder, not a final citation form.
            - Adopted supplements must be synchronized across `supplement_candidate_register.csv`, `fulltext_request_register.csv`, `online_todo_register.csv`, `evidence_gap_register.csv`, `07_section_literature_analysis.md`, `08_paragraph_outline.md`, and `STEP8_EVIDENCE_RESOLUTION_REPORT.md`.
            - Step 8 report must include a Citation normalization map: original token/raw DOI, token_type, normalized_ref_id, Zotero key, DOI, paragraph_id, decision, updated files, remaining blockers.
            - Step 8 must also build a supporting_refs readiness map for each paragraph: evidence_role, citation_intent, read_scope_required, read_status, claim_coverage, citation_allowed_in_C, and blocker_if_no.
            - Do not mark a paragraph `evidence_closed` while it still contains `[ONLINE_SUPP:*]`, `[SUPP:DOI]`, raw DOI citation, missing `[REXXX]`, or adopted supplement without required Zotero/fulltext verification.

            ## Step 8 global RE registry gate for supplemental literature

            `REXXX` supplemental citation IDs are library-global, not section-local. Never assign the next ID only from the current section's new supplement order.

            Before duplicate/adopt/normalize decisions for any supplemental paper:

            1. Check `GLOBAL_RE_REGISTRY.csv`, all Stage4 section workspaces under the expected Stage4 root, existing DOI/title/Zotero key records, and Zotero tags that look like bare `REXXX`.
            2. Treat DOI and Zotero key as the primary identity; `[ONLINE_SUPP:*]`, `[SUPP:DOI]`, raw DOI strings, and row numbers are temporary placeholders only.
            3. Treat `REXXX` as a formal identity only when it comes from explicit structured fields such as `normalized_ref_id`, `ref_id`, `reference_id`, or a verified Citation normalization map. Never infer a supplement's identity from free-text notes, rationale, support_claim, why_needed, or prose that merely mentions seed refs such as `RE206` / `RE254`.
            4. If the DOI/title/Zotero key already appears to have an assigned reference ID, first verify that the same `REXXX` is not bound in Zotero or `GLOBAL_RE_REGISTRY.csv` to a different DOI/title/Zotero key. If there is any reverse-binding conflict, leave the task open as `conflict` and do not reuse that `REXXX`.
            5. If the DOI/title/Zotero key already has a verified non-conflicting reference ID, reuse that existing `[REXXX]` and update all registers/A/B/report mappings. Do not allocate a new ID.
            6. If the paper is genuinely new and adopted, call `stage4_accept_supplement_for_draft` or the equivalent MCP tool so the tool performs global dedupe/allocation and records `normalized_ref_id=[REXXX]`.
            7. Do not manually force requested IDs such as `[RE275]` when another section or Zotero already uses that ID for a different DOI/title/Zotero key. Leave the task open as a conflict until it is normalized to a non-conflicting global ID.
            8. The Citation normalization map must show the original token/raw DOI, final `normalized_ref_id`, DOI, Zotero key, duplicate/adopt decision, and every updated file/table.

            ## Step 8 Zotero reference-tag writeback hard gate

            When Step 8 adopts, normalizes, supersedes, or assigns any formal `[REXXX]` citation ID to a paper, the mapping is not complete until the corresponding Zotero item is verified to carry the same reference tag.

            For every adopted supplemental or newly normalized source:

            1. Define the canonical citation label as `[REXXX]`.
            2. Sync or update the Zotero item through ReviewFlow MCP / library-ops / Zotero Local API only; never edit `zotero.sqlite` directly.
            3. The Zotero item must receive all of the following tags:
               - the section evidence-role tag: `#\(section)` for core/direct evidence, or `##\(section)` for context/background evidence
               - `stage4:\(section)`
               - `AI补充` when the item was added as a supplement
               - `AI章节分类记录`
               - the exact normalized reference tag as a bare Zotero tag, e.g. `RE275` (Markdown citations still use `[RE275]`)
            4. After the writeback/watcher/manual sync, fetch the Zotero item again and verify that the exact bare `REXXX` tag is present in the Zotero `tags` field.
            5. Record the verification in Step 8 audit tables with fields or notes equivalent to: `normalized_ref=[REXXX]`, `zotero_key=...`, `zotero_reference_tag=REXXX`, `zotero_reference_tag_applied=yes`, `zotero_reference_tag_verified_at=...`, `citation_allowed_in_C=yes/no`.
            6. Do not mark the citation-normalization task as fully resolved, and do not allow Step 9 to cite `[REXXX]`, unless both conditions are true: the source has been normalized in Stage4 registers/outline/report; and the corresponding Zotero item has been fetched after sync and verified to contain the exact bare `REXXX` tag.
            7. If the Zotero item is synced but the bare `REXXX` tag is missing, treat this as `zotero_reference_tag_pending`, queue or apply a tag-update writeback, and leave the relevant Step 8 closure row open until verified.
            8. During Step 8.5 normalization, scan all adopted online supplements and newly added papers for missing bare `REXXX` Zotero tags. Backfill missing tags before reporting `evidence_closed`.
            9. Also validate section evidence-role tag spelling: use `#\(section)` for core/direct evidence and `##\(section)` for context/background evidence; do not let a correct RE id hide a wrong section role tag.

            Important distinction: Stage4 CSV/register normalization alone is not sufficient. A paper is considered fully normalized only when the Stage4 registers, Step 8 report, paragraph outline, and Zotero item tags all agree on the same `[REXXX]` identity.
            """
        } else {
            step8Extra = ""
        }

        let step9Extra: String
        if marker.contains("09_PARAGRAPH") {
            step9Extra = """
            ## Step 9 hard override for local_mcp C paragraph writing

            If any older base prompt below conflicts with this block, this block wins.

            - This run writes exactly one paragraph. If no target paragraph_id is specified, read the 08 outline and existing 09 outputs, then choose only the first incomplete paragraph whose evidence is closed. If none exists, stop with `decision: pause_for_evidence`.
            - Step 9 consumes Step 8 evidence only. It does not restart large-scale retrieval, browser download, fulltext queue execution, supplemental-literature adoption, Zotero sync, or citation normalization.
            - Do not write a final paragraph if required/core/direct evidence is pending, queued, failed, browser/manual pending, `local_ai_read_required`, not normalized to `[REXXX]`, or adopted but not Zotero/fulltext verified when required.
            - 08 outline `supporting_refs` are an evidence pool, not all supporting_refs need to be cited. However, every [REXXX] actually cited in the final Draft paragraph must have `citation_allowed_in_C=yes`; core/direct, quantitative, mechanism, method, material-system, validation, and limitation claims require fulltext/fulltext-snippet evidence, not abstract-only metadata.
            - Final `Draft paragraph` citations may use only `[REXXX]`. `[ONLINE_SUPP:*]`, `[SUPP:DOI]`, raw DOI, author-year placeholders, TODO markers, and unresolved citation keys are forbidden in the final draft.
            - Updating `09_section_draft.md` may only assemble completed paragraph files; do not invent missing paragraphs or mark `section_complete=true` until every planned paragraph is complete.
            - Audit notes must list only actual MCP/Zotero/PDF calls that succeeded in this run. Never simulate tool calls or claim project writes without successful `stage4_*` returns.

            ## Citation evidence gate — avoid narrow core/direct interpretation

            Do not interpret `core/direct` narrowly as only the 1-2 most important papers. In Step 9, any reference that will appear in the final Draft paragraph is evidence-bearing.

            Before drafting, create a Citation Evidence Matrix for every `supporting_ref`:

            | ref | planned_use | claim_type | fulltext_status | citation_allowed_in_C | final_decision |
            |---|---|---|---|---|---|

            Classify `claim_type` as one or more of:
            core_claim, material_system, mechanism, method/model, screening_metric, quantitative_performance, benchmark, experimental_validation, limitation, counterexample, trade_off, context_only, unused_backup.

            Hard rule:
            - Any [REXXX] cited in the final Draft paragraph must have `citation_allowed_in_C=yes`.
            - Any [REXXX] used for core_claim, material_system, mechanism, method/model, screening_metric, quantitative_performance, benchmark, experimental_validation, limitation, counterexample, or trade_off must have readable正文 PDF/fulltext/fulltext-snippet evidence already read in Step 8 or explicitly read in this Step 9 run.
            - Abstract-only metadata is not enough for any cited evidence-bearing claim.
            - Review/proceedings/general-context papers may be cited only as `context_only`, and only if their fulltext/fulltext snippet has been read; they must not carry original SSE evidence claims.
            - If a ref lacks readable fulltext, either set `final_decision=do_not_cite` or stop with `decision: pause_for_evidence`.
            - Supporting_refs are an evidence pool, not a citation requirement. It is better to omit a ref than to cite it without the required evidence.

            Writing rule:
            After drafting, audit every cited [REXXX] sentence-by-sentence. If any cited ref did not pass the matrix gate, remove that citation and claim, or pause for evidence. Do not write the final paragraph until all actually cited refs pass this gate.
            """
        } else {
            step9Extra = ""
        }

        let override = """
        # ReviewFlow app route override — \(route)

        本提示词由 `/Applications/ReviewFlow.app` 主线按钮复制；本轮 \(stepLabel) 的执行路线固定为 `\(route)`。

        ## Route lock

        - 本轮主线按 `local_mcp` 执行：ReviewFlow app、本地 ReviewFlow MCP、项目 root、Zotero、全文/library-ops 队列应在同一台 Mac 或同一可信本地环境。
        - 所有项目写入必须通过本地 ReviewFlow MCP 的 `stage4_*` 白名单工具完成。
        - 若下文仍出现 `Non-negotiable remote MCP write policy`、`remote_mcp`、`远端 MCP`、`远端 Mac`、`只能通过远端` 等旧模板措辞，以本段 override 为准；不要把远端 MCP 当作本轮默认路线。
        - 不要改用 `local_directory`，除非用户显式复制“本地目录主线”或另行要求。
        - 不要创建、复制或修改任何影子项目目录；不要绕过 MCP 直接写 Zotero 数据库、PDF、`.env.local`、密钥或任意非白名单路径。

        ## Hard MCP gate

        正式执行前必须实际调用：

        ```text
        stage4_get_workspace(section="\(section)")
        ```

        或：

        ```text
        stage4_read_context(section="\(section)")
        ```

        继续执行的硬条件是返回路径精确匹配：

        ```text
        expected_stage4_root = "\(root)"
        expected_workspace = "\(workspace)"
        ```

        若返回中包含 `section` 字段，也必须满足：

        ```text
        section == "\(section)"
        ```

        若 `stage4_*` 工具不可见/不可调用、本地 MCP 不可用、调用失败、workspace 不匹配或可用性不确定，立即停止写入并输出：

        ```text
        decision: pause_for_local_mcp
        reason: local MCP unavailable or workspace mismatch
        ```

        提示用户启动或修正 ReviewFlow app 的 `MCP -> 本地 MCP`，不得创建本地替代文件、下载包、影子 workspace 或伪造 MCP 返回结果。

        \(step8Extra)
        \(step9Extra)
        ---

        """
        return override + text
    }

    func stage4PromptPath(marker: String) -> String {
        let prefix = step07Prefix(material.targetSection)
        return pathJoin(pathJoin(stage4WorkspaceDir(), "02_ai_prompts"), "\(prefix)_\(marker).md")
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
        runReviewFlowCLI(args, label: "生成 Step 07 章节材料包", module: "reviewflow.step07.cli", afterSuccess: { [weak self] in
            guard let self else { return }
            let prefix = self.step07Prefix(self.material.targetSection)
            self.material.outputsDir = self.pathJoin(self.pathJoin(self.material.outDir, self.material.targetSection), "outputs")
            self.material.mergedAnalysis = self.pathJoin(self.pathJoin(self.material.outDir, self.material.targetSection), "\(prefix)_analysis_merged.csv")
        })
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
        syncSharedEnvLocalForAppSettings(showLog: false)
        let text = mcpShellCommand(profile: "local", transport: mcp.localTransport, host: mcp.localHost, port: mcp.localPort)
        NSPasteboard.general.clearContents()
        NSPasteboard.general.setString(text, forType: .string)
        appendLog("本地 MCP 启动命令已复制到剪贴板。")
    }

    func copyRemoteMCPCommand() {
        syncSharedEnvLocalForAppSettings(showLog: false)
        var parts = [
            mcpShellCommand(profile: "public", transport: mcp.remoteTransport, host: mcp.remoteHost, port: mcp.remotePort, includeWriteTokenHint: true)
        ]
        if mcp.remoteSSHTunnelEnabled {
            parts.append("# 另开一个终端启动 SSH 反向隧道：\n\(remoteSSHTunnelShellCommand())")
        }
        let text = parts.joined(separator: "\n\n")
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

    func toggleLocalMCPService() {
        if localMCPProcess == nil {
            startLocalMCPService()
        } else {
            stopLocalMCPService()
        }
    }

    func toggleRemoteMCPService() {
        if remoteMCPProcess == nil {
            startRemoteMCPService()
        } else {
            stopRemoteMCPService()
        }
    }

    func startLocalMCPService() {
        startMCPService(
            isRemote: false,
            profile: "local",
            transport: mcp.localTransport,
            host: mcp.localHost,
            port: mcp.localPort
        )
    }

    func startRemoteMCPService() {
        startMCPService(
            isRemote: true,
            profile: "public",
            transport: mcp.remoteTransport,
            host: mcp.remoteHost,
            port: mcp.remotePort
        )
    }

    func stopLocalMCPService() {
        stopMCPService(isRemote: false)
    }

    func stopRemoteMCPService() {
        stopMCPService(isRemote: true)
    }

    func stopMCPServices() {
        stopLocalMCPService()
        stopRemoteMCPService()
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
        runReviewFlowCLI(args, label: "解析 DOI 全文路径", module: "reviewflow.library_ops.cli", afterSuccess: { [weak self] in
            guard let self else { return }
            self.fulltext.resultSummary = self.readResolveSummary(path: out)
        })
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
        runReviewFlowCLI(args, label: "生成补全文计划", module: "reviewflow.library_ops.cli", afterSuccess: { [weak self] in
            guard let self else { return }
            self.fulltext.latestPlan = self.latestPlanPath(queueRoot: self.fulltext.queueRoot) ?? self.fulltext.latestPlan
            self.fulltext.resultSummary = "已生成 plan：\(self.fulltext.latestPlan)"
        })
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
        runReviewFlowCLI(args, label: "生成补文献入库计划", module: "reviewflow.library_ops.cli", afterSuccess: { [weak self] in
            guard let self else { return }
            self.fulltext.latestPlan = self.latestPlanPath(queueRoot: self.fulltext.queueRoot) ?? self.fulltext.latestPlan
            self.fulltext.resultSummary = "已生成 ingest plan：\(self.fulltext.latestPlan)"
        })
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
        runReviewFlowCLI(args, label: autoApply ? "执行并自动挂回 Zotero" : "执行全文下载计划", module: "reviewflow.library_ops.cli", afterSuccess: { [weak self] in
            guard let self else { return }
            let planID = URL(fileURLWithPath: self.fulltext.latestPlan).deletingPathExtension().lastPathComponent
            let report = self.pathJoin(self.pathJoin(self.pathJoin(self.fulltext.queueRoot, "executions"), planID), "execution_report.json")
            self.fulltext.resultSummary = self.readExecutionSummary(path: report)
        })
    }

    func chooseManualPDFForStage4Todo(_ todo: Stage4EvidenceTodo) {
        guard todo.canAttachPDF else { return }
        if todo.refOrDoi.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty && todo.zoteroKey.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty {
            showAlert(title: "缺少 DOI 或 ZoteroKey", message: "这个待办没有 DOI/ZoteroKey。为避免误建重复条目，请先让 AI/Zotero 补齐定位信息，或打开 CSV 人工修正。", style: .warning)
            return
        }
        let panel = NSOpenPanel()
        panel.title = "选择正文 PDF，不要选择 Supporting Information / Supplementary Material"
        panel.canChooseFiles = true
        panel.canChooseDirectories = false
        panel.allowsMultipleSelection = false
        panel.allowedContentTypes = [.pdf]
        panel.directoryURL = URL(fileURLWithPath: libraryOpsQueueRoot(workspaceRoot: section.projectRoot))
        guard panel.runModal() == .OK, let url = panel.url else { return }
        attachManualPDFForStage4Todo(todo, pdfPath: url.path)
    }

    private func attachManualPDFForStage4Todo(_ todo: Stage4EvidenceTodo, pdfPath: String) {
        let workspace = stage4WorkspaceDir()
        let queueRoot = libraryOpsQueueRoot(workspaceRoot: inferProjectRoot())
        let safeID = sanitizeFilenameComponent(todo.requestID.isEmpty ? todo.refOrDoi + todo.zoteroKey : todo.requestID)
        let reportOut = pathJoin(pathJoin(workspace, "05_audit"), "manual_pdf_attach_\(safeID).json")
        let collection = firstNonEmpty(material.stage4TargetCollection, watcher.targetCollection, fulltext.targetCollection)
        let tags = firstNonEmpty(fulltext.targetTags, "#\(material.targetSection),全文已补")
        var args = [
            "attach-pdf",
            "--pdf", pdfPath,
            "--queue-root", queueRoot,
            "--target-tags", tags,
            "--out", reportOut,
            "--auto-apply-zotero",
        ]
        if !collection.isEmpty { args.append(contentsOf: ["--target-collection", collection]) }
        if !todo.refOrDoi.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty { args.append(contentsOf: ["--doi", todo.refOrDoi]) }
        if !todo.zoteroKey.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty { args.append(contentsOf: ["--item-key", todo.zoteroKey]) }
        if !todo.title.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty { args.append(contentsOf: ["--title", todo.title]) }
        runReviewFlowCLI(args, label: "补 PDF 并挂回 Zotero", module: "reviewflow.library_ops.cli", afterSuccess: { [weak self] in
            guard let self else { return }
            let payload = self.readJSONDict(reportOut)
            let planID = payload["plan_id"] as? String ?? ""
            let attachReport = payload["report_json"] as? String ?? reportOut
            self.registerManualPDFForStage4Todo(todo, pdfPath: pdfPath, libraryOpsPlanID: planID, attachReport: attachReport)
        })
    }

    private func registerManualPDFForStage4Todo(_ todo: Stage4EvidenceTodo, pdfPath: String, libraryOpsPlanID: String, attachReport: String) {
        var args = [
            "stage4-register-manual-fulltext-pdf",
            "--workspace", stage4WorkspaceDir(),
            "--pdf", pdfPath,
            "--attach-report", attachReport,
        ]
        if !todo.requestID.isEmpty { args.append(contentsOf: ["--request-id", todo.requestID]) }
        if !todo.refOrDoi.isEmpty { args.append(contentsOf: ["--ref-or-doi", todo.refOrDoi]) }
        if !todo.zoteroKey.isEmpty { args.append(contentsOf: ["--zotero-key", todo.zoteroKey]) }
        if !todo.title.isEmpty { args.append(contentsOf: ["--title", todo.title]) }
        if !todo.paragraphID.isEmpty { args.append(contentsOf: ["--paragraph-id", todo.paragraphID]) }
        if !libraryOpsPlanID.isEmpty { args.append(contentsOf: ["--library-ops-plan-id", libraryOpsPlanID]) }
        runReviewFlowCLI(args, label: "登记人工 PDF 并刷新证据闭环", module: "reviewflow.step07.cli", afterSuccess: { [weak self] in
            self?.loadStage4QueueStatus()
        })
    }

    func markSupplementSyncedForStage4Todo(_ todo: Stage4EvidenceTodo) {
        guard todo.canManualSync else { return }
        let target = todo.refOrDoi.trimmingCharacters(in: .whitespacesAndNewlines)
        let isDOI = target.lowercased().hasPrefix("10.") || (target.contains("/") && target.rangeOfCharacter(from: .decimalDigits) != nil)
        if target.isEmpty && todo.title.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty && todo.sourceKey.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty {
            showAlert(title: "缺少文献定位信息", message: "这条待办没有 DOI、标题或 source_key。请先打开源表补齐后再登记同步。", style: .warning)
            return
        }
        var args = [
            "stage4-register-manual-supplement-sync",
            "--workspace", stage4WorkspaceDir(),
            "--sync-note", "已在远端 Zotero 手动同步、去重、打章节标签并写入 AI章节分类记录。",
            "--human-reviewer", "macos_gui_manual"
        ]
        let candidate = firstNonEmpty(todo.sourceKey, todo.requestID, todo.id)
        if !candidate.isEmpty { args.append(contentsOf: ["--candidate-id", candidate]) }
        if isDOI { args.append(contentsOf: ["--doi", target]) }
        if !todo.zoteroKey.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty { args.append(contentsOf: ["--zotero-key", todo.zoteroKey]) }
        if !todo.title.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty { args.append(contentsOf: ["--title", todo.title]) }
        if !todo.paragraphID.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty { args.append(contentsOf: ["--paragraph-id", todo.paragraphID]) }
        runReviewFlowCLI(args, label: "登记人工文献同步并刷新证据闭环", module: "reviewflow.step07.cli", afterSuccess: { [weak self] in
            self?.loadStage4QueueStatus()
        })
    }

    func openStage4TodoSource(_ todo: Stage4EvidenceTodo) {
        openURLFromPath(pathJoin(stage4WorkspaceDir(), todo.sourceFile))
    }

    func copyStage4TodoForAI(_ todo: Stage4EvidenceTodo) {
        let sectionID = material.targetSection.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty ? "2.1" : material.targetSection.trimmingCharacters(in: .whitespacesAndNewlines)
        let text = """
请处理这个 ReviewFlow Stage4 Step 8 单条证据闭环待办。

先确认执行路线：remote_mcp、local_mcp 或 local_directory 三选一。remote_mcp/local_mcp 路线所有写回通过 stage4_* MCP 白名单工具；local_directory 路线只能直接编辑真实 section workspace 的白名单文件并运行 stage4-progress 刷新。不得写影子项目副本。Step 8 只做证据闭环，不写 09 段落或 section draft。

## Zotero reference-tag writeback hard gate

凡是本待办涉及 adopted / normalized / superseded / assigned 的正式 `[REXXX]`，归一化不算完成，直到对应 Zotero item 被重新 fetch 并确认 `tags` 字段含同一个裸 `REXXX` tag。

采用或新归一化来源必须通过 ReviewFlow MCP / library-ops / Zotero Local API 写回，不得直接改 `zotero.sqlite`。Zotero item 至少要有正确 evidence-role 章节标签（core/direct 用 `#\(sectionID)`，context/background 用 `##\(sectionID)`）、`stage4:\(sectionID)`、补充文献的 `AI补充`、`AI章节分类记录`、裸 `REXXX`。写回后必须记录 `normalized_ref=[REXXX]`、`zotero_key`、`zotero_reference_tag=REXXX`、`zotero_reference_tag_applied=yes`、`zotero_reference_tag_verified_at`、`citation_allowed_in_C=yes/no`。如果 Zotero 已同步但缺裸 `REXXX` tag，标 `zotero_reference_tag_pending`，排队/执行 tag-update writeback，并保持相关 Step 8 closure row open；不得让 Step 9 引用该 `[REXXX]`。

补充文献的正式 `REXXX` 只能来自明确结构化字段（`normalized_ref_id` / `ref_id` / `reference_id`）或已验证的 Citation normalization map；不得从说明文字、why_needed、support_claim、notes 中提到的 seed refs 抽取。即使 DOI/title 查重命中已有 `REXXX`，也必须反查该 `REXXX` 没有在 Zotero 或 `GLOBAL_RE_REGISTRY.csv` 绑定到另一篇 DOI/title/Zotero key；有冲突则保持待办 open/conflict，不得复用。

待办字段：
- type: \(todo.kind.rawValue)
- title: \(todo.title)
- paragraph_id: \(todo.paragraphID)
- ref_or_doi: \(todo.refOrDoi)
- zotero_key: \(todo.zoteroKey)
- request_id: \(todo.requestID)
- plan_id: \(todo.planID)
- status: \(todo.status)
- action: \(todo.actionHint)

执行顺序：
1. MCP 路线调用 stage4_get_workspace、stage4_read_context 核对 workspace；local_directory 路线读取 stage4_manifest.json/stage4_progress.json 核对真实目录。
2. 读取 evidence_closure_todo_register.csv，但不要直接编辑它；应更新 source_register 或调用专用 MCP 工具，然后刷新进度。只处理未闭环状态：open/pending/queued/queued_for_watcher/waiting_for_watcher/manual_pdf_attached_needs_ai_read/local_ai_read_required/browser_login_needed/waiting_for_human_browser_login/failed_needs_manual_supply/manual_zotero_sync_needed/manual_zotero_synced_needs_verification。resolved/rejected/deferred 只记录。
3. 对 failed_needs_manual_supply：只有用户已人工补 PDF、登记 Zotero 同步，或 todo 给出新的 MCP-readable path / Zotero key 时才继续核销；否则保留人工待办。
4. 若有 related_plan_id，先查 plan 状态；已 applied/synced 只刷新核销，pending 且 MCP 支持时再 execute_library_ops_plan(auto_apply_zotero=true)，failed 写 failure_reason 和人工说明。
5. 按 task_type 执行：
   - supplement_zotero_sync_or_decision：查重 → 全局 RE registry / Zotero / Scopus / ScienceDirect 核实 → 验证研究型论文 → duplicate/reject/defer 用 stage4_upsert_audit_row；adopt 用 stage4_accept_supplement_for_draft；已同步时先验证 Zotero key/DOI/章节标签/AI章节分类记录/裸 `REXXX` tag，能验证才 stage4_mark_supplement_manually_synced，否则保留 manual_zotero_synced_needs_verification 或 zotero_reference_tag_pending。
   - research_article_type_validation：用 metadata/abstract/source type 核实；非研究型 core/direct 文献降级、替换、defer 或 reject。
   - fulltext_fetch_or_read：Zotero PDF/text first → resolve_fulltext_path(create_fetch_plan=true) 检查 direct/OA/Unpaywall/Crossref/browser candidates/plan_id → ScienceDirect/Elsevier/10.1016 必须 API/direct/queue 优先，不先 browser → 非 Elsevier 先 direct/OA/Crossref/queue，再 browser fallback → 只有实际读取正文 PDF/fulltext 且确认不是 SI/ESI/MMC 后才 stage4_mark_fulltext_used；失败写 failed_needs_manual_supply/browser_login_needed/manual_instruction。
   - evidence_gap_resolution：按 workspace min_refs_per_paragraph、B 大纲 supporting_refs 和人工标准判断，不要为凑数引入边界外文献；证据足够则 evidence_gap_register=resolved；仍缺则创建 supplement/fulltext 任务或标 waiting/defer/write_with_caveat。
   - online_todo_*：先完成其指向的真实 supplement/fulltext/evidence action；若涉及 Zotero/归一化，必须验证裸 `REXXX` tag 后再核销 online_todo_register。
   - zotero_writeback_plan：先查 related plan 状态；已完成只刷新，pending 才 execute_library_ops_plan(auto_apply_zotero=true)，failed 写人工说明。
6. 完成或转 pending 后先刷新：MCP 路线调用 stage4_refresh_progress；local_directory 路线运行 reviewflow-step07 stage4-progress --workspace <当前section workspace>。读取刷新后的 evidence_closure_todo_register/evidence_closure，必要时写 STEP8_EVIDENCE_RESOLUTION_REPORT.md，再刷新一次，并根据最后一次 evidence_closure 汇报 status、evidence_pending_total、remaining_actions、manual_fulltext_supply_needed。

完成定义：supplement 需 duplicate/rejected/deferred 或 synced/manual_zotero_synced 且 Zotero 标签/AI章节分类记录/裸 `REXXX` tag 可验证；fulltext 必须读到正文并 stage4_mark_fulltext_used 或在 local_directory 路线写入等价 source register 状态；online_todo 只有其指向的真实任务完成后才可 resolved。工具名以当前 MCP 实际暴露为准，不存在的工具不要伪造调用结果。
"""
        NSPasteboard.general.clearContents()
        NSPasteboard.general.setString(text, forType: .string)
        appendLog("已复制待办给 AI：\(todo.title)")
    }

    func openFulltextBrowserLogin() {
        let root = inferProjectRoot()
        section.projectRoot = root
        let backend = backendRoot(forWorkspaceRoot: root)
        let python = shellQuote(pythonExecutable(workspaceRoot: root, backendRoot: backend))
        let pythonPath = shellQuote(URL(fileURLWithPath: backend).appendingPathComponent("src").standardizedFileURL.path)
        let publisher = fulltext.publisherHint == "auto" ? "generic" : fulltext.publisherHint
        var commands = [
            "export PYTHONDONTWRITEBYTECODE=1",
            "export PYTHONNOUSERSITE=1",
            "export PYTHONPATH=\(pythonPath)${PYTHONPATH:+:$PYTHONPATH}"
        ]
        commands.insert(contentsOf: sourceEnvShellLines(), at: 0)
        commands.append(contentsOf: playwrightBrowserShellLines())
        commands.append("\(python) -m reviewflow.library_ops.cli browser-login --publisher \(shellQuote(publisher)) --browser-profile-dir \(shellQuote(fulltext.browserProfileDir))")
        let command = commands.joined(separator: " && ")
        let process = Process()
        process.executableURL = URL(fileURLWithPath: "/bin/zsh")
        process.arguments = ["-lc", command]
        process.currentDirectoryURL = URL(fileURLWithPath: root)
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
        runReviewFlowCLI(args, label: "检查浏览器会话", module: "reviewflow.library_ops.cli", afterSuccess: { [weak self] in
            self?.fulltext.resultSummary = "已检查浏览器会话：\(self?.fulltext.browserCdpUrl ?? "")"
        })
    }

    func startBrowserSession(openLogins: Bool) {
        var args = ["browser-session", "start", "--cdp-url", fulltext.browserCdpUrl, "--browser-profile-dir", fulltext.browserProfileDir]
        if let port = URL(string: fulltext.browserCdpUrl)?.port {
            args.append(contentsOf: ["--cdp-port", String(port)])
        }
        if openLogins {
            args.append("--open-logins")
        }
        runReviewFlowCLI(args, label: openLogins ? "启动浏览器会话并打开登录页组" : "启动浏览器会话", module: "reviewflow.library_ops.cli", afterSuccess: { [weak self] in
            self?.fulltext.resultSummary = "浏览器会话已启动。请在该窗口中完成机构/出版社登录。"
        })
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
        runReviewFlowCLI(args, label: "在浏览器会话打开 DOI", module: "reviewflow.library_ops.cli", afterSuccess: { [weak self] in
            self?.fulltext.resultSummary = "已在 ReviewFlow 浏览器会话打开当前 DOI。"
        })
    }

    private func startMCPService(isRemote: Bool, profile: String, transport: String, host: String, port: String) {
        if isRemote, remoteMCPProcess != nil {
            appendLog("远程 MCP 已在运行。")
            return
        }
        if !isRemote, localMCPProcess != nil {
            appendLog("本地 MCP 已在运行。")
            return
        }

        let root = inferProjectRoot()
        section.projectRoot = root
        let label = isRemote ? "远程 MCP" : "本地 MCP"
        let backend = backendRoot(forWorkspaceRoot: root)
        guard backendRootReady(backend) else {
            if isRemote {
                mcp.remoteEnabled = false
                remoteMCPStatus = "启动失败"
            } else {
                mcp.localEnabled = false
                localMCPStatus = "启动失败"
            }
            appendLog("ERROR: \(label) 无法启动：找不到 ReviewFlow 后端代码目录。当前写作项目：\(root)。请设置 REVIEWFLOW_BACKEND_ROOT=/Users/chenn/Document2/reviewflow，或把 ReviewFlow 后端放到 ~/Document2/reviewflow。")
            return
        }
        let stage4Root = stage4RootForMCP(workspaceRoot: root)
        let queueRoot = libraryOpsQueueRoot(workspaceRoot: root)
        syncSharedEnvLocalForAppSettings(workspaceRoot: root, showLog: false)
        let sectionCode = material.targetSection.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty ? "2.1" : material.targetSection
        let currentStage4Manifest = pathJoin(pathJoin(stage4Root, stage4SectionSlug(sectionCode)), "stage4_manifest.json")
        let command = mcpShellCommand(profile: profile, transport: transport, host: host, port: port, includeWriteTokenHint: isRemote)
        appendLog("▶︎ 启动\(label)：\(transport) \(host):\(port)")
        appendLog("\(label) workspace=\(root)")
        appendLog("\(label) backend=\(backend)")
        appendLog("\(label) 自动注入 REVIEWFLOW_STAGE4_ROOT=\(stage4Root)")
        appendLog("\(label) 自动注入 REVIEWFLOW_PLAN_QUEUE_DIR=\(queueRoot)")
        if FileManager.default.fileExists(atPath: currentStage4Manifest) {
            appendLog("\(label) 当前章节工作区已就绪：\(currentStage4Manifest)")
        } else {
            appendLog("WARNING: \(label) 当前章节工作区尚未生成：\(currentStage4Manifest)。MCP 会启动；请先在 Stage4 中生成当前章节工作区，或生成全部章节工作区。")
        }

        let process = Process()
        let stdout = Pipe()
        let stderr = Pipe()
        process.executableURL = URL(fileURLWithPath: "/bin/zsh")
        process.arguments = ["-lc", command]
        process.currentDirectoryURL = URL(fileURLWithPath: root)
        process.environment = ProcessInfo.processInfo.environment
        process.standardOutput = stdout
        process.standardError = stderr

        stdout.fileHandleForReading.readabilityHandler = { [weak self] handle in
            let data = handle.availableData
            guard !data.isEmpty, let text = String(data: data, encoding: .utf8) else { return }
            Task { @MainActor in self?.appendMCPOutput(text, isRemote: isRemote) }
        }
        stderr.fileHandleForReading.readabilityHandler = { [weak self] handle in
            let data = handle.availableData
            guard !data.isEmpty, let text = String(data: data, encoding: .utf8) else { return }
            Task { @MainActor in self?.appendMCPOutput(text, isRemote: isRemote) }
        }

        process.terminationHandler = { [weak self, weak process] finished in
            Task { @MainActor in
                guard let self else { return }
                if isRemote {
                    guard let process, self.remoteMCPProcess === process else { return }
                    self.remoteMCPStdout?.fileHandleForReading.readabilityHandler = nil
                    self.remoteMCPStderr?.fileHandleForReading.readabilityHandler = nil
                    self.remoteMCPProcess = nil
                    self.remoteMCPStdout = nil
                    self.remoteMCPStderr = nil
                    self.mcp.remoteEnabled = false
                    self.remoteMCPStatus = finished.terminationStatus == 0 ? "已停止" : "已退出（\(finished.terminationStatus)）"
                    self.appendLog("■ 远程 MCP 退出码：\(finished.terminationStatus)")
                    self.stopRemoteSSHTunnel()
                } else {
                    guard let process, self.localMCPProcess === process else { return }
                    self.localMCPStdout?.fileHandleForReading.readabilityHandler = nil
                    self.localMCPStderr?.fileHandleForReading.readabilityHandler = nil
                    self.localMCPProcess = nil
                    self.localMCPStdout = nil
                    self.localMCPStderr = nil
                    self.mcp.localEnabled = false
                    self.localMCPStatus = finished.terminationStatus == 0 ? "已停止" : "已退出（\(finished.terminationStatus)）"
                    self.appendLog("■ 本地 MCP 退出码：\(finished.terminationStatus)")
                }
            }
        }

        do {
            try process.run()
            if isRemote {
                remoteMCPProcess = process
                remoteMCPStdout = stdout
                remoteMCPStderr = stderr
                mcp.remoteEnabled = true
                remoteMCPStatus = "运行中"
                startRemoteSSHTunnelIfNeeded()
            } else {
                localMCPProcess = process
                localMCPStdout = stdout
                localMCPStderr = stderr
                mcp.localEnabled = true
                localMCPStatus = "运行中"
            }
            appendLog("\(label) 已启动。")
        } catch {
            if isRemote {
                mcp.remoteEnabled = false
                remoteMCPStatus = "启动失败"
            } else {
                mcp.localEnabled = false
                localMCPStatus = "启动失败"
            }
            appendLog("ERROR: \(label) 启动失败：\(error.localizedDescription)")
        }
    }

    private func stopMCPService(isRemote: Bool) {
        if isRemote {
            stopRemoteSSHTunnel()
            guard let process = remoteMCPProcess else {
                mcp.remoteEnabled = false
                remoteMCPStatus = "未启动"
                return
            }
            appendLog("停止远程 MCP。")
            mcp.remoteEnabled = false
            remoteMCPStatus = "正在停止"
            process.terminate()
        } else {
            guard let process = localMCPProcess else {
                mcp.localEnabled = false
                localMCPStatus = "未启动"
                return
            }
            appendLog("停止本地 MCP。")
            mcp.localEnabled = false
            localMCPStatus = "正在停止"
            process.terminate()
        }
    }

    private func startRemoteSSHTunnelIfNeeded() {
        guard mcp.remoteSSHTunnelEnabled else {
            remoteSSHTunnelStatus = "未启用"
            return
        }
        if remoteSSHTunnelProcess != nil {
            appendLog("远程 MCP SSH 反向隧道已在运行。")
            return
        }

        let command = remoteSSHTunnelShellCommand()
        appendLog("▶︎ 启动远程 MCP SSH 反向隧道：\(mcp.remoteSSHTunnelHost) \(mcp.remoteSSHTunnelBindHost):\(mcp.remoteSSHTunnelBindPort) -> \(mcp.remoteHost):\(mcp.remotePort)")

        let process = Process()
        let stdout = Pipe()
        let stderr = Pipe()
        process.executableURL = URL(fileURLWithPath: "/bin/zsh")
        process.arguments = ["-lc", command]
        process.currentDirectoryURL = URL(fileURLWithPath: inferProjectRoot())
        process.environment = ProcessInfo.processInfo.environment
        process.standardOutput = stdout
        process.standardError = stderr

        stdout.fileHandleForReading.readabilityHandler = { [weak self] handle in
            let data = handle.availableData
            guard !data.isEmpty, let text = String(data: data, encoding: .utf8) else { return }
            Task { @MainActor in self?.appendRemoteSSHTunnelOutput(text) }
        }
        stderr.fileHandleForReading.readabilityHandler = { [weak self] handle in
            let data = handle.availableData
            guard !data.isEmpty, let text = String(data: data, encoding: .utf8) else { return }
            Task { @MainActor in self?.appendRemoteSSHTunnelOutput(text) }
        }

        process.terminationHandler = { [weak self, weak process] finished in
            Task { @MainActor in
                guard let self, let process, self.remoteSSHTunnelProcess === process else { return }
                self.remoteSSHTunnelStdout?.fileHandleForReading.readabilityHandler = nil
                self.remoteSSHTunnelStderr?.fileHandleForReading.readabilityHandler = nil
                self.remoteSSHTunnelProcess = nil
                self.remoteSSHTunnelStdout = nil
                self.remoteSSHTunnelStderr = nil
                self.remoteSSHTunnelStatus = finished.terminationStatus == 0 ? "已停止" : "已退出（\(finished.terminationStatus)）"
                if self.remoteMCPProcess != nil, finished.terminationStatus != 0 {
                    self.remoteMCPStatus = "运行中（隧道已退出）"
                }
                self.appendLog("■ 远程 MCP SSH 反向隧道退出码：\(finished.terminationStatus)")
            }
        }

        do {
            try process.run()
            remoteSSHTunnelProcess = process
            remoteSSHTunnelStdout = stdout
            remoteSSHTunnelStderr = stderr
            remoteSSHTunnelStatus = "运行中"
            appendLog("远程 MCP SSH 反向隧道已启动。")
        } catch {
            remoteSSHTunnelStatus = "启动失败"
            remoteMCPStatus = "运行中（隧道启动失败）"
            appendLog("ERROR: 远程 MCP SSH 反向隧道启动失败：\(error.localizedDescription)")
        }
    }

    private func stopRemoteSSHTunnel() {
        guard let process = remoteSSHTunnelProcess else {
            if remoteSSHTunnelStatus != "已停止" {
                remoteSSHTunnelStatus = mcp.remoteSSHTunnelEnabled ? "未启动" : "未启用"
            }
            return
        }
        appendLog("停止远程 MCP SSH 反向隧道。")
        remoteSSHTunnelStatus = "正在停止"
        process.terminate()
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
        if watcher.ignoreExisting {
            let pendingCount = pendingLibraryOpsPlanCount()
            if pendingCount > 0 {
                appendLog("WARNING: 当前 queue 已有 \(pendingCount) 个 pending plan，但已启用“忽略启动前已有 plan”；这些 plan 不会被本次 watcher 挂回 Zotero。")
            }
        }

        let process = Process()
        let stdout = Pipe()
        let stderr = Pipe()
        process.executableURL = URL(fileURLWithPath: "/bin/zsh")
        process.arguments = ["-lc", command]
        process.currentDirectoryURL = URL(fileURLWithPath: section.projectRoot)
        var env = ProcessInfo.processInfo.environment
        let watcherBackend = backendRoot(forWorkspaceRoot: section.projectRoot)
        env["PYTHONPATH"] = URL(fileURLWithPath: watcherBackend).appendingPathComponent("src").standardizedFileURL.path
        env["PYTHONDONTWRITEBYTECODE"] = "1"
        env["PYTHONNOUSERSITE"] = "1"
        env["REVIEWFLOW_PLAN_QUEUE_DIR"] = libraryOpsQueueRoot(workspaceRoot: section.projectRoot)
        applyPlaywrightBrowserEnvironment(&env)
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
        [ -f .venv/bin/activate ] && source .venv/bin/activate
        if [ -f \(shellQuote(Self.sharedEnvLocalPath())) ]; then set -a; source \(shellQuote(Self.sharedEnvLocalPath())); set +a; fi
        export REVIEWFLOW_PLAN_QUEUE_DIR=\(shellQuote(libraryOpsQueueRoot(workspaceRoot: section.projectRoot)))
        export REVIEWFLOW_TARGET_COLLECTION=\(shellQuote(watcher.targetCollection.trimmingCharacters(in: .whitespacesAndNewlines)))
        reviewflow-library-ops \(args.map(shellQuote).joined(separator: " "))
        """
        NSPasteboard.general.clearContents()
        NSPasteboard.general.setString(text, forType: .string)
        appendLog("自动同步 watcher 启动命令已复制到剪贴板。")
    }

    func chooseProjectSyncLocalDirectory() {
        if let url = NativeFilePicker.openDirectory() {
            projectSync.localProjectDir = url.path
            section.projectRoot = url.path
            appendLog("本机同步目录已设置：\(url.path)")
        }
    }

    func useProjectRootForSyncLocalDirectory() {
        let root = inferProjectRoot()
        section.projectRoot = root
        projectSync.localProjectDir = root
        appendLog("本机同步目录已改为当前项目目录：\(root)")
    }

    func copyRemoteProjectSyncCommand(direction: ProjectSyncDirection = .pull) {
        guard let command = makeRemoteProjectSyncCommand(direction: direction, multiline: true) else { return }
        NSPasteboard.general.clearContents()
        NSPasteboard.general.setString(command, forType: .string)
        appendLog("远程项目\(direction.title)命令已复制到剪贴板。")
    }

    func runRemoteProjectSyncInApp(direction: ProjectSyncDirection = .pull) {
        guard !isProjectSyncRunning else {
            appendLog("远程项目同步正在运行。")
            return
        }
        guard let args = makeRemoteProjectSyncArguments(direction: direction, batchMode: true) else { return }
        let localDir = standardizedPath(effectiveProjectSyncLocalDir())
        if direction == .pull {
            do {
                try FileManager.default.createDirectory(atPath: localDir, withIntermediateDirectories: true)
            } catch {
                appendLog("ERROR: 创建本机同步目录失败：\(error.localizedDescription)")
                showAlert(title: "无法创建本机目录", message: error.localizedDescription, style: .warning)
                return
            }
        } else {
            var isDirectory: ObjCBool = false
            guard FileManager.default.fileExists(atPath: localDir, isDirectory: &isDirectory), isDirectory.boolValue else {
                appendLog("ERROR: 本机推送目录不存在：\(localDir)")
                showAlert(title: "本机目录不存在", message: "推送前请先确认本机写作目录存在：\(localDir)", style: .warning)
                return
            }
        }

        let executable: String
        let finalArgs: [String]
        if FileManager.default.isExecutableFile(atPath: "/usr/bin/rsync") {
            executable = "/usr/bin/rsync"
            finalArgs = args
        } else {
            executable = "/usr/bin/env"
            finalArgs = ["rsync"] + args
        }

        isProjectSyncRunning = true
        projectSync.lastStatus = "\(direction.title)中：\(syncEndpointDescription(direction: direction))"
        appendLog("▶︎ \(direction.logTitle)（直接）")
        appendLog("\(executable) \(finalArgs.map(shellQuote).joined(separator: " "))")
        savePersistedSettings(showLog: false)

        Task.detached {
            let result = ProcessRunner.run(
                executable: executable,
                arguments: finalArgs,
                currentDirectory: localDir,
                environment: [:]
            )
            await MainActor.run {
                if !result.stdout.isEmpty {
                    self.appendLog(result.stdout.trimmingCharacters(in: .newlines))
                }
                if !result.stderr.isEmpty {
                    self.appendLog(result.stderr.trimmingCharacters(in: .newlines))
                }
                if result.exitCode == 0 && !result.timedOut {
                    self.projectSync.lastStatus = "\(direction.title)完成：\(self.syncEndpointDescription(direction: direction))"
                    self.section.projectRoot = localDir
                    self.appendLog("■ \(direction.logTitle)完成。")
                } else {
                    self.projectSync.lastStatus = "\(direction.title)失败（退出码 \(result.exitCode)）。请检查 SSH key/ssh-agent，或用 Terminal \(direction.title)输入密码。"
                    self.appendLog("■ \(direction.logTitle)失败，退出码：\(result.exitCode)")
                }
                self.isProjectSyncRunning = false
                self.savePersistedSettings(showLog: false)
            }
        }
    }

    func openRemoteProjectSyncInTerminal(direction: ProjectSyncDirection = .pull) {
        guard let syncCommand = makeRemoteProjectSyncCommand(direction: direction, multiline: false) else { return }
        let terminalCommand = [
            "clear",
            "echo \(shellQuote("ReviewFlow \(direction.logTitle)"))",
            "echo \(shellQuote(syncEndpointDescription(direction: direction)))",
            syncCommand,
            "status=$?",
            "echo",
            "if [ $status -eq 0 ]; then echo \(shellQuote("\(direction.title)完成。")); else echo \(shellQuote("\(direction.title)失败，退出码："))$status; fi",
            "echo \(shellQuote("窗口已保留，可查看 rsync 输出；密钥登录时通常不会要求密码。"))",
            "exec $SHELL -l"
        ].joined(separator: "; ")
        let appleScript = """
        tell application "Terminal"
            activate
            do script \(appleScriptString(terminalCommand))
        end tell
        """
        var error: NSDictionary?
        if let script = NSAppleScript(source: appleScript) {
            script.executeAndReturnError(&error)
        }
        if let error {
            appendLog("ERROR: 打开 Terminal 同步失败：\(error)")
            showAlert(title: "无法打开 Terminal", message: "请复制同步命令后手动执行。", style: .warning)
            return
        }
        projectSync.lastStatus = "已在 Terminal 启动\(direction.title)：\(syncEndpointDescription(direction: direction))"
        appendLog(projectSync.lastStatus)
        savePersistedSettings(showLog: false)
    }

    func openCurrentRunDirectory() {
        if selectedStepID == "06" {
            openURLFromPath(section.outDir)
        } else if ["07", "07I", "07C"].contains(selectedStepID) {
            openURLFromPath(stage4WorkspaceDir())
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

    private func makeRemoteProjectSyncCommand(direction: ProjectSyncDirection, multiline: Bool) -> String? {
        guard let args = makeRemoteProjectSyncArguments(direction: direction, batchMode: false) else { return nil }
        let localDir = effectiveProjectSyncLocalDir()
        let mkdir: String
        if direction == .pull {
            mkdir = "mkdir -p \(shellQuote(standardizedPath(localDir)))"
        } else {
            mkdir = "test -d \(shellQuote(standardizedPath(localDir)))"
        }
        let rsync = (["rsync"] + args).map(shellQuote).joined(separator: " ")
        return multiline ? "\(mkdir)\n\(rsync)" : "\(mkdir) && \(rsync)"
    }

    private func makeRemoteProjectSyncArguments(direction: ProjectSyncDirection, batchMode: Bool) -> [String]? {
        let remote = projectSync.remoteAlias.trimmingCharacters(in: .whitespacesAndNewlines)
        let remoteDir = projectSync.remoteProjectDir.trimmingCharacters(in: .whitespacesAndNewlines)
        let localDir = effectiveProjectSyncLocalDir()
        guard !remote.isEmpty else {
            showAlert(title: "缺少远程别名", message: "请先填写 SSH 别名，例如 remote-mac。", style: .warning)
            return nil
        }
        guard !remoteDir.isEmpty else {
            showAlert(title: "缺少远程目录", message: "请填写远程 Mac 上的写作项目目录，例如 /Users/chenn/Desktop/APRreview。", style: .warning)
            return nil
        }
        guard !localDir.isEmpty else {
            showAlert(title: "缺少本机目录", message: "请填写本机写作项目目录，或先选择项目目录。", style: .warning)
            return nil
        }

        let remotePath = trailingSlash(remoteDir)
        let localPath = trailingSlash(standardizedPath(localDir))
        let source: String
        let target: String
        switch direction {
        case .pull:
            source = "\(remote):\(remotePath)"
            target = localPath
        case .push:
            source = localPath
            target = "\(remote):\(remotePath)"
        }
        var args = ["-avz"]
        if batchMode {
            args.append(contentsOf: ["-e", "ssh -o BatchMode=yes"])
        }
        if direction == .push {
            args.append("--rsync-path=mkdir -p \(shellQuote(remotePath)) && rsync")
        }
        if projectSync.mirrorDelete {
            args.append("--delete")
        }
        for excluded in remoteSyncExcludes() {
            args.append(contentsOf: ["--exclude", excluded])
        }
        args.append(contentsOf: [source, target])
        return args
    }

    private func syncEndpointDescription(direction: ProjectSyncDirection) -> String {
        let remote = projectSync.remoteAlias.trimmingCharacters(in: .whitespacesAndNewlines)
        let remoteDir = projectSync.remoteProjectDir.trimmingCharacters(in: .whitespacesAndNewlines)
        let localDir = effectiveProjectSyncLocalDir()
        switch direction {
        case .pull:
            return "\(remote):\(remoteDir) -> \(localDir)"
        case .push:
            return "\(localDir) -> \(remote):\(remoteDir)"
        }
    }

    private func effectiveProjectSyncLocalDir() -> String {
        let configured = projectSync.localProjectDir.trimmingCharacters(in: .whitespacesAndNewlines)
        if !configured.isEmpty { return configured }
        return section.projectRoot.trimmingCharacters(in: .whitespacesAndNewlines)
    }

    private func remoteSyncExcludes() -> [String] {
        [".env.local", ".venv", ".git", "__pycache__", ".DS_Store", ".pytest_cache", "node_modules"]
    }

    private func trailingSlash(_ value: String) -> String {
        value.hasSuffix("/") ? value : value + "/"
    }

    private func standardizedPath(_ path: String) -> String {
        URL(fileURLWithPath: (path as NSString).expandingTildeInPath).standardizedFileURL.path
    }

    private func appleScriptString(_ value: String) -> String {
        "\"" + value
            .replacingOccurrences(of: "\\", with: "\\\\")
            .replacingOccurrences(of: "\"", with: "\\\"")
            .replacingOccurrences(of: "\n", with: "\\n") + "\""
    }

    private func showAlert(title: String, message: String, style: NSAlert.Style = .informational) {
        let alert = NSAlert()
        alert.messageText = title
        alert.informativeText = message
        alert.alertStyle = style
        alert.addButton(withTitle: "好")
        alert.runModal()
    }

    private func syncReportSummary(_ path: String) -> (summary: String, hasErrors: Bool)? {
        guard let text = try? String(contentsOfFile: path, encoding: .utf8) else { return nil }
        let lines = text.split(whereSeparator: \.isNewline).map(String.init)
        guard let header = lines.first else { return nil }
        let columns = parseCSVLine(header).map { $0.replacingOccurrences(of: "\u{feff}", with: "").lowercased() }
        guard let statusIndex = columns.firstIndex(of: "status") else { return nil }
        var counts: [String: Int] = [:]
        for line in lines.dropFirst() {
            let values = parseCSVLine(line)
            guard values.count > statusIndex else { continue }
            let status = values[statusIndex].trimmingCharacters(in: .whitespacesAndNewlines)
            if !status.isEmpty {
                counts[status, default: 0] += 1
            }
        }
        guard !counts.isEmpty else { return nil }
        let summary = counts.keys.sorted().map { "\($0)=\(counts[$0] ?? 0)" }.joined(separator: ", ")
        return ("报告统计：\(summary)", (counts["error"] ?? 0) > 0)
    }

    private func parseCSVLine(_ line: String) -> [String] {
        var values: [String] = []
        var current = ""
        var inQuotes = false
        var iterator = line.makeIterator()
        while let char = iterator.next() {
            if char == "\"" {
                if inQuotes, let next = iterator.next() {
                    if next == "\"" {
                        current.append("\"")
                    } else {
                        inQuotes = false
                        if next == "," {
                            values.append(current)
                            current = ""
                        } else {
                            current.append(next)
                        }
                    }
                } else {
                    inQuotes.toggle()
                }
            } else if char == "," && !inQuotes {
                values.append(current)
                current = ""
            } else {
                current.append(char)
            }
        }
        values.append(current)
        return values
    }

    func clearLog() {
        commandLog = ""
    }

    private static func detectProjectRoot() -> String {
        if let envRoot = ProcessInfo.processInfo.environment["REVIEWFLOW_PROJECT_ROOT"], !envRoot.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty {
            return URL(fileURLWithPath: envRoot).standardizedFileURL.path
        }
        let starts = [
            URL(fileURLWithPath: FileManager.default.currentDirectoryPath).standardizedFileURL,
            Bundle.main.bundleURL.standardizedFileURL
        ]
        for start in starts {
            if let root = findProjectRoot(startingAt: start) { return root }
        }
        if bundledBackendRoot() != nil {
            return defaultWorkspaceRoot()
        }
        return FileManager.default.currentDirectoryPath
    }

    private static func bundledBackendRoot() -> String? {
        guard let resourceURL = Bundle.main.resourceURL else { return nil }
        let root = resourceURL.appendingPathComponent("reviewflow-backend").standardizedFileURL.path
        return isProjectRoot(root) ? root : nil
    }

    private static func defaultWorkspaceRoot() -> String {
        let documents = FileManager.default.urls(for: .documentDirectory, in: .userDomainMask).first
        return (documents ?? URL(fileURLWithPath: FileManager.default.currentDirectoryPath))
            .appendingPathComponent("ReviewFlow")
            .standardizedFileURL
            .path
    }

    private static func findProjectRoot(startingAt start: URL) -> String? {
        var url = start.standardizedFileURL
        for _ in 0..<12 {
            if isProjectRoot(url.path) { return url.path }
            let parent = url.deletingLastPathComponent()
            if parent.path == url.path { break }
            url = parent
        }
        return nil
    }

    private static func isProjectRoot(_ path: String) -> Bool {
        let url = URL(fileURLWithPath: path).standardizedFileURL
        let src = url.appendingPathComponent("src/reviewflow").path
        let pyproject = url.appendingPathComponent("pyproject.toml").path
        return FileManager.default.fileExists(atPath: src) && FileManager.default.fileExists(atPath: pyproject)
    }

    private func inferProjectRoot() -> String {
        let raw = section.projectRoot.trimmingCharacters(in: .whitespacesAndNewlines)
        let candidate = URL(fileURLWithPath: raw.isEmpty ? Self.detectProjectRoot() : raw).standardizedFileURL.path
        if Self.isProjectRoot(candidate) {
            return candidate
        }
        var isDirectory: ObjCBool = false
        if FileManager.default.fileExists(atPath: candidate, isDirectory: &isDirectory), isDirectory.boolValue {
            return candidate
        }
        if !FileManager.default.fileExists(atPath: candidate) {
            try? FileManager.default.createDirectory(atPath: candidate, withIntermediateDirectories: true)
            if FileManager.default.fileExists(atPath: candidate, isDirectory: &isDirectory), isDirectory.boolValue {
                return candidate
            }
        }
        if let root = Self.findProjectRoot(startingAt: URL(fileURLWithPath: candidate)) {
            return root
        }
        return FileManager.default.currentDirectoryPath
    }

    private func backendRoot(forWorkspaceRoot workspaceRoot: String) -> String {
        if Self.isProjectRoot(workspaceRoot) {
            return workspaceRoot
        }
        if let bundled = Self.bundledBackendRoot() {
            return bundled
        }
        let dotenv = dotenvEnvironment(path: Self.sharedEnvLocalPath())
        let env = ProcessInfo.processInfo.environment
        for key in ["REVIEWFLOW_BACKEND_ROOT", "REVIEWFLOW_SOURCE_ROOT", "REVIEWFLOW_CODE_ROOT"] {
            if let value = env[key], Self.isProjectRoot(value) {
                return URL(fileURLWithPath: value).standardizedFileURL.path
            }
            if let value = dotenv[key], Self.isProjectRoot(value) {
                return URL(fileURLWithPath: value).standardizedFileURL.path
            }
        }
        let home = URL(fileURLWithPath: NSHomeDirectory())
        for rel in ["Document2/reviewflow", "Documents/reviewflow", "Desktop/reviewflow", "Developer/reviewflow", "Code/reviewflow", "reviewflow"] {
            let candidate = home.appendingPathComponent(rel).standardizedFileURL.path
            if Self.isProjectRoot(candidate) {
                return candidate
            }
        }
        if let root = Self.findProjectRoot(startingAt: URL(fileURLWithPath: FileManager.default.currentDirectoryPath)) {
            return root
        }
        return workspaceRoot
    }

    private func backendRootReady(_ backend: String) -> Bool {
        Self.isProjectRoot(backend)
    }

    private func runReviewFlowCLI(_ args: [String], label: String, module: String = "reviewflow.step10.cli", extraEnvironment: [String: String] = [:], timeoutSeconds: TimeInterval? = nil, afterFinish: ((ProcessResult) -> Void)? = nil, afterSuccess: (() -> Void)? = nil) {
        guard !isRunning else {
            appendLog("已有任务运行中，请等待当前命令完成。")
            return
        }
        let root = inferProjectRoot()
        section.projectRoot = root
        syncSharedEnvLocalForAppSettings(workspaceRoot: root, showLog: false)
        let backend = backendRoot(forWorkspaceRoot: root)
        guard backendRootReady(backend) else {
            appendLog("ERROR: 找不到 ReviewFlow 后端代码目录。当前写作项目：\(root)。请设置 REVIEWFLOW_BACKEND_ROOT=/Users/chenn/Document2/reviewflow，或把 ReviewFlow 后端放到 ~/Document2/reviewflow。")
            return
        }
        let python = pythonExecutable(workspaceRoot: root, backendRoot: backend)
        let env = reviewFlowEnvironment(workspaceRoot: root, backendRoot: backend, extraEnvironment: extraEnvironment)
        isRunning = true
        appendLog("▶︎ \(label)")
        appendLog("workspace=\(root)")
        appendLog("backend=\(backend)")
        appendLog("\(python) -m \(module) \(args.joined(separator: " "))")

        Task.detached {
            let result = ProcessRunner.run(
                executable: python,
                arguments: ["-m", module] + args,
                currentDirectory: root,
                environment: env,
                timeoutSeconds: timeoutSeconds
            )
            await MainActor.run {
                if !result.stdout.isEmpty { self.appendLog(result.stdout.trimmingCharacters(in: .newlines)) }
                if !result.stderr.isEmpty { self.appendLog(result.stderr.trimmingCharacters(in: .newlines)) }
                if result.timedOut { self.appendLog("ERROR: 命令超时，已停止。") }
                self.appendLog("■ 退出码：\(result.exitCode)")
                self.isRunning = false
                if result.exitCode == 0 && !result.timedOut { afterSuccess?() }
                afterFinish?(result)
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

    private func stage4SectionSlug(_ section: String) -> String {
        let slug = section
            .trimmingCharacters(in: .whitespacesAndNewlines)
            .replacingOccurrences(of: "[^0-9A-Za-z_.-]+", with: "_", options: .regularExpression)
            .trimmingCharacters(in: CharacterSet(charactersIn: "_"))
        return slug.isEmpty ? "section" : slug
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
        if cleaned.contains("processed:") || cleaned.contains("failed:") || cleaned.contains("Auto apply:") {
            refreshStage4Progress()
        }
    }

    private func appendMCPOutput(_ text: String, isRemote: Bool) {
        let cleaned = text.trimmingCharacters(in: .newlines)
        guard !cleaned.isEmpty else { return }
        appendLog("\(isRemote ? "远程 MCP" : "本地 MCP"): \(cleaned)")
    }

    private func appendRemoteSSHTunnelOutput(_ text: String) {
        let cleaned = text.trimmingCharacters(in: .newlines)
        guard !cleaned.isEmpty else { return }
        appendLog("远程 MCP SSH 隧道: \(cleaned)")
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

    private func firstNonEmpty(_ values: String...) -> String {
        for value in values {
            let trimmed = value.trimmingCharacters(in: .whitespacesAndNewlines)
            if !trimmed.isEmpty { return trimmed }
        }
        return ""
    }

    private func sanitizeFilenameComponent(_ value: String) -> String {
        let trimmed = value.trimmingCharacters(in: .whitespacesAndNewlines)
        let sanitized = trimmed.replacingOccurrences(of: "[^0-9A-Za-z._-]+", with: "_", options: .regularExpression)
            .trimmingCharacters(in: CharacterSet(charactersIn: "_"))
        return sanitized.isEmpty ? "todo" : sanitized
    }

    private func readJSONDict(_ path: String) -> [String: Any] {
        let absolute = absolutePath(path)
        guard
            let data = FileManager.default.contents(atPath: absolute),
            let obj = try? JSONSerialization.jsonObject(with: data) as? [String: Any]
        else { return [:] }
        return obj
    }

    private func stage4RootForMCP(workspaceRoot: String? = nil) -> String {
        let raw = material.stage4OutDir.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty ? "runs/stage4_sections" : material.stage4OutDir
        if raw.hasPrefix("/") {
            return URL(fileURLWithPath: raw).standardizedFileURL.path
        }
        let root = workspaceRoot ?? inferProjectRoot()
        return URL(fileURLWithPath: root).appendingPathComponent(raw).standardizedFileURL.path
    }

    private func libraryOpsQueueRoot(workspaceRoot: String? = nil) -> String {
        let raw = watcher.queueRoot.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty ? "runs/library_ops_queue" : watcher.queueRoot
        if raw.hasPrefix("/") {
            return URL(fileURLWithPath: raw).standardizedFileURL.path
        }
        let root = workspaceRoot ?? inferProjectRoot()
        return URL(fileURLWithPath: root).appendingPathComponent(raw).standardizedFileURL.path
    }

    private func pendingLibraryOpsPlanCount() -> Int {
        let dir = URL(fileURLWithPath: libraryOpsQueueRoot(workspaceRoot: section.projectRoot)).appendingPathComponent("plans")
        guard let urls = try? FileManager.default.contentsOfDirectory(at: dir, includingPropertiesForKeys: nil) else { return 0 }
        return urls.filter { $0.pathExtension == "json" && !$0.lastPathComponent.hasSuffix(".status.json") }.count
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
        let backend = backendRoot(forWorkspaceRoot: resolvedRoot)
        let root = shellQuote(resolvedRoot)
        let collection = shellQuote(watcher.targetCollection.trimmingCharacters(in: .whitespacesAndNewlines))
        let queueRoot = shellQuote(libraryOpsQueueRoot(workspaceRoot: resolvedRoot))
        let python = shellQuote(pythonExecutable(workspaceRoot: resolvedRoot, backendRoot: backend))
        let pythonPath = shellQuote(URL(fileURLWithPath: backend).appendingPathComponent("src").standardizedFileURL.path)
        let commandArgs = arguments.map(shellQuote).joined(separator: " ")
        var commands = [
            "cd \(root)",
            "test -x \(python)",
            "export REVIEWFLOW_PLAN_QUEUE_DIR=\(queueRoot)",
            "export REVIEWFLOW_TARGET_COLLECTION=\(collection)",
            "export PYTHONDONTWRITEBYTECODE=1",
            "export PYTHONNOUSERSITE=1",
            "export PYTHONPATH=\(pythonPath)${PYTHONPATH:+:$PYTHONPATH}"
        ]
        commands.insert(contentsOf: sourceEnvShellLines(), at: 2)
        commands.append(contentsOf: playwrightBrowserShellLines())
        commands.append("exec \(python) -m reviewflow.library_ops.cli \(commandArgs)")
        return commands.joined(separator: " && ")
    }

    private func mcpShellCommand(profile: String, transport: String, host: String, port: String, includeWriteTokenHint: Bool = false) -> String {
        let resolvedRoot = inferProjectRoot()
        section.projectRoot = resolvedRoot
        let backend = backendRoot(forWorkspaceRoot: resolvedRoot)
        let root = shellQuote(resolvedRoot)
        let python = shellQuote(pythonExecutable(workspaceRoot: resolvedRoot, backendRoot: backend))
        let pythonPath = shellQuote(URL(fileURLWithPath: backend).appendingPathComponent("src").standardizedFileURL.path)
        let stage4Root = stage4RootForMCP(workspaceRoot: resolvedRoot)
        let queueRoot = libraryOpsQueueRoot(workspaceRoot: resolvedRoot)
        var lines = [
            "cd \(root)",
            "export PYTHONDONTWRITEBYTECODE=1",
            "export PYTHONNOUSERSITE=1",
            "export PYTHONPATH=\(pythonPath)${PYTHONPATH:+:$PYTHONPATH}",
            "export REVIEWFLOW_STAGE4_ROOT=\(shellQuote(stage4Root))",
            "export REVIEWFLOW_PLAN_QUEUE_DIR=\(shellQuote(queueRoot))"
        ]
        lines.insert(contentsOf: sourceEnvShellLines(), at: 1)
        lines.append(contentsOf: playwrightBrowserShellLines())
        if includeWriteTokenHint {
            lines.append("# 可选但推荐公网 MCP 设置：export REVIEWFLOW_STAGE4_WRITE_TOKEN='替换为随机长 token'")
        }
        lines.append("\(python) -m reviewflow.mcp.research_gateway --profile \(shellQuote(profile)) --transport \(shellQuote(transport)) --host \(shellQuote(host)) --port \(shellQuote(port))")
        return lines.joined(separator: "\n")
    }

    private func remoteSSHTunnelShellCommand() -> String {
        let sshHost = mcp.remoteSSHTunnelHost.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty ? "dmit" : mcp.remoteSSHTunnelHost.trimmingCharacters(in: .whitespacesAndNewlines)
        let bindHost = mcp.remoteSSHTunnelBindHost.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty ? "127.0.0.1" : mcp.remoteSSHTunnelBindHost.trimmingCharacters(in: .whitespacesAndNewlines)
        let bindPort = mcp.remoteSSHTunnelBindPort.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty ? "18021" : mcp.remoteSSHTunnelBindPort.trimmingCharacters(in: .whitespacesAndNewlines)
        let targetHost = mcp.remoteHost.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty ? "127.0.0.1" : mcp.remoteHost.trimmingCharacters(in: .whitespacesAndNewlines)
        let targetPort = mcp.remotePort.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty ? "8021" : mcp.remotePort.trimmingCharacters(in: .whitespacesAndNewlines)
        let remoteForward = "\(bindHost):\(bindPort):\(targetHost):\(targetPort)"
        return [
            "exec /usr/bin/ssh",
            "-N",
            "-T",
            "-o BatchMode=yes",
            "-o ExitOnForwardFailure=yes",
            "-o ServerAliveInterval=30",
            "-o ServerAliveCountMax=3",
            "-R \(shellQuote(remoteForward))",
            shellQuote(sshHost)
        ].joined(separator: " ")
    }

    private func pythonExecutable(workspaceRoot: String, backendRoot: String) -> String {
        let candidates = [
            URL(fileURLWithPath: backendRoot).appendingPathComponent("reviewflow-python/bin/python3").standardizedFileURL.path,
            URL(fileURLWithPath: backendRoot).appendingPathComponent(".venv/bin/python3").standardizedFileURL.path,
            URL(fileURLWithPath: workspaceRoot).appendingPathComponent(".venv/bin/python3").standardizedFileURL.path
        ]
        for candidate in candidates where FileManager.default.isExecutableFile(atPath: candidate) {
            return candidate
        }
        return "/usr/bin/python3"
    }

    private static func sharedEnvLocalPath() -> String {
        URL(fileURLWithPath: NSHomeDirectory())
            .appendingPathComponent(".reviewflow/.env.local")
            .standardizedFileURL
            .path
    }

    private func syncSharedEnvLocalForAppSettings(workspaceRoot: String? = nil, showLog: Bool = false) {
        let root = workspaceRoot ?? inferProjectRoot()
        let updates = [
            "REVIEWFLOW_STAGE4_ROOT": stage4RootForMCP(workspaceRoot: root),
            "REVIEWFLOW_PLAN_QUEUE_DIR": libraryOpsQueueRoot(workspaceRoot: root)
        ]
        do {
            try upsertSharedEnvLocal(updates)
            if showLog {
                appendLog("已同步 app 设置到 \(Self.sharedEnvLocalPath())：REVIEWFLOW_STAGE4_ROOT=\(updates["REVIEWFLOW_STAGE4_ROOT"] ?? "")")
            }
        } catch {
            appendLog("WARNING: 无法同步 app 设置到 \(Self.sharedEnvLocalPath())：\(error.localizedDescription)")
        }
    }

    private func upsertSharedEnvLocal(_ updates: [String: String]) throws {
        let url = URL(fileURLWithPath: Self.sharedEnvLocalPath())
        try FileManager.default.createDirectory(at: url.deletingLastPathComponent(), withIntermediateDirectories: true)
        let existing = (try? String(contentsOf: url, encoding: .utf8)) ?? ""
        var lines = existing.split(separator: "\n", omittingEmptySubsequences: false).map(String.init)
        if lines.last == "" {
            lines.removeLast()
        }
        var seen = Set<String>()
        for index in lines.indices {
            guard let key = dotenvAssignmentKey(lines[index]), let value = updates[key] else { continue }
            lines[index] = sharedEnvAssignmentLine(key: key, value: value)
            seen.insert(key)
        }
        for key in ["REVIEWFLOW_STAGE4_ROOT", "REVIEWFLOW_PLAN_QUEUE_DIR"] {
            guard let value = updates[key], !seen.contains(key) else { continue }
            lines.append(sharedEnvAssignmentLine(key: key, value: value))
        }
        try (lines.joined(separator: "\n") + "\n").write(to: url, atomically: true, encoding: .utf8)
    }

    private func dotenvAssignmentKey(_ rawLine: String) -> String? {
        var line = rawLine.trimmingCharacters(in: .whitespacesAndNewlines)
        if line.isEmpty || line.hasPrefix("#") { return nil }
        if line.hasPrefix("export ") {
            line.removeFirst("export ".count)
            line = line.trimmingCharacters(in: .whitespacesAndNewlines)
        }
        guard let equal = line.firstIndex(of: "=") else { return nil }
        let key = String(line[..<equal]).trimmingCharacters(in: .whitespacesAndNewlines)
        guard key.range(of: "^[A-Za-z_][A-Za-z0-9_]*$", options: .regularExpression) != nil else { return nil }
        return key
    }

    private func sharedEnvAssignmentLine(key: String, value: String) -> String {
        "export \(key)=\(shellQuote(value))"
    }

    private func reviewFlowEnvironment(workspaceRoot: String, backendRoot: String, extraEnvironment: [String: String]) -> [String: String] {
        var env = dotenvEnvironment(path: Self.sharedEnvLocalPath())
        for (key, value) in extraEnvironment { env[key] = value }
        env["REVIEWFLOW_STAGE4_ROOT"] = stage4RootForMCP(workspaceRoot: workspaceRoot)
        env["REVIEWFLOW_PLAN_QUEUE_DIR"] = libraryOpsQueueRoot(workspaceRoot: workspaceRoot)
        let srcPath = URL(fileURLWithPath: backendRoot).appendingPathComponent("src").standardizedFileURL.path
        if let existing = env["PYTHONPATH"], !existing.isEmpty {
            env["PYTHONPATH"] = "\(srcPath):\(existing)"
        } else {
            env["PYTHONPATH"] = srcPath
        }
        env["PYTHONDONTWRITEBYTECODE"] = "1"
        env["PYTHONNOUSERSITE"] = "1"
        applyPlaywrightBrowserEnvironment(&env)
        return env
    }

    private func bundledPlaywrightBrowsersPath() -> String? {
        guard let resourceURL = Bundle.main.resourceURL else { return nil }
        let path = resourceURL.appendingPathComponent("ms-playwright").standardizedFileURL.path
        return FileManager.default.fileExists(atPath: path) ? path : nil
    }

    private func applyPlaywrightBrowserEnvironment(_ env: inout [String: String]) {
        if let browsersPath = bundledPlaywrightBrowsersPath() {
            env["PLAYWRIGHT_BROWSERS_PATH"] = browsersPath
        } else if (env["REVIEWFLOW_BROWSER_CHANNEL"] ?? "").trimmingCharacters(in: .whitespacesAndNewlines).isEmpty {
            env["REVIEWFLOW_BROWSER_CHANNEL"] = "chrome"
        }
    }

    private func playwrightBrowserShellLines() -> [String] {
        if let browsersPath = bundledPlaywrightBrowsersPath() {
            return ["export PLAYWRIGHT_BROWSERS_PATH=\(shellQuote(browsersPath))"]
        }
        return ["export REVIEWFLOW_BROWSER_CHANNEL=${REVIEWFLOW_BROWSER_CHANNEL:-chrome}"]
    }

    private func sourceEnvShellLines() -> [String] {
        let shared = shellQuote(Self.sharedEnvLocalPath())
        return [
            "if [ -f \(shared) ]; then set -a; source \(shared); set +a; fi"
        ]
    }

    private func dotenvEnvironment(path: String) -> [String: String] {
        guard let text = try? String(contentsOfFile: path, encoding: .utf8) else { return [:] }
        var env: [String: String] = [:]
        for rawLine in text.split(whereSeparator: \.isNewline).map(String.init) {
            var line = rawLine.trimmingCharacters(in: .whitespacesAndNewlines)
            if line.isEmpty || line.hasPrefix("#") { continue }
            if line.hasPrefix("export ") {
                line.removeFirst("export ".count)
                line = line.trimmingCharacters(in: .whitespacesAndNewlines)
            }
            guard let equal = line.firstIndex(of: "=") else { continue }
            let key = String(line[..<equal]).trimmingCharacters(in: .whitespacesAndNewlines)
            var value = String(line[line.index(after: equal)...]).trimmingCharacters(in: .whitespacesAndNewlines)
            if (value.hasPrefix("\"") && value.hasSuffix("\"")) || (value.hasPrefix("'") && value.hasSuffix("'")) {
                value = String(value.dropFirst().dropLast())
            }
            value = expandDotenvValue(value)
            if !key.isEmpty { env[key] = value }
        }
        return env
    }

    private func expandDotenvValue(_ value: String) -> String {
        var expanded = value
        let home = NSHomeDirectory()
        expanded = expanded.replacingOccurrences(of: "${HOME}", with: home)
        expanded = expanded.replacingOccurrences(of: "$HOME", with: home)
        if expanded == "~" {
            return home
        }
        if expanded.hasPrefix("~/") {
            return home + String(expanded.dropFirst())
        }
        return expanded
    }

    private func shellQuote(_ value: String) -> String {
        "'" + value.replacingOccurrences(of: "'", with: "'\\''") + "'"
    }
}

struct ProcessResult {
    let stdout: String
    let stderr: String
    let exitCode: Int32
    let timedOut: Bool
}

enum ProcessRunner {
    static func run(executable: String, arguments: [String], currentDirectory: String, environment: [String: String], timeoutSeconds: TimeInterval? = nil) -> ProcessResult {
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
            var timedOut = false
            if let timeoutSeconds {
                let deadline = Date().addingTimeInterval(timeoutSeconds)
                while task.isRunning && Date() < deadline {
                    Thread.sleep(forTimeInterval: 0.2)
                }
                if task.isRunning {
                    timedOut = true
                    task.terminate()
                    Thread.sleep(forTimeInterval: 1.0)
                    if task.isRunning {
                        kill(task.processIdentifier, SIGKILL)
                    }
                }
            }
            task.waitUntilExit()
            let outData = stdout.fileHandleForReading.readDataToEndOfFile()
            let errData = stderr.fileHandleForReading.readDataToEndOfFile()
            return ProcessResult(
                stdout: String(data: outData, encoding: .utf8) ?? "",
                stderr: String(data: errData, encoding: .utf8) ?? "",
                exitCode: task.terminationStatus,
                timedOut: timedOut
            )
        } catch {
            return ProcessResult(stdout: "", stderr: "Process 启动失败：\(error.localizedDescription)", exitCode: -1, timedOut: false)
        }
    }
}
