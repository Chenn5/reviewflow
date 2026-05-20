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
        guard let url = iconURL(),
              let image = NSImage(contentsOf: url) else {
            return
        }

        NSApplication.shared.applicationIconImage = image
    }

    private static func iconURL() -> URL? {
        if let url = Bundle.main.url(forResource: "ReviewFlowAppIcon", withExtension: "icns") {
            return url
        }
        if let resourceURL = Bundle.main.resourceURL {
            let direct = resourceURL.appendingPathComponent("ReviewFlowAppIcon.icns")
            if FileManager.default.fileExists(atPath: direct.path) { return direct }
            let bundled = resourceURL
                .appendingPathComponent("ReviewFlowMac_ReviewFlowMac.bundle")
                .appendingPathComponent("ReviewFlowAppIcon.icns")
            if FileManager.default.fileExists(atPath: bundled.path) { return bundled }
        }
        let rootBundle = Bundle.main.bundleURL
            .appendingPathComponent("ReviewFlowMac_ReviewFlowMac.bundle")
            .appendingPathComponent("ReviewFlowAppIcon.icns")
        if FileManager.default.fileExists(atPath: rootBundle.path) { return rootBundle }
        return nil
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
            model.stopMCPServices()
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
            AppAlignedPage {
                StepHeader(step: step)
                if step.id == "06" {
                    SectionClassificationView()
                } else if step.id == "07" {
                    SectionMaterialsView()
                } else if step.id == "07I" {
                    IntroductionDraftingView()
                } else if step.id == "07C" {
                    ConclusionOutlookDraftingView()
                } else if step.id == "10" {
                    FactCheckPolishView()
                } else if step.id == "11" {
                    FigurePlanningView()
                } else {
                    StepOverviewView(step: step)
                }
            }
            .padding(24)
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
            ToolbarRemoteProjectSyncButton(onSettings: { showProjectSettings = true })
            ToolbarMCPButton(kind: .local)
            ToolbarMCPButton(kind: .remote)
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

struct ToolbarRemoteProjectSyncButton: View {
    @EnvironmentObject private var model: ReviewFlowModel
    @State private var showPopover = false
    let onSettings: () -> Void

    var body: some View {
        Button {
            showPopover.toggle()
        } label: {
            Image(systemName: "arrow.triangle.2.circlepath")
                .font(.system(size: 20, weight: .semibold))
                .foregroundStyle(model.isProjectSyncRunning ? .orange : .blue)
                .symbolRenderingMode(.hierarchical)
                .frame(width: 34, height: 34)
                .contentShape(Rectangle())
        }
        .buttonStyle(.borderless)
        .help("远程项目同步：\(model.projectSync.remoteAlias) -> \(model.projectSync.localProjectDir.isEmpty ? model.section.projectRoot : model.projectSync.localProjectDir)")
        .popover(isPresented: $showPopover, arrowEdge: .bottom) {
            VStack(alignment: .leading, spacing: 12) {
                HStack {
                    Label("远程项目同步", systemImage: "arrow.down.doc")
                        .font(.headline)
                    Spacer()
                    Button("设置") {
                        showPopover = false
                        onSettings()
                    }
                }
                SyncMiniField(title: "SSH 别名", text: $model.projectSync.remoteAlias)
                SyncMiniField(title: "远程目录", text: $model.projectSync.remoteProjectDir)
                HStack(spacing: 8) {
                    Text("本机目录")
                        .frame(width: 70, alignment: .leading)
                    TextField("", text: $model.projectSync.localProjectDir)
                        .textFieldStyle(.roundedBorder)
                    Button("选择") { model.chooseProjectSyncLocalDirectory() }
                }
                Toggle("镜像删除目标多余文件", isOn: $model.projectSync.mirrorDelete)
                Text(model.projectSync.lastStatus)
                    .font(.caption)
                    .foregroundStyle(.secondary)
                    .lineLimit(2)
                HStack {
                    Button(model.isProjectSyncRunning ? "运行中..." : "拉取") {
                        showPopover = false
                        model.runRemoteProjectSyncInApp(direction: .pull)
                    }
                    .buttonStyle(.borderedProminent)
                    .disabled(model.isProjectSyncRunning)
                    Button("推送") {
                        showPopover = false
                        model.runRemoteProjectSyncInApp(direction: .push)
                    }
                    .disabled(model.isProjectSyncRunning)
                    Menu("Terminal") {
                        Button("Terminal 拉取") {
                            showPopover = false
                            model.openRemoteProjectSyncInTerminal(direction: .pull)
                        }
                        Button("Terminal 推送") {
                            showPopover = false
                            model.openRemoteProjectSyncInTerminal(direction: .push)
                        }
                    }
                    Menu("复制命令") {
                        Button("复制拉取命令") { model.copyRemoteProjectSyncCommand(direction: .pull) }
                        Button("复制推送命令") { model.copyRemoteProjectSyncCommand(direction: .push) }
                    }
                }
                HStack {
                    Label("拉取：远程到本机", systemImage: "arrow.down")
                    Label("推送：本机到远程", systemImage: "arrow.up")
                }
                .font(.caption)
                .foregroundStyle(.secondary)
            }
            .padding(16)
            .frame(width: 520)
        }
    }
}

struct SyncMiniField: View {
    let title: String
    @Binding var text: String

    var body: some View {
        HStack(spacing: 8) {
            Text(title)
                .frame(width: 70, alignment: .leading)
            TextField("", text: $text)
                .textFieldStyle(.roundedBorder)
        }
    }
}

enum ToolbarMCPKind {
    case local
    case remote
}

struct ToolbarMCPButton: View {
    @EnvironmentObject private var model: ReviewFlowModel
    let kind: ToolbarMCPKind

    private var isRemote: Bool { kind == .remote }
    private var isRunning: Bool { isRemote ? model.mcp.remoteEnabled : model.mcp.localEnabled }
    private var status: String { isRemote ? model.remoteMCPStatus : model.localMCPStatus }
    private var title: String { isRemote ? "远程 MCP" : "本地 MCP" }
    private var icon: String { isRemote ? "network" : "personalhotspot" }
    private var endpoint: String {
        if isRemote {
            return "\(model.mcp.remoteTransport) · \(model.mcp.remoteHost):\(model.mcp.remotePort)"
        }
        return "\(model.mcp.localTransport) · \(model.mcp.localHost):\(model.mcp.localPort)"
    }

    var body: some View {
        ToolbarIconButton(
            systemName: icon,
            isActive: isRunning,
            help: "\(title)：\(status) · \(endpoint)"
        ) {
            if isRemote {
                model.toggleRemoteMCPService()
            } else {
                model.toggleLocalMCPService()
            }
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
    case sync = "同步"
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

            ScrollView {
                AppAlignedPage {
                switch page {
                case .zotero:
                    AppPanel("Zotero Web API") {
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
                    AppPanel("写回测试") {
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

                case .sync:
                    AppPanel("远程项目同步") {
                        TextField("SSH 别名", text: $model.projectSync.remoteAlias)
                        TextField("远程写作目录", text: $model.projectSync.remoteProjectDir)
                        PathField(title: "本机写作目录", path: $model.projectSync.localProjectDir, mode: .directory)
                        Toggle("镜像删除目标多余文件", isOn: $model.projectSync.mirrorDelete)
                        Text(model.projectSync.lastStatus)
                            .font(.caption)
                            .foregroundStyle(.secondary)
                        HStack {
                            Button("使用当前项目目录") { model.useProjectRootForSyncLocalDirectory() }
                            Button(model.isProjectSyncRunning ? "运行中..." : "拉取") { model.runRemoteProjectSyncInApp(direction: .pull) }
                                .buttonStyle(.borderedProminent)
                                .disabled(model.isProjectSyncRunning)
                            Button("推送") { model.runRemoteProjectSyncInApp(direction: .push) }
                                .disabled(model.isProjectSyncRunning)
                            Menu("复制命令") {
                                Button("复制拉取命令") { model.copyRemoteProjectSyncCommand(direction: .pull) }
                                Button("复制推送命令") { model.copyRemoteProjectSyncCommand(direction: .push) }
                            }
                            Menu("Terminal") {
                                Button("Terminal 拉取") { model.openRemoteProjectSyncInTerminal(direction: .pull) }
                                Button("Terminal 推送") { model.openRemoteProjectSyncInTerminal(direction: .push) }
                            }
                        }
                    }
                    AppPanel("同步排除项") {
                        Text(".env.local, .venv, .git, __pycache__, .DS_Store, .pytest_cache, node_modules")
                            .font(.system(.callout, design: .monospaced))
                            .foregroundStyle(.secondary)
                            .textSelection(.enabled)
                    }

                case .mcp:
                    AppPanel("本地 MCP") {
                        HStack {
                            Label(model.localMCPStatus, systemImage: model.mcp.localEnabled ? "checkmark.circle.fill" : "circle")
                                .foregroundStyle(model.mcp.localEnabled ? .green : .secondary)
                            Spacer()
                            Button(model.mcp.localEnabled ? "停止本地 MCP" : "启动本地 MCP") {
                                model.toggleLocalMCPService()
                            }
                        }
                        Picker("Transport", selection: $model.mcp.localTransport) {
                            Text("sse").tag("sse")
                            Text("streamable-http").tag("streamable-http")
                        }
                        TextField("Host", text: $model.mcp.localHost)
                        TextField("Port", text: $model.mcp.localPort)
                        Button("复制本地 MCP 启动命令") { model.copyLocalMCPCommand() }
                    }
                    AppPanel("远程 MCP") {
                        HStack {
                            Label(model.remoteMCPStatus, systemImage: model.mcp.remoteEnabled ? "checkmark.circle.fill" : "circle")
                                .foregroundStyle(model.mcp.remoteEnabled ? .green : .secondary)
                            Spacer()
                            Button(model.mcp.remoteEnabled ? "停止远程 MCP" : "启动远程 MCP") {
                                model.toggleRemoteMCPService()
                            }
                        }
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
                        Toggle("SSH 反向隧道", isOn: $model.mcp.remoteSSHTunnelEnabled)
                        HStack {
                            Label(model.remoteSSHTunnelStatus, systemImage: model.remoteSSHTunnelStatus == "运行中" ? "arrow.left.arrow.right.circle.fill" : "arrow.left.arrow.right.circle")
                                .foregroundStyle(model.remoteSSHTunnelStatus == "运行中" ? .green : .secondary)
                            Spacer()
                        }
                        TextField("SSH 别名", text: $model.mcp.remoteSSHTunnelHost)
                        HStack {
                            TextField("VPS 绑定 Host", text: $model.mcp.remoteSSHTunnelBindHost)
                            TextField("VPS 绑定 Port", text: $model.mcp.remoteSSHTunnelBindPort)
                        }
                        HStack {
                            Button("复制远程 MCP 启动命令") { model.copyRemoteMCPCommand() }
                            Button("复制 Connector URL") { model.copyRemoteMCPURL() }
                        }
                    }

                case .browser:
                    AppPanel("浏览器会话") {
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
                    AppPanel("自动同步 Watcher") {
                        TextField("Queue 根目录", text: $model.watcher.queueRoot)
                        TextField("目标 Collection", text: $model.watcher.targetCollection)
                        TextField("扫描间隔（秒）", text: $model.watcher.interval)
                        TextField("每轮最多处理", text: $model.watcher.limit)
                        Toggle("自动写回 Zotero", isOn: $model.watcher.autoApplyZotero)
                        Toggle("忽略启动前已有 plan", isOn: $model.watcher.ignoreExisting)
                        Toggle("允许浏览器回退", isOn: $model.watcher.allowBrowserFallback)
                        Toggle("允许缺少目标 Collection", isOn: $model.watcher.allowMissingTargetCollection)
                    }
                    AppPanel("Watcher 操作") {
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
                    AppPanel("状态") {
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
                .padding(16)
            }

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
        .frame(width: 122, alignment: .center)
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

private enum AppLayout {
    static let contentWidth: CGFloat = 1120
    static let fieldLabelWidth: CGFloat = 148
}

struct AppAlignedPage<Content: View>: View {
    let content: () -> Content

    init(@ViewBuilder content: @escaping () -> Content) {
        self.content = content
    }

    var body: some View {
        VStack(alignment: .leading, spacing: 18) {
            content()
        }
        .frame(maxWidth: AppLayout.contentWidth, alignment: .leading)
        .frame(maxWidth: .infinity, alignment: .leading)
    }
}

struct AppPanel<Content: View>: View {
    let title: String
    let content: () -> Content

    init(_ title: String, @ViewBuilder content: @escaping () -> Content) {
        self.title = title
        self.content = content
    }

    var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            Text(title)
                .font(.headline)
                .frame(maxWidth: .infinity, alignment: .leading)
            GroupBox {
                VStack(alignment: .leading, spacing: 10) {
                    content()
                }
                .frame(maxWidth: .infinity, alignment: .leading)
            }
            .frame(maxWidth: .infinity, alignment: .leading)
        }
        .frame(maxWidth: AppLayout.contentWidth, alignment: .leading)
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
        AppAlignedPage {
            AppPanel("本步输入") {
                PathField(title: "论文大纲", path: $model.section.outlinePath, mode: .openFile(["txt", "md"]))
                PathField(title: "文献库表格", path: $model.section.libraryPath, mode: .openFile(["xlsx", "xls", "csv"]))
                TextField("Excel Sheet，可留空", text: $model.section.sheetName)
                TextField("每批文献数", text: $model.section.batchSize)
                PathField(title: "任务包输出目录", path: syncedOutDir, mode: .directory)
            }
            AppPanel("操作") {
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
            AppPanel("生成后文件") {
                FileListView(items: [
                    "upload_to_gpt/STEP06_FULL_UPLOAD_TO_GPT_PRO.md",
                    "upload_to_gpt/STEP06_FULL_UPLOAD_TO_GPT_PRO.zip",
                    "outputs/STEP06_FULL_RESULT.csv",
                    "batches/batch_001_prompt.md ... 备用"
                ])
            }
        }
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
        AppAlignedPage {
            AppPanel("GPT Pro 批次结果") {
                PathField(title: "AI 输出目录", path: $model.section.outputsDir, mode: .directory)
                PathField(title: "合并表输出", path: $model.section.mergedTable, mode: .saveFile("csv"))
            }
            AppPanel("操作") {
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
            AppPanel("命名要求") {
                Text("单次上传模式：请把 GPT Pro 下载的 STEP06_FULL_RESULT.csv 放入 outputs/。如果单次模式失败，备用分批结果再保存为 batch_001_result.csv、batch_002_result.csv ...。")
                    .foregroundStyle(.secondary)
                    .frame(maxWidth: .infinity, alignment: .leading)
            }
        }
    }
}

struct ZoteroSyncPane: View {
    @EnvironmentObject private var model: ReviewFlowModel

    var body: some View {
        AppAlignedPage {
            AppPanel("Zotero Web API 写回（默认）") {
                Text("标签、子笔记和轻量 metadata 默认通过 Zotero Web API 写回。API Key 和 User ID 在项目设置中填写；本地 JS 写回包仍保留为备用。")
                    .font(.callout)
                    .foregroundStyle(.secondary)
                    .frame(maxWidth: .infinity, alignment: .leading)
                PathField(title: "config.yaml，可选", path: $model.section.configPath, mode: .saveFile("yaml"))
            }
            AppPanel("输入与输出") {
                PathField(title: "AI 分类表", path: $model.section.mergedTable, mode: .openFile(["csv"]))
                PathField(title: "Web API 同步报告 CSV", path: $model.zoteroWeb.syncReport, mode: .saveFile("csv"))
                PathField(title: "本地备用计划 JSON", path: $model.section.zoteroPlan, mode: .saveFile("json"))
                Toggle("跳过已成功报告", isOn: $model.zoteroWeb.skipSuccessfulReport)
            }
            AppPanel("同步状态") {
                Text(model.zoteroSyncStatus)
                    .font(.callout)
                    .foregroundStyle(.secondary)
                    .frame(maxWidth: .infinity, alignment: .leading)
                HStack {
                    Button("打开报告") { model.openURLFromPath(model.zoteroWeb.syncReport) }
                    Button("打开输出目录") { model.openURLFromPath(URL(fileURLWithPath: model.zoteroWeb.syncReport).deletingLastPathComponent().path) }
                }
            }
            AppPanel("操作") {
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
            AppPanel("本地备用说明") {
                Text("生成本地备用包会创建 zotero_update_plan.json、preview、report 和 *_local_apply.js。只有使用备用自动执行时才需要 Zotero 正在运行和 macOS 辅助功能权限。")
                    .font(.callout)
                    .foregroundStyle(.secondary)
                    .frame(maxWidth: .infinity, alignment: .leading)
            }
        }
    }
}
struct LogPane: View {
    @EnvironmentObject private var model: ReviewFlowModel

    var body: some View {
        AppAlignedPage {
            AppPanel("运行日志") {
                HStack {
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
                    .frame(maxWidth: .infinity, alignment: .leading)
            }
        }
    }
}

struct SectionMaterialsView: View {
    @EnvironmentObject private var model: ReviewFlowModel
    @State private var page: MaterialsPage = .stage4

    var body: some View {
        VStack(alignment: .leading, spacing: 16) {
            GroupBox {
                HStack(spacing: 12) {
                    FlowItem(title: "输入", subtitle: "06分类表 + Zotero库", icon: "1.circle")
                    Image(systemName: "chevron.right").foregroundStyle(.tertiary)
                    FlowItem(title: "工作区", subtitle: "section workspace", icon: "square.stack.3d.up")
                    Image(systemName: "chevron.right").foregroundStyle(.tertiary)
                    FlowItem(title: "AI + MCP", subtitle: "读文献 · 写回工作区", icon: "sparkles")
                    Image(systemName: "chevron.right").foregroundStyle(.tertiary)
                    FlowItem(title: "审计", subtitle: "outputs/audit/Zotero写回", icon: "checklist")
                }
                .frame(maxWidth: .infinity, alignment: .leading)
            }

            Picker("阶段", selection: $page) {
                ForEach(MaterialsPage.allCases) { page in
                    Text(page.rawValue).tag(page)
                }
            }
            .pickerStyle(.segmented)
            .frame(maxWidth: 780)

            switch page {
            case .stage4:
                Stage4WorkspacePane()
            case .prompts:
                Stage4PromptsPane()
            case .review:
                Stage4ReviewPane()
            case .logs:
                LogPane()
            }
        }
    }
}

enum MaterialsPage: String, CaseIterable, Identifiable {
    case stage4 = "选择章节/生成工作区"
    case prompts = "线上/本地协作主线"
    case review = "本节进度/审查"
    case logs = "日志"
    var id: String { rawValue }
}

struct Stage4WorkspacePane: View {
    @EnvironmentObject private var model: ReviewFlowModel

    var body: some View {
        AppAlignedPage {
            AppPanel("当前 section 输入") {
                TextField("当前写作章节号，如 2.1", text: $model.material.targetSection)
                TextField("写作语言", text: $model.material.stage4Language)
                Toggle("纳入间接相关文献", isOn: $model.material.includeIndirect)
                PathField(title: "论文大纲", path: $model.material.outlinePath, mode: .openFile(["txt", "md"]))
                PathField(title: "文献库表格", path: $model.material.libraryPath, mode: .openFile(["xlsx", "xls", "csv"]))
                PathField(title: "06分类表", path: $model.material.classificationTable, mode: .openFile(["csv"]))
                TextField("综述题目，可留空", text: $model.material.stage4Topic)
                TextField("Excel Sheet，可留空", text: $model.material.sheetName)
                TextField("本节 seed 文献上限", text: $model.material.maxPapers)
                TextField("每段建议最少文献", text: $model.material.stage4MinParagraphRefs)
                TextField("MCP profile", text: $model.material.stage4MCPProfile)
                TextField("补充文献目标 Collection", text: $model.material.stage4TargetCollection)
                PathField(title: "章节初稿根目录", path: $model.material.stage4OutDir, mode: .directory)
            }
            AppPanel("操作") {
                VStack(alignment: .leading, spacing: 8) {
                    OperationLine(title: "准备") {
                        OrderedActionButton(order: "0", title: "同步 Zotero 文献库表格") { model.syncStage4LibraryFromZotero() }
                        ActionArrow()
                        OrderedActionButton(order: "1", title: "生成当前章节", isDefault: true) { model.makeStage4Workspace() }
                        Spacer()
                        InlineRunIndicator(isRunning: model.isRunning)
                    }
                    AlternativeActions {
                        Button("生成全部章节") { model.makeStage4Workspace(allSections: true) }
                        Button("刷新本节") { model.refreshStage4Progress() }
                        Button("刷新整篇") { model.refreshStage4Index() }
                        Button("打开工作区") { model.openURLFromPath(model.stage4WorkspaceDir()) }
                        Button("打开整篇进度表") { model.openURLFromPath(model.stage4RootDir() + "/stage4_sections_index.csv") }
                    }
                }
            }
            AppPanel("本节完成后核心文件") {
                FileListView(items: [
                    "02_ai_prompts/SECTION_x.x_AI_MASTER_PROMPT.md",
                    "03_outputs/07_section_literature_analysis.md",
                    "03_outputs/08_paragraph_outline.md",
                    "03_outputs/09_section_draft.md",
                    "05_audit/evidence_gap_register.csv",
                    "05_audit/supplement_candidate_register.csv",
                    "05_audit/online_todo_register.csv",
                    "05_audit/LOCAL_AI_TODO.md",
                    "07_online_roundtrip/*.zip",
                    "06_zotero_writeback/zotero_stage4_writeback_plan.jsonl",
                    "stage4_sections_index.csv"
                ])
            }
        }
    }
}

struct IntroductionDraftingView: View {
    @EnvironmentObject private var model: ReviewFlowModel

    var body: some View {
        AppAlignedPage {
            AppPanel("引言工作区") {
                DerivedPathRow(title: "引言工作区目录", path: model.stage4IntroductionWorkspaceDir()) {
                    model.openURLFromPath(model.stage4IntroductionWorkspaceDir())
                }
                Text("引言在底层仍是 Stage4 07-09 特殊 section，但本页只显示引言流程。普通正文 section 请回到 `07-09. 章节初稿写作 section_drafting`。")
                    .foregroundStyle(.secondary)
                    .frame(maxWidth: .infinity, alignment: .leading)
                PathField(title: "论文大纲", path: $model.material.outlinePath, mode: .openFile(["txt", "md"]))
                PathField(title: "文献库表格", path: $model.material.libraryPath, mode: .openFile(["xlsx", "xls", "csv"]))
                TextField("综述题目，可留空", text: $model.material.stage4Topic)
                TextField("写作语言", text: $model.material.stage4Language)
                TextField("每段建议最少文献", text: $model.material.stage4MinParagraphRefs)
                TextField("引言 Scopus 检索式，可留空", text: $model.material.stage4IntroQuery)
                TextField("引言顶刊综述上限", text: $model.material.stage4IntroMaxReviews)
                TextField("补充文献目标 Collection", text: $model.material.stage4TargetCollection)
                PathField(title: "章节初稿根目录", path: $model.material.stage4OutDir, mode: .directory)
            }

            AppPanel("准备") {
                VStack(alignment: .leading, spacing: 8) {
                    OperationLine(title: "本地") {
                        OrderedActionButton(order: "0", title: "同步 Zotero 文献库表格") { model.syncStage4LibraryFromZotero() }
                        ActionArrow()
                        OrderedActionButton(order: "1I", title: "生成引言工作区", isDefault: true) { model.makeStage4IntroductionWorkspace() }
                        Spacer()
                        InlineRunIndicator(isRunning: model.isRunning)
                    }
                    Text("文献库表格建议先同步一次；引言工作区固定使用 section `1`。")
                        .foregroundStyle(.secondary)
                        .frame(maxWidth: .infinity, alignment: .leading)
                }
            }

            AppPanel("AI 检索与范文选择") {
                VStack(alignment: .leading, spacing: 8) {
                    AuxiliaryActions {
                        Button("复制引言综述入队提示词") { model.copyStage4IntroductionPrompt(marker: "INTRO_REVIEW_QUEUE_MCP_PROMPT") }
                        Button("复制引言范文重选提示词") { model.copyStage4IntroductionExemplarReselectPrompt() }
                        Button("打开 review 文献库") { model.openURLFromPath(model.stage4IntroductionWorkspaceDir() + "/01_inputs/INTRO_review_library.csv") }
                        Button("打开范文选择文件") { model.openURLFromPath(model.stage4IntroductionWorkspaceDir() + "/01_inputs/INTRO_EXEMPLAR_SELECTION.json") }
                    }
                    Text("`复制引言综述入队提示词` 会让 AI 重新生成检索式并重新检索；`复制引言范文重选提示词` 只从已有 `INTRO_review_library.*` 中重挑两篇，不重新检索、不新建 Zotero 同步队列。")
                        .font(.callout)
                        .foregroundStyle(.secondary)
                        .frame(maxWidth: .infinity, alignment: .leading)
                }
            }

            AppPanel("材料准备与线上包") {
                VStack(alignment: .leading, spacing: 8) {
                    HStack {
                        Text("线上包 phase")
                            .frame(width: AppLayout.fieldLabelWidth, alignment: .leading)
                        TextField("AB", text: $model.material.stage4OnlinePhase)
                            .textFieldStyle(.roundedBorder)
                            .frame(width: 120)
                    }
                    OperationLine(title: "线上") {
                        OrderedActionButton(order: "2I", title: "准备引言材料", isDefault: true) { model.prepareStage4IntroductionInputs() }
                        ActionArrow()
                        OrderedActionButton(order: "2", title: "线上输入包") { model.makeStage4IntroductionOnlinePack() }
                        ActionArrow()
                        OrderedActionButton(order: "5", title: "合并输出包") { model.chooseAndMergeStage4IntroductionOnlineOutput() }
                        ActionArrow()
                        OrderedActionButton(order: "6", title: "刷新本节") { model.refreshStage4IntroductionProgress() }
                    }
                    OperationLine(title: "本地") {
                        OrderedActionButton(order: "8", title: "复制本地MCP闭环") { model.copyStage4IntroductionPrompt(marker: "LOCAL_EVIDENCE_RESOLVER_PROMPT", preferredRoute: "local_mcp") }
                        ActionArrow()
                        OrderedActionButton(order: "9", title: "复制本地MCP C提示") { model.copyStage4IntroductionPrompt(marker: "09_PARAGRAPH_WRITING_PROMPT_TEMPLATE", preferredRoute: "local_mcp") }
                        ActionArrow()
                        OrderedActionButton(order: "10", title: "刷新全局") { model.refreshStage4IntroductionProgressAndIndex() }
                    }
                    AuxiliaryActions {
                        Button("复制线上往返提示词") { model.copyStage4IntroductionPrompt(marker: "ONLINE_ROUNDTRIP_PROMPT") }
                        Button("打开线上往返目录") { model.openURLFromPath(model.stage4IntroductionWorkspaceDir() + "/07_online_roundtrip") }
                        Button("打开引言分批文献上下文") { model.openURLFromPath(model.stage4IntroductionWorkspaceDir() + "/01_inputs/INTRO_combined_library.md") }
                        Button("打开引言范文目录") { model.openURLFromPath(model.stage4IntroductionWorkspaceDir() + "/01_inputs/INTRO_exemplar_introductions") }
                        Button("查看线上待处理") { model.openURLFromPath(model.stage4IntroductionWorkspaceDir() + "/05_audit/online_todo_register.csv") }
                        Button("打开本地待办") { model.openURLFromPath(model.stage4IntroductionWorkspaceDir() + "/05_audit/LOCAL_AI_TODO.md") }
                        Button("打开 outputs") { model.openURLFromPath(model.stage4IntroductionWorkspaceDir() + "/03_outputs") }
                        Button("打开 audit") { model.openURLFromPath(model.stage4IntroductionWorkspaceDir() + "/05_audit") }
                        Button("打开 Zotero写回") { model.openURLFromPath(model.stage4IntroductionWorkspaceDir() + "/06_zotero_writeback") }
                    }
                    Text("推荐顺序：先让 AI 入队综述或只重选范文；watcher 同步后点 `2I, 准备引言材料`；再点 `2, 线上输入包`；合并输出后按 `8/9` 走本地 MCP 证据闭环和 C 写作。")
                        .foregroundStyle(.secondary)
                        .frame(maxWidth: .infinity, alignment: .leading)
                }
            }

            AppPanel("引言核心文件") {
                FileListView(items: [
                    "01_inputs/INTRO_review_library.csv",
                    "01_inputs/INTRO_EXEMPLAR_SELECTION.json",
                    "01_inputs/INTRO_combined_library.md",
                    "01_inputs/INTRO_combined_library_part_*.md",
                    "01_inputs/INTRO_exemplar_introductions/*.md",
                    "01_inputs/INTRO_merged_body_sections.md",
                    "02_ai_prompts/SECTION_1_INTRO_REVIEW_QUEUE_MCP_PROMPT.md",
                    "02_ai_prompts/SECTION_1_INTRO_EXEMPLAR_RESELECT_MCP_PROMPT.md",
                    "07_online_roundtrip/*.zip",
                    "03_outputs/07_section_literature_analysis.md",
                    "03_outputs/08_paragraph_outline.md"
                ])
            }
        }
        .onAppear {
            model.ensureIntroductionSectionSelected()
        }
    }
}

struct ConclusionOutlookDraftingView: View {
    @EnvironmentObject private var model: ReviewFlowModel

    var body: some View {
        AppAlignedPage {
            AppPanel("结论与展望工作区") {
                DerivedPathRow(title: "结论与展望工作区目录", path: model.stage4ConclusionWorkspaceDir()) {
                    model.openURLFromPath(model.stage4ConclusionWorkspaceDir())
                }
                Text("结论与展望在底层仍是 Stage4 07-09 特殊 section。它不重新筛文献，而是基于已完成正文、Step10 精修/事实核查稿和范文结论结构做收束写作。")
                    .foregroundStyle(.secondary)
                    .frame(maxWidth: .infinity, alignment: .leading)
                PathField(title: "论文大纲", path: $model.material.outlinePath, mode: .openFile(["txt", "md"]))
                TextField("综述题目，可留空", text: $model.material.stage4Topic)
                TextField("写作语言", text: $model.material.stage4Language)
                TextField("正文溯源最低引用数", text: $model.material.stage4MinParagraphRefs)
                PathField(title: "范文结论目录", path: $model.material.stage4ConclusionExemplarDir, mode: .directory)
                PathField(title: "章节初稿根目录", path: $model.material.stage4OutDir, mode: .directory)
            }

            AppPanel("准备") {
                VStack(alignment: .leading, spacing: 8) {
                    OperationLine(title: "本地") {
                        OrderedActionButton(order: "1C", title: "生成结论工作区", isDefault: true) { model.makeStage4ConclusionWorkspace() }
                        ActionArrow()
                        OrderedActionButton(order: "2C", title: "准备结论材料") { model.prepareStage4ConclusionInputs() }
                        Spacer()
                        InlineRunIndicator(isRunning: model.isRunning)
                    }
                    Text("准备材料会优先合并各正文 section 的 Step10 精修稿，其次事实核查稿，最后才使用 Stage4 初稿；范文目录可留空，但会生成本地 TODO。")
                        .foregroundStyle(.secondary)
                        .frame(maxWidth: .infinity, alignment: .leading)
                    AuxiliaryActions {
                        Button("复制结论范文选择提示词") { model.copyStage4ConclusionPrompt(marker: "CONCLUSION_REVIEW_QUEUE_MCP_PROMPT") }
                        Button("复制结论范文重选提示词") { model.copyStage4ConclusionExemplarReselectPrompt() }
                        Button("打开 review 文献库") { model.openURLFromPath(model.stage4ConclusionWorkspaceDir() + "/01_inputs/CONCLUSION_review_library.csv") }
                        Button("打开范文选择文件") { model.openURLFromPath(model.stage4ConclusionWorkspaceDir() + "/01_inputs/CONCLUSION_EXEMPLAR_SELECTION.json") }
                    }
                    Text("`复制结论范文选择提示词` 会让本地 AI 只从现有 Zotero 综述文献中收集候选、选择两篇范文来源，并尽量直接准备/校验范文结论材料；`复制结论范文重选提示词` 只从已有 `CONCLUSION_review_library.*` 中重挑两篇，不重新检索、不新增 Zotero 条目。")
                        .foregroundStyle(.secondary)
                        .frame(maxWidth: .infinity, alignment: .leading)
                }
            }

            AppPanel("线上包与本地闭环") {
                VStack(alignment: .leading, spacing: 8) {
                    HStack {
                        Text("线上包 phase")
                            .frame(width: AppLayout.fieldLabelWidth, alignment: .leading)
                        TextField("AB", text: $model.material.stage4OnlinePhase)
                            .textFieldStyle(.roundedBorder)
                            .frame(width: 120)
                    }
                    OperationLine(title: "线上") {
                        OrderedActionButton(order: "3C", title: "线上输入包", isDefault: true) { model.makeStage4ConclusionOnlinePack() }
                        ActionArrow()
                        OrderedActionButton(order: "5", title: "合并输出包") { model.chooseAndMergeStage4ConclusionOnlineOutput() }
                        ActionArrow()
                        OrderedActionButton(order: "6", title: "刷新本节") { model.refreshStage4ConclusionProgress() }
                    }
                    OperationLine(title: "本地") {
                        OrderedActionButton(order: "8", title: "复制正文溯源闭环") { model.copyStage4ConclusionPrompt(marker: "LOCAL_EVIDENCE_RESOLVER_PROMPT", preferredRoute: "local_mcp") }
                        ActionArrow()
                        OrderedActionButton(order: "9", title: "复制结论C提示") { model.copyStage4ConclusionPrompt(marker: "09_PARAGRAPH_WRITING_PROMPT_TEMPLATE", preferredRoute: "local_mcp") }
                        ActionArrow()
                        OrderedActionButton(order: "10", title: "刷新全局") { model.refreshStage4ConclusionProgressAndIndex() }
                    }
                    AuxiliaryActions {
                        Button("复制线上往返提示词") { model.copyStage4ConclusionPrompt(marker: "ONLINE_ROUNDTRIP_PROMPT") }
                        Button("打开线上往返目录") { model.openURLFromPath(model.stage4ConclusionWorkspaceDir() + "/07_online_roundtrip") }
                        Button("打开合并正文") { model.openURLFromPath(model.stage4ConclusionWorkspaceDir() + "/01_inputs/CONCLUSION_merged_body_sections.md") }
                        Button("打开结论 review 文献库") { model.openURLFromPath(model.stage4ConclusionWorkspaceDir() + "/01_inputs/CONCLUSION_review_library.csv") }
                        Button("打开范文目录") { model.openURLFromPath(model.stage4ConclusionWorkspaceDir() + "/01_inputs/CONCLUSION_exemplar_conclusions") }
                        Button("打开本地待办") { model.openURLFromPath(model.stage4ConclusionWorkspaceDir() + "/05_audit/LOCAL_AI_TODO.md") }
                        Button("打开 outputs") { model.openURLFromPath(model.stage4ConclusionWorkspaceDir() + "/03_outputs") }
                        Button("打开 audit") { model.openURLFromPath(model.stage4ConclusionWorkspaceDir() + "/05_audit") }
                    }
                    Text("推荐顺序：先生成工作区，再用本地 AI 的结论范文选择提示词完成选文、准备和范文 QA；若本地 AI 不可用再点准备结论材料。随后生成线上输入包，线上完成 A/B 结构分析和模块化大纲；合并后本地 Step 8 做正文溯源矩阵，Step 9 再写正式结论与展望段落。")
                        .foregroundStyle(.secondary)
                        .frame(maxWidth: .infinity, alignment: .leading)
                }
            }

            AppPanel("结论核心文件") {
                FileListView(items: [
                    "01_inputs/CONCLUSION_merged_body_sections.md",
                    "01_inputs/CONCLUSION_body_source_index.csv",
                    "01_inputs/CONCLUSION_review_library.csv",
                    "01_inputs/CONCLUSION_EXEMPLAR_SELECTION.json",
                    "01_inputs/CONCLUSION_exemplar_conclusions/*.md",
                    "02_ai_prompts/SECTION_conclusion_CONCLUSION_REVIEW_QUEUE_MCP_PROMPT.md",
                    "02_ai_prompts/SECTION_conclusion_LOCAL_EVIDENCE_RESOLVER_PROMPT.md",
                    "02_ai_prompts/SECTION_conclusion_09_PARAGRAPH_WRITING_PROMPT_TEMPLATE.md",
                    "07_online_roundtrip/*.zip",
                    "03_outputs/07_section_literature_analysis.md",
                    "03_outputs/08_paragraph_outline.md",
                    "03_outputs/09_section_draft.md"
                ])
            }
        }
        .onAppear {
            model.ensureConclusionSectionSelected()
        }
    }
}

struct Stage4PromptsPane: View {
    @EnvironmentObject private var model: ReviewFlowModel

    var body: some View {
        AppAlignedPage {
            AppPanel("当前章节工作区") {
                DerivedPathRow(title: "工作区目录", path: model.stage4WorkspaceDir()) {
                    model.openURLFromPath(model.stage4WorkspaceDir())
                }
                Text("默认主线：线上 AI 用输入包完成 A 文献分析、B 段落大纲和 C0 待办；本地合并输出包后，由本地 AI 通过远程 MCP / 本地 MCP / 本地目录三选一处理全文、补文献入 Zotero、[ONLINE_SUPP] 归一化和 C 最终逐段写作。")
                    .foregroundStyle(.secondary)
                    .frame(maxWidth: .infinity, alignment: .leading)
            }
            AppPanel("主线：线上/本地 AI 协作") {
                VStack(alignment: .leading, spacing: 8) {
                    HStack {
                        Text("线上包 phase")
                            .frame(width: AppLayout.fieldLabelWidth, alignment: .leading)
                        TextField("AB", text: $model.material.stage4OnlinePhase)
                            .textFieldStyle(.roundedBorder)
                            .frame(width: 120)
                    }
                    OperationLine(title: "主线") {
                        OrderedActionButton(order: "2", title: "线上输入包", isDefault: true) { model.makeStage4OnlinePack() }
                        ActionArrow()
                        OrderedActionButton(order: "5", title: "合并输出包") { model.chooseAndMergeStage4OnlineOutput() }
                        ActionArrow()
                        OrderedActionButton(order: "6", title: "刷新本节") { model.refreshStage4Progress() }
                        ActionArrow()
                        OrderedActionButton(order: "8", title: "复制本地MCP闭环") { model.copyStage4Prompt(marker: "LOCAL_EVIDENCE_RESOLVER_PROMPT", preferredRoute: "local_mcp") }
                        ActionArrow()
                        OrderedActionButton(order: "9", title: "复制本地MCP C提示") { model.copyStage4Prompt(marker: "09_PARAGRAPH_WRITING_PROMPT_TEMPLATE", preferredRoute: "local_mcp") }
                        ActionArrow()
                        OrderedActionButton(order: "10", title: "刷新全局") { model.refreshStage4ProgressAndIndex() }
                    }
                    AuxiliaryActions {
                        Button("复制线上往返提示词") { model.copyStage4Prompt(marker: "ONLINE_ROUNDTRIP_PROMPT") }
                        Button("打开线上往返目录") { model.openURLFromPath(model.stage4WorkspaceDir() + "/07_online_roundtrip") }
                        Button("查看线上待处理") { model.openURLFromPath(model.stage4WorkspaceDir() + "/05_audit/online_todo_register.csv") }
                        Button("打开本地待办") { model.openURLFromPath(model.stage4WorkspaceDir() + "/05_audit/LOCAL_AI_TODO.md") }
                    }
                    Text("推荐 phase=AB：线上 AI 主要完成 A 文献分析、B 段落大纲和 C0 待办；本地 AI/MCP 再补全文、同步 Zotero、归一化 [ONLINE_SUPP] 并完成 C 最终逐段写作。")
                        .foregroundStyle(.secondary)
                        .frame(maxWidth: .infinity, alignment: .leading)
                    Text("按钮作用：2/5/6/10 会实际生成、合并或刷新文件；主线 8/9 会复制 local_mcp 固定路线提示词，需要先启动本地 MCP 并交给本地 AI 执行。远程 MCP / 本地目录请用下方辅助按钮显式选择。")
                        .font(.callout)
                        .foregroundStyle(.secondary)
                        .frame(maxWidth: .infinity, alignment: .leading)
                }
            }
            AppPanel("辅助：章节写作 11 步说明") {
                DisclosureGroup("展开查看完整流程") {
                    FileListView(items: [
                        "Step 1：生成当前章节工作区",
                        "Step 2：生成线上输入包，phase = AB",
                        "Step 3：上传给线上 AI",
                        "Step 4：线上 AI 返回输出包",
                        "Step 5：合并线上输出包",
                        "Step 6：刷新本节进度",
                        "Step 7：查看线上待本地处理、本地AI待办、证据缺口、全文请求",
                        "Step 8：本地 AI 通过远程 MCP / 本地 MCP / 本地目录三选一执行证据闭环：处理 [ONLINE_SUPP]、补文献入 Zotero、下载/读取全文、补标签和 AI章节分类记录、归一化引用编号",
                        "Step 9：本地 AI 完成 C 逐段初稿",
                        "Step 10：刷新本节进度和整篇进度表",
                        "Step 11：人工审查事实引用、unresolved evidence gap、全文请求、线上补文献同步/拒绝状态和段落论点整合"
                    ])
                }
                .frame(maxWidth: .infinity, alignment: .leading)
            }
            AppPanel("辅助：本地 MCP / 本地目录 / 单步提示词") {
                VStack(alignment: .leading, spacing: 8) {
                    OperationLine(title: "备选") {
                        OrderedActionButton(order: "1", title: "总控") { model.copyStage4MasterPrompt() }
                        ActionArrow()
                        OrderedActionButton(order: "2", title: "A 文献分析") { model.copyStage4Prompt(marker: "07_SECTION_ANALYSIS_PROMPT") }
                        ActionArrow()
                        OrderedActionButton(order: "3", title: "B 段落大纲") { model.copyStage4Prompt(marker: "08_PARAGRAPH_OUTLINE_PROMPT") }
                        ActionArrow()
                        OrderedActionButton(order: "4", title: "C 逐段初稿") { model.copyStage4Prompt(marker: "09_PARAGRAPH_WRITING_PROMPT_TEMPLATE") }
                    }
                    AuxiliaryActions {
                        Button("复制本地MCP主线") { model.copyStage4Prompt(marker: "LOCAL_MCP_EXECUTION_PROMPT") }
                        Button("复制本地目录主线") { model.copyStage4Prompt(marker: "LOCAL_DIRECTORY_EXECUTION_PROMPT") }
                        Button("复制协作Skill") { model.copyStage4Prompt(marker: "STAGE4_COLLABORATION_SKILL") }
                    }
                    Text("本地 MCP 路线仍用 stage4_* 白名单工具；本地目录路线只能改真实 workspace 白名单文件，并用 stage4-progress 刷新。")
                        .foregroundStyle(.secondary)
                        .frame(maxWidth: .infinity, alignment: .leading)
                }
            }
            AppPanel("辅助：工作区文件") {
                AuxiliaryActions {
                    Button("打开 prompts") { model.openURLFromPath(model.stage4WorkspaceDir() + "/02_ai_prompts") }
                    Button("打开 outputs") { model.openURLFromPath(model.stage4WorkspaceDir() + "/03_outputs") }
                    Button("打开 audit") { model.openURLFromPath(model.stage4WorkspaceDir() + "/05_audit") }
                    Button("打开 Zotero写回") { model.openURLFromPath(model.stage4WorkspaceDir() + "/06_zotero_writeback") }
                    Button("打开进度面板") { model.openURLFromPath(model.stage4WorkspaceDir() + "/00_overview/STAGE4_PROGRESS.md") }
                }
            }
        }
    }
}

struct Stage4ReviewPane: View {
    @EnvironmentObject private var model: ReviewFlowModel

    var body: some View {
        AppAlignedPage {
            AppPanel("本节进度") {
                Text("本页直接显示 evidence_closure_todo_register.csv。Step 8 的本地 AI、人工补 PDF/同步文献、watcher 自动同步三条路径都在这张表里核销；核销后刷新即可更新状态。")
                    .foregroundStyle(.secondary)
                    .frame(maxWidth: .infinity, alignment: .leading)
                HStack {
                    Button("刷新本节进度") { model.refreshStage4Progress() }
                    Button("打开 Dashboard") { model.openURLFromPath(model.stage4WorkspaceDir() + "/00_overview/STAGE4_DASHBOARD.md") }
                    Button("打开 Progress") { model.openURLFromPath(model.stage4WorkspaceDir() + "/00_overview/STAGE4_PROGRESS.md") }
                    Button("打开整篇进度表") { model.openURLFromPath(model.stage4RootDir() + "/stage4_sections_index.csv") }
                }
                Text(model.stage4DashboardStatus)
                    .font(.system(.callout, design: .monospaced))
                    .textSelection(.enabled)
                    .padding(10)
                    .frame(maxWidth: .infinity, alignment: .leading)
                    .background(.blue.opacity(0.08), in: RoundedRectangle(cornerRadius: 8))
                Text(model.stage4QueueStatus)
                    .font(.system(.callout, design: .monospaced))
                    .textSelection(.enabled)
                    .foregroundStyle(.secondary)
                    .frame(maxWidth: .infinity, alignment: .leading)
            }
            AppPanel("证据闭环待办") {
                Stage4TodoBoard()
            }
            AppPanel("本节核心输出") {
                AuxiliaryActions {
                    Button("本节文献清单") {
                        model.openURLFromPath(model.stage4WorkspaceDir() + "/01_inputs/SECTION_" + model.material.targetSection + "_selection.csv")
                    }
                    Button("A 文献分析") { model.openURLFromPath(model.stage4WorkspaceDir() + "/03_outputs/07_section_literature_analysis.md") }
                    Button("B 段落大纲") { model.openURLFromPath(model.stage4WorkspaceDir() + "/03_outputs/08_paragraph_outline.md") }
                    Button("C 章节初稿") { model.openURLFromPath(model.stage4WorkspaceDir() + "/03_outputs/09_section_draft.md") }
                    Button("完成报告") { model.openURLFromPath(model.stage4WorkspaceDir() + "/03_outputs/09_section_completion_report.md") }
                }
            }
            AppPanel("审计与 Zotero 闭环") {
                AuxiliaryActions {
                    Button("证据缺口") { model.openURLFromPath(model.stage4WorkspaceDir() + "/05_audit/evidence_gap_register.csv") }
                    Button("补文献记录") { model.openURLFromPath(model.stage4WorkspaceDir() + "/05_audit/supplement_candidate_register.csv") }
                    Button("全文请求记录") { model.openURLFromPath(model.stage4WorkspaceDir() + "/05_audit/fulltext_request_register.csv") }
                    Button("线上待本地处理") { model.openURLFromPath(model.stage4WorkspaceDir() + "/05_audit/online_todo_register.csv") }
                    Button("本地AI待办") { model.openURLFromPath(model.stage4WorkspaceDir() + "/05_audit/LOCAL_AI_TODO.md") }
                    Button("Zotero 写回计划") { model.openURLFromPath(model.stage4WorkspaceDir() + "/06_zotero_writeback/zotero_stage4_writeback_plan.jsonl") }
                }
            }
            AppPanel("人工审查重点") {
                FileListView(items: [
                    "具体事实是否都使用正式 [REXXX]，且没有遗留 [SUPP:DOI] / [ONLINE_SUPP]",
                    "是否还有 unresolved evidence gap",
                    "是否还有全文请求没处理",
                    "线上补文献是否都已同步或拒绝",
                    "段落是否是论点整合，而不是文献堆砌"
                ])
            }
        }
        .onAppear {
            model.loadStage4QueueStatus()
        }
    }
}

struct Stage4TodoBoard: View {
    @EnvironmentObject private var model: ReviewFlowModel

    var body: some View {
        let hasOpenTodos = model.stage4EvidenceTodos.contains { $0.isOpen }
        VStack(alignment: .leading, spacing: 10) {
            HStack(alignment: .center) {
                Label(model.stage4EvidenceClosureStatus, systemImage: hasOpenTodos ? "exclamationmark.triangle" : "checkmark.seal")
                    .foregroundStyle(hasOpenTodos ? .orange : .green)
                    .font(.callout.weight(.medium))
                Spacer()
                Button {
                    model.refreshStage4Progress()
                } label: {
                    Label("刷新", systemImage: "arrow.clockwise")
                }
            }
            HStack(alignment: .center, spacing: 12) {
                Toggle("只看未完成", isOn: $model.stage4ShowOpenTodosOnly)
                    .toggleStyle(.checkbox)
                Text("显示 \(model.stage4EvidenceTodos.count) 条")
                    .font(.caption)
                    .foregroundStyle(.secondary)
                Spacer()
                Button {
                    model.openURLFromPath(model.stage4WorkspaceDir() + "/05_audit/evidence_closure_todo_register.csv")
                } label: {
                    Label("打开CSV", systemImage: "tablecells")
                }
                .buttonStyle(.bordered)
            }
            if model.stage4EvidenceTodos.isEmpty {
                Text(model.stage4ShowOpenTodosOnly ? "当前没有未完成证据闭环待办。若刚合并线上包，请先点刷新本节进度。" : "当前没有解析出的证据闭环待办。若刚合并线上包，请先点刷新本节进度。")
                    .foregroundStyle(.secondary)
                    .frame(maxWidth: .infinity, alignment: .leading)
            } else {
                VStack(alignment: .leading, spacing: 0) {
                    ForEach(model.stage4EvidenceTodos) { todo in
                        Stage4TodoRow(todo: todo)
                        if todo.id != model.stage4EvidenceTodos.last?.id {
                            Divider()
                        }
                    }
                }
                .background(.quaternary.opacity(0.35), in: RoundedRectangle(cornerRadius: 8))
            }
        }
        .frame(maxWidth: .infinity, alignment: .leading)
    }
}

struct Stage4TodoRow: View {
    @EnvironmentObject private var model: ReviewFlowModel
    let todo: Stage4EvidenceTodo

    var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            HStack(alignment: .top, spacing: 10) {
                Label(todo.kind.rawValue, systemImage: icon)
                    .font(.caption.weight(.semibold))
                    .foregroundStyle(todo.isBlocking ? .orange : .secondary)
                    .frame(width: 86, alignment: .leading)
                VStack(alignment: .leading, spacing: 4) {
                    Text(todo.title)
                        .font(.callout.weight(.medium))
                        .lineLimit(2)
                    HStack(spacing: 8) {
                        if !todo.paragraphID.isEmpty {
                            Text(todo.paragraphID)
                        }
                        if !todo.refOrDoi.isEmpty {
                            Text(todo.refOrDoi)
                        }
                        if !todo.status.isEmpty {
                            Text(todo.status)
                        }
                    }
                    .font(.caption)
                    .foregroundStyle(.secondary)
                    Text(todo.actionHint)
                        .font(.caption)
                        .foregroundStyle(.secondary)
                }
                Spacer()
                HStack(spacing: 6) {
                    if todo.isOpen && todo.canAttachPDF {
                        Button {
                            model.chooseManualPDFForStage4Todo(todo)
                        } label: {
                            Label("补PDF", systemImage: "paperclip")
                        }
                    }
                    if todo.isOpen && todo.canManualSync {
                        Button {
                            model.markSupplementSyncedForStage4Todo(todo)
                        } label: {
                            Label("同步文献", systemImage: "checkmark.rectangle.stack")
                        }
                    }
                    Button {
                        model.copyStage4TodoForAI(todo)
                    } label: {
                        Label("给AI", systemImage: "sparkles")
                    }
                    Button {
                        model.openStage4TodoSource(todo)
                    } label: {
                        Label("记录", systemImage: "tablecells")
                    }
                }
                .labelStyle(.iconOnly)
                .buttonStyle(.bordered)
            }
            if !todo.detail.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty {
                Text(todo.detail)
                    .font(.caption)
                    .foregroundStyle(.secondary)
                    .lineLimit(2)
                    .padding(.leading, 96)
            }
        }
        .padding(.vertical, 9)
        .padding(.horizontal, 10)
    }

    private var icon: String {
        switch todo.kind {
        case .fulltext: return "doc.text.magnifyingglass"
        case .supplement: return "plus.rectangle.on.folder"
        case .onlineTodo: return "arrow.down.doc"
        case .evidenceGap: return "exclamationmark.bubble"
        case .zoteroWriteback: return "tray.and.arrow.down"
        }
    }
}

struct FigurePlanningView: View {
    @EnvironmentObject private var model: ReviewFlowModel

    var body: some View {
        AppAlignedPage {
            AppPanel("Step 11 配图工作区") {
                DerivedPathRow(title: "配图工作区", path: model.figureWorkspaceDir()) {
                    model.openURLFromPath(model.figureWorkspaceDir())
                }
                PathField(title: "自定义工作区", path: $model.figures.workspace, mode: .directory)
                PathField(title: "论文全文", path: $model.figures.manuscriptPath, mode: .openFile(["md", "txt"]))
                PathField(title: "配图范文", path: $model.figures.figureExamplesPath, mode: .openFile(["md", "txt"]))
                PathField(title: "原始范文 PDF 或材料目录，可选", path: $model.figures.exampleMaterialsPath, mode: .fileOrDirectory(["pdf", "md", "txt", "png", "jpg", "jpeg", "tif", "tiff"]))
                PathField(title: "RE / 文献映射", path: $model.figures.referenceMapPath, mode: .openFile(["csv", "md", "txt"]))
                TextField("论文标题，可留空", text: $model.figures.manuscriptTitle)
                TextField("目标期刊/风格", text: $model.figures.targetJournal)
                TextField("图表要求简述", text: $model.figures.figureRequirements)
                OperationLine(title: "配图") {
                    OrderedActionButton(order: "1", title: "生成工作区", isDefault: true) { model.makeFigureWorkspace() }
                    ActionArrow()
                    OrderedActionButton(order: "2", title: "复制一站式范文整理提示") { model.copyFigurePrompt(kind: "example") }
                    ActionArrow()
                    OrderedActionButton(order: "3", title: "复制策略提示") { model.copyFigurePrompt(kind: "strategy") }
                    ActionArrow()
                    OrderedActionButton(order: "4", title: "复制路线图提示") { model.copyFigurePrompt(kind: "roadmap") }
                    ActionArrow()
                    OrderedActionButton(order: "5", title: "复制溯源版权提示") { model.copyFigurePrompt(kind: "source") }
                    ActionArrow()
                    OrderedActionButton(order: "6", title: "合并输出包") { model.chooseAndMergeFigureOutput() }
                    ActionArrow()
                    OrderedActionButton(order: "7", title: "刷新进度") { model.refreshFigureProgress() }
                }
                AuxiliaryActions {
                    Button("打开 prompts") { model.openURLFromPath(model.figureWorkspaceDir() + "/02_ai_prompts") }
                    Button("打开范文包") { model.openURLFromPath(model.figureWorkspaceDir() + "/01_inputs/figure_examples.md") }
                    Button("打开范文材料") { model.openURLFromPath(model.figureWorkspaceDir() + "/01_inputs/example_review_materials") }
                    Button("打开输出模板") { model.openURLFromPath(model.figureWorkspaceDir() + "/07_roundtrip/OUTPUT_PACKAGE_TEMPLATE") }
                    Button("打开策略报告") { model.openURLFromPath(model.figureWorkspaceDir() + "/03_outputs/figure_strategy_report.md") }
                    Button("打开路线图") { model.openURLFromPath(model.figureWorkspaceDir() + "/03_outputs/figure_execution_roadmap.md") }
                    Button("打开配图清单") { model.openURLFromPath(model.figureWorkspaceDir() + "/05_audit/figure_inventory.csv") }
                    Button("打开版权清单") { model.openURLFromPath(model.figureWorkspaceDir() + "/05_audit/permission_register.csv") }
                    Button("打开图注") { model.openURLFromPath(model.figureWorkspaceDir() + "/03_outputs/figure_captions.md") }
                }
                Text(model.figureStatus)
                    .font(.system(.callout, design: .monospaced))
                    .textSelection(.enabled)
                    .padding(10)
                    .frame(maxWidth: .infinity, alignment: .leading)
                    .background(.blue.opacity(0.08), in: RoundedRectangle(cornerRadius: 8))
                Text("配图步骤不会自动确认图片来源或版权。AI 只负责生成策略和清单；每张引用/改编图都必须回到原始论文核对，并保存授权凭证。")
                    .foregroundStyle(.secondary)
                    .frame(maxWidth: .infinity, alignment: .leading)
            }
            AppPanel("输出文件") {
                FileListView(items: [
                    "11_figures/01_inputs/figure_examples.md",
                    "11_figures/01_inputs/example_review_materials/",
                    "11_figures/01_inputs/example_review_materials/EXAMPLE_MATERIALS_INDEX.md",
                    "11_figures/02_ai_prompts/FIGURE_EXAMPLE_DIGEST_PROMPT.md",
                    "11_figures/02_ai_prompts/FIGURE_STRATEGY_ANALYSIS_PROMPT.md",
                    "11_figures/02_ai_prompts/FIGURE_EXECUTION_ROADMAP_PROMPT.md",
                    "11_figures/02_ai_prompts/FIGURE_SOURCE_TRACE_AND_PERMISSION_PROMPT.md",
                    "11_figures/03_outputs/figure_strategy_report.md",
                    "11_figures/03_outputs/figure_execution_roadmap.md",
                    "11_figures/03_outputs/figure_captions.md",
                    "11_figures/05_audit/figure_inventory.csv",
                    "11_figures/05_audit/source_image_register.csv",
                    "11_figures/05_audit/permission_register.csv",
                    "11_figures/source_images/",
                    "11_figures/draft_layouts/",
                    "11_figures/permissions/"
                ])
            }
        }
        .onAppear { model.loadFigureStatus() }
    }
}

struct FactCheckPolishView: View {
    @EnvironmentObject private var model: ReviewFlowModel

    var body: some View {
        AppAlignedPage {
            AppPanel("全文语言与逻辑精修") {
                DerivedPathRow(title: "Stage4 sections", path: model.stage4SectionsRootDir()) {
                    model.openURLFromPath(model.stage4SectionsRootDir())
                }
                DerivedPathRow(title: "语言逻辑工作区", path: model.manuscriptLanguageWorkspaceDir()) {
                    model.openURLFromPath(model.manuscriptLanguageWorkspaceDir())
                }
                TextField("稿件标题，可留空", text: $model.stage5.manuscriptTitle)
                PathField(title: "自定义语言工作区，可留空", path: $model.stage5.manuscriptLanguageWorkspace, mode: .directory)
                TextField("目标期刊/风格标签", text: $model.stage5.targetJournal)
                PathField(title: "范文/风格样例，可留空", path: $model.stage5.styleExamplesPath, mode: .openFile(["md", "txt"]))
                OperationLine(title: "全文") {
                    OrderedActionButton(order: "1", title: "生成全文工作区", isDefault: true) { model.makeManuscriptLanguageWorkspace() }
                    ActionArrow()
                    OrderedActionButton(order: "2", title: "复制精修提示") { model.copyManuscriptLanguagePrompt() }
                    ActionArrow()
                    OrderedActionButton(order: "3", title: "线上精修包") { model.makeManuscriptLanguageOnlinePack() }
                    ActionArrow()
                    OrderedActionButton(order: "4", title: "合并返回包") { model.chooseAndMergeManuscriptLanguageOutput() }
                    ActionArrow()
                    OrderedActionButton(order: "5", title: "刷新进度") { model.refreshManuscriptLanguageProgress() }
                }
                AuxiliaryActions {
                    Button("打开合并稿") { model.openURLFromPath(model.manuscriptLanguageWorkspaceDir() + "/01_inputs/merged_manuscript_raw.md") }
                    Button("打开精修稿") { model.openURLFromPath(model.manuscriptLanguageWorkspaceDir() + "/03_outputs/manuscript_language_polished.md") }
                    Button("打开 change log") { model.openURLFromPath(model.manuscriptLanguageWorkspaceDir() + "/05_audit/language_logic_change_log.csv") }
                    Button("打开 risk register") { model.openURLFromPath(model.manuscriptLanguageWorkspaceDir() + "/05_audit/meaning_change_risk_register.csv") }
                    Button("打开线上往返目录") { model.openURLFromPath(model.manuscriptLanguageWorkspaceDir() + "/07_online_roundtrip") }
                }
                Text(model.manuscriptLanguageStatus)
                    .font(.system(.callout, design: .monospaced))
                    .textSelection(.enabled)
                    .padding(10)
                    .frame(maxWidth: .infinity, alignment: .leading)
                    .background(.blue.opacity(0.08), in: RoundedRectangle(cornerRadius: 8))
                Text("这一步只做英文语言和逻辑精修：段落流、论证链、重复/矛盾、句子通顺、术语一致和学术表达自然度；不做正式事实核查，不新增事实。")
                    .foregroundStyle(.secondary)
                    .frame(maxWidth: .infinity, alignment: .leading)
            }
            AppPanel("全文事实核查") {
                DerivedPathRow(title: "语言逻辑工作区", path: model.manuscriptLanguageWorkspaceDir()) {
                    model.openURLFromPath(model.manuscriptLanguageWorkspaceDir())
                }
                DerivedPathRow(title: "事实核查工作区", path: model.manuscriptFactcheckWorkspaceDir()) {
                    model.openURLFromPath(model.manuscriptFactcheckWorkspaceDir())
                }
                PathField(title: "自定义核查工作区，可留空", path: $model.stage5.manuscriptFactcheckWorkspace, mode: .directory)
                OperationLine(title: "核查") {
                    OrderedActionButton(order: "1", title: "生成核查工作区", isDefault: true) { model.makeManuscriptFactcheckWorkspace() }
                    ActionArrow()
                    OrderedActionButton(order: "2", title: "复制核查提示") { model.copyManuscriptFactcheckPrompt() }
                    ActionArrow()
                    OrderedActionButton(order: "3", title: "合并核查包") { model.chooseAndMergeManuscriptFactcheckOutput() }
                    ActionArrow()
                    OrderedActionButton(order: "4", title: "刷新进度") { model.refreshManuscriptFactcheckProgress() }
                }
                AuxiliaryActions {
                    Button("打开 polished 输入") { model.openURLFromPath(model.manuscriptFactcheckWorkspaceDir() + "/01_inputs/manuscript_language_polished.md") }
                    Button("打开 sentence inventory") { model.openURLFromPath(model.manuscriptFactcheckWorkspaceDir() + "/01_inputs/sentence_inventory.csv") }
                    Button("打开 evidence audit") { model.openURLFromPath(model.manuscriptFactcheckWorkspaceDir() + "/03_outputs/sentence_evidence_audit.csv") }
                    Button("打开事实核查稿") { model.openURLFromPath(model.manuscriptFactcheckWorkspaceDir() + "/03_outputs/manuscript_factchecked.md") }
                }
                Text(model.manuscriptFactcheckStatus)
                    .font(.system(.callout, design: .monospaced))
                    .textSelection(.enabled)
                    .padding(10)
                    .frame(maxWidth: .infinity, alignment: .leading)
                    .background(.blue.opacity(0.08), in: RoundedRectangle(cornerRadius: 8))
                Text("事实核查只基于 manuscript_language_polished.md 执行；meaning_change_risk_register.csv 会作为高优先级线索。它只修事实边界，不再做风格重写。")
                    .foregroundStyle(.secondary)
                    .frame(maxWidth: .infinity, alignment: .leading)
            }
            AppPanel("输出文件") {
                FileListView(items: [
                    "stage5_manuscript_language_logic/01_inputs/merged_manuscript_raw.md",
                    "stage5_manuscript_language_logic/03_outputs/manuscript_language_polished.md",
                    "stage5_manuscript_language_logic/05_audit/meaning_change_risk_register.csv",
                    "stage5_manuscript_factcheck/01_inputs/sentence_inventory.csv",
                    "stage5_manuscript_factcheck/03_outputs/sentence_evidence_audit.csv",
                    "stage5_manuscript_factcheck/03_outputs/manuscript_factchecked.md",
                    "stage5_manuscript_factcheck/05_audit/claim_issue_register.csv",
                    "stage5_manuscript_factcheck/05_audit/fulltext_followup_register.csv"
                ])
            }
        }
        .onAppear {
            model.loadManuscriptLanguageStatus()
            model.loadManuscriptFactcheckStatus()
        }
    }
}

struct SectionMaterialPackPane: View {
    @EnvironmentObject private var model: ReviewFlowModel

    var body: some View {
        AppAlignedPage {
            AppPanel("本步输入") {
                PathField(title: "论文大纲", path: $model.material.outlinePath, mode: .openFile(["txt", "md"]))
                PathField(title: "文献库表格", path: $model.material.libraryPath, mode: .openFile(["xlsx", "xls", "csv"]))
                PathField(title: "06分类表", path: $model.material.classificationTable, mode: .openFile(["csv"]))
                TextField("当前写作章节号，如 2.1", text: $model.material.targetSection)
                TextField("Excel Sheet，可留空", text: $model.material.sheetName)
                TextField("max_papers", text: $model.material.maxPapers)
                TextField("备用批次大小", text: $model.material.batchSize)
                Toggle("纳入间接相关文献", isOn: $model.material.includeIndirect)
                PathField(title: "材料包输出目录", path: $model.material.outDir, mode: .directory)
            }
            AppPanel("操作") {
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
            AppPanel("生成后文件") {
                FileListView(items: [
                    "SECTION_x.x_UPLOAD_TO_GPT_PRO.md",
                    "SECTION_x.x_UPLOAD_TO_GPT_PRO.zip",
                    "outputs/SECTION_x.x_ANALYSIS_RESULT.csv",
                    "SECTION_x.x_selection.csv",
                    "section_materials_index.csv"
                ])
            }
        }
    }
}

struct SectionMaterialOutputPane: View {
    @EnvironmentObject private var model: ReviewFlowModel

    var body: some View {
        AppAlignedPage {
            AppPanel("GPT Pro 章节分析结果") {
                PathField(title: "AI 输出目录", path: $model.material.outputsDir, mode: .directory)
                PathField(title: "合并分析表", path: $model.material.mergedAnalysis, mode: .saveFile("csv"))
            }
            AppPanel("操作") {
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
            AppPanel("命名要求") {
                Text("把 GPT Pro 下载的 SECTION_x.x_ANALYSIS_RESULT.csv 放入 outputs/。校验通过后，SECTION_x.x_analysis_merged.csv 将进入 08 段落大纲与论点聚类。")
                    .foregroundStyle(.secondary)
                    .frame(maxWidth: .infinity, alignment: .leading)
            }
        }
    }
}

struct FulltextBrowserPane: View {
    @EnvironmentObject private var model: ReviewFlowModel
    private let publishers = ["auto", "springer", "nature", "wiley", "acs", "rsc", "aaas_science", "generic"]

    var body: some View {
        AppAlignedPage {
            AppPanel("全文下载 / 浏览器登录") {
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
            AppPanel("操作") {
                VStack(alignment: .leading, spacing: 8) {
                    OperationLine(title: "主流程") {
                        OrderedActionButton(order: "1", title: "解析") { model.resolveFulltextDOI() }
                        ActionArrow()
                        OrderedActionButton(order: "2", title: "全文计划", isDefault: true) { model.proposeFulltextPlan() }
                        ActionArrow()
                        OrderedActionButton(order: "3", title: "执行并挂回") { model.executeFulltextPlan(autoApply: true) }
                        Spacer()
                        InlineRunIndicator(isRunning: model.isRunning)
                    }
                    AlternativeActions {
                        Button("入库计划") { model.proposeIngestPlan() }
                        Button("仅执行") { model.executeFulltextPlan(autoApply: false) }
                    }
                }
            }
            AppPanel("执行结果") {
                Text(model.fulltext.resultSummary)
                    .font(.system(.callout, design: .monospaced))
                    .textSelection(.enabled)
                    .frame(maxWidth: .infinity, alignment: .leading)
            }
            AppPanel("边界") {
                Text("浏览器登录只在本机执行，使用 REVIEWFLOW_BROWSER_PROFILE_DIR 保存 session。GUI 执行计划时不会阻塞等待登录；如果 report 显示 login_required，请先打开浏览器完成机构登录，再点击执行计划。")
                    .foregroundStyle(.secondary)
                    .frame(maxWidth: .infinity, alignment: .leading)
            }
        }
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
            return "确认 step06_ai_classification_merged.csv 和 Zotero 标签同步完成后，进入章节初稿写作工作台，选择第一个 section。"
        }
        if id == "07" {
            return "主线是线上/本地协作：先生成线上输入包，让线上 AI 完成 A/B/C0；合并输出包后，用本地 AI/MCP 解决全文、补文献和 [ONLINE_SUPP] 归一化，再写 C 最终段落。"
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
                .frame(width: AppLayout.fieldLabelWidth, alignment: .leading)
            TextField("", text: $path)
                .textFieldStyle(.roundedBorder)
            Button("选择…") {
                switch mode {
                case .openFile(let extensions):
                    if let url = NativeFilePicker.openFile(extensions: extensions) { path = url.path }
                case .fileOrDirectory(let extensions):
                    if let url = NativeFilePicker.openFileOrDirectory(extensions: extensions) { path = url.path }
                case .directory:
                    if let url = NativeFilePicker.openDirectory() { path = url.path }
                case .saveFile(let ext):
                    if let url = NativeFilePicker.saveFile(defaultExtension: ext) { path = url.path }
                }
            }
        }
    }
}

struct DerivedPathRow: View {
    let title: String
    let path: String
    let open: () -> Void

    var body: some View {
        HStack {
            Text(title)
                .frame(width: AppLayout.fieldLabelWidth, alignment: .leading)
            Text(path)
                .font(.system(.callout, design: .monospaced))
                .foregroundStyle(.secondary)
                .lineLimit(1)
                .truncationMode(.middle)
                .textSelection(.enabled)
                .frame(maxWidth: .infinity, alignment: .leading)
            Button("打开", action: open)
        }
    }
}

enum PathPickerMode {
    case openFile([String])
    case fileOrDirectory([String])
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

    static func openFileOrDirectory(extensions: [String]) -> URL? {
        let panel = NSOpenPanel()
        panel.canChooseFiles = true
        panel.canChooseDirectories = true
        panel.allowsMultipleSelection = false
        if !extensions.isEmpty {
            let types = extensions.compactMap { UTType(filenameExtension: $0) }
            if !types.isEmpty { panel.allowedContentTypes = types }
        }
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
