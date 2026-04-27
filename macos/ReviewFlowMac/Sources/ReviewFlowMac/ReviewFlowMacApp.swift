import SwiftUI
import AppKit
import UniformTypeIdentifiers

@main
struct ReviewFlowMacApp: App {
    @StateObject private var model = ReviewFlowModel()

    init() {
        ReviewFlowAppIcon.install()
    }

    var body: some Scene {
        WindowGroup {
            RootView()
                .environmentObject(model)
                .frame(minWidth: 1180, minHeight: 760)
                .task {
                    model.bootstrapDefaults()
                }
        }
        .commands {
            CommandGroup(replacing: .newItem) { }
            CommandMenu("ReviewFlow") {
                Button("打开项目目录…") { model.chooseProjectRoot() }
                    .keyboardShortcut("O", modifiers: [.command, .shift])
                Button("清空日志") { model.clearLog() }
                    .keyboardShortcut("K", modifiers: [.command])
            }
        }
    }
}

private enum ReviewFlowAppIcon {
    static func install() {
        guard let url = Bundle.module.url(forResource: "ReviewFlowAppIcon", withExtension: "icns"),
              let image = NSImage(contentsOf: url) else {
            return
        }

        NSApplication.shared.applicationIconImage = image
    }
}

struct RootView: View {
    @EnvironmentObject private var model: ReviewFlowModel

    var body: some View {
        NavigationSplitView {
            SidebarView()
                .navigationSplitViewColumnWidth(min: 250, ideal: 292, max: 340)
        } detail: {
            HStack(spacing: 0) {
                StepDetailView(step: model.selectedStep)
                    .frame(maxWidth: .infinity, maxHeight: .infinity)
                if model.showInspector {
                    Divider()
                    InspectorPanel(step: model.selectedStep)
                        .frame(width: 320)
                        .transition(.move(edge: .trailing).combined(with: .opacity))
                }
            }
            .toolbar {
                ToolbarItem(placement: .automatic) {
                    ProjectServicesToolbar()
                }

                ToolbarItemGroup(placement: .primaryAction) {
                    Button {
                        withAnimation(.easeInOut(duration: 0.18)) { model.showInspector.toggle() }
                    } label: {
                        Label("检查器", systemImage: "sidebar.right")
                    }
                }
            }
        }
        .onReceive(NotificationCenter.default.publisher(for: NSApplication.willTerminateNotification)) { _ in
            model.savePersistedSettings()
            model.stopLibraryOpsWatcher()
        }
        .onDisappear {
            model.savePersistedSettings()
        }
    }
}

struct SidebarView: View {
    @EnvironmentObject private var model: ReviewFlowModel

    var body: some View {
        List(selection: $model.selectedStepID) {
            Section("四阶段综述工作流") {
                ForEach(model.steps) { step in
                    Label {
                        VStack(alignment: .leading, spacing: 3) {
                            Text("\(step.code). \(step.title)")
                                .lineLimit(1)
                            Text(step.status.rawValue)
                                .font(.caption)
                                .foregroundStyle(step.status.tint)
                        }
                    } icon: {
                        Image(systemName: step.icon)
                            .foregroundStyle(step.status.tint)
                    }
                    .tag(step.id)
                }
            }
        }
        .listStyle(.sidebar)
        .navigationTitle("ReviewFlow")
    }
}

struct StepDetailView: View {
    @EnvironmentObject private var model: ReviewFlowModel
    let step: WorkflowStep

    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 18) {
                StepHeader(step: step)
                if step.id == "06" {
                    SectionClassificationView()
                } else if step.id == "07" {
                    SectionMaterialsView()
                } else {
                    StepOverviewView(step: step)
                }
            }
            .padding(24)
            .frame(maxWidth: .infinity, alignment: .leading)
        }
        .background(Color(nsColor: .windowBackgroundColor))
        .navigationTitle(step.title)
    }
}

struct StepHeader: View {
    let step: WorkflowStep

    var body: some View {
        VStack(alignment: .leading, spacing: 10) {
            HStack(alignment: .center, spacing: 12) {
                Image(systemName: step.icon)
                    .font(.title2)
                    .foregroundStyle(step.status.tint)
                    .symbolRenderingMode(.hierarchical)
                VStack(alignment: .leading, spacing: 4) {
                    Text("\(step.code). \(step.title)")
                        .font(.largeTitle.weight(.semibold))
                    Text(step.purpose)
                        .font(.callout)
                        .foregroundStyle(.secondary)
                }
                Spacer()
                StatusPill(status: step.status)
            }
        }
    }
}

struct StatusPill: View {
    let status: StepStatus

    var body: some View {
        Text(status.rawValue)
            .font(.caption.weight(.semibold))
            .padding(.horizontal, 10)
            .padding(.vertical, 5)
            .background(status.tint.opacity(0.12), in: Capsule())
            .foregroundStyle(status.tint)
    }
}

struct StepOverviewView: View {
    let step: WorkflowStep

    var body: some View {
        VStack(alignment: .leading, spacing: 16) {
            HStack(alignment: .top, spacing: 12) {
                RoleCard(title: "AI 负责", icon: "sparkles", text: step.aiRole)
                RoleCard(title: "本地代码负责", icon: "terminal", text: step.localRole)
                RoleCard(title: "人工负责", icon: "person.crop.circle", text: step.humanRole)
            }

            HStack(alignment: .top, spacing: 12) {
                FileListCard(title: "本步输入文件", icon: "square.and.arrow.down", items: step.inputs)
                FileListCard(title: "本步输出文件", icon: "square.and.arrow.up", items: step.outputs)
            }

            GroupBox("状态") {
                Text(step.status == .implemented ? "该步骤已接入执行逻辑。" : "该步骤目前是流程占位：GUI 先明确文件流，后续再接入代码和 AI 任务包。")
                    .frame(maxWidth: .infinity, alignment: .leading)
                    .foregroundStyle(.secondary)
            }
        }
    }
}

struct RoleCard: View {
    let title: String
    let icon: String
    let text: String

    var body: some View {
        GroupBox {
            VStack(alignment: .leading, spacing: 8) {
                Label(title, systemImage: icon)
                    .font(.headline)
                Text(text)
                    .font(.callout)
                    .foregroundStyle(.secondary)
                    .fixedSize(horizontal: false, vertical: true)
            }
            .frame(maxWidth: .infinity, alignment: .leading)
            .padding(.vertical, 4)
        }
    }
}

struct FileListCard: View {
    let title: String
    let icon: String
    let items: [String]

    var body: some View {
        GroupBox {
            VStack(alignment: .leading, spacing: 9) {
                Label(title, systemImage: icon)
                    .font(.headline)
                ForEach(items, id: \.self) { item in
                    Label(item, systemImage: "doc")
                        .font(.callout)
                        .foregroundStyle(.secondary)
                }
            }
            .frame(maxWidth: .infinity, alignment: .leading)
            .padding(.vertical, 4)
        }
    }
}

struct ProjectServicesToolbar: View {
    @EnvironmentObject private var model: ReviewFlowModel
    @State private var showProjectSettings = false

    var body: some View {
        HStack(spacing: 14) {
            ToolbarIconToggle(
                title: "本地 MCP",
                systemImage: "personalhotspot",
                subtitle: "\(model.mcp.localTransport) · \(model.mcp.localHost):\(model.mcp.localPort)",
                isOn: $model.mcp.localEnabled
            )
            ToolbarIconToggle(
                title: "远程 MCP",
                systemImage: "network",
                subtitle: "\(model.mcp.remoteTransport) · \(model.mcp.remoteHost):\(model.mcp.remotePort)",
                isOn: $model.mcp.remoteEnabled
            )
            ToolbarWatcherSwitch(onSettings: { showProjectSettings = true })
            ToolbarBrowserSessionSwitch()
            ToolbarGearButton(help: "项目通用设置", action: { showProjectSettings = true })
        }
        .fixedSize(horizontal: true, vertical: false)
        .sheet(isPresented: $showProjectSettings) {
            ProjectSettingsSheet()
                .environmentObject(model)
                .frame(minWidth: 560, minHeight: 560)
        }
    }
}

struct ToolbarIconToggle: View {
    let title: String
    let systemImage: String
    let subtitle: String
    @Binding var isOn: Bool

    var body: some View {
        ToolbarIconButton(
            systemName: systemImage,
            isActive: isOn,
            help: "\(title)：\(isOn ? "开启" : "关闭") · \(subtitle)"
        ) {
            isOn.toggle()
        }
    }
}

struct ToolbarWatcherSwitch: View {
    @EnvironmentObject private var model: ReviewFlowModel
    @State private var showPopover = false
    let onSettings: () -> Void

    var body: some View {
        Button {
            showPopover.toggle()
        } label: {
            Image(systemName: "bolt.circle")
                .font(.system(size: 20, weight: .semibold))
                .foregroundStyle(model.isWatcherRunning ? .green : .secondary)
                .symbolRenderingMode(.hierarchical)
                .frame(width: 34, height: 34)
                .contentShape(Rectangle())
        }
        .buttonStyle(.borderless)
        .help("同步 Watcher：\(model.watcherStatus) · \(model.watcher.queueRoot) · \(model.watcher.targetCollection)")
        .popover(isPresented: $showPopover, arrowEdge: .bottom) {
            VStack(alignment: .leading, spacing: 12) {
                HStack(spacing: 8) {
                    Image(systemName: model.isWatcherRunning ? "checkmark.circle.fill" : "circle")
                        .foregroundStyle(model.isWatcherRunning ? .green : .secondary)
                    Text("同步 Watcher")
                        .font(.headline)
                    Spacer()
                    Text(model.watcherStatus)
                        .foregroundStyle(.secondary)
                }
                Text("Queue: \(model.watcher.queueRoot)")
                    .font(.caption)
                    .foregroundStyle(.secondary)
                Text("Collection: \(model.watcher.targetCollection)")
                    .font(.caption)
                    .foregroundStyle(.secondary)
                Toggle("自动写回 Zotero", isOn: $model.watcher.autoApplyZotero)
                Toggle("复用浏览器会话", isOn: $model.fulltext.browserSessionEnabled)
                HStack {
                    Button(model.isWatcherRunning ? "停止 Watcher" : "启动 Watcher") {
                        if model.isWatcherRunning {
                            model.stopLibraryOpsWatcher()
                        } else {
                            model.startLibraryOpsWatcher()
                        }
                    }
                    .buttonStyle(.borderedProminent)
                    Button("设置") {
                        showPopover = false
                        onSettings()
                    }
                    Button("复制命令") {
                        model.copyLibraryOpsWatcherCommand()
                    }
                }
            }
            .padding(16)
            .frame(width: 360)
        }
    }
}

struct ToolbarBrowserSessionSwitch: View {
    @EnvironmentObject private var model: ReviewFlowModel

    var body: some View {
        ToolbarIconButton(
            systemName: "safari",
            isActive: model.fulltext.browserSessionEnabled,
            help: "ReviewFlow 浏览器会话：\(model.fulltext.browserSessionEnabled ? "复用" : "关闭") · \(model.fulltext.browserCdpUrl)"
        ) {
            model.fulltext.browserSessionEnabled.toggle()
            if model.fulltext.browserSessionEnabled {
                model.startBrowserSession(openLogins: false)
            }
        }
    }
}

struct ToolbarIconButton: View {
    let systemName: String
    let isActive: Bool
    let help: String
    let action: () -> Void

    var body: some View {
        Button(action: action) {
            Image(systemName: systemName)
                .font(.system(size: 20, weight: .semibold))
                .foregroundStyle(isActive ? .green : .secondary)
                .symbolRenderingMode(.hierarchical)
                .frame(width: 34, height: 34)
                .contentShape(Rectangle())
        }
        .buttonStyle(.borderless)
        .help(help)
    }
}

struct ToolbarGearButton: View {
    let help: String
    let action: () -> Void

    var body: some View {
        Button(action: action) {
            Image(systemName: "gearshape")
                .font(.system(size: 19, weight: .medium))
                .frame(width: 34, height: 34)
                .contentShape(Rectangle())
        }
        .buttonStyle(.borderless)
        .controlSize(.small)
        .help(help)
    }
}

enum ProjectSettingsPage: String, CaseIterable, Identifiable {
    case zotero = "Zotero"
    case mcp = "MCP"
    case browser = "浏览器"
    case watcher = "Watcher"
    case status = "状态"
    var id: String { rawValue }
}

struct ProjectSettingsSheet: View {
    @EnvironmentObject private var model: ReviewFlowModel
    @Environment(\.dismiss) private var dismiss
    @State private var page: ProjectSettingsPage = .zotero

    var body: some View {
        VStack(spacing: 0) {
            Picker("设置分类", selection: $page) {
                ForEach(ProjectSettingsPage.allCases) { page in
                    Text(page.rawValue).tag(page)
                }
            }
            .pickerStyle(.segmented)
            .padding([.top, .horizontal], 16)

            Form {
                switch page {
                case .zotero:
                    Section("Zotero Web API") {
                        Toggle("轻量写回使用 Web API", isOn: $model.zoteroWeb.enabled)
                        Picker("Library 类型", selection: $model.zoteroWeb.libraryType) {
                            Text("user").tag("user")
                            Text("group").tag("group")
                        }
                        TextField("User ID / Group ID", text: $model.zoteroWeb.libraryID)
                        SecureField("API Key（随设置保存）", text: $model.zoteroWeb.apiKey)
                            .onChange(of: model.zoteroWeb.apiKey) { _ in
                                model.savePersistedSettings(showLog: false)
                            }
                            .onSubmit {
                                model.savePersistedSettings()
                            }
                        TextField("API Key 环境变量", text: $model.zoteroWeb.apiKeyEnv)
                        Toggle("跳过已成功报告", isOn: $model.zoteroWeb.skipSuccessfulReport)
                    }
                    Section("写回测试") {
                        TextField("同步报告 CSV", text: $model.zoteroWeb.syncReport)
                        Text(model.zoteroSyncStatus)
                            .font(.caption)
                            .foregroundStyle(.secondary)
                        HStack {
                            Button("预演") { model.syncZoteroWebAPI(dryRun: true) }
                            Button("同步") { model.syncZoteroWebAPI(dryRun: false) }
                            Button("打开报告") { model.openURLFromPath(model.zoteroWeb.syncReport) }
                        }
                    }

                case .mcp:
                    Section("本地 MCP") {
                        Toggle("启用本地 MCP", isOn: $model.mcp.localEnabled)
                        Picker("Transport", selection: $model.mcp.localTransport) {
                            Text("sse").tag("sse")
                            Text("streamable-http").tag("streamable-http")
                        }
                        TextField("Host", text: $model.mcp.localHost)
                        TextField("Port", text: $model.mcp.localPort)
                        Button("复制本地 MCP 启动命令") { model.copyLocalMCPCommand() }
                    }
                    Section("远程 MCP") {
                        Toggle("启用远程 MCP", isOn: $model.mcp.remoteEnabled)
                        Picker("Transport", selection: $model.mcp.remoteTransport) {
                            Text("sse").tag("sse")
                            Text("streamable-http").tag("streamable-http")
                        }
                        .onChange(of: model.mcp.remoteTransport) { newValue in
                            model.mcp.remotePublicURL = MCPSettings.normalizedPublicURL(model.mcp.remotePublicURL, transport: newValue)
                        }
                        TextField("Host", text: $model.mcp.remoteHost)
                        TextField("Port", text: $model.mcp.remotePort)
                        TextField("Public URL", text: $model.mcp.remotePublicURL)
                        HStack {
                            Button("复制远程 MCP 启动命令") { model.copyRemoteMCPCommand() }
                            Button("复制 Connector URL") { model.copyRemoteMCPURL() }
                        }
                    }

                case .browser:
                    Section("浏览器会话") {
                        Toggle("复用 ReviewFlow 浏览器会话", isOn: $model.fulltext.browserSessionEnabled)
                        TextField("CDP URL", text: $model.fulltext.browserCdpUrl)
                        TextField("Profile 目录", text: $model.fulltext.browserProfileDir)
                        HStack {
                            Button("启动") { model.startBrowserSession(openLogins: false) }
                            Button("登录页组") { model.startBrowserSession(openLogins: true) }
                            Button("状态") { model.browserSessionStatus() }
                        }
                    }

                case .watcher:
                    Section("自动同步 Watcher") {
                        TextField("Queue 根目录", text: $model.watcher.queueRoot)
                        TextField("目标 Collection", text: $model.watcher.targetCollection)
                        TextField("扫描间隔（秒）", text: $model.watcher.interval)
                        TextField("每轮最多处理", text: $model.watcher.limit)
                        Toggle("自动写回 Zotero", isOn: $model.watcher.autoApplyZotero)
                        Toggle("忽略启动前已有 plan", isOn: $model.watcher.ignoreExisting)
                        Toggle("允许浏览器回退", isOn: $model.watcher.allowBrowserFallback)
                        Toggle("允许缺少目标 Collection", isOn: $model.watcher.allowMissingTargetCollection)
                    }
                    Section("Watcher 操作") {
                        HStack {
                            if model.isWatcherRunning {
                                Button("停止 Watcher", role: .destructive) { model.stopLibraryOpsWatcher() }
                            } else {
                                Button("启动 Watcher") { model.startLibraryOpsWatcher() }
                            }
                            Button("复制 Watcher 启动命令") { model.copyLibraryOpsWatcherCommand() }
                        }
                    }

                case .status:
                    Section("状态") {
                        HStack {
                            Label(model.watcherStatus, systemImage: model.isWatcherRunning ? "checkmark.circle.fill" : "circle")
                                .foregroundStyle(model.isWatcherRunning ? .green : .secondary)
                            Spacer()
                            Button("复制 Watcher 启动命令") { model.copyLibraryOpsWatcherCommand() }
                        }
                        Text("项目目录：\(model.section.projectRoot)")
                            .font(.caption)
                            .foregroundStyle(.secondary)
                        Text("Zotero 写回：\(model.zoteroWeb.enabled ? "Web API" : "本地备用")")
                            .font(.caption)
                            .foregroundStyle(.secondary)
                    }
                }
            }
            .formStyle(.grouped)

            Divider()
            HStack {
                Text("设置会自动保存；API Key 随本机 app 设置保存，不写入 config.yaml。")
                    .font(.caption)
                    .foregroundStyle(.secondary)
                Spacer()
                Button("保存") { model.savePersistedSettings() }
                Button("完成") {
                    model.savePersistedSettings()
                    dismiss()
                }
            }
            .padding(16)
        }
        .onDisappear { model.savePersistedSettings() }
    }
}

struct SectionClassificationView: View {
    @EnvironmentObject private var model: ReviewFlowModel
    @State private var page: ClassificationPage = .promptPack

    var body: some View {
        VStack(alignment: .leading, spacing: 16) {
            FlowStrip()

            Picker("阶段", selection: $page) {
                ForEach(ClassificationPage.allCases) { page in
                    Text(page.rawValue).tag(page)
                }
            }
            .pickerStyle(.segmented)
            .frame(maxWidth: 560)

            switch page {
            case .promptPack:
                PromptPackPane()
            case .aiOutput:
                AIOutputPane()
            case .zotero:
                ZoteroSyncPane()
            case .logs:
                LogPane()
            }
        }
    }
}

enum ClassificationPage: String, CaseIterable, Identifiable {
    case promptPack = "任务包"
    case aiOutput = "AI 输出"
    case zotero = "Zotero"
    case logs = "日志"
    var id: String { rawValue }
}

struct FlowStrip: View {
    var body: some View {
        GroupBox {
            HStack(spacing: 12) {
                FlowItem(title: "输入", subtitle: "大纲 + 文献库", icon: "1.circle")
                Image(systemName: "chevron.right").foregroundStyle(.tertiary)
                FlowItem(title: "GPT Pro", subtitle: "章节分类判断", icon: "sparkles")
                Image(systemName: "chevron.right").foregroundStyle(.tertiary)
                FlowItem(title: "本地", subtitle: "合并 / 校验", icon: "gearshape")
                Image(systemName: "chevron.right").foregroundStyle(.tertiary)
                FlowItem(title: "Zotero", subtitle: "标签 / 笔记", icon: "tag")
            }
            .frame(maxWidth: .infinity, alignment: .leading)
        }
    }
}

struct FlowItem: View {
    let title: String
    let subtitle: String
    let icon: String

    var body: some View {
        Label {
            VStack(alignment: .leading, spacing: 2) {
                Text(title).font(.headline)
                Text(subtitle).font(.caption).foregroundStyle(.secondary)
            }
        } icon: {
            Image(systemName: icon)
                .foregroundStyle(.blue)
        }
    }
}

struct OrderedActionButton: View {
    let order: String
    let title: String
    var isDefault: Bool = false
    let action: () -> Void

    private var label: some View {
        HStack(spacing: 6) {
            Text(order)
                .font(.caption.weight(.semibold))
                .foregroundStyle(.blue)
                .frame(width: 20, height: 20)
                .background((isDefault ? Color.white.opacity(0.95) : Color.blue.opacity(0.12)), in: Circle())
            Text(title)
                .frame(minWidth: 48, alignment: .leading)
        }
        .frame(width: 94, alignment: .center)
    }

    @ViewBuilder
    var body: some View {
        if isDefault {
            Button(action: action) {
                label
            }
            .buttonStyle(.borderedProminent)
            .keyboardShortcut(.return, modifiers: [.command])
        } else {
            Button(action: action) {
                label
            }
            .buttonStyle(.bordered)
        }
    }
}

struct ActionArrow: View {
    var body: some View {
        Image(systemName: "chevron.right")
            .font(.caption)
            .foregroundStyle(.tertiary)
    }
}

struct OperationLine<Content: View>: View {
    let title: String
    let content: () -> Content

    init(title: String, @ViewBuilder content: @escaping () -> Content) {
        self.title = title
        self.content = content
    }

    var body: some View {
        HStack(alignment: .center, spacing: 10) {
            Text(title)
                .font(.caption.weight(.semibold))
                .foregroundStyle(.secondary)
                .frame(width: 52, alignment: .trailing)
            HStack(spacing: 8) {
                content()
            }
            .frame(maxWidth: .infinity, alignment: .leading)
        }
        .frame(minHeight: 30)
    }
}

struct AuxiliaryActions<Content: View>: View {
    let content: () -> Content

    init(@ViewBuilder content: @escaping () -> Content) {
        self.content = content
    }

    var body: some View {
        OperationLine(title: "辅助") {
            content()
        }
    }
}

struct AlternativeActions<Content: View>: View {
    let content: () -> Content

    init(@ViewBuilder content: @escaping () -> Content) {
        self.content = content
    }

    var body: some View {
        OperationLine(title: "备选") {
            content()
        }
    }
}

struct InlineRunIndicator: View {
    let isRunning: Bool

    var body: some View {
        if isRunning {
            HStack(spacing: 6) {
                ProgressView()
                    .controlSize(.small)
                Text("运行中")
                    .font(.caption)
                    .foregroundStyle(.secondary)
            }
            .frame(width: 72, alignment: .leading)
        }
    }
}

struct PromptPackPane: View {
    @EnvironmentObject private var model: ReviewFlowModel

    private var syncedOutDir: Binding<String> {
        Binding(
            get: { model.section.outDir },
            set: { newValue in
                model.section.outDir = newValue
                model.syncSectionOutputPaths()
            }
        )
    }

    var body: some View {
        Form {
            Section("本步输入") {
                PathField(title: "论文大纲", path: $model.section.outlinePath, mode: .openFile(["txt", "md"]))
                PathField(title: "文献库表格", path: $model.section.libraryPath, mode: .openFile(["xlsx", "xls", "csv"]))
                TextField("Excel Sheet，可留空", text: $model.section.sheetName)
                TextField("每批文献数", text: $model.section.batchSize)
                PathField(title: "任务包输出目录", path: syncedOutDir, mode: .directory)
            }
            Section("操作") {
                VStack(alignment: .leading, spacing: 8) {
                    OperationLine(title: "主流程") {
                        OrderedActionButton(order: "1", title: "生成", isDefault: true) { model.makePromptPack() }
                        Spacer()
                        InlineRunIndicator(isRunning: model.isRunning)
                    }
                    AuxiliaryActions {
                        Button("复制说明") { model.copyGPTInstructions() }
                        Button("打开目录") { model.openURLFromPath(model.section.outDir) }
                    }
                }
            }
            Section("生成后文件") {
                FileListView(items: [
                    "upload_to_gpt/STEP06_FULL_UPLOAD_TO_GPT_PRO.md",
                    "upload_to_gpt/STEP06_FULL_UPLOAD_TO_GPT_PRO.zip",
                    "outputs/STEP06_FULL_RESULT.csv",
                    "batches/batch_001_prompt.md ... 备用"
                ])
            }
        }
        .formStyle(.grouped)
        .onChange(of: model.section.outDir) { _ in
            model.syncSectionOutputPaths()
        }
        .onAppear {
            model.syncSectionOutputPaths()
        }
    }
}

struct AIOutputPane: View {
    @EnvironmentObject private var model: ReviewFlowModel

    var body: some View {
        Form {
            Section("GPT Pro 批次结果") {
                PathField(title: "AI 输出目录", path: $model.section.outputsDir, mode: .directory)
                PathField(title: "合并表输出", path: $model.section.mergedTable, mode: .saveFile("csv"))
            }
            Section("操作") {
                VStack(alignment: .leading, spacing: 8) {
                    OperationLine(title: "主流程") {
                        OrderedActionButton(order: "1", title: "扫描") { model.scanAIOutputs() }
                        ActionArrow()
                        OrderedActionButton(order: "2", title: "合并") { model.mergeAIOutputs() }
                        ActionArrow()
                        OrderedActionButton(order: "3", title: "校验") { model.validateAITable() }
                        Spacer()
                        InlineRunIndicator(isRunning: model.isRunning)
                    }
                    AuxiliaryActions {
                        Button("打开目录") { model.openURLFromPath(model.section.outputsDir) }
                    }
                }
            }
            Section("命名要求") {
                Text("单次上传模式：请把 GPT Pro 下载的 STEP06_FULL_RESULT.csv 放入 outputs/。如果单次模式失败，备用分批结果再保存为 batch_001_result.csv、batch_002_result.csv ...。")
                    .foregroundStyle(.secondary)
            }
        }
        .formStyle(.grouped)
    }
}

struct ZoteroSyncPane: View {
    @EnvironmentObject private var model: ReviewFlowModel

    var body: some View {
        Form {
            Section("Zotero Web API 写回（默认）") {
                Text("标签、子笔记和轻量 metadata 默认通过 Zotero Web API 写回。API Key 和 User ID 在项目设置中填写；本地 JS 写回包仍保留为备用。")
                    .font(.callout)
                    .foregroundStyle(.secondary)
                PathField(title: "config.yaml，可选", path: $model.section.configPath, mode: .saveFile("yaml"))
            }
            Section("输入与输出") {
                PathField(title: "AI 分类表", path: $model.section.mergedTable, mode: .openFile(["csv"]))
                PathField(title: "Web API 同步报告 CSV", path: $model.zoteroWeb.syncReport, mode: .saveFile("csv"))
                PathField(title: "本地备用计划 JSON", path: $model.section.zoteroPlan, mode: .saveFile("json"))
                Toggle("跳过已成功报告", isOn: $model.zoteroWeb.skipSuccessfulReport)
            }
            Section("同步状态") {
                Text(model.zoteroSyncStatus)
                    .font(.callout)
                    .foregroundStyle(.secondary)
                HStack {
                    Button("打开报告") { model.openURLFromPath(model.zoteroWeb.syncReport) }
                    Button("打开输出目录") { model.openURLFromPath(URL(fileURLWithPath: model.zoteroWeb.syncReport).deletingLastPathComponent().path) }
                }
            }
            Section("操作") {
                VStack(alignment: .leading, spacing: 8) {
                    OperationLine(title: "主流程") {
                        OrderedActionButton(order: "1", title: "预演") { model.syncZoteroWebAPI(dryRun: true) }
                        ActionArrow()
                        OrderedActionButton(order: "2", title: "同步", isDefault: true) { model.syncZotero(autoApply: true) }
                        Spacer()
                        InlineRunIndicator(isRunning: model.isRunning)
                    }
                    AlternativeActions {
                        Button("备用包") { model.syncZotero(autoApply: false) }
                    }
                    AuxiliaryActions {
                        Button("配置") { model.writeConfig() }
                    }
                }
            }
            Section("本地备用说明") {
                Text("生成本地备用包会创建 zotero_update_plan.json、preview、report 和 *_local_apply.js。只有使用备用自动执行时才需要 Zotero 正在运行和 macOS 辅助功能权限。")
                    .font(.callout)
                    .foregroundStyle(.secondary)
            }
        }
        .formStyle(.grouped)
    }
}
struct LogPane: View {
    @EnvironmentObject private var model: ReviewFlowModel

    var body: some View {
        VStack(alignment: .leading, spacing: 10) {
            HStack {
                Text("运行日志")
                    .font(.headline)
                Spacer()
                Button("清空") { model.clearLog() }
                Button("复制") { NSPasteboard.general.setString(model.commandLog, forType: .string) }
            }
            TextEditor(text: $model.commandLog)
                .font(.system(.callout, design: .monospaced))
                .scrollContentBackground(.hidden)
                .background(Color(nsColor: .textBackgroundColor), in: RoundedRectangle(cornerRadius: 8))
                .overlay(RoundedRectangle(cornerRadius: 8).stroke(Color(nsColor: .separatorColor)))
                .frame(minHeight: 420)
        }
    }
}

struct SectionMaterialsView: View {
    @EnvironmentObject private var model: ReviewFlowModel
    @State private var page: MaterialsPage = .pack

    var body: some View {
        VStack(alignment: .leading, spacing: 16) {
            GroupBox {
                HStack(spacing: 12) {
                    FlowItem(title: "输入", subtitle: "06分类表 + 文献库", icon: "1.circle")
                    Image(systemName: "chevron.right").foregroundStyle(.tertiary)
                    FlowItem(title: "本地", subtitle: "按章节筛选", icon: "shippingbox")
                    Image(systemName: "chevron.right").foregroundStyle(.tertiary)
                    FlowItem(title: "GPT Pro", subtitle: "逐篇素材分析", icon: "sparkles")
                    Image(systemName: "chevron.right").foregroundStyle(.tertiary)
                    FlowItem(title: "下一步", subtitle: "08论点聚类", icon: "text.alignleft")
                }
                .frame(maxWidth: .infinity, alignment: .leading)
            }

            Picker("阶段", selection: $page) {
                ForEach(MaterialsPage.allCases) { page in
                    Text(page.rawValue).tag(page)
                }
            }
            .pickerStyle(.segmented)
            .frame(maxWidth: 560)

            switch page {
            case .pack:
                SectionMaterialPackPane()
            case .aiOutput:
                SectionMaterialOutputPane()
            case .fulltext:
                FulltextBrowserPane()
            case .logs:
                LogPane()
            }
        }
    }
}

enum MaterialsPage: String, CaseIterable, Identifiable {
    case pack = "材料包"
    case aiOutput = "AI 输出"
    case fulltext = "全文下载"
    case logs = "日志"
    var id: String { rawValue }
}

struct SectionMaterialPackPane: View {
    @EnvironmentObject private var model: ReviewFlowModel

    var body: some View {
        Form {
            Section("本步输入") {
                PathField(title: "论文大纲", path: $model.material.outlinePath, mode: .openFile(["txt", "md"]))
                PathField(title: "文献库表格", path: $model.material.libraryPath, mode: .openFile(["xlsx", "xls", "csv"]))
                PathField(title: "06分类表", path: $model.material.classificationTable, mode: .openFile(["csv"]))
                TextField("目标章节号，如 2.1", text: $model.material.targetSection)
                TextField("Excel Sheet，可留空", text: $model.material.sheetName)
                TextField("max_papers", text: $model.material.maxPapers)
                TextField("备用批次大小", text: $model.material.batchSize)
                Toggle("纳入间接相关文献", isOn: $model.material.includeIndirect)
                PathField(title: "材料包输出目录", path: $model.material.outDir, mode: .directory)
            }
            Section("操作") {
                VStack(alignment: .leading, spacing: 8) {
                    OperationLine(title: "主流程") {
                        OrderedActionButton(order: "1", title: "生成", isDefault: true) { model.makeSectionMaterialPack() }
                        Spacer()
                        InlineRunIndicator(isRunning: model.isRunning)
                    }
                    AuxiliaryActions {
                        Button("复制说明") { model.copyStep07GPTInstructions() }
                        Button("打开目录") { model.openURLFromPath(model.material.outDir + "/" + model.material.targetSection) }
                    }
                }
            }
            Section("生成后文件") {
                FileListView(items: [
                    "SECTION_x.x_UPLOAD_TO_GPT_PRO.md",
                    "SECTION_x.x_UPLOAD_TO_GPT_PRO.zip",
                    "outputs/SECTION_x.x_ANALYSIS_RESULT.csv",
                    "SECTION_x.x_selection.csv",
                    "section_materials_index.csv"
                ])
            }
        }
        .formStyle(.grouped)
    }
}

struct SectionMaterialOutputPane: View {
    @EnvironmentObject private var model: ReviewFlowModel

    var body: some View {
        Form {
            Section("GPT Pro 章节分析结果") {
                PathField(title: "AI 输出目录", path: $model.material.outputsDir, mode: .directory)
                PathField(title: "合并分析表", path: $model.material.mergedAnalysis, mode: .saveFile("csv"))
            }
            Section("操作") {
                VStack(alignment: .leading, spacing: 8) {
                    OperationLine(title: "主流程") {
                        OrderedActionButton(order: "1", title: "扫描") { model.scanSectionOutputs() }
                        ActionArrow()
                        OrderedActionButton(order: "2", title: "合并") { model.mergeSectionAnalysis() }
                        ActionArrow()
                        OrderedActionButton(order: "3", title: "校验") { model.validateSectionAnalysis() }
                        Spacer()
                        InlineRunIndicator(isRunning: model.isRunning)
                    }
                    AuxiliaryActions {
                        Button("打开目录") { model.openURLFromPath(model.material.outputsDir) }
                    }
                }
            }
            Section("命名要求") {
                Text("把 GPT Pro 下载的 SECTION_x.x_ANALYSIS_RESULT.csv 放入 outputs/。校验通过后，SECTION_x.x_analysis_merged.csv 将进入 08 段落大纲与论点聚类。")
                    .foregroundStyle(.secondary)
            }
        }
        .formStyle(.grouped)
    }
}

struct FulltextBrowserPane: View {
    @EnvironmentObject private var model: ReviewFlowModel
    private let publishers = ["auto", "springer", "nature", "wiley", "acs", "rsc", "aaas_science", "generic"]

    var body: some View {
        Form {
            Section("全文下载 / 浏览器登录") {
                TextField("DOI", text: $model.fulltext.doi)
                TextField("Title，可留空", text: $model.fulltext.title)
                Picker("Publisher hint", selection: $model.fulltext.publisherHint) {
                    ForEach(publishers, id: \.self) { Text($0).tag($0) }
                }
                TextField("已有 ZoteroKey，可留空", text: $model.fulltext.itemKey)
                TextField("目标 Collection", text: $model.fulltext.targetCollection)
                TextField("目标标签，逗号分隔", text: $model.fulltext.targetTags)
                PathField(title: "Queue 根目录", path: $model.fulltext.queueRoot, mode: .directory)
                PathField(title: "浏览器 profile", path: $model.fulltext.browserProfileDir, mode: .directory)
                PathField(title: "最近生成的 plan", path: $model.fulltext.latestPlan, mode: .openFile(["json"]))
            }
            Section("操作") {
                VStack(alignment: .leading, spacing: 8) {
                    OperationLine(title: "主流程") {
                        OrderedActionButton(order: "1", title: "解析") { model.resolveFulltextDOI() }
                        ActionArrow()
                        OrderedActionButton(order: "2", title: "全文计划", isDefault: true) { model.proposeFulltextPlan() }
                        ActionArrow()
                        OrderedActionButton(order: "3", title: "执行") { model.executeFulltextPlan(autoApply: false) }
                        Spacer()
                        InlineRunIndicator(isRunning: model.isRunning)
                    }
                    AlternativeActions {
                        Button("入库计划") { model.proposeIngestPlan() }
                        Button("挂回") { model.executeFulltextPlan(autoApply: true) }
                    }
                }
            }
            Section("执行结果") {
                Text(model.fulltext.resultSummary)
                    .font(.system(.callout, design: .monospaced))
                    .textSelection(.enabled)
                    .frame(maxWidth: .infinity, alignment: .leading)
            }
            Section("边界") {
                Text("浏览器登录只在本机执行，使用 REVIEWFLOW_BROWSER_PROFILE_DIR 保存 session。GUI 执行计划时不会阻塞等待登录；如果 report 显示 login_required，请先打开浏览器完成机构登录，再点击执行计划。")
                    .foregroundStyle(.secondary)
            }
        }
        .formStyle(.grouped)
    }
}

struct InspectorPanel: View {
    let step: WorkflowStep

    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 16) {
                Text("检查器")
                    .font(.title2.weight(.semibold))
                GroupBox("本步分工") {
                    VStack(alignment: .leading, spacing: 10) {
                        InspectorRow(label: "AI", value: step.aiRole)
                        InspectorRow(label: "本地", value: step.localRole)
                        InspectorRow(label: "人工", value: step.humanRole)
                    }
                }
                GroupBox("输入文件") {
                    FileListView(items: step.inputs)
                }
                GroupBox("输出文件") {
                    FileListView(items: step.outputs)
                }
                GroupBox("下一步提示") {
                    Text(nextStepHint(for: step.id))
                        .foregroundStyle(.secondary)
                        .frame(maxWidth: .infinity, alignment: .leading)
                }
            }
            .padding(18)
        }
        .background(.bar)
    }

    private func nextStepHint(for id: String) -> String {
        if id == "06" {
            return "确认 step06_ai_classification_merged.csv 和 Zotero 标签同步完成后，进入 07 章节材料包生成。"
        }
        if id == "07" {
            return "校验 SECTION_x.x_analysis_merged.csv 后，进入 08 段落大纲与论点聚类。"
        }
        return "每一步结束时请保留输出文件，并在下一步作为输入加载。"
    }
}

struct InspectorRow: View {
    let label: String
    let value: String

    var body: some View {
        VStack(alignment: .leading, spacing: 4) {
            Text(label)
                .font(.caption.weight(.semibold))
                .foregroundStyle(.secondary)
            Text(value)
                .font(.callout)
                .fixedSize(horizontal: false, vertical: true)
        }
        .frame(maxWidth: .infinity, alignment: .leading)
    }
}

struct FileListView: View {
    let items: [String]

    var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            ForEach(items, id: \.self) { item in
                Label(item, systemImage: "doc.text")
                    .foregroundStyle(.secondary)
                    .frame(maxWidth: .infinity, alignment: .leading)
            }
        }
        .padding(.vertical, 2)
    }
}

struct PathField: View {
    let title: String
    @Binding var path: String
    let mode: PathPickerMode

    var body: some View {
        HStack {
            Text(title)
                .frame(width: 148, alignment: .leading)
            TextField(title, text: $path)
                .textFieldStyle(.roundedBorder)
            Button("选择…") {
                switch mode {
                case .openFile(let extensions):
                    if let url = NativeFilePicker.openFile(extensions: extensions) { path = url.path }
                case .directory:
                    if let url = NativeFilePicker.openDirectory() { path = url.path }
                case .saveFile(let ext):
                    if let url = NativeFilePicker.saveFile(defaultExtension: ext) { path = url.path }
                }
            }
        }
    }
}

enum PathPickerMode {
    case openFile([String])
    case directory
    case saveFile(String)
}

enum NativeFilePicker {
    static func openFile(extensions: [String]) -> URL? {
        let panel = NSOpenPanel()
        panel.canChooseFiles = true
        panel.canChooseDirectories = false
        panel.allowsMultipleSelection = false
        if !extensions.isEmpty {
            let types = extensions.compactMap { UTType(filenameExtension: $0) }
            if !types.isEmpty { panel.allowedContentTypes = types }
        }
        return panel.runModal() == .OK ? panel.url : nil
    }

    static func openDirectory() -> URL? {
        let panel = NSOpenPanel()
        panel.canChooseFiles = false
        panel.canChooseDirectories = true
        panel.allowsMultipleSelection = false
        return panel.runModal() == .OK ? panel.url : nil
    }

    static func saveFile(defaultExtension: String) -> URL? {
        let panel = NSSavePanel()
        panel.canCreateDirectories = true
        if let type = UTType(filenameExtension: defaultExtension) {
            panel.allowedContentTypes = [type]
        }
        return panel.runModal() == .OK ? panel.url : nil
    }
}
