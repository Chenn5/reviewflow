from __future__ import annotations

import glob
import csv
import json
import os
import platform
import shlex
import shutil
import subprocess
import sys
import traceback
from urllib.parse import urlsplit, urlunsplit
from datetime import datetime
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog, ttk
from tkinter.scrolledtext import ScrolledText

from reviewflow.step10.merge_validate import merge_ai_outputs, validate_ai_table
from reviewflow.step10.promptpack import make_promptpack
from reviewflow.step10.zotero_sync import sync_zotero
from reviewflow.zotero.update_plan import make_update_plan
from reviewflow.step07.section_pack import make_section_pack, section_prefix, section_slug
from reviewflow.step07.stage4_workspace import (
    build_stage4_index,
    make_all_stage4_workspaces,
    make_stage4_workspace,
    refresh_stage4_progress,
    register_stage4_manual_fulltext_pdf,
    register_stage4_manual_supplement_sync,
)
from reviewflow.step07.stage4_online_roundtrip import make_stage4_online_input_pack, merge_stage4_online_output
from reviewflow.step07.stage4_introduction import make_stage4_introduction_workspace, prepare_stage4_introduction_inputs
from reviewflow.step07.stage4_conclusion import make_stage4_conclusion_workspace, prepare_stage4_conclusion_inputs
from reviewflow.step07.merge_validate import merge_section_outputs, validate_section_analysis
from reviewflow.zotero.library_export import export_zotero_library_table
from reviewflow.stage5.online_roundtrip import make_stage5_online_input_pack, merge_stage5_online_output
from reviewflow.stage5.workspace import make_stage5_workspace, refresh_stage5_progress
from reviewflow.stage5.manuscript_language import (
    default_manuscript_language_workspace,
    make_manuscript_language_online_pack,
    make_manuscript_language_workspace,
    merge_manuscript_language_online_output,
    refresh_manuscript_language_progress,
)
from reviewflow.stage5.manuscript_factcheck import (
    default_manuscript_factcheck_workspace,
    make_manuscript_factcheck_workspace,
    merge_manuscript_factcheck_output,
    refresh_manuscript_factcheck_progress,
)
from reviewflow.step11.figures import (
    default_figure_workspace,
    make_figure_strategy_online_pack,
    make_figure_workspace,
    merge_figure_output,
    refresh_figure_progress,
)
from reviewflow.gui.workflow import WORKFLOW_STEPS, WorkflowStep
from reviewflow.fulltext import resolve_fulltext
from reviewflow.fulltext.browser_downloader import browser_session_open_doi, browser_session_open_logins, browser_session_status, ensure_browser_session
from reviewflow.library_ops.queue import create_plan as create_library_ops_plan, list_plans as list_library_ops_plans
from reviewflow.library_ops.executor import execute_plan as execute_library_ops_plan

APP_BG = "#F6F8FB"
CARD_BG = "#FFFFFF"
TEXT = "#111827"
MUTED = "#6B7280"
BORDER = "#E5E7EB"
PRIMARY = "#2563EB"
PRIMARY_DARK = "#1D4ED8"
SUCCESS = "#059669"
WARNING = "#D97706"
DANGER = "#DC2626"
LIGHT_BLUE = "#EFF6FF"


class ReviewFlowApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("ReviewFlow AI 综述写作工作流 - 浅色主题")
        self.geometry("1240x820")
        self.minsize(1120, 720)
        self.configure(bg=APP_BG)
        self.project_root = Path.cwd()
        self.selected_step_index = 6
        self.vars: dict[str, tk.Variable] = {}
        self._configure_style()
        self._init_vars()
        self._build_layout()
        self._render_step(self.selected_step_index)

    def _configure_style(self) -> None:
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("TFrame", background=APP_BG)
        style.configure("Card.TFrame", background=CARD_BG, relief="flat")
        style.configure("TLabel", background=APP_BG, foreground=TEXT, font=("Microsoft YaHei UI", 10))
        style.configure("Muted.TLabel", background=APP_BG, foreground=MUTED, font=("Microsoft YaHei UI", 9))
        style.configure("Card.TLabel", background=CARD_BG, foreground=TEXT, font=("Microsoft YaHei UI", 10))
        style.configure("Title.TLabel", background=APP_BG, foreground=TEXT, font=("Microsoft YaHei UI", 18, "bold"))
        style.configure("Subtitle.TLabel", background=APP_BG, foreground=MUTED, font=("Microsoft YaHei UI", 10))
        style.configure("SectionTitle.TLabel", background=CARD_BG, foreground=TEXT, font=("Microsoft YaHei UI", 13, "bold"))
        style.configure("Primary.TButton", background=PRIMARY, foreground="white", font=("Microsoft YaHei UI", 10, "bold"), padding=(14, 8), borderwidth=0)
        style.map("Primary.TButton", background=[("active", PRIMARY_DARK), ("disabled", "#93C5FD")])
        style.configure("TButton", font=("Microsoft YaHei UI", 10), padding=(10, 6), background="#F9FAFB")
        style.configure("TEntry", padding=(6, 6), fieldbackground="#FFFFFF")
        style.configure("TCombobox", padding=(6, 6), fieldbackground="#FFFFFF")
        style.configure("TNotebook", background=APP_BG, borderwidth=0)
        style.configure("TNotebook.Tab", padding=(16, 9), font=("Microsoft YaHei UI", 10))
        style.map("TNotebook.Tab", background=[("selected", CARD_BG)], foreground=[("selected", PRIMARY)])
        style.configure("Horizontal.TProgressbar", background=PRIMARY, troughcolor="#E5E7EB")

    def _init_vars(self) -> None:
        def sv(value: str = "") -> tk.StringVar:
            return tk.StringVar(self, value=value)

        def bv(value: bool = False) -> tk.BooleanVar:
            return tk.BooleanVar(self, value=value)

        self.vars["outline"] = sv("runs/demo_step10/outline.md" if Path("runs/demo_step10/outline.md").exists() else "")
        self.vars["library"] = sv("")
        self.vars["sheet"] = sv("")
        self.vars["batch_size"] = sv("50")
        self.vars["outdir"] = sv("runs/section_classification")
        self.vars["ai_outputs_dir"] = sv("runs/section_classification/outputs")
        self.vars["merged_table"] = sv("runs/section_classification/step06_ai_classification_merged.csv")
        self.vars["config_path"] = sv("config.yaml")
        self.vars["zotero_library_type"] = sv("user")
        self.vars["zotero_library_id"] = sv("")
        self.vars["zotero_api_key"] = sv("")
        self.vars["skip_success_report"] = bv(True)
        self.vars["sync_report"] = sv("runs/section_classification/zotero_plan/zotero_web_api_sync_report.csv")
        self.vars["zotero_plan"] = sv("runs/section_classification/zotero_plan/zotero_update_plan.json")
        self.vars["zotero_local_js"] = sv("runs/section_classification/zotero_plan/zotero_update_plan_local_apply.js")
        self.vars["mcp_local_enabled"] = bv(True)
        self.vars["mcp_remote_enabled"] = bv(False)
        self.vars["mcp_local_transport"] = sv("sse")
        self.vars["mcp_local_host"] = sv("127.0.0.1")
        self.vars["mcp_local_port"] = sv("8020")
        self.vars["mcp_remote_transport"] = sv("sse")
        self.vars["mcp_remote_host"] = sv("10.77.0.2")
        self.vars["mcp_remote_port"] = sv("8021")
        self.vars["mcp_remote_public_url"] = sv("https://mcp.cayflower.top/sse/")
        self.vars["dry_run"] = bv(True)

        # Step 07 / section material pack
        self.vars["step07_outline"] = sv("runs/demo_step10/outline.md" if Path("runs/demo_step10/outline.md").exists() else "")
        self.vars["step07_library"] = sv("")
        self.vars["step07_classification"] = sv("runs/section_classification/step06_ai_classification_merged.csv")
        self.vars["step07_section"] = sv("2.1")
        self.vars["step07_sheet"] = sv("")
        self.vars["step07_outdir"] = sv("runs/section_materials")
        self.vars["step07_max_papers"] = sv("120")
        self.vars["step07_batch_size"] = sv("50")
        self.vars["step07_include_indirect"] = bv(True)
        self.vars["step07_outputs_dir"] = sv("runs/section_materials/2.1/outputs")
        self.vars["step07_merged_analysis"] = sv("runs/section_materials/2.1/SECTION_2.1_analysis_merged.csv")
        self.vars["step07_stage4_outdir"] = sv("runs/stage4_sections")
        self.vars["step07_stage4_workspace"] = sv("runs/stage4_sections/2.1")
        self.vars["step07_stage4_topic"] = sv("")
        self.vars["step07_stage4_language"] = sv("English")
        self.vars["step07_stage4_min_refs"] = sv("4")
        self.vars["step07_stage4_mcp_profile"] = sv("local_or_public")
        self.vars["step07_stage4_online_phase"] = sv("AB")
        self.vars["step07_intro_query"] = sv("")
        self.vars["step07_intro_max_reviews"] = sv("80")
        self.vars["step07_conclusion_exemplar_dir"] = sv("")
        self.vars["step07_stage4_todo_open_only"] = bv(True)
        self.vars["step07_queue_root"] = sv("runs/library_ops_queue")
        self.vars["step07_browser_profile_dir"] = sv(str(Path.home() / ".reviewflow/.reviewflow-playwright"))
        self.vars["step07_browser_session_enabled"] = bv(True)
        self.vars["step07_browser_cdp_url"] = sv(os.environ.get("REVIEWFLOW_BROWSER_CDP_URL") or "http://127.0.0.1:9224")
        self.vars["step07_resolve_doi"] = sv("")
        self.vars["step07_resolve_title"] = sv("")
        self.vars["step07_resolve_publisher_hint"] = sv("auto")
        self.vars["step07_resolve_item_key"] = sv("")
        self.vars["step07_target_collection"] = sv(os.environ.get("REVIEWFLOW_TARGET_COLLECTION") or os.environ.get("REVIEWFLOW_ZOTERO_COLLECTION") or "")
        self.vars["step07_resolve_tags"] = sv("")
        self.vars["step07_latest_plan"] = sv("")
        self.vars["step07_browser_result"] = sv("等待解析或执行。")
        self.vars["step10_stage4_workspace"] = sv(self.vars["step07_stage4_workspace"].get())
        self.vars["step10_target_journal"] = sv("")
        self.vars["step10_style_examples"] = sv("")
        self.vars["step10_manuscript_stage4_root"] = sv(self.vars["step07_stage4_outdir"].get())
        self.vars["step10_manuscript_workspace"] = sv(str(default_manuscript_language_workspace(self.vars["step07_stage4_outdir"].get())))
        self.vars["step10_manuscript_title"] = sv("")
        self.vars["step10_manuscript_prefer_stage5"] = bv(False)
        self.vars["step10_factcheck_language_workspace"] = sv(self.vars["step10_manuscript_workspace"].get())
        self.vars["step10_factcheck_workspace"] = sv(str(default_manuscript_factcheck_workspace(self.vars["step10_manuscript_workspace"].get())))
        self.vars["step11_workspace"] = sv(str(default_figure_workspace(Path.cwd())))
        self.vars["step11_manuscript"] = sv("runs/stage5_manuscript_factcheck/03_outputs/manuscript_factchecked.md")
        self.vars["step11_figure_examples"] = sv("")
        self.vars["step11_example_materials"] = sv("")
        self.vars["step11_reference_map"] = sv("runs/stage4_sections/GLOBAL_RE_REGISTRY.csv")
        self.vars["step11_target_journal"] = sv("")
        self.vars["step11_title"] = sv("")
        self.vars["step11_figure_requirements"] = sv("")

        self.vars["mcp_remote_transport"].trace_add("write", self._refresh_remote_public_url)
        self.vars["mcp_remote_public_url"].trace_add("write", lambda *_: None)
        self.vars["outdir"].trace_add("write", self._sync_step06_paths_from_outdir)
        self.vars["step07_section"].trace_add("write", self._sync_stage4_workspace_dir)
        self.vars["step07_stage4_outdir"].trace_add("write", self._sync_stage4_workspace_dir)
        self._refresh_remote_public_url()
        self._sync_stage4_workspace_dir()

    def _build_layout(self) -> None:
        root = ttk.Frame(self)
        root.pack(fill="both", expand=True)

        sidebar = tk.Frame(root, bg="#FFFFFF", width=310, highlightbackground=BORDER, highlightthickness=1)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        header = tk.Frame(sidebar, bg="#FFFFFF")
        header.pack(fill="x", padx=18, pady=(18, 10))
        tk.Label(header, text="ReviewFlow", bg="#FFFFFF", fg=TEXT, font=("Microsoft YaHei UI", 18, "bold")).pack(anchor="w")

        self.step_list = tk.Listbox(
            sidebar,
            bg="#FFFFFF",
            fg=TEXT,
            selectbackground=LIGHT_BLUE,
            selectforeground=PRIMARY,
            activestyle="none",
            relief="flat",
            borderwidth=0,
            highlightthickness=0,
            font=("Microsoft YaHei UI", 10),
            height=20,
        )
        self.step_list.pack(fill="both", expand=True, padx=10, pady=(4, 12))
        for step in WORKFLOW_STEPS:
            self.step_list.insert("end", f"{step.code}. {step.title}   [{step.status}]")
        self.step_list.selection_set(self.selected_step_index)
        self.step_list.bind("<<ListboxSelect>>", self._on_step_select)

        footer = tk.Frame(sidebar, bg="#FFFFFF")
        footer.pack(fill="x", padx=18, pady=(0, 18))
        tk.Label(footer, text="当前实现重点：06 整体文献库准备 + 章节初稿写作 + MCP/Zotero", bg="#FFFFFF", fg=MUTED, font=("Microsoft YaHei UI", 9), wraplength=260, justify="left").pack(anchor="w")

        main = ttk.Frame(root)
        main.pack(side="left", fill="both", expand=True)

        topbar = ttk.Frame(main)
        topbar.pack(fill="x", padx=24, pady=(18, 10))
        ttk.Label(topbar, text="AI 综述写作全流程工作台", style="Title.TLabel").pack(anchor="w")
        ttk.Label(topbar, text="每一步显示输入文件、输出文件、AI/本地/人工分工。浅色主题，本地运行。", style="Subtitle.TLabel").pack(anchor="w", pady=(4, 0))

        self._build_mcp_bar(main)

        self.content = ttk.Frame(main)
        self.content.pack(fill="both", expand=True, padx=24, pady=(0, 16))

    def _on_step_select(self, _event=None) -> None:
        selection = self.step_list.curselection()
        if selection:
            self.selected_step_index = int(selection[0])
            self._render_step(self.selected_step_index)

    def _clear_content(self) -> None:
        for child in self.content.winfo_children():
            child.destroy()

    def _render_step(self, idx: int) -> None:
        self._clear_content()
        step = WORKFLOW_STEPS[idx]
        if step.code == "06":
            self._render_section_classification(step)
        elif step.code in {"07", "07-09"}:
            self._render_section_materials(step)
        elif step.code == "10":
            self._render_stage5_factcheck_polish(step)
        elif step.code == "11":
            self._render_figure_planning(step)
        else:
            self._render_step_overview(step)

    def _render_step_overview(self, step: WorkflowStep) -> None:
        card = self._card(self.content)
        card.pack(fill="both", expand=True)
        ttk.Label(card, text=f"{step.code}. {step.title}", style="SectionTitle.TLabel").pack(anchor="w")
        self._status_badge(card, step.status).pack(anchor="w", pady=(8, 10))
        self._paragraph(card, step.purpose)

        cols = ttk.Frame(card, style="Card.TFrame")
        cols.pack(fill="x", pady=(18, 8))
        self._mini_panel(cols, "AI 负责", step.ai_role).pack(side="left", fill="both", expand=True, padx=(0, 8))
        self._mini_panel(cols, "本地代码负责", step.local_role).pack(side="left", fill="both", expand=True, padx=8)
        self._mini_panel(cols, "人工负责", step.human_role).pack(side="left", fill="both", expand=True, padx=(8, 0))

        io = ttk.Frame(card, style="Card.TFrame")
        io.pack(fill="both", expand=True, pady=(18, 0))
        left = self._list_panel(io, "本步需要准备的输入文件", step.inputs)
        right = self._list_panel(io, "本步输出给下一步的文件", step.outputs)
        left.pack(side="left", fill="both", expand=True, padx=(0, 8))
        right.pack(side="left", fill="both", expand=True, padx=(8, 0))

        if step.status != "已实现":
            note = tk.Label(card, text="这个步骤当前是流程占位：GUI 会先帮用户明确文件流，后续再逐步接入本地代码和 AI 任务包。", bg=CARD_BG, fg=MUTED, font=("Microsoft YaHei UI", 10), wraplength=850, justify="left")
            note.pack(anchor="w", pady=(18, 0))

    def _render_section_classification(self, step: WorkflowStep) -> None:
        wrapper = ttk.Frame(self.content)
        wrapper.pack(fill="both", expand=True)

        top = self._card(wrapper, pad=16)
        top.pack(fill="x", pady=(0, 12))
        ttk.Label(top, text=f"{step.code}. {step.title}", style="SectionTitle.TLabel").pack(anchor="w")
        self._paragraph(top, "本步只让 GPT Pro 做章节分类判断；本地 GUI 负责生成单次上传任务包、导入并校验 GPT 结果，并默认通过 Zotero Web API 一键同步标签和笔记。底层仍保留本地写回包与 *_local_apply.js 作为回退。")
        flow = tk.Label(
            top,
            text="输入：outline + library_tagged → 本地生成 STEP06_FULL_UPLOAD_TO_GPT_PRO.md → GPT Pro 生成 STEP06_FULL_RESULT.csv → 本地合并校验 → Zotero Web API 写回 tags + notes",
            bg=CARD_BG,
            fg=PRIMARY,
            font=("Microsoft YaHei UI", 10, "bold"),
            wraplength=920,
            justify="left",
        )
        flow.pack(anchor="w", pady=(10, 0))

        body = ttk.Frame(wrapper)
        body.pack(fill="both", expand=True)

        notebook = ttk.Notebook(body)
        notebook.pack(fill="both", expand=True)

        tab1 = ttk.Frame(notebook)
        tab2 = ttk.Frame(notebook)
        tab3 = ttk.Frame(notebook)
        tab4 = ttk.Frame(notebook)
        notebook.add(tab1, text="1 生成 GPT Pro 单次上传包")
        notebook.add(tab2, text="2 接收并合并 AI 输出")
        notebook.add(tab3, text="3 Zotero 同步")
        notebook.add(tab4, text="文件流总览")

        self._render_promptpack_tab(tab1)
        self._render_merge_tab(tab2)
        self._render_zotero_tab(tab3)
        self._render_fileflow_tab(tab4, step)

    def _render_promptpack_tab(self, parent: ttk.Frame) -> None:
        card = self._card(parent)
        card.pack(fill="both", expand=True, padx=2, pady=2)
        ttk.Label(card, text="输入文件", style="SectionTitle.TLabel").pack(anchor="w")
        self._path_row(card, "大纲文件 outline", "outline", filetypes=(("Text / Markdown", "*.txt *.md"), ("All files", "*.*")))
        self._path_row(card, "文献库 Excel/CSV", "library", filetypes=(("Excel / CSV", "*.xlsx *.xls *.csv"), ("All files", "*.*")))
        self._entry_row(card, "Excel Sheet 名称，可留空", "sheet")
        self._entry_row(card, "每批文献数", "batch_size")
        self._dir_row(card, "任务包输出目录", "outdir")

        actions = ttk.Frame(card, style="Card.TFrame")
        actions.pack(fill="x", pady=(14, 10))
        ttk.Button(actions, text="生成 GPT Pro 单次上传包", style="Primary.TButton", command=self._generate_promptpack).pack(side="left")
        ttk.Button(actions, text="使用已有 demo_step10", command=self._use_demo_step10).pack(side="left", padx=(10, 0))
        ttk.Button(actions, text="打开任务包文件夹", command=lambda: self._open_path(self.vars["outdir"].get())).pack(side="left", padx=(10, 0))
        ttk.Button(actions, text="复制 GPT Pro 操作说明", command=self._copy_gpt_instructions).pack(side="left", padx=(10, 0))

        self.promptpack_status = tk.Label(card, text="等待生成任务包。若项目中已有 runs/demo_step10，可直接使用 demo。", bg=CARD_BG, fg=MUTED, font=("Microsoft YaHei UI", 10), justify="left", wraplength=900)
        self.promptpack_status.pack(anchor="w", pady=(6, 8))

        ttk.Label(card, text="运行日志", style="SectionTitle.TLabel").pack(anchor="w", pady=(10, 4))
        self.log_prompt = self._log_box(card, height=8)
        self._refresh_promptpack_summary()

    def _render_merge_tab(self, parent: ttk.Frame) -> None:
        card = self._card(parent)
        card.pack(fill="both", expand=True, padx=2, pady=2)
        ttk.Label(card, text="GPT Pro 输出文件", style="SectionTitle.TLabel").pack(anchor="w")
        self._dir_row(card, "AI 输出目录 outputs", "ai_outputs_dir")
        self._path_row(card, "合并后的分类表", "merged_table", save=True, filetypes=(("CSV", "*.csv"), ("All files", "*.*")))

        actions = ttk.Frame(card, style="Card.TFrame")
        actions.pack(fill="x", pady=(14, 10))
        ttk.Button(actions, text="扫描 outputs 文件", command=self._scan_outputs).pack(side="left")
        ttk.Button(actions, text="合并 AI 输出", style="Primary.TButton", command=self._merge_ai_outputs).pack(side="left", padx=(10, 0))
        ttk.Button(actions, text="校验合并表", command=self._validate_ai_table).pack(side="left", padx=(10, 0))
        ttk.Button(actions, text="打开 outputs", command=lambda: self._open_path(self.vars["ai_outputs_dir"].get())).pack(side="left", padx=(10, 0))

        info = tk.Label(
            card,
            text="单次上传模式：把 GPT Pro 下载的 STEP06_FULL_RESULT.csv 放入 outputs/。如果单次模式失败，备用分批结果再保存为 batch_001_result.csv、batch_002_result.csv ...。",
            bg=CARD_BG,
            fg=MUTED,
            font=("Microsoft YaHei UI", 10),
            wraplength=900,
            justify="left",
        )
        info.pack(anchor="w", pady=(4, 10))

        ttk.Label(card, text="运行日志", style="SectionTitle.TLabel").pack(anchor="w", pady=(10, 4))
        self.log_merge = self._log_box(card, height=13)
        self._scan_outputs(silent=True)

    def _render_zotero_tab(self, parent: ttk.Frame) -> None:
        card = self._card(parent)
        card.pack(fill="both", expand=True, padx=2, pady=2)
        ttk.Label(card, text="Zotero Web API 写回（默认）", style="SectionTitle.TLabel").pack(anchor="w")
        self._path_row(card, "config.yaml，可选：只控制标签/笔记规则", "config_path", filetypes=(("YAML", "*.yaml *.yml"), ("All files", "*.*")))
        api = ttk.Frame(card, style="Card.TFrame")
        api.pack(fill="x", pady=(8, 0))
        ttk.Label(api, text="Library 类型").pack(side="left")
        ttk.Combobox(api, textvariable=self.vars["zotero_library_type"], values=("user", "group"), width=8, state="readonly").pack(side="left", padx=(8, 16))
        ttk.Label(api, text="User/Group ID").pack(side="left")
        ttk.Entry(api, textvariable=self.vars["zotero_library_id"], width=16).pack(side="left", padx=(8, 16))
        ttk.Label(api, text="API Key").pack(side="left")
        ttk.Entry(api, textvariable=self.vars["zotero_api_key"], width=28, show="•").pack(side="left", padx=(8, 0))
        ttk.Checkbutton(card, text="跳过已成功报告", variable=self.vars["skip_success_report"]).pack(anchor="w", pady=(8, 0))
        self._path_row(card, "AI 分类表", "merged_table", filetypes=(("CSV", "*.csv"), ("All files", "*.*")))
        self._path_row(card, "Web API 同步报告 CSV", "sync_report", save=True, filetypes=(("CSV", "*.csv"), ("All files", "*.*")))
        self._path_row(card, "本地备用计划 JSON", "zotero_plan", save=True, filetypes=(("JSON", "*.json"), ("All files", "*.*")))

        actions = ttk.Frame(card, style="Card.TFrame")
        actions.pack(fill="x", pady=(12, 10))
        ttk.Button(actions, text="生成默认 config.yaml", command=self._write_config).pack(side="left")
        ttk.Button(actions, text="一键同步回 Zotero", style="Primary.TButton", command=self._sync_zotero_auto).pack(side="left", padx=(10, 0))
        ttk.Button(actions, text="Web API 预演", command=lambda: self._sync_zotero_web_api(dry_run=True)).pack(side="left", padx=(10, 0))
        ttk.Button(actions, text="生成本地备用包", command=self._sync_zotero).pack(side="left", padx=(10, 0))
        ttk.Button(actions, text="打开输出目录", command=lambda: self._open_path(Path(self.vars["sync_report"].get()).parent)).pack(side="left", padx=(10, 0))

        tags = tk.Label(
            card,
            text="标签、子笔记和轻量 metadata 默认通过 Zotero Web API 写回。API Key 只在当前 GUI 进程内传给写回命令，不写入 config.yaml；本地 JS/插件写回包仍保留为备用。",
            bg=CARD_BG,
            fg=MUTED,
            font=("Microsoft YaHei UI", 10),
            wraplength=900,
            justify="left",
        )
        tags.pack(anchor="w", pady=(4, 10))

        ttk.Label(card, text="运行日志", style="SectionTitle.TLabel").pack(anchor="w", pady=(10, 4))
        self.log_zotero = self._log_box(card, height=12)

    def _render_section_materials(self, step: WorkflowStep) -> None:
        wrapper = ttk.Frame(self.content)
        wrapper.pack(fill="both", expand=True)
        top = self._card(wrapper, pad=16)
        top.pack(fill="x", pady=(0, 12))
        ttk.Label(top, text=f"{step.code}. {step.title}", style="SectionTitle.TLabel").pack(anchor="w")
        self._paragraph(top, "06 之前是整体文献库准备；从这里开始进入具体章节写作。先选择一个 section（例如 2.1），再在该 section 工作区内完成文献分析、段落大纲、逐段写作与初稿合并。AI 可按远程 MCP、本地 MCP 或本地目录路线执行；MCP 路线通过 stage4_* 白名单工具写入，本地目录路线只改真实 workspace 白名单文件。摘要不足就补 PDF/全文，段落证据不足就用 MCP/本地证据闭环补文献；ScienceDirect/Elsevier 全文必须先走 MCP/API，失败后才允许浏览器/人工补充。")
        flow = tk.Label(
            top,
            text="输入：outline + library_tagged + 06分类表 → 选择 section（如 2.1）→ 生成 section 工作区 → 线上 A/B/C0 或远程 MCP/本地 MCP/本地目录路线 → Step 8 先闭合证据/全文/Zotero → Step 9 再写 C 逐段初稿；写回必须走 stage4_* MCP 或真实 workspace 白名单。",
            bg=CARD_BG,
            fg=PRIMARY,
            font=("Microsoft YaHei UI", 10, "bold"),
            wraplength=920,
            justify="left",
        )
        flow.pack(anchor="w", pady=(10, 0))
        body = ttk.Frame(wrapper)
        body.pack(fill="both", expand=True)
        notebook = ttk.Notebook(body)
        notebook.pack(fill="both", expand=True)
        tab1 = ttk.Frame(notebook); tab2 = ttk.Frame(notebook); tab3 = ttk.Frame(notebook)
        notebook.add(tab1, text="1 选择章节/生成工作区")
        notebook.add(tab2, text="2 本节写作流程")
        notebook.add(tab3, text="3 本节进度/审查")
        self._render_stage4_workspace_tab(tab1)
        self._render_stage4_prompts_tab(tab2)
        self._render_stage4_review_tab(tab3)

    def _render_stage4_workspace_tab(self, parent: ttk.Frame) -> None:
        card = self._card(parent)
        card.pack(fill="both", expand=True, padx=2, pady=2)
        ttk.Label(card, text="选择要写的 section，并生成本节初稿工作区", style="SectionTitle.TLabel").pack(anchor="w")
        self._path_row(card, "大纲文件 outline", "step07_outline", filetypes=(("Text / Markdown", "*.txt *.md"), ("All files", "*.*")))
        self._path_row(card, "文献库 Excel/CSV", "step07_library", filetypes=(("Excel / CSV", "*.xlsx *.xls *.csv"), ("All files", "*.*")))
        self._path_row(card, "06 合并分类表", "step07_classification", filetypes=(("CSV", "*.csv"), ("All files", "*.*")))
        self._entry_row(card, "当前写作章节号", "step07_section")
        self._entry_row(card, "综述题目，可留空", "step07_stage4_topic")
        self._entry_row(card, "Excel Sheet，可留空", "step07_sheet")
        self._entry_row(card, "本节 seed 文献上限", "step07_max_papers")
        self._entry_row(card, "写作语言", "step07_stage4_language")
        self._entry_row(card, "每段建议最少文献", "step07_stage4_min_refs")
        self._entry_row(card, "MCP profile", "step07_stage4_mcp_profile")
        self._entry_row(card, "引言 Scopus 检索式，可留空", "step07_intro_query")
        self._entry_row(card, "引言顶刊综述上限", "step07_intro_max_reviews")
        self._dir_row(card, "结论范文目录，可留空", "step07_conclusion_exemplar_dir")
        row = ttk.Frame(card, style="Card.TFrame"); row.pack(fill="x", pady=4)
        tk.Checkbutton(row, text="纳入间接相关文献", variable=self.vars["step07_include_indirect"], bg=CARD_BG, fg=TEXT, activebackground=CARD_BG, selectcolor=CARD_BG).pack(anchor="w")
        self._dir_row(card, "章节初稿根目录", "step07_stage4_outdir")
        self._entry_row(card, "Zotero Collection", "step07_target_collection")
        actions = ttk.Frame(card, style="Card.TFrame"); actions.pack(fill="x", pady=(14, 10))
        ttk.Button(actions, text="同步 Zotero 文献库表格", command=self._sync_stage4_library_from_zotero).pack(side="left")
        ttk.Button(actions, text="生成当前章节工作区", style="Primary.TButton", command=self._generate_stage4_workspace).pack(side="left")
        ttk.Button(actions, text="生成引言工作区", command=self._generate_stage4_introduction_workspace).pack(side="left", padx=(10, 0))
        ttk.Button(actions, text="生成结论工作区", command=self._generate_stage4_conclusion_workspace).pack(side="left", padx=(10, 0))
        ttk.Button(actions, text="生成全部章节工作区", command=self._generate_all_stage4_workspaces).pack(side="left", padx=(10, 0))
        ttk.Button(actions, text="刷新整篇文章进度表", command=self._refresh_stage4_index).pack(side="left", padx=(10, 0))
        ttk.Button(actions, text="打开工作区", command=lambda: self._open_path(self._stage4_section_dir())).pack(side="left", padx=(10, 0))
        self.stage4_status = tk.Label(card, text="等待生成当前章节工作区。", bg=CARD_BG, fg=MUTED, font=("Microsoft YaHei UI", 10), justify="left", wraplength=900)
        self.stage4_status.pack(anchor="w", pady=(6, 8))
        ttk.Label(card, text="运行日志", style="SectionTitle.TLabel").pack(anchor="w", pady=(10, 4))
        self.log_stage4 = self._log_box(card, height=9)
        self._refresh_stage4_summary()

    def _render_stage4_prompts_tab(self, parent: ttk.Frame) -> None:
        card = self._card(parent)
        card.pack(fill="both", expand=True, padx=2, pady=2)
        ttk.Label(card, text="本节写作主线：线上 A/B/C0 → Step 8 证据闭环待办表 → C 逐段初稿", style="SectionTitle.TLabel").pack(anchor="w")
        self._readonly_path_row(card, "当前章节工作区", "step07_stage4_workspace", command=lambda: self._open_path(self._stage4_section_dir()))
        info = tk.Label(
            card,
            text="默认主线：线上 AI 用输入包完成 A 文献分析、B 段落大纲和 C0 待办；线上补文献以研究型论文为主。合并输出包后，Step 8 证据闭环可以走远程 MCP、本地 MCP 或本地目录执行；本地 AI、人工补全文/补文献、watcher 自动同步三条路径最终都以 evidence_closure_todo_register.csv 为总待办表核销。Step 9 才写 C 最终逐段初稿。",
            bg=CARD_BG,
            fg=MUTED,
            font=("Microsoft YaHei UI", 10),
            wraplength=900,
            justify="left",
        )
        info.pack(anchor="w", pady=(6, 10))
        ttk.Label(card, text="主线：线上/本地 AI 协作", style="SectionTitle.TLabel").pack(anchor="w", pady=(2, 4))
        online = ttk.Frame(card, style="Card.TFrame"); online.pack(fill="x", pady=(0, 8))
        tk.Label(online, text="线上包 phase", bg=CARD_BG, fg=TEXT, font=("Microsoft YaHei UI", 10)).pack(side="left")
        ttk.Entry(online, textvariable=self.vars["step07_stage4_online_phase"], width=10).pack(side="left", padx=(8, 10))
        ttk.Button(online, text="生成线上输入包", style="Primary.TButton", command=self._make_stage4_online_pack).pack(side="left")
        ttk.Button(online, text="准备引言材料", command=self._prepare_stage4_introduction).pack(side="left", padx=(10, 0))
        ttk.Button(online, text="准备结论材料", command=self._prepare_stage4_conclusion).pack(side="left", padx=(10, 0))
        ttk.Button(online, text="合并线上输出包", command=self._merge_stage4_online_output).pack(side="left", padx=(10, 0))
        ttk.Button(online, text="刷新本节进度", command=self._refresh_stage4_progress).pack(side="left", padx=(10, 0))

        main_actions = ttk.Frame(card, style="Card.TFrame"); main_actions.pack(fill="x", pady=(0, 10))
        ttk.Button(main_actions, text="复制本地MCP Step 8", command=lambda: self._copy_stage4_prompt("LOCAL_EVIDENCE_RESOLVER_PROMPT", preferred_route="local_mcp")).pack(side="left")
        ttk.Button(main_actions, text="复制本地MCP Step 9", command=lambda: self._copy_stage4_prompt("09_PARAGRAPH_WRITING_PROMPT_TEMPLATE", preferred_route="local_mcp")).pack(side="left", padx=(10, 0))
        ttk.Button(main_actions, text="复制本地目录主线", command=lambda: self._copy_stage4_prompt("LOCAL_DIRECTORY_EXECUTION_PROMPT")).pack(side="left", padx=(10, 0))
        ttk.Button(main_actions, text="复制引言综述入队提示词", command=lambda: self._copy_stage4_prompt("INTRO_REVIEW_QUEUE_MCP_PROMPT")).pack(side="left", padx=(10, 0))
        ttk.Button(main_actions, text="复制结论范文选择提示词", command=lambda: self._copy_stage4_prompt("CONCLUSION_REVIEW_QUEUE_MCP_PROMPT")).pack(side="left", padx=(10, 0))
        ttk.Button(main_actions, text="复制结论范文重选提示词", command=lambda: self._copy_stage4_prompt("CONCLUSION_EXEMPLAR_RESELECT_MCP_PROMPT")).pack(side="left", padx=(10, 0))
        ttk.Button(main_actions, text="刷新整篇进度表", command=self._refresh_stage4_index).pack(side="left", padx=(10, 0))
        ttk.Button(main_actions, text="打开线上往返目录", command=lambda: self._open_path(self._stage4_section_dir() / "07_online_roundtrip")).pack(side="left", padx=(10, 0))
        ttk.Button(main_actions, text="打开引言分批文献上下文", command=lambda: self._open_path(self._stage4_section_dir() / "01_inputs" / "INTRO_combined_library.md")).pack(side="left", padx=(10, 0))
        ttk.Button(main_actions, text="打开引言范文目录", command=lambda: self._open_path(self._stage4_section_dir() / "01_inputs" / "INTRO_exemplar_introductions")).pack(side="left", padx=(10, 0))
        ttk.Button(main_actions, text="打开结论合并正文", command=lambda: self._open_path(self._stage4_section_dir() / "01_inputs" / "CONCLUSION_merged_body_sections.md")).pack(side="left", padx=(10, 0))
        ttk.Button(main_actions, text="打开结论 review 文献库", command=lambda: self._open_path(self._stage4_section_dir() / "01_inputs" / "CONCLUSION_review_library.csv")).pack(side="left", padx=(10, 0))
        ttk.Button(main_actions, text="打开结论范文选择", command=lambda: self._open_path(self._stage4_section_dir() / "01_inputs" / "CONCLUSION_EXEMPLAR_SELECTION.json")).pack(side="left", padx=(10, 0))
        ttk.Button(main_actions, text="打开结论范文目录", command=lambda: self._open_path(self._stage4_section_dir() / "01_inputs" / "CONCLUSION_exemplar_conclusions")).pack(side="left", padx=(10, 0))
        ttk.Button(main_actions, text="打开证据闭环待办表", command=lambda: self._open_path(self._stage4_section_dir() / "05_audit" / "evidence_closure_todo_register.csv")).pack(side="left", padx=(10, 0))
        ttk.Button(main_actions, text="打开本地AI待办", command=lambda: self._open_path(self._stage4_section_dir() / "05_audit" / "LOCAL_AI_TODO.md")).pack(side="left", padx=(10, 0))
        tk.Label(
            card,
            text="按钮作用：生成/合并/刷新会实际写文件或刷新进度；主线 Step 8/9 会复制 local_mcp 固定路线提示词，先启动本地 MCP 再交给本地 AI 执行。远程 MCP / 本地目录请用辅助按钮显式选择。",
            bg=CARD_BG,
            fg=MUTED,
            font=("Microsoft YaHei UI", 10),
            wraplength=900,
            justify="left",
        ).pack(anchor="w", pady=(0, 10))

        ttk.Label(card, text="辅助：章节写作 11 步说明", style="SectionTitle.TLabel").pack(anchor="w", pady=(2, 4))
        mainline = tk.Label(
            card,
            text=(
                "1 生成当前章节工作区；2 生成线上输入包 phase=AB；3 上传给线上 AI；4 线上 AI 返回输出包；"
                "5 合并线上输出包；6 刷新本节进度；7 优先查看证据闭环待办表，必要时再看线上待本地处理/本地AI待办/证据缺口/全文请求；"
                "8 本地 AI 通过远程 MCP / 本地 MCP / 本地目录三选一只做证据闭环：处理 [ONLINE_SUPP]、补文献入 Zotero、下载/读取全文、补标签和 AI章节分类记录、归一化引用准备，拿不到的全文登记为需人工补充并刷新显示；"
                "9 本地 AI 才完成 C 逐段初稿；10 刷新本节进度和整篇进度表；11 人工审查事实引用、证据缺口、全文请求、线上补文献状态和段落论点整合。"
            ),
            bg="#F9FAFB",
            fg=MUTED,
            font=("Microsoft YaHei UI", 9),
            wraplength=900,
            justify="left",
            anchor="w",
            padx=12,
            pady=8,
        )
        mainline.pack(fill="x", pady=(0, 10))

        ttk.Label(card, text="辅助：本地 MCP / 本地目录 / 单步提示词", style="SectionTitle.TLabel").pack(anchor="w", pady=(2, 4))
        actions = ttk.Frame(card, style="Card.TFrame"); actions.pack(fill="x", pady=(0, 10))
        ttk.Button(actions, text="复制总控提示词", command=lambda: self._copy_stage4_prompt("AI_MASTER_PROMPT")).pack(side="left")
        ttk.Button(actions, text="复制 A 文献分析", command=lambda: self._copy_stage4_prompt("07_SECTION_ANALYSIS_PROMPT")).pack(side="left", padx=(10, 0))
        ttk.Button(actions, text="复制 B 段落大纲", command=lambda: self._copy_stage4_prompt("08_PARAGRAPH_OUTLINE_PROMPT")).pack(side="left", padx=(10, 0))
        ttk.Button(actions, text="复制本地MCP主线", command=lambda: self._copy_stage4_prompt("LOCAL_MCP_EXECUTION_PROMPT")).pack(side="left", padx=(10, 0))
        ttk.Button(actions, text="复制协作Skill", command=lambda: self._copy_stage4_prompt("STAGE4_COLLABORATION_SKILL")).pack(side="left", padx=(10, 0))
        ttk.Button(actions, text="复制线上往返提示词", command=lambda: self._copy_stage4_prompt("ONLINE_ROUNDTRIP_PROMPT")).pack(side="left", padx=(10, 0))

        ttk.Label(card, text="辅助：工作区文件", style="SectionTitle.TLabel").pack(anchor="w", pady=(2, 4))
        actions2 = ttk.Frame(card, style="Card.TFrame"); actions2.pack(fill="x", pady=(0, 10))
        ttk.Button(actions2, text="打开 prompts", command=lambda: self._open_path(self._stage4_section_dir() / "02_ai_prompts")).pack(side="left")
        ttk.Button(actions2, text="打开 outputs", command=lambda: self._open_path(self._stage4_section_dir() / "03_outputs")).pack(side="left", padx=(10, 0))
        ttk.Button(actions2, text="打开 audit", command=lambda: self._open_path(self._stage4_section_dir() / "05_audit")).pack(side="left", padx=(10, 0))
        ttk.Button(actions2, text="打开 Zotero 写回", command=lambda: self._open_path(self._stage4_section_dir() / "06_zotero_writeback")).pack(side="left", padx=(10, 0))
        ttk.Label(card, text="进度 / 日志", style="SectionTitle.TLabel").pack(anchor="w", pady=(10, 4))
        self.log_stage4_prompts = self._log_box(card, height=14)

    def _render_stage4_review_tab(self, parent: ttk.Frame) -> None:
        card = self._card(parent)
        card.pack(fill="both", expand=True, padx=2, pady=2)
        ttk.Label(card, text="本节进度与证据闭环审查", style="SectionTitle.TLabel").pack(anchor="w")
        self._paragraph(
            card,
            "本页直接显示 05_audit/evidence_closure_todo_register.csv。Step 8 的本地 AI、人工补 PDF/同步文献、watcher 自动同步三条路径都在这张表里核销；核销后点击刷新即可更新状态。",
        )
        actions = ttk.Frame(card, style="Card.TFrame"); actions.pack(fill="x", pady=(12, 8))
        ttk.Button(actions, text="刷新本节进度/待办表", style="Primary.TButton", command=self._refresh_stage4_progress).pack(side="left")
        ttk.Button(actions, text="打开 Dashboard", command=lambda: self._open_path(self._stage4_section_dir() / "00_overview" / "STAGE4_DASHBOARD.md")).pack(side="left", padx=(10, 0))
        ttk.Button(actions, text="打开 Progress", command=lambda: self._open_path(self._stage4_section_dir() / "00_overview" / "STAGE4_PROGRESS.md")).pack(side="left", padx=(10, 0))
        ttk.Button(actions, text="打开整篇进度表", command=lambda: self._open_path(Path(self.vars["step07_stage4_outdir"].get()) / "stage4_sections_index.csv")).pack(side="left", padx=(10, 0))
        ttk.Button(actions, text="打开待办CSV", command=lambda: self._open_path(self._stage4_section_dir() / "05_audit" / "evidence_closure_todo_register.csv")).pack(side="left", padx=(10, 0))

        self.stage4_queue_status = tk.Label(
            card,
            text="待办摘要：请点击“刷新本节进度/待办表”。",
            bg="#FFF7ED",
            fg=WARNING,
            font=("Microsoft YaHei UI", 10, "bold"),
            wraplength=980,
            justify="left",
            anchor="w",
            padx=12,
            pady=10,
        )
        self.stage4_queue_status.pack(fill="x", pady=(4, 6))

        todo_toolbar = ttk.Frame(card, style="Card.TFrame"); todo_toolbar.pack(fill="x", pady=(4, 6))
        tk.Checkbutton(
            todo_toolbar,
            text="只看未完成",
            variable=self.vars["step07_stage4_todo_open_only"],
            command=self._load_stage4_evidence_todo_table,
            bg=CARD_BG,
            fg=TEXT,
            activebackground=CARD_BG,
            selectcolor=CARD_BG,
        ).pack(side="left")
        ttk.Button(todo_toolbar, text="人工补PDF并登记", command=self._stage4_register_manual_pdf_from_selected_todo).pack(side="left", padx=(10, 0))
        ttk.Button(todo_toolbar, text="登记文献已同步Zotero", command=self._stage4_register_manual_supplement_sync_from_selected_todo).pack(side="left", padx=(10, 0))
        ttk.Button(todo_toolbar, text="复制选中待办给本地AI", command=self._copy_selected_stage4_todo_for_ai).pack(side="left", padx=(10, 0))
        ttk.Button(todo_toolbar, text="打开选中源表", command=self._open_selected_stage4_todo_source).pack(side="left", padx=(10, 0))
        ttk.Button(todo_toolbar, text="打开 audit", command=lambda: self._open_path(self._stage4_section_dir() / "05_audit")).pack(side="left", padx=(10, 0))

        table_wrap = tk.Frame(card, bg=CARD_BG, highlightbackground=BORDER, highlightthickness=1)
        table_wrap.pack(fill="both", expand=True, pady=(0, 10))
        columns = ("status", "task_type", "paragraph_id", "target", "title", "required_path", "blocking", "next_action")
        self.stage4_todo_table = ttk.Treeview(table_wrap, columns=columns, show="headings", height=11, selectmode="browse")
        headings = {
            "status": "状态",
            "task_type": "任务类型",
            "paragraph_id": "段落",
            "target": "DOI / Ref / Key",
            "title": "标题/对象",
            "required_path": "处理路径",
            "blocking": "阻塞",
            "next_action": "下一步",
        }
        widths = {
            "status": 110,
            "task_type": 180,
            "paragraph_id": 64,
            "target": 170,
            "title": 260,
            "required_path": 210,
            "blocking": 90,
            "next_action": 360,
        }
        for col in columns:
            self.stage4_todo_table.heading(col, text=headings[col])
            self.stage4_todo_table.column(col, width=widths[col], anchor="w", stretch=True)
        yscroll = ttk.Scrollbar(table_wrap, orient="vertical", command=self.stage4_todo_table.yview)
        xscroll = ttk.Scrollbar(table_wrap, orient="horizontal", command=self.stage4_todo_table.xview)
        self.stage4_todo_table.configure(yscrollcommand=yscroll.set, xscrollcommand=xscroll.set)
        self.stage4_todo_table.grid(row=0, column=0, sticky="nsew")
        yscroll.grid(row=0, column=1, sticky="ns")
        xscroll.grid(row=1, column=0, sticky="ew")
        table_wrap.grid_rowconfigure(0, weight=1)
        table_wrap.grid_columnconfigure(0, weight=1)
        self.stage4_todo_table.bind("<Double-1>", lambda _event: self._open_selected_stage4_todo_source())

        self.stage4_todo_detail = tk.Label(
            card,
            text="选中一条待办后，可在这里查看人工说明和下一步动作。",
            bg="#F9FAFB",
            fg=TEXT,
            font=("Microsoft YaHei UI", 10),
            wraplength=980,
            justify="left",
            anchor="w",
            padx=12,
            pady=10,
        )
        self.stage4_todo_detail.pack(fill="x", pady=(0, 8))
        self.stage4_todo_table.bind("<<TreeviewSelect>>", lambda _event: self._update_stage4_todo_detail())

        self.stage4_dashboard_status = tk.Label(
            card,
            text="Dashboard：请点击“刷新本节进度/待办表”。",
            bg="#EFF6FF",
            fg=TEXT,
            font=("Microsoft YaHei UI", 10),
            wraplength=980,
            justify="left",
            anchor="w",
            padx=12,
            pady=10,
        )
        self.stage4_dashboard_status.pack(fill="x", pady=(0, 8))

        files = ttk.Frame(card, style="Card.TFrame"); files.pack(fill="x", pady=(4, 8))
        ttk.Button(files, text="本节文献清单", command=lambda: self._open_path(self._stage4_section_dir() / "01_inputs" / f"SECTION_{self.vars['step07_section'].get().strip()}_selection.csv")).pack(side="left")
        ttk.Button(files, text="A 文献分析", command=lambda: self._open_path(self._stage4_section_dir() / "03_outputs" / "07_section_literature_analysis.md")).pack(side="left", padx=(10, 0))
        ttk.Button(files, text="B 段落大纲", command=lambda: self._open_path(self._stage4_section_dir() / "03_outputs" / "08_paragraph_outline.md")).pack(side="left", padx=(10, 0))
        ttk.Button(files, text="C 章节初稿", command=lambda: self._open_path(self._stage4_section_dir() / "03_outputs" / "09_section_draft.md")).pack(side="left", padx=(10, 0))
        ttk.Button(files, text="完成报告", command=lambda: self._open_path(self._stage4_section_dir() / "03_outputs" / "09_section_completion_report.md")).pack(side="left", padx=(10, 0))

        audit = ttk.Frame(card, style="Card.TFrame"); audit.pack(fill="x", pady=(0, 8))
        ttk.Button(audit, text="证据缺口", command=lambda: self._open_path(self._stage4_section_dir() / "05_audit" / "evidence_gap_register.csv")).pack(side="left")
        ttk.Button(audit, text="补文献记录", command=lambda: self._open_path(self._stage4_section_dir() / "05_audit" / "supplement_candidate_register.csv")).pack(side="left", padx=(10, 0))
        ttk.Button(audit, text="全文请求记录", command=lambda: self._open_path(self._stage4_section_dir() / "05_audit" / "fulltext_request_register.csv")).pack(side="left", padx=(10, 0))
        ttk.Button(audit, text="线上待本地处理", command=lambda: self._open_path(self._stage4_section_dir() / "05_audit" / "online_todo_register.csv")).pack(side="left", padx=(10, 0))
        ttk.Button(audit, text="本地AI待办", command=lambda: self._open_path(self._stage4_section_dir() / "05_audit" / "LOCAL_AI_TODO.md")).pack(side="left", padx=(10, 0))
        ttk.Button(audit, text="Zotero 写回计划", command=lambda: self._open_path(self._stage4_section_dir() / "06_zotero_writeback" / "zotero_stage4_writeback_plan.jsonl")).pack(side="left", padx=(10, 0))

        ttk.Label(card, text="本节审查日志", style="SectionTitle.TLabel").pack(anchor="w", pady=(6, 4))
        self.log_stage4_review = self._log_box(card, height=5)
        self._load_stage4_review_snapshot()

    def _render_stage5_factcheck_polish(self, step: WorkflowStep) -> None:
        wrapper = ttk.Frame(self.content)
        wrapper.pack(fill="both", expand=True)
        top = self._card(wrapper, pad=16)
        top.pack(fill="x", pady=(0, 12))
        ttk.Label(top, text=f"{step.code}. {step.title}", style="SectionTitle.TLabel").pack(anchor="w")
        self._paragraph(top, "推荐主线：标题、引言、正文和结论都已有初稿后，先做全文级语言与逻辑精修，再基于语言精修完成稿做全文逐句事实核查。界面只保留全文路线，避免 section 级旧流程和整稿流程混用。")
        flow = tk.Label(
            top,
            text="全文路线：merged_manuscript_raw.md → 线上 AI 语言与逻辑精修 → manuscript_language_polished.md + meaning_change_risk_register.csv → 本地 AI 逐句事实核查 → manuscript_factchecked.md",
            bg=CARD_BG,
            fg=PRIMARY,
            font=("Microsoft YaHei UI", 10, "bold"),
            wraplength=920,
            justify="left",
        )
        flow.pack(anchor="w", pady=(10, 0))

        body = ttk.Frame(wrapper)
        body.pack(fill="both", expand=True)
        notebook = ttk.Notebook(body)
        notebook.pack(fill="both", expand=True)
        tab0 = ttk.Frame(notebook); tabf = ttk.Frame(notebook)
        notebook.add(tab0, text="0 全文语言逻辑")
        notebook.add(tabf, text="1 全文事实核查")
        self._render_manuscript_language_tab(tab0)
        self._render_manuscript_factcheck_tab(tabf)

    def _render_figure_planning(self, step: WorkflowStep) -> None:
        wrapper = ttk.Frame(self.content)
        wrapper.pack(fill="both", expand=True)
        top = self._card(wrapper, pad=16)
        top.pack(fill="x", pady=(0, 12))
        ttk.Label(top, text=f"{step.code}. {step.title}", style="SectionTitle.TLabel").pack(anchor="w")
        self._paragraph(top, "Step 11 会生成配图工作区：先用本地 AI 一次性准备范文 PDF/图片材料包并整理成 figure_examples.md，再做配图叙事策略分析，随后基于自己的论文生成逐图执行路线图，最后把引用图溯源、图注、排版和版权授权闭环到清单。")
        flow = tk.Label(
            top,
            text="配图路线：范文 PDF/截图/caption → figure_examples.md → strategy report → execution roadmap → figure_inventory/source_image_register/permission_register → captions + permissions",
            bg=CARD_BG,
            fg=PRIMARY,
            font=("Microsoft YaHei UI", 10, "bold"),
            wraplength=920,
            justify="left",
        )
        flow.pack(anchor="w", pady=(10, 0))

        card = self._card(wrapper)
        card.pack(fill="both", expand=True)
        ttk.Label(card, text="配图工作区", style="SectionTitle.TLabel").pack(anchor="w")
        self._dir_row(card, "配图工作区", "step11_workspace")
        self._path_row(card, "论文全文", "step11_manuscript", filetypes=(("Markdown / Text", "*.md *.txt"), ("All files", "*.*")))
        self._path_row(card, "配图范文", "step11_figure_examples", filetypes=(("Markdown / Text", "*.md *.txt"), ("All files", "*.*")))
        self._path_or_dir_row(card, "原始范文 PDF或材料目录", "step11_example_materials", filetypes=(("PDF / image / text", "*.pdf *.png *.jpg *.jpeg *.tif *.tiff *.md *.txt"), ("All files", "*.*")))
        self._path_row(card, "RE / 文献映射", "step11_reference_map", filetypes=(("CSV / Markdown", "*.csv *.md *.txt"), ("All files", "*.*")))
        self._entry_row(card, "论文标题，可留空", "step11_title")
        self._entry_row(card, "目标期刊/风格", "step11_target_journal")
        self._entry_row(card, "图表要求简述", "step11_figure_requirements")
        actions = ttk.Frame(card, style="Card.TFrame"); actions.pack(fill="x", pady=(14, 10))
        ttk.Button(actions, text="生成配图工作区", style="Primary.TButton", command=self._generate_figure_workspace).pack(side="left")
        ttk.Button(actions, text="复制一站式范文整理提示词", command=lambda: self._copy_figure_prompt("example_digest")).pack(side="left", padx=(10, 0))
        ttk.Button(actions, text="复制策略提示词", command=lambda: self._copy_figure_prompt("strategy")).pack(side="left", padx=(10, 0))
        ttk.Button(actions, text="复制路线图提示词", command=lambda: self._copy_figure_prompt("roadmap")).pack(side="left", padx=(10, 0))
        ttk.Button(actions, text="复制溯源版权提示词", command=lambda: self._copy_figure_prompt("source_trace")).pack(side="left", padx=(10, 0))
        ttk.Button(actions, text="合并 AI 输出包", command=self._merge_figure_output).pack(side="left", padx=(10, 0))
        ttk.Button(actions, text="刷新进度", command=self._refresh_figure_progress).pack(side="left", padx=(10, 0))
        files = ttk.Frame(card, style="Card.TFrame"); files.pack(fill="x", pady=(0, 10))
        ttk.Button(files, text="打开工作区", command=lambda: self._open_path(self._figure_workspace())).pack(side="left")
        ttk.Button(files, text="打开 prompts", command=lambda: self._open_path(self._figure_workspace() / "02_ai_prompts")).pack(side="left", padx=(10, 0))
        ttk.Button(files, text="打开范文包", command=lambda: self._open_path(self._figure_workspace() / "01_inputs" / "figure_examples.md")).pack(side="left", padx=(10, 0))
        ttk.Button(files, text="打开范文材料", command=lambda: self._open_path(self._figure_workspace() / "01_inputs" / "example_review_materials")).pack(side="left", padx=(10, 0))
        ttk.Button(files, text="打开输出模板", command=lambda: self._open_path(self._figure_workspace() / "07_roundtrip" / "OUTPUT_PACKAGE_TEMPLATE")).pack(side="left", padx=(10, 0))
        ttk.Button(files, text="打开路线图", command=lambda: self._open_path(self._figure_workspace() / "03_outputs" / "figure_execution_roadmap.md")).pack(side="left", padx=(10, 0))
        ttk.Button(files, text="打开配图清单", command=lambda: self._open_path(self._figure_workspace() / "05_audit" / "figure_inventory.csv")).pack(side="left", padx=(10, 0))
        ttk.Button(files, text="打开版权清单", command=lambda: self._open_path(self._figure_workspace() / "05_audit" / "permission_register.csv")).pack(side="left", padx=(10, 0))
        ttk.Button(files, text="打开图注", command=lambda: self._open_path(self._figure_workspace() / "03_outputs" / "figure_captions.md")).pack(side="left", padx=(10, 0))
        self.figure_status = tk.Label(
            card,
            text="等待生成配图工作区。",
            bg="#EFF6FF",
            fg=TEXT,
            font=("Microsoft YaHei UI", 10),
            wraplength=980,
            justify="left",
            anchor="w",
            padx=12,
            pady=10,
        )
        self.figure_status.pack(fill="x", pady=(4, 8))
        ttk.Label(card, text="运行日志", style="SectionTitle.TLabel").pack(anchor="w", pady=(10, 4))
        self.log_figures = self._log_box(card, height=12)
        self._load_figure_snapshot()

    def _render_manuscript_language_tab(self, parent: ttk.Frame) -> None:
        card = self._card(parent)
        card.pack(fill="both", expand=True, padx=2, pady=2)
        ttk.Label(card, text="全文级语言与逻辑精修：先合并完整英文 manuscript，再进入逐句事实核查", style="SectionTitle.TLabel").pack(anchor="w")
        self._dir_row(card, "Stage4 sections 根目录", "step10_manuscript_stage4_root")
        self._dir_row(card, "全文语言逻辑工作区", "step10_manuscript_workspace")
        self._entry_row(card, "稿件标题，可留空", "step10_manuscript_title")
        self._entry_row(card, "目标期刊/风格标签", "step10_target_journal")
        self._path_row(card, "范文/风格样例，可留空", "step10_style_examples", filetypes=(("Markdown / Text", "*.md *.txt"), ("All files", "*.*")))
        actions = ttk.Frame(card, style="Card.TFrame"); actions.pack(fill="x", pady=(14, 10))
        ttk.Button(actions, text="生成全文工作区", style="Primary.TButton", command=self._generate_manuscript_language_workspace).pack(side="left")
        ttk.Button(actions, text="复制全文精修提示词", command=self._copy_manuscript_language_prompt).pack(side="left", padx=(10, 0))
        ttk.Button(actions, text="生成线上精修包", command=self._make_manuscript_language_online_pack).pack(side="left", padx=(10, 0))
        ttk.Button(actions, text="合并线上返回包", command=self._merge_manuscript_language_online_output).pack(side="left", padx=(10, 0))
        ttk.Button(actions, text="刷新进度", command=self._refresh_manuscript_language_progress).pack(side="left", padx=(10, 0))
        files = ttk.Frame(card, style="Card.TFrame"); files.pack(fill="x", pady=(0, 10))
        ttk.Button(files, text="打开工作区", command=lambda: self._open_path(self._manuscript_language_workspace())).pack(side="left")
        ttk.Button(files, text="打开合并稿", command=lambda: self._open_path(self._manuscript_language_workspace() / "01_inputs" / "merged_manuscript_raw.md")).pack(side="left", padx=(10, 0))
        ttk.Button(files, text="打开精修稿", command=lambda: self._open_path(self._manuscript_language_workspace() / "03_outputs" / "manuscript_language_polished.md")).pack(side="left", padx=(10, 0))
        ttk.Button(files, text="打开 change log", command=lambda: self._open_path(self._manuscript_language_workspace() / "05_audit" / "language_logic_change_log.csv")).pack(side="left", padx=(10, 0))
        ttk.Button(files, text="打开 risk register", command=lambda: self._open_path(self._manuscript_language_workspace() / "05_audit" / "meaning_change_risk_register.csv")).pack(side="left", padx=(10, 0))
        self.manuscript_language_status = tk.Label(
            card,
            text="等待生成全文语言逻辑工作区。",
            bg="#EFF6FF",
            fg=TEXT,
            font=("Microsoft YaHei UI", 10),
            wraplength=980,
            justify="left",
            anchor="w",
            padx=12,
            pady=10,
        )
        self.manuscript_language_status.pack(fill="x", pady=(4, 8))
        ttk.Label(card, text="运行日志", style="SectionTitle.TLabel").pack(anchor="w", pady=(10, 4))
        self.log_manuscript_language = self._log_box(card, height=12)
        self._load_manuscript_language_snapshot()

    def _render_manuscript_factcheck_tab(self, parent: ttk.Frame) -> None:
        card = self._card(parent)
        card.pack(fill="both", expand=True, padx=2, pady=2)
        ttk.Label(card, text="全文级事实核查：基于语言与逻辑精修完成稿逐句核查", style="SectionTitle.TLabel").pack(anchor="w")
        self._dir_row(card, "语言逻辑工作区", "step10_factcheck_language_workspace")
        self._dir_row(card, "全文事实核查工作区", "step10_factcheck_workspace")
        info = tk.Label(
            card,
            text="输入必须是 03_outputs/manuscript_language_polished.md；meaning_change_risk_register.csv 会作为高优先级核查线索。事实核查只修事实边界，不再做风格重写。",
            bg=CARD_BG,
            fg=MUTED,
            font=("Microsoft YaHei UI", 10),
            wraplength=900,
            justify="left",
        )
        info.pack(anchor="w", pady=(6, 10))
        actions = ttk.Frame(card, style="Card.TFrame"); actions.pack(fill="x", pady=(8, 10))
        ttk.Button(actions, text="生成事实核查工作区", style="Primary.TButton", command=self._generate_manuscript_factcheck_workspace).pack(side="left")
        ttk.Button(actions, text="复制事实核查提示词", command=self._copy_manuscript_factcheck_prompt).pack(side="left", padx=(10, 0))
        ttk.Button(actions, text="合并核查输出包", command=self._merge_manuscript_factcheck_output).pack(side="left", padx=(10, 0))
        ttk.Button(actions, text="刷新进度", command=self._refresh_manuscript_factcheck_progress).pack(side="left", padx=(10, 0))
        files = ttk.Frame(card, style="Card.TFrame"); files.pack(fill="x", pady=(0, 10))
        ttk.Button(files, text="打开工作区", command=lambda: self._open_path(self._manuscript_factcheck_workspace())).pack(side="left")
        ttk.Button(files, text="打开 polished 输入", command=lambda: self._open_path(self._manuscript_factcheck_workspace() / "01_inputs" / "manuscript_language_polished.md")).pack(side="left", padx=(10, 0))
        ttk.Button(files, text="打开 sentence inventory", command=lambda: self._open_path(self._manuscript_factcheck_workspace() / "01_inputs" / "sentence_inventory.csv")).pack(side="left", padx=(10, 0))
        ttk.Button(files, text="打开 evidence audit", command=lambda: self._open_path(self._manuscript_factcheck_workspace() / "03_outputs" / "sentence_evidence_audit.csv")).pack(side="left", padx=(10, 0))
        ttk.Button(files, text="打开事实核查稿", command=lambda: self._open_path(self._manuscript_factcheck_workspace() / "03_outputs" / "manuscript_factchecked.md")).pack(side="left", padx=(10, 0))
        self.manuscript_factcheck_status = tk.Label(
            card,
            text="等待生成全文事实核查工作区。",
            bg="#EFF6FF",
            fg=TEXT,
            font=("Microsoft YaHei UI", 10),
            wraplength=980,
            justify="left",
            anchor="w",
            padx=12,
            pady=10,
        )
        self.manuscript_factcheck_status.pack(fill="x", pady=(4, 8))
        ttk.Label(card, text="运行日志", style="SectionTitle.TLabel").pack(anchor="w", pady=(10, 4))
        self.log_manuscript_factcheck = self._log_box(card, height=12)
        self._load_manuscript_factcheck_snapshot()

    def _render_stage5_local_tab(self, parent: ttk.Frame) -> None:
        card = self._card(parent)
        card.pack(fill="both", expand=True, padx=2, pady=2)
        ttk.Label(card, text="本地 AI 路线：生成并复制事实核查提示词", style="SectionTitle.TLabel").pack(anchor="w")
        self._dir_row(card, "Stage4 section 工作区", "step10_stage4_workspace")
        self._entry_row(card, "目标期刊/风格标签", "step10_target_journal")
        self._path_row(card, "范文/风格样例，可留空", "step10_style_examples", filetypes=(("Markdown / Text", "*.md *.txt"), ("All files", "*.*")))
        actions = ttk.Frame(card, style="Card.TFrame"); actions.pack(fill="x", pady=(14, 10))
        ttk.Button(actions, text="生成 Step10 工作区", style="Primary.TButton", command=self._generate_stage5_workspace).pack(side="left")
        ttk.Button(actions, text="复制本地事实核查提示词", command=self._copy_stage5_local_prompt).pack(side="left", padx=(10, 0))
        ttk.Button(actions, text="打开 Step10 工作区", command=lambda: self._open_path(self._stage5_dir())).pack(side="left", padx=(10, 0))
        ttk.Button(actions, text="打开 prompts", command=lambda: self._open_path(self._stage5_dir() / "02_ai_prompts")).pack(side="left", padx=(10, 0))
        ttk.Button(actions, text="刷新进度", command=self._refresh_stage5_progress).pack(side="left", padx=(10, 0))
        self.stage5_local_status = tk.Label(
            card,
            text="等待生成 Step10 工作区。",
            bg=CARD_BG,
            fg=MUTED,
            font=("Microsoft YaHei UI", 10),
            wraplength=900,
            justify="left",
        )
        self.stage5_local_status.pack(anchor="w", pady=(6, 8))
        ttk.Label(card, text="运行日志", style="SectionTitle.TLabel").pack(anchor="w", pady=(10, 4))
        self.log_stage5_local = self._log_box(card, height=12)
        self._load_stage5_snapshot()

    def _render_stage5_online_tab(self, parent: ttk.Frame) -> None:
        card = self._card(parent)
        card.pack(fill="both", expand=True, padx=2, pady=2)
        ttk.Label(card, text="线上/本地往返路线：语言精修输入包与输出合并", style="SectionTitle.TLabel").pack(anchor="w")
        self._readonly_path_row(card, "Stage4 section 工作区", "step10_stage4_workspace", command=lambda: self._open_path(self._stage5_stage4_workspace()))
        info = tk.Label(
            card,
            text="线上包包含本地 AI 已完成的 fact-check 表、FACT_CHECK_SUMMARY 和 section_factchecked_for_polish.md，并附带 target style examples。线上 AI 只做语言精修，不重新做事实核查；合并只进入 10_factcheck_polish/。",
            bg=CARD_BG,
            fg=MUTED,
            font=("Microsoft YaHei UI", 10),
            wraplength=900,
            justify="left",
        )
        info.pack(anchor="w", pady=(6, 10))
        actions = ttk.Frame(card, style="Card.TFrame"); actions.pack(fill="x", pady=(8, 10))
        ttk.Button(actions, text="生成线上精修包", style="Primary.TButton", command=self._make_stage5_online_pack).pack(side="left")
        ttk.Button(actions, text="合并精修输出包", command=self._merge_stage5_online_output).pack(side="left", padx=(10, 0))
        ttk.Button(actions, text="打开线上往返目录", command=lambda: self._open_path(self._stage5_dir() / "07_online_roundtrip")).pack(side="left", padx=(10, 0))
        ttk.Button(actions, text="打开输出模板/结果", command=lambda: self._open_path(self._stage5_dir() / "03_outputs")).pack(side="left", padx=(10, 0))
        self.stage5_online_status = tk.Label(
            card,
            text="等待本地事实核查完成后生成线上语言精修包。",
            bg=CARD_BG,
            fg=MUTED,
            font=("Microsoft YaHei UI", 10),
            wraplength=900,
            justify="left",
        )
        self.stage5_online_status.pack(anchor="w", pady=(6, 8))
        ttk.Label(card, text="运行日志", style="SectionTitle.TLabel").pack(anchor="w", pady=(10, 4))
        self.log_stage5_online = self._log_box(card, height=15)

    def _render_stage5_progress_tab(self, parent: ttk.Frame) -> None:
        card = self._card(parent)
        card.pack(fill="both", expand=True, padx=2, pady=2)
        ttk.Label(card, text="Step10 进度与审查文件", style="SectionTitle.TLabel").pack(anchor="w")
        actions = ttk.Frame(card, style="Card.TFrame"); actions.pack(fill="x", pady=(12, 8))
        ttk.Button(actions, text="刷新 Step10 进度", style="Primary.TButton", command=self._refresh_stage5_progress).pack(side="left")
        ttk.Button(actions, text="打开 fact-check CSV", command=lambda: self._open_path(self._stage5_dir() / "03_outputs" / "fact_checks" / "section_fact_check.csv")).pack(side="left", padx=(10, 0))
        ttk.Button(actions, text="打开事实交接稿", command=lambda: self._open_path(self._stage5_dir() / "03_outputs" / "fact_checks" / "section_factchecked_for_polish.md")).pack(side="left", padx=(10, 0))
        ttk.Button(actions, text="打开 claim issues", command=lambda: self._open_path(self._stage5_dir() / "05_audit" / "claim_issue_register.csv")).pack(side="left", padx=(10, 0))
        ttk.Button(actions, text="打开精修稿", command=lambda: self._open_path(self._stage5_dir() / "03_outputs" / "revised_sections" / "section_polished.md")).pack(side="left", padx=(10, 0))
        ttk.Button(actions, text="打开人工清单", command=lambda: self._open_path(self._stage5_dir() / "05_audit" / "human_review_checklist.md")).pack(side="left", padx=(10, 0))
        self.stage5_progress_status = tk.Label(
            card,
            text="Step10 进度：请点击刷新。",
            bg="#EFF6FF",
            fg=TEXT,
            font=("Microsoft YaHei UI", 10),
            wraplength=980,
            justify="left",
            anchor="w",
            padx=12,
            pady=10,
        )
        self.stage5_progress_status.pack(fill="x", pady=(4, 8))
        ttk.Label(card, text="运行日志", style="SectionTitle.TLabel").pack(anchor="w", pady=(10, 4))
        self.log_stage5_progress = self._log_box(card, height=12)
        self._load_stage5_snapshot()

    def _render_step07_legacy_tab(self, parent: ttk.Frame) -> None:
        notebook = ttk.Notebook(parent)
        notebook.pack(fill="both", expand=True)
        pack_tab = ttk.Frame(notebook); output_tab = ttk.Frame(notebook)
        notebook.add(pack_tab, text="旧07上传包")
        notebook.add(output_tab, text="旧07输出合并")
        self._render_step07_pack_tab(pack_tab)
        self._render_step07_outputs_tab(output_tab)

    def _render_step07_pack_tab(self, parent: ttk.Frame) -> None:
        card = self._card(parent)
        card.pack(fill="both", expand=True, padx=2, pady=2)
        ttk.Label(card, text="输入文件与目标章节", style="SectionTitle.TLabel").pack(anchor="w")
        self._path_row(card, "大纲文件 outline", "step07_outline", filetypes=(("Text / Markdown", "*.txt *.md"), ("All files", "*.*")))
        self._path_row(card, "文献库 Excel/CSV", "step07_library", filetypes=(("Excel / CSV", "*.xlsx *.xls *.csv"), ("All files", "*.*")))
        self._path_row(card, "06 合并分类表", "step07_classification", filetypes=(("CSV", "*.csv"), ("All files", "*.*")))
        self._entry_row(card, "当前写作章节号", "step07_section")
        self._entry_row(card, "Excel Sheet，可留空", "step07_sheet")
        self._entry_row(card, "max_papers", "step07_max_papers")
        self._entry_row(card, "备用批次大小", "step07_batch_size")
        row = ttk.Frame(card, style="Card.TFrame"); row.pack(fill="x", pady=4)
        tk.Checkbutton(row, text="纳入间接相关文献", variable=self.vars["step07_include_indirect"], bg=CARD_BG, fg=TEXT, activebackground=CARD_BG, selectcolor=CARD_BG).pack(anchor="w")
        self._dir_row(card, "材料包输出目录", "step07_outdir")
        actions = ttk.Frame(card, style="Card.TFrame"); actions.pack(fill="x", pady=(14, 10))
        ttk.Button(actions, text="生成章节材料包", style="Primary.TButton", command=self._generate_step07_pack).pack(side="left")
        ttk.Button(actions, text="复制 GPT Pro 操作说明", command=self._copy_step07_gpt_instructions).pack(side="left", padx=(10, 0))
        ttk.Button(actions, text="打开材料包目录", command=lambda: self._open_path(self._step07_section_dir())).pack(side="left", padx=(10, 0))
        self.step07_status = tk.Label(card, text="等待生成章节材料包。请先完成 06 并选择 step06_ai_classification_merged.csv。", bg=CARD_BG, fg=MUTED, font=("Microsoft YaHei UI", 10), justify="left", wraplength=900)
        self.step07_status.pack(anchor="w", pady=(6, 8))
        ttk.Label(card, text="运行日志", style="SectionTitle.TLabel").pack(anchor="w", pady=(10, 4))
        self.log_step07 = self._log_box(card, height=9)
        self._refresh_step07_summary()

    def _render_step07_outputs_tab(self, parent: ttk.Frame) -> None:
        card = self._card(parent)
        card.pack(fill="both", expand=True, padx=2, pady=2)
        ttk.Label(card, text="GPT Pro 章节分析结果", style="SectionTitle.TLabel").pack(anchor="w")
        self._dir_row(card, "AI 输出目录 outputs", "step07_outputs_dir")
        self._path_row(card, "合并后的章节分析表", "step07_merged_analysis", save=True, filetypes=(("CSV", "*.csv"), ("All files", "*.*")))
        actions = ttk.Frame(card, style="Card.TFrame"); actions.pack(fill="x", pady=(14, 10))
        ttk.Button(actions, text="扫描 outputs 文件", command=self._scan_step07_outputs).pack(side="left")
        ttk.Button(actions, text="合并章节分析结果", style="Primary.TButton", command=self._merge_step07_outputs).pack(side="left", padx=(10, 0))
        ttk.Button(actions, text="校验章节分析结果", command=self._validate_step07_analysis).pack(side="left", padx=(10, 0))
        ttk.Button(actions, text="打开 outputs", command=lambda: self._open_path(self.vars["step07_outputs_dir"].get())).pack(side="left", padx=(10, 0))
        info = tk.Label(card, text="把 GPT Pro 下载的 SECTION_x.x_ANALYSIS_RESULT.csv 放入 outputs/。这张表是 08 段落大纲与论点聚类的输入。", bg=CARD_BG, fg=MUTED, font=("Microsoft YaHei UI", 10), wraplength=900, justify="left")
        info.pack(anchor="w", pady=(4, 10))
        ttk.Label(card, text="运行日志", style="SectionTitle.TLabel").pack(anchor="w", pady=(10, 4))
        self.log_step07_merge = self._log_box(card, height=13)

    def _render_step07_queue_tab(self, parent: ttk.Frame) -> None:
        card = self._card(parent)
        card.pack(fill="both", expand=True, padx=2, pady=2)
        ttk.Label(card, text="全文下载 / 浏览器登录", style="SectionTitle.TLabel").pack(anchor="w")
        self._entry_row(card, "已有 ZoteroKey，可留空", "step07_resolve_item_key")
        self._entry_row(card, "DOI", "step07_resolve_doi")
        self._entry_row(card, "标题，可留空", "step07_resolve_title")
        self._combo_row(card, "publisher hint", "step07_resolve_publisher_hint", ("auto", "springer", "nature", "wiley", "acs", "rsc", "aaas_science", "generic"))
        self._entry_row(card, "目标分类/Collection", "step07_target_collection")
        self._entry_row(card, "目标标签，逗号分隔", "step07_resolve_tags")
        self._dir_row(card, "queue 根目录", "step07_queue_root")
        self._dir_row(card, "浏览器 profile 目录", "step07_browser_profile_dir")
        self._path_row(card, "最近生成的 plan", "step07_latest_plan", filetypes=(("JSON", "*.json"), ("All files", "*.*")))
        actions = ttk.Frame(card, style="Card.TFrame"); actions.pack(fill="x", pady=(14, 10))
        ttk.Button(actions, text="解析 DOI", command=self._step07_resolve_fulltext).pack(side="left")
        ttk.Button(actions, text="生成补文献入库提议", command=self._step07_propose_ingest).pack(side="left", padx=(10, 0))
        ttk.Button(actions, text="生成补全文计划", style="Primary.TButton", command=self._step07_propose_fulltext).pack(side="left", padx=(10, 0))
        ttk.Button(actions, text="扫描 queue", command=self._step07_scan_queue).pack(side="left", padx=(10, 0))
        ttk.Button(actions, text="仅下载/生成 bundle", command=lambda: self._step07_execute_queue_plan(auto_apply=False, prefer_browser=True)).pack(side="left", padx=(10, 0))
        ttk.Button(actions, text="打开当前 DOI", command=self._step07_browser_session_open_current_doi).pack(side="left", padx=(10, 0))
        ttk.Button(actions, text="执行并自动挂回 Zotero", style="Primary.TButton", command=lambda: self._step07_execute_queue_plan(auto_apply=True, prefer_browser=True)).pack(side="left", padx=(10, 0))
        ttk.Button(actions, text="打开 queue", command=lambda: self._open_path(self.vars["step07_queue_root"].get())).pack(side="left", padx=(10, 0))
        info = tk.Label(card, text="本地浏览器只使用你自己的机构登录 / CARSI / OpenAthens / cookies。GUI 执行时不会阻塞等待密码；如果 report 显示 login_required，请先打开浏览器完成登录，再继续执行计划。", bg=CARD_BG, fg=MUTED, font=("Microsoft YaHei UI", 10), wraplength=900, justify="left")
        info.pack(anchor="w", pady=(4, 10))
        result = tk.Label(card, textvariable=self.vars["step07_browser_result"], bg="#F9FAFB", fg=TEXT, font=("Microsoft YaHei UI", 10), wraplength=900, justify="left", anchor="w", padx=12, pady=10)
        result.pack(fill="x", pady=(0, 10))
        ttk.Label(card, text="运行日志", style="SectionTitle.TLabel").pack(anchor="w", pady=(10, 4))
        self.log_step07_queue = self._log_box(card, height=12)
    def _render_fileflow_tab(self, parent: ttk.Frame, step: WorkflowStep) -> None:
        card = self._card(parent)
        card.pack(fill="both", expand=True, padx=2, pady=2)
        ttk.Label(card, text="本步骤文件流", style="SectionTitle.TLabel").pack(anchor="w")
        self._paragraph(card, "这个页面用于提醒用户：每一步结束时必须留下哪些文件，才能进入下一步。")
        io = ttk.Frame(card, style="Card.TFrame")
        io.pack(fill="both", expand=True, pady=(12, 0))
        self._list_panel(io, "输入文件", step.inputs).pack(side="left", fill="both", expand=True, padx=(0, 8))
        self._list_panel(io, "输出文件", step.outputs).pack(side="left", fill="both", expand=True, padx=(8, 0))

        manifest = tk.Label(
            card,
            text="建议项目后续加入 manifest.json：记录每个输出文件来自哪一步、用的哪个 prompt、哪个 AI 模型、是否经过人工复核。GUI 可读取 manifest 自动判断下一步是否可开始。",
            bg=CARD_BG,
            fg=PRIMARY,
            font=("Microsoft YaHei UI", 10, "bold"),
            wraplength=900,
            justify="left",
        )
        manifest.pack(anchor="w", pady=(18, 0))

    def _card(self, parent: tk.Widget, pad: int = 20) -> tk.Frame:
        # A plain tk.Frame is used here so the card border/background stays visible
        # across Windows, macOS, and Linux Tk themes. Child widgets are packed
        # directly into this frame.
        return tk.Frame(
            parent,
            bg=CARD_BG,
            padx=pad,
            pady=pad,
            highlightbackground=BORDER,
            highlightthickness=1,
        )

    def _mini_panel(self, parent: tk.Widget, title: str, text: str) -> tk.Frame:
        f = tk.Frame(parent, bg="#F9FAFB", highlightbackground=BORDER, highlightthickness=1)
        tk.Label(f, text=title, bg="#F9FAFB", fg=TEXT, font=("Microsoft YaHei UI", 10, "bold")).pack(anchor="w", padx=12, pady=(10, 4))
        tk.Label(f, text=text, bg="#F9FAFB", fg=MUTED, font=("Microsoft YaHei UI", 9), wraplength=250, justify="left").pack(anchor="w", padx=12, pady=(0, 12))
        return f

    def _list_panel(self, parent: tk.Widget, title: str, items: tuple[str, ...]) -> tk.Frame:
        f = tk.Frame(parent, bg="#F9FAFB", highlightbackground=BORDER, highlightthickness=1)
        tk.Label(f, text=title, bg="#F9FAFB", fg=TEXT, font=("Microsoft YaHei UI", 10, "bold")).pack(anchor="w", padx=12, pady=(10, 6))
        for item in items:
            tk.Label(f, text=f"• {item}", bg="#F9FAFB", fg=TEXT, font=("Microsoft YaHei UI", 9), wraplength=420, justify="left").pack(anchor="w", padx=12, pady=2)
        return f

    def _paragraph(self, parent: tk.Widget, text: str) -> None:
        tk.Label(parent, text=text, bg=CARD_BG, fg=MUTED, font=("Microsoft YaHei UI", 10), wraplength=940, justify="left").pack(anchor="w", pady=(8, 0))

    def _status_badge(self, parent: tk.Widget, status: str) -> tk.Label:
        color = SUCCESS if status == "已实现" else WARNING if status == "下一步建议" else MUTED
        return tk.Label(parent, text=status, bg="#F3F4F6", fg=color, font=("Microsoft YaHei UI", 9, "bold"), padx=10, pady=4)

    def _log_box(self, parent: tk.Widget, height: int = 8) -> ScrolledText:
        box = ScrolledText(parent, height=height, bg="#0F172A", fg="#E5E7EB", insertbackground="#E5E7EB", relief="flat", font=("Consolas", 9), wrap="word")
        box.pack(fill="both", expand=True)
        return box

    def _mcp_default_path(self, transport: str) -> str:
        return "/mcp" if (transport or "").strip() == "streamable-http" else "/sse/"

    def _normalize_public_mcp_url(self, value: str, transport: str) -> str:
        raw = (value or "").strip() or "https://mcp.cayflower.top"
        path = self._mcp_default_path(transport)
        parsed = urlsplit(raw)
        if not parsed.scheme:
            # treat bare host or host/path as https
            raw = "https://" + raw.lstrip("/")
            parsed = urlsplit(raw)
        base_path = parsed.path or ""
        normalized_path = path
        if base_path and base_path not in {"/mcp", "/mcp/", "/sse", "/sse/", ""}:
            # preserve custom non-MCP prefixes, but replace terminal MCP segment if present
            lowered = base_path.lower().rstrip("/")
            if lowered.endswith("/mcp") or lowered.endswith("/sse"):
                normalized_path = base_path[: base_path.rfind("/")] + path
            else:
                normalized_path = base_path.rstrip("/") + path
        normalized = urlunsplit((parsed.scheme or "https", parsed.netloc, normalized_path, "", ""))
        return normalized

    def _refresh_remote_public_url(self, *_args) -> None:
        try:
            current = self.vars["mcp_remote_public_url"].get()
            transport = self.vars["mcp_remote_transport"].get()
            normalized = self._normalize_public_mcp_url(current, transport)
            if normalized != current:
                self.vars["mcp_remote_public_url"].set(normalized)
        except Exception:
            pass

    def _build_mcp_bar(self, parent: tk.Widget) -> None:
        bar = self._card(parent, pad=10)
        bar.pack(fill="x", padx=24, pady=(0, 12))
        row = ttk.Frame(bar, style="Card.TFrame")
        row.pack(fill="x")
        self._mcp_switch_row(row, "本地 MCP", "mcp_local_enabled", lambda: self._open_mcp_settings_dialog("local"), self._copy_local_mcp_command).pack(side="left", fill="x", expand=True, padx=(0, 8))
        self._mcp_switch_row(row, "远程 MCP", "mcp_remote_enabled", lambda: self._open_mcp_settings_dialog("remote"), self._copy_remote_mcp_url).pack(side="left", fill="x", expand=True, padx=(8, 0))
        self._browser_session_toolbar(row).pack(side="left", padx=(12, 0))

    def _browser_session_toolbar(self, parent: tk.Widget) -> tk.Frame:
        f = tk.Frame(parent, bg="#F9FAFB", highlightbackground=BORDER, highlightthickness=1)
        inner = tk.Frame(f, bg="#F9FAFB")
        inner.pack(fill="x", padx=8, pady=8)
        tk.Checkbutton(inner, text="◉", variable=self.vars["step07_browser_session_enabled"], indicatoron=False, width=3, bg="#E5E7EB", fg=TEXT, activebackground=LIGHT_BLUE, selectcolor=LIGHT_BLUE, relief="flat", bd=0).pack(side="left")
        ttk.Button(inner, text="▣", width=3, command=lambda: self._step07_browser_session_start(open_logins=False)).pack(side="left", padx=(6, 0))
        ttk.Button(inner, text="⇥", width=3, command=lambda: self._step07_browser_session_start(open_logins=True)).pack(side="left", padx=(6, 0))
        ttk.Button(inner, text="↗", width=3, command=self._step07_browser_session_open_current_doi).pack(side="left", padx=(6, 0))
        ttk.Button(inner, text="✓", width=3, command=self._step07_browser_session_status).pack(side="left", padx=(6, 0))
        return f

    def _mcp_switch_row(self, parent: tk.Widget, title: str, enabled_key: str, settings_cmd, copy_cmd) -> tk.Frame:
        f = tk.Frame(parent, bg="#F9FAFB", highlightbackground=BORDER, highlightthickness=1)
        inner = tk.Frame(f, bg="#F9FAFB")
        inner.pack(fill="x", padx=10, pady=8)
        tk.Label(inner, text=title, bg="#F9FAFB", fg=TEXT, font=("Microsoft YaHei UI", 10, "bold")).pack(side="left")
        tk.Checkbutton(inner, text="开", variable=self.vars[enabled_key], indicatoron=False, width=4, bg="#E5E7EB", fg=TEXT, activebackground=LIGHT_BLUE, selectcolor=LIGHT_BLUE, relief="flat", bd=0).pack(side="left", padx=(8, 0))
        ttk.Button(inner, text="设置", command=settings_cmd).pack(side="right")
        ttk.Button(inner, text="复制", command=copy_cmd).pack(side="right", padx=(0, 8))
        return f

    def _open_mcp_settings_dialog(self, kind: str) -> None:
        win = tk.Toplevel(self)
        win.title("MCP 设置")
        win.transient(self)
        win.grab_set()
        win.configure(bg=APP_BG)
        win.resizable(False, False)
        card = self._card(win, pad=16)
        card.pack(fill="both", expand=True, padx=16, pady=16)
        is_remote = kind == "remote"
        ttk.Label(card, text=("远程 MCP 设置" if is_remote else "本地 MCP 设置"), style="SectionTitle.TLabel").pack(anchor="w")
        prefix = "mcp_remote_" if is_remote else "mcp_local_"
        self._combo_row(card, "Transport", prefix + "transport", ("sse", "streamable-http"))
        self._entry_row(card, "Host", prefix + "host")
        self._entry_row(card, "Port", prefix + "port")
        if is_remote:
            self._entry_row(card, "Public URL", prefix + "public_url")
        btns = ttk.Frame(card, style="Card.TFrame")
        btns.pack(fill="x", pady=(12, 0))
        ttk.Button(btns, text="复制启动命令", command=(self._copy_remote_mcp_command if is_remote else self._copy_local_mcp_command)).pack(side="left")
        if is_remote:
            ttk.Button(btns, text="复制 Connector URL", command=self._copy_remote_mcp_url).pack(side="left", padx=(10, 0))
        ttk.Button(btns, text="关闭", command=win.destroy).pack(side="right")

    def _path_row(self, parent: tk.Widget, label: str, key: str, save: bool = False, filetypes=(('All files', '*.*'),)) -> None:
        row = ttk.Frame(parent, style="Card.TFrame")
        row.pack(fill="x", pady=4)
        tk.Label(row, text=label, bg=CARD_BG, fg=TEXT, font=("Microsoft YaHei UI", 10), width=20, anchor="w").pack(side="left")
        ttk.Entry(row, textvariable=self.vars[key]).pack(side="left", fill="x", expand=True, padx=(8, 8))
        if save:
            cmd = lambda: self._choose_save_file(key, filetypes)
        else:
            cmd = lambda: self._choose_file(key, filetypes)
        ttk.Button(row, text="选择", command=cmd).pack(side="left")

    def _dir_row(self, parent: tk.Widget, label: str, key: str) -> None:
        row = ttk.Frame(parent, style="Card.TFrame")
        row.pack(fill="x", pady=4)
        tk.Label(row, text=label, bg=CARD_BG, fg=TEXT, font=("Microsoft YaHei UI", 10), width=20, anchor="w").pack(side="left")
        ttk.Entry(row, textvariable=self.vars[key]).pack(side="left", fill="x", expand=True, padx=(8, 8))
        ttk.Button(row, text="选择", command=lambda: self._choose_dir(key)).pack(side="left")

    def _path_or_dir_row(self, parent: tk.Widget, label: str, key: str, filetypes=(('All files', '*.*'),)) -> None:
        row = ttk.Frame(parent, style="Card.TFrame")
        row.pack(fill="x", pady=4)
        tk.Label(row, text=label, bg=CARD_BG, fg=TEXT, font=("Microsoft YaHei UI", 10), width=20, anchor="w").pack(side="left")
        ttk.Entry(row, textvariable=self.vars[key]).pack(side="left", fill="x", expand=True, padx=(8, 8))
        ttk.Button(row, text="选文件", command=lambda: self._choose_file(key, filetypes)).pack(side="left")
        ttk.Button(row, text="选目录", command=lambda: self._choose_dir(key)).pack(side="left", padx=(6, 0))

    def _readonly_path_row(self, parent: tk.Widget, label: str, key: str, command=None) -> None:
        row = ttk.Frame(parent, style="Card.TFrame")
        row.pack(fill="x", pady=4)
        tk.Label(row, text=label, bg=CARD_BG, fg=TEXT, font=("Microsoft YaHei UI", 10), width=20, anchor="w").pack(side="left")
        ttk.Entry(row, textvariable=self.vars[key], state="readonly").pack(side="left", fill="x", expand=True, padx=(8, 8))
        if command is not None:
            ttk.Button(row, text="打开", command=command).pack(side="left")

    def _entry_row(self, parent: tk.Widget, label: str, key: str, show: str | None = None) -> None:
        row = ttk.Frame(parent, style="Card.TFrame")
        row.pack(fill="x", pady=4)
        tk.Label(row, text=label, bg=CARD_BG, fg=TEXT, font=("Microsoft YaHei UI", 10), width=20, anchor="w").pack(side="left")
        kwargs = {"textvariable": self.vars[key]}
        if show:
            kwargs["show"] = show
        ttk.Entry(row, **kwargs).pack(side="left", fill="x", expand=True, padx=(8, 8))

    def _combo_row(self, parent: tk.Widget, label: str, key: str, values: tuple[str, ...]) -> None:
        row = ttk.Frame(parent, style="Card.TFrame")
        row.pack(fill="x", pady=4)
        tk.Label(row, text=label, bg=CARD_BG, fg=TEXT, font=("Microsoft YaHei UI", 10), width=20, anchor="w").pack(side="left")
        ttk.Combobox(row, textvariable=self.vars[key], values=values, state="readonly").pack(side="left", fill="x", expand=True, padx=(8, 8))

    def _choose_file(self, key: str, filetypes) -> None:
        path = filedialog.askopenfilename(filetypes=filetypes)
        if path:
            self.vars[key].set(path)

    def _choose_save_file(self, key: str, filetypes) -> None:
        path = filedialog.asksaveasfilename(filetypes=filetypes)
        if path:
            self.vars[key].set(path)

    def _choose_dir(self, key: str) -> None:
        path = filedialog.askdirectory()
        if path:
            self.vars[key].set(path)

    def _append_log(self, box: ScrolledText | None, msg: str) -> None:
        if box is None:
            return
        ts = datetime.now().strftime("%H:%M:%S")
        box.insert("end", f"[{ts}] {msg}\n")
        box.see("end")
        box.update_idletasks()

    def _safe(self, logbox: ScrolledText | None, func, success_msg: str = "完成") -> None:
        try:
            func()
            self._append_log(logbox, success_msg)
        except Exception as exc:
            detail = traceback.format_exc()
            self._append_log(logbox, f"ERROR: {exc}\n{detail}")
            messagebox.showerror("运行失败", f"{exc}\n\n详情已写入日志。")

    def _sync_step06_paths_from_outdir(self, *_args: object) -> None:
        outdir = self.vars["outdir"].get().strip()
        if not outdir:
            return
        base = Path(outdir)
        zotero_dir = base / "zotero_plan"
        self.vars["ai_outputs_dir"].set(str(base / "outputs"))
        self.vars["merged_table"].set(str(base / "step06_ai_classification_merged.csv"))
        self.vars["sync_report"].set(str(zotero_dir / "zotero_web_api_sync_report.csv"))
        self.vars["zotero_plan"].set(str(zotero_dir / "zotero_update_plan.json"))
        self.vars["zotero_local_js"].set(str(zotero_dir / "zotero_update_plan_local_apply.js"))

    def _sync_stage4_workspace_dir(self, *_args: object) -> None:
        section = self.vars["step07_section"].get().strip() or "2.1"
        outdir = self.vars["step07_stage4_outdir"].get().strip() or "runs/stage4_sections"
        self.vars["step07_stage4_workspace"].set(str(Path(outdir) / section_slug(section)))
        if "step10_stage4_workspace" in self.vars:
            self.vars["step10_stage4_workspace"].set(str(Path(outdir) / section_slug(section)))
        if "step10_manuscript_stage4_root" in self.vars:
            root = Path(outdir)
            language_ws = default_manuscript_language_workspace(root)
            self.vars["step10_manuscript_stage4_root"].set(str(root))
            self.vars["step10_manuscript_workspace"].set(str(language_ws))
            if "step10_factcheck_language_workspace" in self.vars:
                self.vars["step10_factcheck_language_workspace"].set(str(language_ws))
                self.vars["step10_factcheck_workspace"].set(str(default_manuscript_factcheck_workspace(language_ws)))
        if "step11_reference_map" in self.vars:
            ref_map = Path(outdir) / "GLOBAL_RE_REGISTRY.csv"
            if not self.vars["step11_reference_map"].get().strip() or self.vars["step11_reference_map"].get().strip().endswith("GLOBAL_RE_REGISTRY.csv"):
                self.vars["step11_reference_map"].set(str(ref_map))

    def _manuscript_language_stage4_root(self) -> Path:
        raw = self.vars["step10_manuscript_stage4_root"].get().strip() or self.vars["step07_stage4_outdir"].get().strip() or "runs/stage4_sections"
        return Path(raw)

    def _manuscript_language_workspace(self) -> Path:
        raw = self.vars["step10_manuscript_workspace"].get().strip()
        return Path(raw) if raw else default_manuscript_language_workspace(self._manuscript_language_stage4_root())

    def _manuscript_language_prompt_path(self) -> Path:
        return self._manuscript_language_workspace() / "02_ai_prompts" / "MANUSCRIPT_LANGUAGE_LOGIC_POLISH_PROMPT.md"

    def _manuscript_factcheck_language_workspace(self) -> Path:
        raw = self.vars["step10_factcheck_language_workspace"].get().strip() or self.vars["step10_manuscript_workspace"].get().strip()
        return Path(raw) if raw else self._manuscript_language_workspace()

    def _manuscript_factcheck_workspace(self) -> Path:
        raw = self.vars["step10_factcheck_workspace"].get().strip()
        return Path(raw) if raw else default_manuscript_factcheck_workspace(self._manuscript_factcheck_language_workspace())

    def _manuscript_factcheck_prompt_path(self) -> Path:
        return self._manuscript_factcheck_workspace() / "02_ai_prompts" / "MANUSCRIPT_FACTCHECK_PROMPT.md"

    def _figure_workspace(self) -> Path:
        raw = self.vars["step11_workspace"].get().strip()
        return Path(raw) if raw else default_figure_workspace(Path.cwd())

    def _figure_prompt_path(self, kind: str) -> Path:
        names = {
            "example_digest": "FIGURE_EXAMPLE_DIGEST_PROMPT.md",
            "strategy": "FIGURE_STRATEGY_ANALYSIS_PROMPT.md",
            "roadmap": "FIGURE_EXECUTION_ROADMAP_PROMPT.md",
            "source_trace": "FIGURE_SOURCE_TRACE_AND_PERMISSION_PROMPT.md",
        }
        return self._figure_workspace() / "02_ai_prompts" / names[kind]

    def _optional_figure_input_path(self, var_name: str, label: str) -> str | None:
        raw = self.vars[var_name].get().strip()
        if not raw:
            return None
        if Path(raw).expanduser().exists():
            return raw
        self._append_log(self.log_figures if hasattr(self, "log_figures") else None, f"WARNING: {label} 路径不存在，先生成占位输入：{raw}")
        return None

    def _format_figure_progress_summary(self, progress: dict) -> str:
        if not progress or progress.get("overall_status") == "not_created":
            return "配图：尚未创建工作区。"
        lines = [
            f"配图状态：{progress.get('overall_status')}",
            f"example materials={progress.get('example_material_files', 0)}；figures={progress.get('figure_rows', 0)}；source images={progress.get('source_image_rows', 0)}；permissions={progress.get('permission_rows', 0)}；open permissions={progress.get('open_permissions', 0)}",
            f"strategy={'done' if progress.get('strategy_report_ready') else 'missing'}；roadmap={'done' if progress.get('execution_roadmap_ready') else 'missing'}；captions={'done' if progress.get('captions_ready') else 'missing'}",
        ]
        missing = progress.get("missing_inputs") or []
        if missing:
            lines.append("缺少输入：" + ", ".join(missing))
        next_actions = progress.get("next_actions") or []
        if next_actions:
            lines.append("下一步：" + next_actions[0])
        return "\n".join(lines)

    def _update_figure_widgets(self, progress: dict) -> None:
        if not hasattr(self, "figure_status"):
            return
        text = self._format_figure_progress_summary(progress)
        status = progress.get("overall_status", "")
        color = SUCCESS if status == "figures_ready_for_submission_check" else (WARNING if status in {"missing_required_inputs", "figures_need_permission_closure"} else TEXT)
        bg = "#ECFDF5" if color == SUCCESS else ("#FFF7ED" if color == WARNING else "#EFF6FF")
        extra = ""
        example_prompt = self._figure_prompt_path("example_digest")
        strategy = self._figure_prompt_path("strategy")
        if example_prompt.exists():
            extra = f"\n范文整理提示词：{example_prompt}"
        if strategy.exists():
            extra += f"\n策略提示词：{strategy}"
        self.figure_status.configure(text=text + extra, fg=color, bg=bg)

    def _load_figure_snapshot(self) -> None:
        progress_file = self._figure_workspace() / "figure_progress.json"
        if not progress_file.exists():
            self._update_figure_widgets({"overall_status": "not_created"})
            return
        try:
            progress = json.loads(progress_file.read_text(encoding="utf-8"))
        except Exception:
            progress = {"overall_status": "not_created"}
        self._update_figure_widgets(progress)

    def _generate_figure_workspace(self) -> None:
        def run() -> None:
            result = make_figure_workspace(
                outdir=self._figure_workspace(),
                manuscript=self._optional_figure_input_path("step11_manuscript", "论文全文"),
                figure_examples=self._optional_figure_input_path("step11_figure_examples", "配图范文"),
                figure_example_materials=self._optional_figure_input_path("step11_example_materials", "原始范文 PDF 或材料目录"),
                reference_map=self._optional_figure_input_path("step11_reference_map", "RE / 文献映射"),
                title=self.vars["step11_title"].get().strip(),
                target_journal=self.vars["step11_target_journal"].get().strip(),
                figure_requirements=self.vars["step11_figure_requirements"].get().strip(),
            )
            self.vars["step11_workspace"].set(str(result.workspace))
            self._append_log(self.log_figures if hasattr(self, "log_figures") else None, f"配图工作区已生成：{result.workspace}")
            self._append_log(self.log_figures if hasattr(self, "log_figures") else None, f"范文整理提示词：{result.example_digest_prompt_file}")
            self._append_log(self.log_figures if hasattr(self, "log_figures") else None, f"策略提示词：{result.strategy_prompt_file}")
            self._append_log(self.log_figures if hasattr(self, "log_figures") else None, f"路线图提示词：{result.roadmap_prompt_file}")
            self._update_figure_widgets(refresh_figure_progress(result.workspace))
        self._safe(self.log_figures if hasattr(self, "log_figures") else None, run)

    def _copy_figure_prompt(self, kind: str) -> None:
        path = self._figure_prompt_path(kind)
        if not path.exists():
            messagebox.showwarning("未找到提示词", f"请先生成配图工作区。\n缺少：{path}")
            return
        text = path.read_text(encoding="utf-8")
        if not text.strip():
            messagebox.showwarning("提示词为空", f"提示词为空：{path}")
            return
        self.clipboard_clear()
        self.clipboard_append(text)
        messagebox.showinfo("已复制", f"已复制配图提示词：{path.name}")

    def _make_figure_strategy_online_pack(self, include_images: bool = False) -> None:
        workspace = self._figure_workspace()
        if not (workspace / "figure_workspace_manifest.json").exists():
            messagebox.showwarning("未找到工作区", "请先生成配图工作区。")
            return

        def run() -> None:
            result = make_figure_strategy_online_pack(workspace, include_example_images=include_images)
            mode = "范文+图" if include_images else "范文"
            self._append_log(self.log_figures if hasattr(self, "log_figures") else None, f"策略线上输入包（{mode}）：{result.zip_file}")
            self._append_log(self.log_figures if hasattr(self, "log_figures") else None, f"解压目录：{result.pack_dir}")
            self._open_path(result.zip_file.parent)
            self._update_figure_widgets(refresh_figure_progress(workspace))
        self._safe(self.log_figures if hasattr(self, "log_figures") else None, run)

    def _merge_figure_output(self) -> None:
        workspace = self._figure_workspace()
        if not (workspace / "figure_workspace_manifest.json").exists():
            messagebox.showwarning("未找到工作区", "请先生成配图工作区。")
            return
        path = filedialog.askopenfilename(
            title="选择配图 AI 返回输出包 zip",
            filetypes=(("Zip package", "*.zip"), ("All files", "*.*")),
        )
        if not path:
            folder = filedialog.askdirectory(title="或选择配图 AI 返回输出目录")
            path = folder or ""
        if not path:
            return

        def run() -> None:
            result = merge_figure_output(workspace, path)
            self._append_log(self.log_figures if hasattr(self, "log_figures") else None, f"已合并配图输出包：{result.source}")
            self._append_log(self.log_figures if hasattr(self, "log_figures") else None, f"Markdown：{len(result.copied_markdown_outputs)}；CSV：{len(result.merged_csv_outputs)}；TODO：{len(result.appended_todo_files)}")
            self._update_figure_widgets(result.progress)
        self._safe(self.log_figures if hasattr(self, "log_figures") else None, run)

    def _refresh_figure_progress(self) -> None:
        def run() -> None:
            progress = refresh_figure_progress(self._figure_workspace())
            self._append_log(self.log_figures if hasattr(self, "log_figures") else None, self._format_figure_progress_summary(progress))
            self._update_figure_widgets(progress)
        self._safe(self.log_figures if hasattr(self, "log_figures") else None, run)

    def _format_manuscript_language_progress_summary(self, progress: dict) -> str:
        if not progress or progress.get("overall_status") == "not_created":
            return "全文语言逻辑精修：尚未创建工作区。"
        lines = [
            f"全文语言逻辑状态：{progress.get('overall_status')}",
            f"sections={progress.get('section_count', 0)}；source rows={progress.get('source_rows', 0)}",
            f"merged={'done' if progress.get('merged_manuscript_ready') else 'missing'}；polished={'done' if progress.get('polished_manuscript_ready') else 'missing'}；report={'done' if progress.get('revision_report_ready') else 'missing'}",
            f"change rows={progress.get('language_logic_change_rows', 0)}；logic issues={progress.get('language_logic_issue_rows', 0)}；meaning-change risks={progress.get('meaning_change_risk_rows', 0)}；CJK chars in polished={progress.get('cjk_chars_in_polished_manuscript', 0)}",
        ]
        next_actions = progress.get("next_actions") or []
        if next_actions:
            lines.append("下一步：" + next_actions[0])
        return "\n".join(lines)

    def _update_manuscript_language_widgets(self, progress: dict) -> None:
        if not hasattr(self, "manuscript_language_status"):
            return
        text = self._format_manuscript_language_progress_summary(progress)
        status = progress.get("overall_status", "")
        color = SUCCESS if status in {"manuscript_language_logic_ready_for_factcheck", "manuscript_language_logic_ready_for_factcheck_planning"} else (WARNING if status in {"polished_manuscript_contains_non_english_text", "polished_manuscript_missing_change_log"} else TEXT)
        bg = "#ECFDF5" if color == SUCCESS else ("#FFF7ED" if color == WARNING else "#EFF6FF")
        prompt = self._manuscript_language_prompt_path()
        extra = f"\n全文精修提示词：{prompt}" if prompt.exists() else ""
        self.manuscript_language_status.configure(text=text + extra, fg=color, bg=bg)

    def _load_manuscript_language_snapshot(self) -> None:
        progress_file = self._manuscript_language_workspace() / "manuscript_language_progress.json"
        if not progress_file.exists():
            self._update_manuscript_language_widgets({"overall_status": "not_created"})
            return
        try:
            progress = json.loads(progress_file.read_text(encoding="utf-8"))
        except Exception:
            progress = {"overall_status": "not_created"}
        self._update_manuscript_language_widgets(progress)

    def _generate_manuscript_language_workspace(self) -> None:
        def run() -> None:
            stage4_root = self._manuscript_language_stage4_root()
            if not stage4_root.exists():
                raise FileNotFoundError(f"找不到 Stage4 sections 根目录：{stage4_root}")
            style = self.vars["step10_style_examples"].get().strip() or None
            if style and not Path(style).exists():
                raise FileNotFoundError(f"范文/风格样例不存在：{style}")
            result = make_manuscript_language_workspace(
                stage4_root,
                outdir=self._manuscript_language_workspace(),
                title=self.vars["step10_manuscript_title"].get().strip(),
                target_journal=self.vars["step10_target_journal"].get().strip(),
                style_examples=style,
                writing_language=self.vars["step07_stage4_language"].get().strip() or "English",
                prefer_stage5=bool(self.vars["step10_manuscript_prefer_stage5"].get()),
            )
            self.vars["step10_manuscript_workspace"].set(str(result.workspace))
            self.vars["step10_factcheck_language_workspace"].set(str(result.workspace))
            self.vars["step10_factcheck_workspace"].set(str(default_manuscript_factcheck_workspace(result.workspace)))
            self._append_log(self.log_manuscript_language if hasattr(self, "log_manuscript_language") else None, f"全文语言逻辑工作区已生成：{result.workspace}")
            self._append_log(self.log_manuscript_language if hasattr(self, "log_manuscript_language") else None, f"合并稿：{result.merged_manuscript_file}")
            self._append_log(self.log_manuscript_language if hasattr(self, "log_manuscript_language") else None, f"提示词：{result.prompt_file}")
            self._append_log(self.log_manuscript_language if hasattr(self, "log_manuscript_language") else None, f"合并 section 数：{result.section_count}")
            self._update_manuscript_language_widgets(refresh_manuscript_language_progress(result.workspace))
        self._safe(self.log_manuscript_language if hasattr(self, "log_manuscript_language") else None, run)

    def _copy_manuscript_language_prompt(self) -> None:
        path = self._manuscript_language_prompt_path()
        if not path.exists():
            messagebox.showwarning("未找到提示词", f"请先生成全文语言逻辑工作区。\n缺少：{path}")
            return
        text = path.read_text(encoding="utf-8")
        self.clipboard_clear()
        self.clipboard_append(text)
        messagebox.showinfo("已复制", f"已复制全文语言逻辑精修提示词：{path.name}")

    def _make_manuscript_language_online_pack(self) -> None:
        def run() -> None:
            stage4_root = self._manuscript_language_stage4_root()
            if not stage4_root.exists():
                raise FileNotFoundError(f"找不到 Stage4 sections 根目录：{stage4_root}")
            style = self.vars["step10_style_examples"].get().strip() or None
            if style and not Path(style).exists():
                raise FileNotFoundError(f"范文/风格样例不存在：{style}")
            result = make_manuscript_language_online_pack(
                stage4_root,
                workspace_outdir=self._manuscript_language_workspace(),
                title=self.vars["step10_manuscript_title"].get().strip(),
                target_journal=self.vars["step10_target_journal"].get().strip(),
                style_examples=style,
                writing_language=self.vars["step07_stage4_language"].get().strip() or "English",
                prefer_stage5=bool(self.vars["step10_manuscript_prefer_stage5"].get()),
            )
            self.vars["step10_manuscript_workspace"].set(str(result.workspace))
            self.vars["step10_factcheck_language_workspace"].set(str(result.workspace))
            self.vars["step10_factcheck_workspace"].set(str(default_manuscript_factcheck_workspace(result.workspace)))
            self._append_log(self.log_manuscript_language if hasattr(self, "log_manuscript_language") else None, f"全文线上语言逻辑精修包已生成：{result.zip_file}")
            self._append_log(self.log_manuscript_language if hasattr(self, "log_manuscript_language") else None, f"线上 prompt：{result.prompt_file}")
            self._open_path(result.zip_file.parent)
            self._update_manuscript_language_widgets(refresh_manuscript_language_progress(result.workspace))
        self._safe(self.log_manuscript_language if hasattr(self, "log_manuscript_language") else None, run)

    def _merge_manuscript_language_online_output(self) -> None:
        workspace = self._manuscript_language_workspace()
        if not (workspace / "manuscript_language_manifest.json").exists():
            messagebox.showwarning("未找到工作区", "请先生成全文语言逻辑工作区。")
            return
        path = filedialog.askopenfilename(
            title="选择全文语言逻辑线上 AI 返回输出包 zip",
            filetypes=(("Zip package", "*.zip"), ("All files", "*.*")),
        )
        if not path:
            folder = filedialog.askdirectory(title="或选择全文语言逻辑线上 AI 返回输出目录")
            path = folder or ""
        if not path:
            return

        def run() -> None:
            result = merge_manuscript_language_online_output(workspace, path)
            self._append_log(self.log_manuscript_language if hasattr(self, "log_manuscript_language") else None, f"已合并全文语言逻辑输出包：{result.source}")
            self._append_log(self.log_manuscript_language if hasattr(self, "log_manuscript_language") else None, f"Markdown：{len(result.copied_markdown_outputs)}；CSV：{len(result.merged_csv_outputs)}；TODO：{len(result.appended_todo_files)}")
            self._update_manuscript_language_widgets(result.progress)
        self._safe(self.log_manuscript_language if hasattr(self, "log_manuscript_language") else None, run)

    def _refresh_manuscript_language_progress(self) -> None:
        def run() -> None:
            workspace = self._manuscript_language_workspace()
            progress = refresh_manuscript_language_progress(workspace)
            self._append_log(self.log_manuscript_language if hasattr(self, "log_manuscript_language") else None, self._format_manuscript_language_progress_summary(progress))
            self._update_manuscript_language_widgets(progress)
        self._safe(self.log_manuscript_language if hasattr(self, "log_manuscript_language") else None, run)

    def _format_manuscript_factcheck_progress_summary(self, progress: dict) -> str:
        if not progress or progress.get("overall_status") == "not_created":
            return "全文事实核查：尚未创建工作区。"
        lines = [
            f"全文事实核查状态：{progress.get('overall_status')}",
            f"sentences={progress.get('sentence_count', 0)}；audit rows={progress.get('audit_rows', 0)}；problem rows={progress.get('problem_audit_rows', 0)}",
            f"polished input={'done' if progress.get('polished_manuscript_ready') else 'missing'}；factchecked manuscript={'done' if progress.get('factchecked_manuscript_ready') else 'missing'}；summary={'done' if progress.get('factcheck_summary_ready') else 'missing'}",
            f"open claim issues={progress.get('open_claim_issues', 0)}；open fulltext follow-ups={progress.get('open_fulltext_followups', 0)}",
        ]
        next_actions = progress.get("next_actions") or []
        if next_actions:
            lines.append("下一步：" + next_actions[0])
        return "\n".join(lines)

    def _update_manuscript_factcheck_widgets(self, progress: dict) -> None:
        if not hasattr(self, "manuscript_factcheck_status"):
            return
        text = self._format_manuscript_factcheck_progress_summary(progress)
        status = progress.get("overall_status", "")
        color = SUCCESS if status == "manuscript_factcheck_ready_for_final_copyedit" else (WARNING if status == "factcheck_issues_need_resolution" else TEXT)
        bg = "#ECFDF5" if color == SUCCESS else ("#FFF7ED" if color == WARNING else "#EFF6FF")
        prompt = self._manuscript_factcheck_prompt_path()
        extra = f"\n事实核查提示词：{prompt}" if prompt.exists() else ""
        self.manuscript_factcheck_status.configure(text=text + extra, fg=color, bg=bg)

    def _load_manuscript_factcheck_snapshot(self) -> None:
        progress_file = self._manuscript_factcheck_workspace() / "manuscript_factcheck_progress.json"
        if not progress_file.exists():
            self._update_manuscript_factcheck_widgets({"overall_status": "not_created"})
            return
        try:
            progress = json.loads(progress_file.read_text(encoding="utf-8"))
        except Exception:
            progress = {"overall_status": "not_created"}
        self._update_manuscript_factcheck_widgets(progress)

    def _generate_manuscript_factcheck_workspace(self) -> None:
        def run() -> None:
            language_workspace = self._manuscript_factcheck_language_workspace()
            if not (language_workspace / "manuscript_language_manifest.json").exists():
                raise FileNotFoundError(f"找不到语言逻辑工作区 manifest：{language_workspace / 'manuscript_language_manifest.json'}")
            if not (language_workspace / "03_outputs" / "manuscript_language_polished.md").exists():
                raise FileNotFoundError(f"找不到语言精修完成稿：{language_workspace / '03_outputs' / 'manuscript_language_polished.md'}")
            result = make_manuscript_factcheck_workspace(
                language_workspace,
                outdir=self._manuscript_factcheck_workspace(),
            )
            self.vars["step10_factcheck_language_workspace"].set(str(result.language_workspace))
            self.vars["step10_factcheck_workspace"].set(str(result.workspace))
            self._append_log(self.log_manuscript_factcheck if hasattr(self, "log_manuscript_factcheck") else None, f"全文事实核查工作区已生成：{result.workspace}")
            self._append_log(self.log_manuscript_factcheck if hasattr(self, "log_manuscript_factcheck") else None, f"事实核查 prompt：{result.prompt_file}")
            self._append_log(self.log_manuscript_factcheck if hasattr(self, "log_manuscript_factcheck") else None, f"句子数：{result.sentence_count}")
            self._update_manuscript_factcheck_widgets(refresh_manuscript_factcheck_progress(result.workspace))
        self._safe(self.log_manuscript_factcheck if hasattr(self, "log_manuscript_factcheck") else None, run)

    def _copy_manuscript_factcheck_prompt(self) -> None:
        path = self._manuscript_factcheck_prompt_path()
        if not path.exists():
            messagebox.showwarning("未找到提示词", f"请先生成全文事实核查工作区。\n缺少：{path}")
            return
        text = path.read_text(encoding="utf-8")
        self.clipboard_clear()
        self.clipboard_append(text)
        messagebox.showinfo("已复制", f"已复制全文事实核查提示词：{path.name}")

    def _merge_manuscript_factcheck_output(self) -> None:
        workspace = self._manuscript_factcheck_workspace()
        if not (workspace / "manuscript_factcheck_manifest.json").exists():
            messagebox.showwarning("未找到工作区", "请先生成全文事实核查工作区。")
            return
        path = filedialog.askopenfilename(
            title="选择全文事实核查输出包 zip",
            filetypes=(("Zip package", "*.zip"), ("All files", "*.*")),
        )
        if not path:
            folder = filedialog.askdirectory(title="或选择全文事实核查输出目录")
            path = folder or ""
        if not path:
            return

        def run() -> None:
            result = merge_manuscript_factcheck_output(workspace, path)
            self._append_log(self.log_manuscript_factcheck if hasattr(self, "log_manuscript_factcheck") else None, f"已合并全文事实核查输出包：{result.source}")
            self._append_log(self.log_manuscript_factcheck if hasattr(self, "log_manuscript_factcheck") else None, f"Markdown：{len(result.copied_markdown_outputs)}；CSV：{len(result.merged_csv_outputs)}；TODO：{len(result.appended_todo_files)}")
            self._update_manuscript_factcheck_widgets(result.progress)
        self._safe(self.log_manuscript_factcheck if hasattr(self, "log_manuscript_factcheck") else None, run)

    def _refresh_manuscript_factcheck_progress(self) -> None:
        def run() -> None:
            workspace = self._manuscript_factcheck_workspace()
            progress = refresh_manuscript_factcheck_progress(workspace)
            self._append_log(self.log_manuscript_factcheck if hasattr(self, "log_manuscript_factcheck") else None, self._format_manuscript_factcheck_progress_summary(progress))
            self._update_manuscript_factcheck_widgets(progress)
        self._safe(self.log_manuscript_factcheck if hasattr(self, "log_manuscript_factcheck") else None, run)

    def _stage5_stage4_workspace(self) -> Path:
        raw = self.vars["step10_stage4_workspace"].get().strip() or self.vars["step07_stage4_workspace"].get().strip() or "runs/stage4_sections/2.1"
        return Path(raw)

    def _stage5_dir(self) -> Path:
        return self._stage5_stage4_workspace() / "10_factcheck_polish"

    def _stage5_local_prompt_path(self) -> Path:
        prompt_dir = self._stage5_dir() / "02_ai_prompts"
        matches = sorted(prompt_dir.glob("*LOCAL_FACTCHECK_PROMPT.md"))
        if not matches:
            matches = sorted(prompt_dir.glob("*LOCAL_FACTCHECK_POLISH_PROMPT.md"))
        return matches[0] if matches else prompt_dir / "LOCAL_FACTCHECK_PROMPT.md"

    def _format_stage5_progress_summary(self, progress: dict) -> str:
        if not progress or progress.get("overall_status") == "not_created":
            return "Step10 进度：尚未创建 10_factcheck_polish/。"
        lines = [
            f"Step10 状态：{progress.get('overall_status')}",
            f"paragraphs={progress.get('paragraph_count', 0)}；fact-check rows={progress.get('fact_check_rows', 0)}；problem rows={progress.get('problem_fact_check_rows', 0)}",
            f"fact-checked handoff={'done' if progress.get('fact_checked_section_ready') else 'missing'}；polished section={'done' if progress.get('polished_section_ready') else 'missing'}",
            f"open claim issues={progress.get('open_claim_issues', 0)}；open revision decisions={progress.get('open_revision_decisions', 0)}；open style issues={progress.get('open_style_issues', 0)}",
        ]
        outputs = progress.get("outputs") or {}
        if outputs:
            lines.append("outputs: " + "；".join(f"{k}={v}" for k, v in outputs.items()))
        next_actions = progress.get("next_actions") or []
        if next_actions:
            lines.append("下一步：" + next_actions[0])
        return "\n".join(lines)

    def _update_stage5_widgets(self, progress: dict) -> None:
        text = self._format_stage5_progress_summary(progress)
        status = progress.get("overall_status", "")
        color = SUCCESS if status == "section_stage5_ready_for_human_final_read" else (WARNING if progress.get("problem_fact_check_rows") or progress.get("open_claim_issues") else TEXT)
        bg = "#ECFDF5" if color == SUCCESS else ("#FFF7ED" if color == WARNING else "#EFF6FF")
        if hasattr(self, "stage5_local_status"):
            prompt = self._stage5_local_prompt_path()
            extra = f"\n本地提示词：{prompt}" if prompt.exists() else ""
            self.stage5_local_status.configure(text=text + extra, fg=color)
        if hasattr(self, "stage5_online_status"):
            self.stage5_online_status.configure(text=text, fg=color)
        if hasattr(self, "stage5_progress_status"):
            self.stage5_progress_status.configure(text=text, fg=color, bg=bg)

    def _load_stage5_snapshot(self) -> None:
        progress_file = self._stage5_dir() / "stage5_progress.json"
        if not progress_file.exists():
            self._update_stage5_widgets({"overall_status": "not_created"})
            return
        try:
            progress = json.loads(progress_file.read_text(encoding="utf-8"))
        except Exception:
            progress = {"overall_status": "not_created"}
        self._update_stage5_widgets(progress)

    def _generate_stage5_workspace(self) -> None:
        def run() -> None:
            workspace = self._stage5_stage4_workspace()
            if not (workspace / "stage4_manifest.json").exists():
                raise FileNotFoundError(f"找不到 Stage4 section 工作区 manifest：{workspace / 'stage4_manifest.json'}")
            style = self.vars["step10_style_examples"].get().strip() or None
            if style and not Path(style).exists():
                raise FileNotFoundError(f"范文/风格样例不存在：{style}")
            result = make_stage5_workspace(
                workspace,
                target_journal=self.vars["step10_target_journal"].get().strip(),
                style_examples=style,
                writing_language=self.vars["step07_stage4_language"].get().strip() or None,
            )
            self._append_log(self.log_stage5_local if hasattr(self, "log_stage5_local") else None, f"Step10 工作区已生成：{result.stage5_dir}")
            self._append_log(self.log_stage5_local if hasattr(self, "log_stage5_local") else None, f"本地事实核查 prompt：{result.local_prompt_file}")
            self._append_log(self.log_stage5_local if hasattr(self, "log_stage5_local") else None, f"段落数：{result.paragraph_count}")
            self._update_stage5_widgets(refresh_stage5_progress(workspace))
        self._safe(self.log_stage5_local if hasattr(self, "log_stage5_local") else None, run)

    def _copy_stage5_local_prompt(self) -> None:
        path = self._stage5_local_prompt_path()
        if not path.exists():
            messagebox.showwarning("未找到提示词", f"请先生成 Step10 工作区。\n缺少：{path}")
            return
        text = path.read_text(encoding="utf-8")
        self.clipboard_clear()
        self.clipboard_append(text)
        messagebox.showinfo("已复制", f"已复制本地事实核查提示词：{path.name}")

    def _make_stage5_online_pack(self) -> None:
        def run() -> None:
            workspace = self._stage5_stage4_workspace()
            if not (workspace / "stage4_manifest.json").exists():
                raise FileNotFoundError(f"找不到 Stage4 section 工作区 manifest：{workspace / 'stage4_manifest.json'}")
            style = self.vars["step10_style_examples"].get().strip() or None
            if style and not Path(style).exists():
                raise FileNotFoundError(f"范文/风格样例不存在：{style}")
            result = make_stage5_online_input_pack(
                workspace,
                target_journal=self.vars["step10_target_journal"].get().strip(),
                style_examples=style,
                writing_language=self.vars["step07_stage4_language"].get().strip() or None,
            )
            self._append_log(self.log_stage5_online if hasattr(self, "log_stage5_online") else None, f"线上语言精修输入包已生成：{result.zip_file}")
            self._append_log(self.log_stage5_online if hasattr(self, "log_stage5_online") else None, f"线上精修 prompt：{result.prompt_file}")
            self._open_path(result.zip_file.parent)
            self._update_stage5_widgets(refresh_stage5_progress(workspace))
        self._safe(self.log_stage5_online if hasattr(self, "log_stage5_online") else None, run)

    def _merge_stage5_online_output(self) -> None:
        workspace = self._stage5_stage4_workspace()
        if not (workspace / "stage4_manifest.json").exists():
            messagebox.showwarning("未找到工作区", "请先选择有效的 Stage4 section 工作区。")
            return
        path = filedialog.askopenfilename(
            title="选择 Step10 线上 AI 返回的语言精修输出包 zip",
            filetypes=(("Zip package", "*.zip"), ("All files", "*.*")),
        )
        if not path:
            folder = filedialog.askdirectory(title="或选择 Step10 线上 AI 返回的语言精修输出目录")
            path = folder or ""
        if not path:
            return
        def run() -> None:
            result = merge_stage5_online_output(workspace, path)
            self._append_log(self.log_stage5_online if hasattr(self, "log_stage5_online") else None, f"已合并线上语言精修输出包：{result.source}")
            self._append_log(self.log_stage5_online if hasattr(self, "log_stage5_online") else None, f"Markdown：{len(result.copied_markdown_outputs)}；CSV：{len(result.merged_csv_outputs)}；TODO：{len(result.appended_todo_files)}")
            self._update_stage5_widgets(result.progress)
        self._safe(self.log_stage5_online if hasattr(self, "log_stage5_online") else None, run)

    def _refresh_stage5_progress(self) -> None:
        def run() -> None:
            workspace = self._stage5_stage4_workspace()
            progress = refresh_stage5_progress(workspace)
            self._append_log(self.log_stage5_progress if hasattr(self, "log_stage5_progress") else None, self._format_stage5_progress_summary(progress))
            self._update_stage5_widgets(progress)
        self._safe(self.log_stage5_progress if hasattr(self, "log_stage5_progress") else None, run)

    def _generate_promptpack(self) -> None:
        def run() -> None:
            outline = self.vars["outline"].get().strip()
            library = self.vars["library"].get().strip()
            outdir = self.vars["outdir"].get().strip()
            if not outline or not Path(outline).exists():
                raise FileNotFoundError("请先选择 outline 文件。")
            if not library or not Path(library).exists():
                raise FileNotFoundError("请先选择文献库 Excel/CSV 文件。已有 demo 任务包可点击“使用已有 demo_step10”。")
            batch_size = int(self.vars["batch_size"].get().strip() or "50")
            sheet = self.vars["sheet"].get().strip() or None
            out = make_promptpack(outline, library, outdir, sheet=sheet, batch_size=batch_size)
            self.vars["outdir"].set(str(out))
            self._sync_step06_paths_from_outdir()
            self._write_manifest(Path(out), "promptpack_generated", {"outline": outline, "library": library, "batch_size": batch_size, "sheet": sheet})
            self._refresh_promptpack_summary()
            self._append_log(self.log_prompt, f"任务包已生成：{out}")
        self._safe(self.log_prompt, run)

    def _use_demo_step10(self) -> None:
        demo = Path("runs/demo_step10")
        if not demo.exists():
            messagebox.showwarning("未找到 demo_step10", "当前项目目录下没有 runs/demo_step10。")
            return
        self.vars["outdir"].set(str(demo))
        self.vars["outline"].set(str(demo / "outline.md"))
        self._sync_step06_paths_from_outdir()
        self._refresh_promptpack_summary()
        self._append_log(self.log_prompt, "已切换到 runs/demo_step10。")

    def _refresh_promptpack_summary(self) -> None:
        if not hasattr(self, "promptpack_status"):
            return
        outdir = Path(self.vars["outdir"].get() or "")
        full_upload = outdir / "upload_to_gpt" / "STEP06_FULL_UPLOAD_TO_GPT_PRO.md"
        full_zip = outdir / "upload_to_gpt" / "STEP06_FULL_UPLOAD_TO_GPT_PRO.zip"
        prompts = sorted((outdir / "batches").glob("batch_*_prompt.md")) if outdir.exists() else []
        papers = outdir / "all_papers_for_gpt_pro.jsonl"
        if full_upload.exists():
            msg = (
                "已生成 GPT Pro 单次上传包。下一步：只上传 upload_to_gpt/STEP06_FULL_UPLOAD_TO_GPT_PRO.md，"
                "并粘贴“复制 GPT Pro 操作说明”里的提示词。GPT Pro 应返回 STEP06_FULL_RESULT.csv，下载后放到 outputs/。"
            )
            msg += f"\n单次上传文件：{full_upload}"
            if full_zip.exists():
                msg += f"\n备用 zip：{full_zip}"
            if papers.exists():
                msg += f"\n原始文献清单：{papers}"
            if prompts:
                msg += f"\n备用分批 prompt：{len(prompts)} 个，可在单次模式失败时使用。"
        elif prompts:
            msg = f"已发现 {len(prompts)} 个 GPT Pro 批次 prompt。可分批上传；建议优先重新生成单次上传包。"
        else:
            msg = "等待生成任务包。若项目中已有 runs/demo_step10，可直接使用 demo。"
        self.promptpack_status.configure(text=msg)

    def _copy_gpt_instructions(self) -> None:
        text = """请读取我刚上传的 `STEP06_FULL_UPLOAD_TO_GPT_PRO.zip`，并严格执行其中的 ReviewFlow Step 06 文献智能分类任务。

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
        self.clipboard_clear()
        self.clipboard_append(text)
        messagebox.showinfo("已复制", "GPT Pro 单次上传操作说明已复制到剪贴板。")

    def _copy_local_mcp_command(self) -> None:
        transport = self.vars["mcp_local_transport"].get().strip() or "sse"
        host = self.vars["mcp_local_host"].get().strip() or "127.0.0.1"
        port = self.vars["mcp_local_port"].get().strip() or "8020"
        text = self._mcp_shell_command("local", transport, host, port)
        self.clipboard_clear(); self.clipboard_append(text); messagebox.showinfo("已复制", "本地 MCP 启动命令已复制到剪贴板。")

    def _copy_remote_mcp_command(self) -> None:
        transport = self.vars["mcp_remote_transport"].get().strip() or "sse"
        host = self.vars["mcp_remote_host"].get().strip() or "10.77.0.2"
        port = self.vars["mcp_remote_port"].get().strip() or "8021"
        text = self._mcp_shell_command("public", transport, host, port)
        self.clipboard_clear(); self.clipboard_append(text); messagebox.showinfo("已复制", "远程 MCP 启动命令已复制到剪贴板。")

    def _mcp_shell_command(self, profile: str, transport: str, host: str, port: str) -> str:
        shared_env = Path.home() / ".reviewflow" / ".env.local"
        stage4_root = self.vars.get("step07_stage4_outdir").get().strip() if self.vars.get("step07_stage4_outdir") else "runs/stage4_sections"
        return "\n".join([
            f"cd {shlex.quote(str(self.project_root))}",
            "[ -f .venv/bin/activate ] && source .venv/bin/activate",
            f"if [ -f {shlex.quote(str(shared_env))} ]; then set -a; source {shlex.quote(str(shared_env))}; set +a; fi",
            f"export REVIEWFLOW_STAGE4_ROOT={shlex.quote(stage4_root or 'runs/stage4_sections')}",
            f"reviewflow-research-mcp --profile {shlex.quote(profile)} --transport {shlex.quote(transport)} --host {shlex.quote(host)} --port {shlex.quote(port)}",
        ])

    def _copy_remote_mcp_url(self) -> None:
        self._refresh_remote_public_url()
        text = self.vars["mcp_remote_public_url"].get().strip() or self._normalize_public_mcp_url("https://mcp.cayflower.top", self.vars["mcp_remote_transport"].get())
        self.clipboard_clear(); self.clipboard_append(text); messagebox.showinfo("已复制", "ChatGPT Connector URL 已复制到剪贴板。")

    def _scan_outputs(self, silent: bool = False) -> list[str]:
        outdir = Path(self.vars["ai_outputs_dir"].get().strip() or "")
        full_paths = sorted(glob.glob(str(outdir / "STEP06_FULL_RESULT.csv"))) + sorted(glob.glob(str(outdir / "STEP06_FULL_RESULT.md")))
        if full_paths:
            paths = full_paths
        else:
            paths = sorted(glob.glob(str(outdir / "batch_*_result.csv"))) + sorted(glob.glob(str(outdir / "batch_*_result.md")))
        if hasattr(self, "log_merge") and not silent:
            if paths:
                mode = "单次上传结果" if full_paths else "分批结果"
                self._append_log(self.log_merge, f"发现 {len(paths)} 个 AI 输出文件（{mode}）：")
                for p in paths:
                    self._append_log(self.log_merge, f"- {p}")
            else:
                self._append_log(self.log_merge, f"未发现 STEP06_FULL_RESULT.csv 或 batch_*_result.csv / .md：{outdir}")
        return paths

    def _merge_ai_outputs(self) -> None:
        def run() -> None:
            paths = self._scan_outputs(silent=True)
            if not paths:
                raise FileNotFoundError("outputs 目录没有 STEP06_FULL_RESULT.csv，也没有 batch_*_result.csv 或 .md。")
            out = merge_ai_outputs(paths, self.vars["merged_table"].get().strip())
            self._append_log(self.log_merge, f"已合并 {len(paths)} 个文件 → {out}")
            self._write_manifest(Path(out).parent, "ai_outputs_merged", {"inputs": paths, "merged_table": str(out)})
        self._safe(self.log_merge, run)

    def _validate_ai_table(self) -> None:
        def run() -> None:
            table = self.vars["merged_table"].get().strip()
            outline = self.vars["outline"].get().strip() or None
            if not Path(table).exists():
                raise FileNotFoundError("找不到合并后的 AI 分类表。")
            manifest = Path(self.vars["outdir"].get().strip() or "") / "step06_manifest.json"
            warnings = validate_ai_table(table, outline=outline, manifest=manifest if manifest.exists() else None)
            if warnings:
                self._append_log(self.log_merge, "校验发现问题：")
                for w in warnings:
                    self._append_log(self.log_merge, f"- {w}")
                messagebox.showwarning("校验发现问题", "发现校验警告，请查看日志。建议让 GPT Pro 修正对应批次。")
            else:
                self._append_log(self.log_merge, "OK：编号、ZoteroKey、章节号格式通过校验。")
                messagebox.showinfo("校验通过", "AI 分类表校验通过。")
        self._safe(self.log_merge, run)

    def _write_config(self) -> None:
        path = Path(self.vars["config_path"].get().strip() or "config.yaml")
        text = '# ReviewFlow Step 06 sync configuration\n# API key 不建议写入本文件；GUI 会通过 ZOTERO_API_KEY 环境变量传给 Web API 写回命令。\n\nzotero:\n  preferred_mode: web_api\n  web_api:\n    enabled: true\n    library_type: user\n    library_id: ""\n    api_key_env: ZOTERO_API_KEY\n\nsync:\n  direct_tag_prefix: "#"\n  indirect_tag_prefix: "##"\n  add_ref_id_tag: true\n  write_note: true\n  note_title: "AI章节分类记录"\n  review_tag: "AI分类待复核"\n  unrelated_tag: "无关"\n  unclassified_tag: "未分类"\n  low_confidence_threshold: 0.65\n  replace_existing_classification_tags: true\n  remove_tag_patterns:\n    - \'^RE\\d+\'\n    - \'^#{1,2}\\d+(?:\\.\\d+)*$\'\n    - \'^AI分类待复核$\'\n    - \'^无关$\'\n    - \'^未分类$\'\n\ncolumns:\n  ref_id: ["编号", "RE编号", "ref_id", "Reference ID"]\n  zotero_key: ["ZoteroKey", "Zotero Key", "Key", "item_key", "zotero_item_key"]\n  direct: ["最直接相关章节", "直接相关章节", "direct_section", "primary_section"]\n  indirect: ["间接相关章节", "次要相关章节", "indirect_section", "secondary_section"]\n  contribution: ["核心贡献与应用点", "核心贡献", "contribution"]\n  confidence: ["置信度", "confidence", "score"]\n  reason: ["分类理由", "判断依据", "reason", "evidence"]\n'
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        self._append_log(self.log_zotero, f"已写入本地同步配置：{path}")
        messagebox.showinfo("已写入", f"同步配置文件已写入：{path}\n\n该文件不包含 Zotero API Key；GUI 会通过环境变量传给写回命令。")

    def _build_step06_zotero_bundle(self) -> dict[str, Path]:
        table = self.vars["merged_table"].get().strip()
        config = self.vars["config_path"].get().strip()
        out_json = Path(self.vars["zotero_plan"].get().strip() or "runs/section_classification/zotero_plan/zotero_update_plan.json")
        if not Path(table).exists():
            raise FileNotFoundError("找不到 AI 分类表。")
        config_path = Path(config) if config and Path(config).exists() else None
        out_preview = out_json.with_name(out_json.stem + "_preview.html")
        out_report = out_json.with_name(out_json.stem + "_report.csv")
        out_js = Path(self.vars["zotero_local_js"].get().strip() or str(out_json.with_name(out_json.stem + "_local_apply.js")))
        from reviewflow.zotero.local_sync import make_local_write_bundle
        bundle = make_local_write_bundle(table, config_path=config_path, out_json=out_json, out_preview=out_preview, out_report=out_report, out_js=out_js)
        self.vars["zotero_plan"].set(str(bundle["update_plan_json"]))
        self.vars["zotero_local_js"].set(str(bundle["local_apply_js"]))
        self._append_log(self.log_zotero, "已生成 Zotero 本地备用写回包。")
        self._append_log(self.log_zotero, f"Update plan: {bundle['update_plan_json']}")
        self._append_log(self.log_zotero, f"Preview HTML: {bundle['preview_html']}")
        self._append_log(self.log_zotero, f"CSV report: {bundle['report_csv']}")
        self._append_log(self.log_zotero, f"Local apply JS: {bundle['local_apply_js']}")
        self._write_manifest(Path(bundle["update_plan_json"]).parent, "zotero_local_bundle_generated", {"ai_table": table, "plan": str(bundle['update_plan_json']), "preview": str(bundle['preview_html']), "report": str(bundle['report_csv']), "js": str(bundle['local_apply_js'])})
        return bundle

    def _sync_zotero(self) -> None:
        self._safe(self.log_zotero, self._build_step06_zotero_bundle)

    def _sync_zotero_web_api(self, dry_run: bool = False) -> None:
        def run() -> None:
            table = self.vars["merged_table"].get().strip()
            config = self.vars["config_path"].get().strip()
            report = Path(self.vars["sync_report"].get().strip() or "runs/section_classification/zotero_plan/zotero_web_api_sync_report.csv")
            if not Path(table).exists():
                raise FileNotFoundError("找不到 AI 分类表。")
            library_id = self.vars["zotero_library_id"].get().strip()
            api_key = self.vars["zotero_api_key"].get().strip()
            if not library_id:
                raise ValueError("请先填写 Zotero Web API User/Group ID。")
            if not api_key and not os.environ.get("ZOTERO_API_KEY"):
                raise ValueError("请先填写 Zotero API Key，或设置环境变量 ZOTERO_API_KEY。")
            old_env = {key: os.environ.get(key) for key in ("ZOTERO_LIBRARY_ID", "ZOTERO_LIBRARY_TYPE", "ZOTERO_API_KEY")}
            try:
                os.environ["ZOTERO_LIBRARY_ID"] = library_id
                os.environ["ZOTERO_LIBRARY_TYPE"] = self.vars["zotero_library_type"].get().strip() or "user"
                if api_key:
                    os.environ["ZOTERO_API_KEY"] = api_key
                out = sync_zotero(
                    table,
                    Path(config) if config and Path(config).exists() else None,
                    report,
                    dry_run=dry_run,
                    skip_success_report=report if self.vars["skip_success_report"].get() else None,
                )
            finally:
                for key, value in old_env.items():
                    if value is None:
                        os.environ.pop(key, None)
                    else:
                        os.environ[key] = value
            self._append_log(self.log_zotero, f"Web API {'预演' if dry_run else '同步'}报告：{out}")
            self._write_manifest(report.parent, "zotero_web_api_sync", {"ai_table": table, "report": str(out), "dry_run": dry_run})
            messagebox.showinfo("完成", f"Web API {'预演' if dry_run else '同步'}已完成。\n\n报告：{out}")
        self._safe(self.log_zotero, run)

    def _sync_zotero_auto(self) -> None:
        self._sync_zotero_web_api(dry_run=False)

    def _step07_section_dir(self) -> Path:
        section = self.vars["step07_section"].get().strip() or "2.1"
        return Path(self.vars["step07_outdir"].get().strip() or "runs/section_materials") / section_slug(section)

    def _refresh_step07_summary(self) -> None:
        if not hasattr(self, "step07_status"):
            return
        section = self.vars["step07_section"].get().strip() or "2.1"
        sec_dir = self._step07_section_dir()
        prefix = section_prefix(section)
        upload = sec_dir / f"{prefix}_UPLOAD_TO_GPT_PRO.md"
        result = sec_dir / "outputs" / f"{prefix}_ANALYSIS_RESULT.csv"
        if upload.exists():
            msg = f"已生成 {section} 章节材料包。下一步：上传 {upload.name}，粘贴 GPT Pro 操作说明，下载 {result.name} 后放入 outputs/。\n上传文件：{upload}\n预期结果：{result}"
        else:
            msg = "等待生成章节材料包。请先完成 06，并选择 step06_ai_classification_merged.csv。"
        self.step07_status.configure(text=msg)

    def _generate_step07_pack(self) -> None:
        def run() -> None:
            outline = self.vars["step07_outline"].get().strip()
            library = self.vars["step07_library"].get().strip()
            classification = self.vars["step07_classification"].get().strip()
            outdir = self.vars["step07_outdir"].get().strip()
            section = self.vars["step07_section"].get().strip()
            if not outline or not Path(outline).exists():
                raise FileNotFoundError("请先选择 outline 文件。")
            if not library or not Path(library).exists():
                raise FileNotFoundError("请先选择文献库 Excel/CSV 文件。")
            if not classification or not Path(classification).exists():
                raise FileNotFoundError("请先选择 06 生成的 step06_ai_classification_merged.csv。")
            if not section:
                raise ValueError("请填写目标章节号，例如 2.1。")
            sheet = self.vars["step07_sheet"].get().strip() or None
            max_papers = int(self.vars["step07_max_papers"].get().strip() or "80")
            batch_size = int(self.vars["step07_batch_size"].get().strip() or "50")
            include_indirect = bool(self.vars["step07_include_indirect"].get())
            result = make_section_pack(outline, library, classification, outdir, section=section, sheet=sheet, include_indirect=include_indirect, max_papers=max_papers, batch_size=batch_size)
            prefix = section_prefix(section)
            self.vars["step07_outputs_dir"].set(str(result.section_dir / "outputs"))
            self.vars["step07_merged_analysis"].set(str(result.section_dir / f"{prefix}_analysis_merged.csv"))
            self._append_log(self.log_step07, f"材料包已生成：{result.section_dir}")
            self._append_log(self.log_step07, f"上传文件：{result.upload_file}")
            self._append_log(self.log_step07, f"纳入/候选/省略：{result.selected_count}/{result.candidate_count}/{result.omitted_count}")
            self._write_manifest(result.section_dir, "step07_section_pack_generated", {"section": section, "upload_file": str(result.upload_file), "selected_count": result.selected_count})
            self._refresh_step07_summary()
        self._safe(self.log_step07 if hasattr(self, "log_step07") else None, run)

    def _copy_step07_gpt_instructions(self) -> None:
        section = self.vars["step07_section"].get().strip() or "2.1"
        prefix = section_prefix(section)
        sec_dir = self._step07_section_dir()
        upload_name = f"{prefix}_UPLOAD_TO_GPT_PRO.md"
        result_name = f"{prefix}_ANALYSIS_RESULT.csv"
        text = f"""请读取我刚上传的 `{upload_name}`，并严格执行其中的 ReviewFlow Step 07 单章节文献素材分析任务。

本次我希望只上传一次、下载一次。请完成文件中的全部文献分析后，生成一个可下载的 CSV 文件，文件名必须为：

{result_name}

请严格遵守以下要求：

1. 不要联网补充事实；只根据上传文件中的完整大纲、目标章节、标题、摘要和 Step06 分类信息判断。
2. 不要要求读取任何本地路径；你能使用的全部材料都已经在上传文件中。
3. 这一步不是写正式正文，也不是生成段落大纲；只做逐篇文献的素材分析。
4. 输出 CSV 表头必须完全等于上传文件中规定的表头。
5. 必须处理全部文献，不得遗漏、不得合并、不得改动行顺序。
6. 每行的任务ID、章节号、总序号、编号、ZoteroKey、关联类型必须逐字照抄上传文件。
7. “可引用的关键论据或数据”必须来自标题、摘要或 Step06 分类信息；摘要不足时写明“建议人工读全文核对”，不要编造。
8. 如果当前界面能生成下载文件，请只提供 `{result_name}` 的下载链接和一句“已生成”。不要额外解释。
9. 如果当前界面不能生成下载文件，请只输出一个完整 CSV 代码块，不要输出 Markdown 表格，不要输出解释。

我本地会把结果保存到：
{sec_dir / 'outputs' / result_name}

本地上传文件路径仅供我定位文件，不需要你读取：
{sec_dir / upload_name}
"""
        self.clipboard_clear()
        self.clipboard_append(text)
        messagebox.showinfo("已复制", "Step 07 GPT Pro 操作说明已复制到剪贴板。")

    def _scan_step07_outputs(self, silent: bool = False) -> list[str]:
        outdir = Path(self.vars["step07_outputs_dir"].get().strip() or "")
        section = self.vars["step07_section"].get().strip() or "2.1"
        prefix = section_prefix(section)
        full_paths = sorted(glob.glob(str(outdir / f"{prefix}_ANALYSIS_RESULT.csv"))) + sorted(glob.glob(str(outdir / f"{prefix}_ANALYSIS_RESULT.md")))
        if full_paths:
            paths = full_paths
        else:
            paths = sorted(glob.glob(str(outdir / f"{prefix}_B*_ANALYSIS_RESULT.csv"))) + sorted(glob.glob(str(outdir / f"{prefix}_B*_ANALYSIS_RESULT.md")))
        if hasattr(self, "log_step07_merge") and not silent:
            if paths:
                self._append_log(self.log_step07_merge, f"发现 {len(paths)} 个 Step07 AI 输出文件：")
                for p in paths:
                    self._append_log(self.log_step07_merge, f"- {p}")
            else:
                self._append_log(self.log_step07_merge, f"未发现 {prefix}_ANALYSIS_RESULT.csv 或备用分批结果：{outdir}")
        return paths

    def _merge_step07_outputs(self) -> None:
        def run() -> None:
            paths = self._scan_step07_outputs(silent=True)
            if not paths:
                raise FileNotFoundError("outputs 目录没有 Step07 GPT Pro 结果文件。")
            out = merge_section_outputs(paths, self.vars["step07_merged_analysis"].get().strip())
            self._append_log(self.log_step07_merge, f"已合并 {len(paths)} 个文件 → {out}")
            self._write_manifest(Path(out).parent, "step07_ai_outputs_merged", {"inputs": paths, "merged_analysis": str(out)})
        self._safe(self.log_step07_merge, run)

    def _validate_step07_analysis(self) -> None:
        def run() -> None:
            table = self.vars["step07_merged_analysis"].get().strip()
            if not Path(table).exists():
                raise FileNotFoundError("找不到合并后的 Step07 章节分析表。")
            section = self.vars["step07_section"].get().strip() or "2.1"
            prefix = section_prefix(section)
            manifest = self._step07_section_dir() / f"{prefix}_manifest.json"
            warnings = validate_section_analysis(table, manifest=manifest if manifest.exists() else None)
            if warnings:
                self._append_log(self.log_step07_merge, "校验发现问题：")
                for w in warnings:
                    self._append_log(self.log_step07_merge, f"- {w}")
                messagebox.showwarning("校验发现问题", "发现校验警告，请查看日志。建议让 GPT Pro 修正或人工补齐。")
            else:
                self._append_log(self.log_step07_merge, "OK：章节分析表通过校验，可进入 08 段落大纲与论点聚类。")
                messagebox.showinfo("校验通过", "Step07 章节分析表校验通过。")
        self._safe(self.log_step07_merge, run)

    def _step07_resolve_fulltext(self) -> None:
        def run() -> None:
            doi = self.vars["step07_resolve_doi"].get().strip()
            title = self.vars["step07_resolve_title"].get().strip()
            hint = self.vars["step07_resolve_publisher_hint"].get().strip()
            if not doi:
                raise ValueError("请先填写 DOI。")
            payload = resolve_fulltext(doi, title=title, publisher_hint=hint)
            queue_root = Path(self.vars["step07_queue_root"].get().strip() or "runs/library_ops_queue")
            out = queue_root / "last_resolve.json"
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
            self._append_log(self.log_step07_queue, f"recommended_route = {payload.get('recommended_route')}")
            self._append_log(self.log_step07_queue, f"publisher_route = {payload.get('publisher_route')}")
            self._append_log(self.log_step07_queue, f"browser_landing_url = {payload.get('browser_landing_url')}")
            chosen = payload.get('chosen_candidate') or {}
            if chosen.get('url'):
                self._append_log(self.log_step07_queue, f"chosen_candidate = {chosen.get('source')} {chosen.get('kind')} -> {chosen.get('url')}")
            self.vars["step07_browser_result"].set(
                f"route: {payload.get('recommended_route')}\n"
                f"publisher: {payload.get('publisher_route') or payload.get('publisher')}\n"
                f"browser landing: {payload.get('browser_landing_url')}\n"
                f"browser candidates: {len(payload.get('browser_candidate_urls') or [])}\n"
                f"report path: {out}"
            )
            self._append_log(self.log_step07_queue, f"详情已保存：{out}")
        self._safe(self.log_step07_queue, run)

    def _step07_propose_ingest(self) -> None:
        def run() -> None:
            title = self.vars["step07_resolve_title"].get().strip()
            doi = self.vars["step07_resolve_doi"].get().strip()
            collection = self.vars["step07_target_collection"].get().strip()
            tags = [x.strip() for x in self.vars["step07_resolve_tags"].get().split(',') if x.strip()]
            if not title and not doi:
                raise ValueError("请至少填写标题或 DOI。")
            hint = self.vars["step07_resolve_publisher_hint"].get().strip()
            path = create_library_ops_plan('ingest_candidate', {"title": title, "doi": doi, "publisher_hint": hint, "target_collection": collection, "target_tags": tags, "metadata": {}, "browser_fallback": True}, root=self.vars["step07_queue_root"].get().strip() or None, source='gui', profile='local')
            self.vars["step07_latest_plan"].set(str(path))
            self._append_log(self.log_step07_queue, f"已生成 ingest_candidate plan：{path}")
        self._safe(self.log_step07_queue, run)

    def _step07_propose_fulltext(self) -> None:
        def run() -> None:
            doi = self.vars["step07_resolve_doi"].get().strip()
            title = self.vars["step07_resolve_title"].get().strip()
            hint = self.vars["step07_resolve_publisher_hint"].get().strip()
            item_key = self.vars["step07_resolve_item_key"].get().strip()
            collection = self.vars["step07_target_collection"].get().strip()
            tags = [x.strip() for x in self.vars["step07_resolve_tags"].get().split(',') if x.strip()]
            if not doi:
                raise ValueError("请先填写 DOI。")
            resolution = resolve_fulltext(doi, title=title, publisher_hint=hint)
            path = create_library_ops_plan('fulltext_fetch', {"item_key": item_key or ((resolution.get('local_match') or {}).get('zotero_key') or ''), "doi": resolution.get('doi') or doi, "title": title or resolution.get('title') or '', "publisher_hint": hint or resolution.get('publisher_route') or resolution.get('publisher') or '', "landing_url": resolution.get('browser_landing_url') or resolution.get('landing_url') or '', "candidate_urls": resolution.get('browser_candidate_urls') or [], "browser_fallback": True, "target_collection": collection, "target_tags": tags, "resolution_snapshot": resolution}, root=self.vars["step07_queue_root"].get().strip() or None, source='gui', profile='local')
            self.vars["step07_latest_plan"].set(str(path))
            self._append_log(self.log_step07_queue, f"已生成 fulltext_fetch plan：{path}")
            self._append_log(self.log_step07_queue, f"recommended_route = {resolution.get('recommended_route')}")
        self._safe(self.log_step07_queue, run)

    def _step07_scan_queue(self) -> None:
        def run() -> None:
            root = self.vars["step07_queue_root"].get().strip() or 'runs/library_ops_queue'
            paths = list_library_ops_plans(root=root)
            if not paths:
                self._append_log(self.log_step07_queue, 'queue 为空。')
                return
            self._append_log(self.log_step07_queue, f'发现 {len(paths)} 个 plan：')
            for p in paths[-10:]:
                self._append_log(self.log_step07_queue, f'- {p}')
            self.vars["step07_latest_plan"].set(str(paths[-1]))
        self._safe(self.log_step07_queue, run)

    def _step07_open_browser_login(self) -> None:
        def run() -> None:
            hint = self.vars["step07_resolve_publisher_hint"].get().strip() or "generic"
            publisher = "generic" if hint == "auto" else hint
            profile = self.vars["step07_browser_profile_dir"].get().strip() or str(Path.home() / ".reviewflow/.reviewflow-playwright")
            env = os.environ.copy()
            env["PYTHONPATH"] = str(self.project_root / "src")
            cmd = [
                sys.executable,
                "-m",
                "reviewflow.library_ops.cli",
                "browser-login",
                "--publisher",
                publisher,
                "--browser-profile-dir",
                profile,
            ]
            subprocess.Popen(cmd, cwd=str(self.project_root), env=env)
            self._append_log(self.log_step07_queue, f"已打开浏览器登录进程：publisher={publisher}, profile={profile}")
            self.vars["step07_browser_result"].set("请在打开的浏览器中完成机构登录，然后回到 ReviewFlow 点击执行计划。")
        self._safe(self.log_step07_queue, run)

    def _step07_cdp_url(self) -> str:
        return self.vars["step07_browser_cdp_url"].get().strip() or "http://127.0.0.1:9224"

    def _step07_cdp_port(self) -> int:
        try:
            return int(urlsplit(self._step07_cdp_url()).port or 9224)
        except Exception:
            return 9224

    def _step07_browser_session_status(self) -> None:
        def run() -> None:
            payload = browser_session_status(
                self._step07_cdp_url(),
                profile_dir=self.vars["step07_browser_profile_dir"].get().strip() or None,
            )
            pages = payload.get("pages") or []
            lines = [
                f"browser session: {'ready' if payload.get('ok') else 'not running'}",
                f"cdp: {payload.get('cdp_url')}",
                f"profile: {payload.get('profile_dir')}",
                f"pages: {len(pages)}",
            ]
            for page in pages[:6]:
                lines.append(f"- {page.get('title') or ''} {page.get('url') or ''}")
            self.vars["step07_browser_result"].set("\n".join(lines))
            self._append_log(self.log_step07_queue, lines[0])
        self._safe(self.log_step07_queue, run)

    def _step07_browser_session_start(self, open_logins: bool = False) -> None:
        def run() -> None:
            payload = ensure_browser_session(
                profile_dir=self.vars["step07_browser_profile_dir"].get().strip() or None,
                cdp_port=self._step07_cdp_port(),
                open_login_publishers=["wiley", "acs", "rsc", "aaas_science", "springer", "nature"] if open_logins else None,
            )
            pages = ((payload.get("status") or {}).get("pages") or [])
            self.vars["step07_browser_result"].set(
                "\n".join([
                    f"browser session: {'ready' if payload.get('ok') else 'not running'}",
                    f"cdp: {payload.get('cdp_url')}",
                    f"profile: {payload.get('profile_dir')}",
                    f"opened login tabs: {bool(open_logins)}",
                    f"pages: {len(pages)}",
                    "请在该浏览器中登录出版社/机构账号，后续执行计划会复用它。",
                ])
            )
            self._append_log(self.log_step07_queue, f"浏览器会话已启动：{payload.get('cdp_url')}")
        self._safe(self.log_step07_queue, run)

    def _step07_browser_session_open_current_doi(self) -> None:
        def run() -> None:
            doi = self.vars["step07_resolve_doi"].get().strip()
            if not doi:
                raise ValueError("请先输入 DOI。")
            ensure_browser_session(
                profile_dir=self.vars["step07_browser_profile_dir"].get().strip() or None,
                cdp_port=self._step07_cdp_port(),
            )
            payload = browser_session_open_doi(
                doi,
                publisher_hint=self.vars["step07_resolve_publisher_hint"].get().strip() or "",
                cdp_url=self._step07_cdp_url(),
            )
            self.vars["step07_browser_result"].set(
                f"已在 ReviewFlow 浏览器会话打开 DOI。\ncdp: {payload.get('cdp_url')}\nlanding: {payload.get('landing_url')}"
            )
            self._append_log(self.log_step07_queue, f"已打开 DOI：{doi}")
        self._safe(self.log_step07_queue, run)

    def _update_step07_execution_result(self, report_path: Path) -> None:
        try:
            report = json.loads(report_path.read_text(encoding="utf-8"))
        except Exception:
            return
        lines = [
            f"route: {report.get('route') or ''}",
            f"publisher: {report.get('publisher') or ''}",
            f"downloaded file: {report.get('downloaded_file') or ''}",
            f"PDF valid: {report.get('pdf_valid')}",
            f"Zotero apply status: {report.get('auto_apply_ok')}",
            f"report path: {report_path}",
        ]
        if report.get("failure_reason"):
            lines.append(f"failure_reason: {report.get('failure_reason')}")
            lines.append(f"next_step: {report.get('recommended_next_step')}")
        self.vars["step07_browser_result"].set("\n".join(lines))

    def _step07_execute_queue_plan(self, auto_apply: bool = True, prefer_browser: bool = False) -> None:
        def run() -> None:
            plan = self.vars["step07_latest_plan"].get().strip()
            if not plan or not Path(plan).exists():
                raise FileNotFoundError("请先选择或生成一个 plan 文件。")
            artifacts = execute_library_ops_plan(
                plan,
                root=self.vars["step07_queue_root"].get().strip() or None,
                browser_profile_dir=self.vars["step07_browser_profile_dir"].get().strip() or None,
                prefer_browser=prefer_browser,
                browser_cdp_url=self._step07_cdp_url() if self.vars["step07_browser_session_enabled"].get() else None,
                interactive_login=False,
                auto_apply_zotero=auto_apply,
            )
            self._append_log(self.log_step07_queue, f"执行目录：{artifacts.execution_dir}")
            self._append_log(self.log_step07_queue, f"Report：{artifacts.report_json}")
            self._update_step07_execution_result(artifacts.report_json)
            if artifacts.downloaded_file:
                self._append_log(self.log_step07_queue, f"Downloaded：{artifacts.downloaded_file}")
            if artifacts.apply_js:
                self._append_log(self.log_step07_queue, f"Apply JS：{artifacts.apply_js}")
            if artifacts.auto_apply_ok is not None:
                self._append_log(self.log_step07_queue, f"Auto apply: {artifacts.auto_apply_ok} - {artifacts.auto_apply_message}")
            if artifacts.apply_instructions:
                self._append_log(self.log_step07_queue, f"Instructions：{artifacts.apply_instructions}")
        self._safe(self.log_step07_queue, run)

    def _stage4_section_dir(self) -> Path:
        self._sync_stage4_workspace_dir()
        return Path(self.vars["step07_stage4_workspace"].get().strip() or "runs/stage4_sections/2.1")

    def _stage4_prompt_path(self, marker: str) -> Path:
        section = self.vars["step07_section"].get().strip() or "2.1"
        prefix = section_prefix(section)
        return self._stage4_section_dir() / "02_ai_prompts" / f"{prefix}_{marker}.md"

    def _stage4_todo_csv_path(self) -> Path:
        return self._stage4_section_dir() / "05_audit" / "evidence_closure_todo_register.csv"

    def _read_stage4_evidence_todo_rows(self) -> list[dict[str, str]]:
        path = self._stage4_todo_csv_path()
        if not path.exists():
            return []
        try:
            with path.open("r", encoding="utf-8-sig", newline="") as f:
                return [dict(row) for row in csv.DictReader(f)]
        except Exception as exc:
            self._append_log(self.log_stage4_review if hasattr(self, "log_stage4_review") else None, f"读取证据闭环待办表失败：{exc}")
            return []

    def _stage4_todo_is_open(self, row: dict[str, str]) -> bool:
        status = (row.get("status") or "").strip().lower()
        return status not in {"resolved", "closed", "done", "synced", "applied", "closed_rejected_or_deferred", "rejected", "deferred", "duplicate"}

    def _stage4_todo_table_row_values(self, row: dict[str, str]) -> tuple[str, ...]:
        return (
            row.get("status", ""),
            row.get("task_type", ""),
            row.get("paragraph_id", ""),
            row.get("target_ref_or_doi", ""),
            row.get("title", ""),
            row.get("required_path", ""),
            row.get("blocking_level", ""),
            row.get("next_action", ""),
        )

    def _load_stage4_evidence_todo_table(self) -> None:
        if not hasattr(self, "stage4_todo_table"):
            return
        rows = self._read_stage4_evidence_todo_rows()
        open_only = bool(self.vars.get("step07_stage4_todo_open_only") and self.vars["step07_stage4_todo_open_only"].get())
        if open_only:
            rows = [row for row in rows if self._stage4_todo_is_open(row)]
        rows.sort(key=lambda r: (not self._stage4_todo_is_open(r), r.get("blocking_level", ""), r.get("task_type", ""), r.get("task_id", "")))
        self.stage4_evidence_todo_rows = rows
        for item in self.stage4_todo_table.get_children():
            self.stage4_todo_table.delete(item)
        for idx, row in enumerate(rows[:500]):
            iid = f"todo-{idx}"
            self.stage4_todo_table.insert("", "end", iid=iid, values=self._stage4_todo_table_row_values(row))
        if hasattr(self, "stage4_todo_detail"):
            if rows:
                self.stage4_todo_detail.configure(text=f"已载入 {len(rows)} 条证据闭环待办。选中一条后，可人工补 PDF、登记文献同步、复制给本地 AI 或打开源表。")
            else:
                self.stage4_todo_detail.configure(text="当前没有未完成证据闭环待办。若刚合并线上包，请先刷新本节进度；若显示全部，也可查看已核销项。")

    def _selected_stage4_todo_row(self) -> dict[str, str] | None:
        if not hasattr(self, "stage4_todo_table"):
            return None
        selection = self.stage4_todo_table.selection()
        if not selection:
            messagebox.showwarning("未选择待办", "请先在证据闭环待办表中选中一条任务。")
            return None
        iid = selection[0]
        try:
            idx = int(iid.split("-", 1)[1])
            return getattr(self, "stage4_evidence_todo_rows", [])[idx]
        except Exception:
            return None

    def _update_stage4_todo_detail(self) -> None:
        if not hasattr(self, "stage4_todo_detail"):
            return
        selection = self.stage4_todo_table.selection() if hasattr(self, "stage4_todo_table") else []
        if not selection:
            return
        row = self._selected_stage4_todo_row()
        if not row:
            return
        text = (
            f"任务：{row.get('task_id', '')}\n"
            f"状态：{row.get('status', '')}；证据状态：{row.get('evidence_state', '')}\n"
            f"下一步：{row.get('next_action', '')}\n"
            f"人工说明：{row.get('manual_instruction', '')}\n"
            f"源表：{row.get('source_file', '')}；source_key：{row.get('source_key', '')}；plan：{row.get('related_plan_id', '')}"
        )
        self.stage4_todo_detail.configure(text=text)

    def _open_selected_stage4_todo_source(self) -> None:
        row = self._selected_stage4_todo_row()
        if not row:
            return
        source_file = (row.get("source_file") or "").strip()
        if not source_file:
            messagebox.showinfo("没有源表", "这条待办没有 source_file 字段。")
            return
        self._open_path(self._stage4_section_dir() / source_file)

    def _copy_selected_stage4_todo_for_ai(self) -> None:
        row = self._selected_stage4_todo_row()
        if not row:
            return
        section = self.vars["step07_section"].get().strip() or "2.1"
        text = f"""请处理这个 ReviewFlow Stage4 Step 8 单条证据闭环待办。

先确认执行路线：remote_mcp、local_mcp 或 local_directory 三选一。remote_mcp/local_mcp 路线所有写回通过 stage4_* MCP 白名单工具；local_directory 路线只能直接编辑真实 section workspace 的白名单文件并运行 stage4-progress 刷新。不得写影子项目副本。Step 8 只做证据闭环，不写 09 段落或 section draft。

## Zotero reference-tag writeback hard gate

凡是本待办涉及 adopted / normalized / superseded / assigned 的正式 `[REXXX]`，归一化不算完成，直到对应 Zotero item 被重新 fetch 并确认 `tags` 字段含同一个裸 `REXXX` tag。

采用或新归一化来源必须通过 ReviewFlow MCP / library-ops / Zotero Local API 写回，不得直接改 `zotero.sqlite`。Zotero item 至少要有正确 evidence-role 章节标签（core/direct 用 `#{section}`，context/background 用 `##{section}`）、`stage4:{section}`、补充文献的 `AI补充`、`AI章节分类记录`、裸 `REXXX`。写回后必须记录 `normalized_ref=[REXXX]`、`zotero_key`、`zotero_reference_tag=REXXX`、`zotero_reference_tag_applied=yes`、`zotero_reference_tag_verified_at`、`citation_allowed_in_C=yes/no`。如果 Zotero 已同步但缺裸 `REXXX` tag，标 `zotero_reference_tag_pending`，排队/执行 tag-update writeback，并保持相关 Step 8 closure row open；不得让 Step 9 引用该 `[REXXX]`。

补充文献的正式 `REXXX` 只能来自明确结构化字段（`normalized_ref_id` / `ref_id` / `reference_id`）或已验证的 Citation normalization map；不得从说明文字、why_needed、support_claim、notes 中提到的 seed refs 抽取。即使 DOI/title 查重命中已有 `REXXX`，也必须反查该 `REXXX` 没有在 Zotero 或 `GLOBAL_RE_REGISTRY.csv` 绑定到另一篇 DOI/title/Zotero key；有冲突则保持待办 open/conflict，不得复用。

待办字段：
- task_id: {row.get('task_id', '')}
- task_type: {row.get('task_type', '')}
- paragraph_id: {row.get('paragraph_id', '')}
- target_ref_or_doi: {row.get('target_ref_or_doi', '')}
- title: {row.get('title', '')}
- source_register: {row.get('source_register', '')}
- source_key: {row.get('source_key', '')}
- required_path: {row.get('required_path', '')}
- blocking_level: {row.get('blocking_level', '')}
- status: {row.get('status', '')}
- evidence_state: {row.get('evidence_state', '')}
- related_plan_id: {row.get('related_plan_id', '')}
- next_action: {row.get('next_action', '')}
- manual_instruction: {row.get('manual_instruction', '')}
- source_file: {row.get('source_file', '')}

执行顺序：
1. MCP 路线调用 stage4_get_workspace(section=当前section)、stage4_read_context(section=当前section) 核对 workspace；local_directory 路线读取 stage4_manifest.json/stage4_progress.json 核对真实目录。
2. 读取 evidence_closure_todo_register.csv，但不要直接编辑它；应更新 source_register 或调用专用 MCP 工具，然后刷新进度。只处理未闭环状态：open/pending/queued/queued_for_watcher/waiting_for_watcher/manual_pdf_attached_needs_ai_read/local_ai_read_required/browser_login_needed/waiting_for_human_browser_login/failed_needs_manual_supply/manual_zotero_sync_needed/manual_zotero_synced_needs_verification。resolved/rejected/deferred 只记录。
3. 对 failed_needs_manual_supply：只有用户已人工补 PDF、登记 Zotero 同步，或 todo 给出新的 MCP-readable path / Zotero key 时才继续核销；否则保留人工待办。
4. 若有 related_plan_id，先查 plan 状态；已 applied/synced 只刷新核销，pending 且 MCP 支持时再 execute_library_ops_plan(auto_apply_zotero=true)，failed 写 failure_reason 和人工说明。
5. 按 task_type 执行：
   - supplement_zotero_sync_or_decision：GLOBAL_RE_REGISTRY / DOI / title 查重 → Zotero/Scopus/ScienceDirect 核实 → 验证是否研究型论文 → duplicate/reject/defer 用 stage4_upsert_audit_row；adopt 用 stage4_accept_supplement_for_draft；已人工/watcher 同步 Zotero 时先验证 Zotero key/DOI/章节标签/AI章节分类记录/裸 `REXXX` tag，能验证才 stage4_mark_supplement_manually_synced，否则保留 manual_zotero_synced_needs_verification 或 zotero_reference_tag_pending。
   - research_article_type_validation：用 metadata/abstract/source type 核实 publication_type/study_type；非研究型 core/direct 文献必须降级、替换、defer 或 reject。
   - fulltext_fetch_or_read：Zotero PDF/text first → resolve_fulltext_path(create_fetch_plan=true) 检查 direct/OA/Unpaywall/Crossref/browser candidates/plan_id → ScienceDirect/Elsevier/10.1016 必须 sciencedirect_fulltext_by_doi 或 API/direct/queue 优先，不先 browser → 非 Elsevier 先 direct/OA/Crossref/queue，再 browser fallback → 只有实际读取正文 PDF/fulltext 且确认不是 SI/ESI/MMC 后才 stage4_mark_fulltext_used；失败写 failed_needs_manual_supply/browser_login_needed/manual_instruction。
   - evidence_gap_resolution：回看 A/B；按 workspace 配置 min_refs_per_paragraph、B 大纲 supporting_refs 和人工标准判断，不要为凑数引入边界外文献；证据足够则 upsert evidence_gap_register=resolved；仍缺则创建 supplement/fulltext 任务或标 waiting/defer/write_with_caveat。
   - online_todo_need_local_fulltext：按全文任务处理，全文已读并 mark used 后才能 resolved。
   - online_todo_need_local_zotero_sync：按补文献同步处理，Zotero 入库/标签/AI章节分类记录/裸 `REXXX` tag 完成并可验证后才能 resolved。
   - zotero_writeback_plan：先查 related_plan_id 状态；已完成只刷新，pending 才 execute_library_ops_plan(auto_apply_zotero=true)，failed 写人工说明；不能直接改 JSONL 冒充完成。
6. 完成或转 pending 后先刷新：MCP 路线调用 stage4_refresh_progress；local_directory 路线运行 reviewflow-step07 stage4-progress --workspace <当前section workspace>。读取刷新后的 evidence_closure_todo_register/evidence_closure，必要时写 STEP8_EVIDENCE_RESOLUTION_REPORT.md，再刷新一次，并根据最后一次 evidence_closure 汇报 status、evidence_pending_total、remaining_actions、manual_fulltext_supply_needed。

完成定义：supplement 需 duplicate/rejected/deferred 或 synced/manual_zotero_synced 且 Zotero 标签/AI章节分类记录/裸 `REXXX` tag 可验证；fulltext 必须读到正文并 stage4_mark_fulltext_used 或在 local_directory 路线写入等价 source register 状态；online_todo 只有其指向的真实任务完成后才可 resolved。工具名以当前 MCP 实际暴露为准，不存在的工具不要伪造调用结果。
"""
        self.clipboard_clear()
        self.clipboard_append(text)
        messagebox.showinfo("已复制", "已复制选中待办给本地 AI。")

    def _stage4_register_manual_pdf_from_selected_todo(self) -> None:
        row = self._selected_stage4_todo_row()
        if not row:
            return
        task_text = " ".join([row.get("task_type", ""), row.get("required_path", ""), row.get("source_register", ""), row.get("next_action", "")]).lower()
        if "fulltext" not in task_text and "pdf" not in task_text:
            if not messagebox.askyesno("确认人工补 PDF", "选中任务看起来不是全文/PDF 任务。仍要登记人工补 PDF 吗？"):
                return
        pdf = filedialog.askopenfilename(
            title="选择已经人工补充/准备挂回 Zotero 的正文 PDF",
            filetypes=(("PDF", "*.pdf"), ("All files", "*.*")),
        )
        if not pdf:
            return
        workspace = self._stage4_section_dir()
        target = (row.get("target_ref_or_doi") or "").strip()
        doi = target if target.lower().startswith("10.") or "/" in target else ""
        zotero_key = "" if doi else target
        def run() -> None:
            payload = register_stage4_manual_fulltext_pdf(
                workspace,
                pdf_path=pdf,
                request_id=row.get("source_key") or row.get("task_id") or "",
                ref_or_doi=doi or target,
                zotero_key=zotero_key,
                title=row.get("title", ""),
                paragraph_id=row.get("paragraph_id", ""),
                library_ops_plan_id=row.get("related_plan_id", ""),
                attach_report=f"registered_from_gui:{Path(pdf).name}",
            )
            progress = payload.get("progress") or {}
            self._append_log(self.log_stage4_review if hasattr(self, "log_stage4_review") else None, f"已登记人工 PDF：{payload.get('request_id')}；状态：{payload.get('status')}")
            self._update_stage4_review_widgets(progress)
            self._load_stage4_evidence_todo_table()
        self._safe(self.log_stage4_review if hasattr(self, "log_stage4_review") else None, run)

    def _stage4_register_manual_supplement_sync_from_selected_todo(self) -> None:
        row = self._selected_stage4_todo_row()
        if not row:
            return
        task_text = " ".join([row.get("task_type", ""), row.get("required_path", ""), row.get("source_register", ""), row.get("next_action", "")]).lower()
        if "supplement" not in task_text and "zotero" not in task_text and "文献" not in task_text:
            if not messagebox.askyesno("确认登记文献同步", "选中任务看起来不是补文献/Zotero 同步任务。仍要登记文献已同步吗？"):
                return
        target = (row.get("target_ref_or_doi") or "").strip()
        doi_initial = target if target.lower().startswith("10.") or (target.count("/") == 1 and any(ch.isdigit() for ch in target)) else ""
        zotero_initial = "" if doi_initial else target
        zotero_key = simpledialog.askstring("Zotero Key", "请输入远端 Zotero 条目 key（可留空，但建议填写）：", initialvalue=zotero_initial, parent=self)
        if zotero_key is None:
            return
        note = simpledialog.askstring("同步说明", "请确认已在远端 Zotero 去重/入库/打章节标签/写 AI章节分类记录。可填写说明：", initialvalue="已在远端 Zotero 手动同步、打章节标签和 AI章节分类记录。", parent=self)
        if note is None:
            return
        workspace = self._stage4_section_dir()
        def run() -> None:
            payload = register_stage4_manual_supplement_sync(
                workspace,
                candidate_id=row.get("source_key") or row.get("task_id") or "",
                doi=doi_initial,
                zotero_key=zotero_key.strip(),
                title=row.get("title", ""),
                paragraph_id=row.get("paragraph_id", ""),
                sync_note=note.strip(),
                human_reviewer="gui_manual",
            )
            progress = payload.get("progress") or {}
            self._append_log(self.log_stage4_review if hasattr(self, "log_stage4_review") else None, f"已登记人工同步文献：{payload.get('candidate_id')}；状态：{payload.get('status')}")
            self._update_stage4_review_widgets(progress)
            self._load_stage4_evidence_todo_table()
        self._safe(self.log_stage4_review if hasattr(self, "log_stage4_review") else None, run)

    def _update_stage4_review_widgets(self, progress: dict) -> None:
        if hasattr(self, "stage4_queue_status"):
            self.stage4_queue_status.configure(
                text=self._format_stage4_queue_summary(progress),
                fg=(WARNING if (progress.get("queues") or {}).get("needs_attention") else SUCCESS),
                bg=("#FFF7ED" if (progress.get("queues") or {}).get("needs_attention") else "#ECFDF5"),
            )
        if hasattr(self, "stage4_dashboard_status"):
            dashboard = progress.get("dashboard") or {}
            has_attention = dashboard.get("attention_level") in {"blocked", "review"}
            self.stage4_dashboard_status.configure(
                text=self._format_stage4_dashboard_summary(progress),
                fg=(WARNING if has_attention else SUCCESS),
                bg=("#EFF6FF" if has_attention else "#ECFDF5"),
            )

    def _format_stage4_queue_summary(self, progress: dict) -> str:
        queues = progress.get("queues") or {}
        if not queues:
            return "待办摘要：暂无 queue 信息；请先刷新本节进度。"
        et = queues.get("evidence_closure_todos") or {}
        lines = [
            "证据闭环待办表："
            f"open {et.get('open', 0)} / total {et.get('total', 0)}；"
            f"manual {et.get('manual_path_open', 0)}；"
            f"watcher {et.get('watcher_path_open', 0)}；"
            f"local AI {et.get('local_ai_path_open', 0)}。",
            f"文件：{et.get('file', '05_audit/evidence_closure_todo_register.csv')}",
            "规则：Step 8 只关闭证据闭环待办；proposed/pending/ONLINE_SUPP 不能作为最终正文证据。",
        ]
        top_open = et.get("top_open") or []
        for row in top_open[:5]:
            target = row.get("target_ref_or_doi") or row.get("title") or row.get("task_id")
            lines.append(f"- {row.get('task_type')}: {target} · {row.get('required_path')} · {row.get('next_action')}")
        if not top_open and not int(et.get('open', 0) or 0):
            lines.append("当前证据闭环待办表没有 open 项；可进入 Step 9 前仍需人工终审。")
        return "\n".join(lines)

    def _format_stage4_dashboard_summary(self, progress: dict) -> str:
        dashboard = progress.get("dashboard") or {}
        if not dashboard:
            return "Dashboard：暂无解析结果；请先刷新本节进度。"
        lines = [
            f"Dashboard：{dashboard.get('output_completion_bar', '')} {dashboard.get('output_completion_percent', 0)}% · "
            f"{dashboard.get('attention_level', 'unknown')} · pending {dashboard.get('pending_total', 0)}",
        ]
        phase_cards = dashboard.get("phase_cards") or []
        for card in phase_cards[:4]:
            lines.append(f"- {card.get('key', '')} {card.get('label', '')}: {card.get('status', '')} · {card.get('summary', '')}")
        risks = dashboard.get("risk_flags") or []
        if risks:
            risk_text = "；".join(str(item.get("message", "")) for item in risks[:2] if item.get("message"))
            extra = len(risks) - 2
            lines.append(f"风险：{risk_text}" + (f"；另有 {extra} 项" if extra > 0 else ""))
        else:
            lines.append("风险：当前没有解析出的阻塞项。")
        next_actions = dashboard.get("next_actions") or []
        if next_actions:
            lines.append(f"下一步：{next_actions[0]}")
        return "\n".join(lines)

    def _load_stage4_review_snapshot(self) -> None:
        if not (hasattr(self, "stage4_queue_status") or hasattr(self, "stage4_dashboard_status")):
            return
        progress_file = self._stage4_section_dir() / "stage4_progress.json"
        if not progress_file.exists():
            if hasattr(self, "stage4_queue_status"):
                self.stage4_queue_status.configure(text="待办摘要：暂无 queue 信息；请先刷新本节进度。", fg=WARNING, bg="#FFF7ED")
            if hasattr(self, "stage4_dashboard_status"):
                self.stage4_dashboard_status.configure(text="Dashboard：暂无解析结果；请先刷新本节进度。", fg=MUTED, bg="#EFF6FF")
            return
        try:
            progress = json.loads(progress_file.read_text(encoding="utf-8"))
        except Exception:
            return
        if hasattr(self, "stage4_queue_status"):
            self.stage4_queue_status.configure(
                text=self._format_stage4_queue_summary(progress),
                fg=(WARNING if (progress.get("queues") or {}).get("needs_attention") else SUCCESS),
                bg=("#FFF7ED" if (progress.get("queues") or {}).get("needs_attention") else "#ECFDF5"),
            )
        if hasattr(self, "stage4_dashboard_status"):
            dashboard = progress.get("dashboard") or {}
            has_attention = dashboard.get("attention_level") in {"blocked", "review"}
            self.stage4_dashboard_status.configure(
                text=self._format_stage4_dashboard_summary(progress),
                fg=(WARNING if has_attention else SUCCESS),
                bg=("#EFF6FF" if has_attention else "#ECFDF5"),
            )
        self._load_stage4_evidence_todo_table()

    def _refresh_stage4_summary(self) -> None:
        if not hasattr(self, "stage4_status"):
            return
        workspace = self._stage4_section_dir()
        master = self._stage4_prompt_path("AI_MASTER_PROMPT")
        index = Path(self.vars["step07_stage4_outdir"].get().strip() or "runs/stage4_sections") / "stage4_sections_index.csv"
        if master.exists():
            queue_note = ""
            progress_file = workspace / "stage4_progress.json"
            if progress_file.exists():
                try:
                    progress = json.loads(progress_file.read_text(encoding="utf-8"))
                    queue_note = "\n" + self._format_stage4_queue_summary(progress)
                except Exception:
                    queue_note = ""
            msg = (
                f"已生成当前章节工作区：{workspace}\n"
                f"下一步：可先复制线上往返提示词生成 A/B/C0；合并后复制 Step 8 本地证据闭环提示词，让本地 AI 按 remote_mcp / local_mcp / local_directory 三选一路线补全文、补文献和归一化引用；Step 9 才写逐段初稿。输出保存回当前 workspace 的 03_outputs，审计保存回 05_audit。\n"
                f"AI Master Prompt：{master}\n"
                f"全文章节进度 index：{index}"
                f"{queue_note}"
            )
        else:
            msg = "等待生成当前章节工作区。请先完成 06，并选择 step06_ai_classification_merged.csv。"
        self.stage4_status.configure(text=msg)

    def _generate_stage4_workspace(self) -> None:
        def run() -> None:
            outline = self.vars["step07_outline"].get().strip()
            library = self.vars["step07_library"].get().strip()
            classification = self.vars["step07_classification"].get().strip()
            outdir = self.vars["step07_stage4_outdir"].get().strip() or "runs/stage4_sections"
            section = self.vars["step07_section"].get().strip()
            if not outline or not Path(outline).exists():
                raise FileNotFoundError("请先选择 outline 文件。")
            if not library or not Path(library).exists():
                raise FileNotFoundError("请先选择文献库 Excel/CSV 文件。")
            if not classification or not Path(classification).exists():
                raise FileNotFoundError("请先选择 06 生成的 step06_ai_classification_merged.csv。")
            if not section:
                raise ValueError("请填写目标章节号，例如 2.1。")
            result = make_stage4_workspace(
                outline,
                library,
                classification,
                outdir,
                section=section,
                sheet=self.vars["step07_sheet"].get().strip() or None,
                include_indirect=bool(self.vars["step07_include_indirect"].get()),
                max_papers=int(self.vars["step07_max_papers"].get().strip() or "120"),
                topic=self.vars["step07_stage4_topic"].get().strip() or None,
                writing_language=self.vars["step07_stage4_language"].get().strip() or "English",
                min_paragraph_refs=int(self.vars["step07_stage4_min_refs"].get().strip() or "4"),
                mcp_profile=self.vars["step07_stage4_mcp_profile"].get().strip() or "local_or_public",
                target_collection=self.vars["step07_target_collection"].get().strip() or None,
            )
            self.vars["step07_stage4_workspace"].set(str(result.section_dir))
            self._append_log(self.log_stage4, f"当前章节工作区已生成：{result.section_dir}")
            self._append_log(self.log_stage4, f"AI Master Prompt：{result.master_prompt_file}")
            self._append_log(self.log_stage4, f"纳入/候选/省略：{result.selected_count}/{result.candidate_count}/{result.omitted_count}")
            self._write_manifest(result.section_dir, "stage4_workspace_generated", {"section": section, "master_prompt": str(result.master_prompt_file), "selected_count": result.selected_count})
            self._refresh_stage4_summary()
        self._safe(self.log_stage4 if hasattr(self, "log_stage4") else None, run)

    def _generate_stage4_introduction_workspace(self) -> None:
        def run() -> None:
            outline = self.vars["step07_outline"].get().strip()
            library = self.vars["step07_library"].get().strip()
            outdir = self.vars["step07_stage4_outdir"].get().strip() or "runs/stage4_sections"
            section = self.vars["step07_section"].get().strip()
            if not section or "." in section:
                section = "1"
                self.vars["step07_section"].set(section)
            if not outline or not Path(outline).exists():
                raise FileNotFoundError("请先选择 outline 文件。")
            if not library or not Path(library).exists():
                raise FileNotFoundError("请先选择文献库 Excel/CSV 文件。")
            result = make_stage4_introduction_workspace(
                outline,
                library,
                outdir,
                section=section,
                section_title="Introduction",
                sheet=self.vars["step07_sheet"].get().strip() or None,
                topic=self.vars["step07_stage4_topic"].get().strip() or None,
                writing_language=self.vars["step07_stage4_language"].get().strip() or "English",
                min_paragraph_refs=int(self.vars["step07_stage4_min_refs"].get().strip() or "5"),
                mcp_profile=self.vars["step07_stage4_mcp_profile"].get().strip() or "local_or_public",
                target_collection=self.vars["step07_target_collection"].get().strip() or None,
            )
            self.vars["step07_stage4_workspace"].set(str(result.section_dir))
            self._append_log(self.log_stage4, f"引言特殊章节工作区已生成：{result.section_dir}")
            self._append_log(self.log_stage4, f"AI Master Prompt：{result.master_prompt_file}")
            self._append_log(self.log_stage4, "下一步：点击“准备引言材料”，或直接生成线上输入包时自动准备。")
            self._write_manifest(result.section_dir, "stage4_introduction_workspace_generated", {"section": section, "master_prompt": str(result.master_prompt_file)})
            self._refresh_stage4_summary()
        self._safe(self.log_stage4 if hasattr(self, "log_stage4") else None, run)

    def _generate_stage4_conclusion_workspace(self) -> None:
        def run() -> None:
            outline = self.vars["step07_outline"].get().strip()
            outdir = self.vars["step07_stage4_outdir"].get().strip() or "runs/stage4_sections"
            if not outline or not Path(outline).exists():
                raise FileNotFoundError("请先选择 outline 文件。")
            self.vars["step07_section"].set("conclusion")
            result = make_stage4_conclusion_workspace(
                outline,
                outdir,
                section="conclusion",
                section_title="Conclusion and outlook",
                topic=self.vars["step07_stage4_topic"].get().strip() or None,
                writing_language=self.vars["step07_stage4_language"].get().strip() or "English",
                min_paragraph_refs=int(self.vars["step07_stage4_min_refs"].get().strip() or "0"),
                mcp_profile=self.vars["step07_stage4_mcp_profile"].get().strip() or "local_or_public",
                target_collection=self.vars["step07_target_collection"].get().strip() or None,
            )
            self.vars["step07_stage4_workspace"].set(str(result.section_dir))
            self._append_log(self.log_stage4, f"结论与展望特殊章节工作区已生成：{result.section_dir}")
            self._append_log(self.log_stage4, f"AI Master Prompt：{result.master_prompt_file}")
            self._append_log(self.log_stage4, "下一步：可先复制“结论范文选择提示词”交给本地 AI；新提示词会选择范文并尽量直接准备/校验结论材料。也可点击“准备结论材料”。")
            self._write_manifest(result.section_dir, "stage4_conclusion_workspace_generated", {"section": "conclusion", "master_prompt": str(result.master_prompt_file)})
            self._refresh_stage4_summary()
        self._safe(self.log_stage4 if hasattr(self, "log_stage4") else None, run)

    def _sync_stage4_library_from_zotero(self) -> None:
        def run() -> None:
            root = Path(self.vars["step07_stage4_outdir"].get().strip() or "runs/stage4_sections")
            out_dir = root / "00_zotero_library_exports"
            stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            out = out_dir / f"zotero_library_synced_{stamp}.xlsx"
            collection = self.vars["step07_target_collection"].get().strip()
            self._append_log(self.log_stage4, f"开始同步 Zotero 文献库表格：{out}")
            result = export_zotero_library_table(out, collection=collection, source="auto")
            self.vars["step07_library"].set(str(result.output_file))
            self.vars["library"].set(str(result.output_file))
            self._append_log(self.log_stage4, f"Zotero 文献库表格已更新：{result.output_file}")
            self._append_log(self.log_stage4, f"导出条目：{result.row_count}；跳过无 RE tag：{result.skipped_without_re_tag}；报告：{result.report_file}")
            messagebox.showinfo("同步完成", f"已更新文献库表格并填入“文献库 Excel/CSV”：\n{result.output_file}")
        self._safe(self.log_stage4 if hasattr(self, "log_stage4") else None, run)

    def _prepare_stage4_introduction(self) -> None:
        def run() -> None:
            workspace = self._stage4_section_dir()
            if not (workspace / "stage4_manifest.json").exists():
                raise FileNotFoundError("请先生成引言工作区。")
            result = prepare_stage4_introduction_inputs(
                workspace,
                scopus_query=self.vars["step07_intro_query"].get().strip(),
                max_reviews=int(self.vars["step07_intro_max_reviews"].get().strip() or "80"),
                target_collection=self.vars["step07_target_collection"].get().strip() or None,
            )
            logbox = self.log_stage4_prompts if hasattr(self, "log_stage4_prompts") else (self.log_stage4 if hasattr(self, "log_stage4") else None)
            self._append_log(logbox, f"引言材料准备完成：{result.review_count} 篇顶刊综述。")
            self._append_log(logbox, f"合并后的全量文献库：{result.combined_library_csv}")
            self._append_log(logbox, f"分批文献上下文：{len(result.combined_library_context_files)} 个文件")
            self._append_log(logbox, f"综述-only 审计清单：{result.review_library_csv}")
            self._append_log(logbox, f"正文合并稿：{result.merged_body_file}")
            self._append_log(logbox, f"范文引言文件：{len(result.exemplar_files)} 个；Zotero 同步计划：{len(result.library_ops_plan_ids)} 个")
            self._open_path(result.combined_library_csv.parent)
            self._refresh_stage4_summary()
        self._safe(self.log_stage4_prompts if hasattr(self, "log_stage4_prompts") else (self.log_stage4 if hasattr(self, "log_stage4") else None), run)

    def _prepare_stage4_conclusion(self) -> None:
        def run() -> None:
            workspace = self._stage4_section_dir()
            if not (workspace / "stage4_manifest.json").exists():
                raise FileNotFoundError("请先生成结论与展望工作区。")
            exemplar_dir = self.vars["step07_conclusion_exemplar_dir"].get().strip() or None
            result = prepare_stage4_conclusion_inputs(workspace, exemplar_dir=exemplar_dir)
            logbox = self.log_stage4_prompts if hasattr(self, "log_stage4_prompts") else (self.log_stage4 if hasattr(self, "log_stage4") else None)
            self._append_log(logbox, f"结论材料准备完成：{result.body_section_count} 个正文 section。")
            self._append_log(logbox, f"合并正文：{result.merged_body_file}")
            self._append_log(logbox, f"正文来源索引：{result.body_source_index_csv}")
            self._append_log(logbox, f"范文结论文件：{len(result.exemplar_files)} 个")
            self._open_path(result.merged_body_file.parent)
            self._refresh_stage4_summary()
        self._safe(self.log_stage4_prompts if hasattr(self, "log_stage4_prompts") else (self.log_stage4 if hasattr(self, "log_stage4") else None), run)

    def _generate_all_stage4_workspaces(self) -> None:
        def run() -> None:
            outline = self.vars["step07_outline"].get().strip()
            library = self.vars["step07_library"].get().strip()
            classification = self.vars["step07_classification"].get().strip()
            outdir = self.vars["step07_stage4_outdir"].get().strip() or "runs/stage4_sections"
            if not outline or not Path(outline).exists():
                raise FileNotFoundError("请先选择 outline 文件。")
            if not library or not Path(library).exists():
                raise FileNotFoundError("请先选择文献库 Excel/CSV 文件。")
            if not classification or not Path(classification).exists():
                raise FileNotFoundError("请先选择 06 生成的 step06_ai_classification_merged.csv。")
            results = make_all_stage4_workspaces(
                outline,
                library,
                classification,
                outdir,
                sheet=self.vars["step07_sheet"].get().strip() or None,
                include_indirect=bool(self.vars["step07_include_indirect"].get()),
                max_papers=int(self.vars["step07_max_papers"].get().strip() or "120"),
                topic=self.vars["step07_stage4_topic"].get().strip() or None,
                writing_language=self.vars["step07_stage4_language"].get().strip() or "English",
                min_paragraph_refs=int(self.vars["step07_stage4_min_refs"].get().strip() or "4"),
                mcp_profile=self.vars["step07_stage4_mcp_profile"].get().strip() or "local_or_public",
                target_collection=self.vars["step07_target_collection"].get().strip() or None,
            )
            self._append_log(self.log_stage4, f"已生成 {len(results)} 个章节初稿工作区：{outdir}")
            for r in results[:20]:
                self._append_log(self.log_stage4, f"- {r.section}: {r.selected_count}/{r.candidate_count} -> {r.section_dir}")
            if results:
                current = self.vars["step07_section"].get().strip() or results[0].section
                self.vars["step07_stage4_workspace"].set(str(Path(outdir) / section_slug(current)))
            self._refresh_stage4_summary()
        self._safe(self.log_stage4 if hasattr(self, "log_stage4") else None, run)

    def _refresh_stage4_progress(self) -> None:
        def run() -> None:
            workspace = self._stage4_section_dir()
            progress = refresh_stage4_progress(workspace)
            logbox = self.log_stage4_prompts if hasattr(self, "log_stage4_prompts") else (self.log_stage4 if hasattr(self, "log_stage4") else None)
            self._append_log(logbox, f"整体状态：{progress.get('overall_status')}")
            for name, status in (progress.get("outputs") or {}).items():
                self._append_log(logbox, f"- {name}: {status}")
            queue_summary = self._format_stage4_queue_summary(progress)
            self._append_log(logbox, queue_summary)
            if hasattr(self, "log_stage4_review"):
                self._append_log(self.log_stage4_review, queue_summary)
            if hasattr(self, "stage4_queue_status"):
                self.stage4_queue_status.configure(text=queue_summary, fg=(WARNING if (progress.get("queues") or {}).get("needs_attention") else SUCCESS), bg=("#FFF7ED" if (progress.get("queues") or {}).get("needs_attention") else "#ECFDF5"))
            if hasattr(self, "stage4_dashboard_status"):
                dashboard = progress.get("dashboard") or {}
                has_attention = dashboard.get("attention_level") in {"blocked", "review"}
                self.stage4_dashboard_status.configure(
                    text=self._format_stage4_dashboard_summary(progress),
                    fg=(WARNING if has_attention else SUCCESS),
                    bg=("#EFF6FF" if has_attention else "#ECFDF5"),
                )
            self._load_stage4_evidence_todo_table()
            self._refresh_stage4_summary()
        self._safe(self.log_stage4_prompts if hasattr(self, "log_stage4_prompts") else None, run)

    def _refresh_stage4_index(self) -> None:
        def run() -> None:
            outline = self.vars["step07_outline"].get().strip()
            library = self.vars["step07_library"].get().strip()
            classification = self.vars["step07_classification"].get().strip()
            outdir = self.vars["step07_stage4_outdir"].get().strip() or "runs/stage4_sections"
            if not outline or not Path(outline).exists():
                raise FileNotFoundError("请先选择 outline 文件。")
            if not library or not Path(library).exists():
                raise FileNotFoundError("请先选择文献库 Excel/CSV 文件。")
            if not classification or not Path(classification).exists():
                raise FileNotFoundError("请先选择 06 生成的 step06_ai_classification_merged.csv。")
            out = build_stage4_index(outline, library, classification, outdir, sheet=self.vars["step07_sheet"].get().strip() or None, include_indirect=bool(self.vars["step07_include_indirect"].get()))
            self._append_log(self.log_stage4 if hasattr(self, "log_stage4") else None, f"整篇文章章节进度表已刷新：{out}")
            self._refresh_stage4_summary()
        self._safe(self.log_stage4 if hasattr(self, "log_stage4") else None, run)

    def _make_stage4_online_pack(self) -> None:
        def run() -> None:
            workspace = self._stage4_section_dir()
            if not (workspace / "stage4_manifest.json").exists():
                raise FileNotFoundError("请先生成当前章节工作区。")
            phase = self.vars["step07_stage4_online_phase"].get().strip() or "AB"
            result = make_stage4_online_input_pack(
                workspace,
                phase=phase,
                introduction_query=self.vars["step07_intro_query"].get().strip(),
                max_introduction_reviews=int(self.vars["step07_intro_max_reviews"].get().strip() or "80"),
                conclusion_exemplar_dir=self.vars["step07_conclusion_exemplar_dir"].get().strip() or None,
            )
            logbox = self.log_stage4_prompts if hasattr(self, "log_stage4_prompts") else None
            self._append_log(logbox, f"线上输入包已生成：{result.zip_file}")
            self._append_log(logbox, f"线上提示词：{result.prompt_file}")
            self._append_log(logbox, "建议上传整个 zip；线上 AI 返回 output package 后点击“合并线上输出包”。")
            self._open_path(result.zip_file.parent)
            self._refresh_stage4_summary()
        self._safe(self.log_stage4_prompts if hasattr(self, "log_stage4_prompts") else None, run)

    def _merge_stage4_online_output(self) -> None:
        workspace = self._stage4_section_dir()
        if not (workspace / "stage4_manifest.json").exists():
            messagebox.showwarning("未找到工作区", "请先生成当前章节工作区。")
            return
        path = filedialog.askopenfilename(
            title="选择线上 AI 返回的输出包 zip",
            filetypes=(("Zip package", "*.zip"), ("All files", "*.*")),
        )
        if not path:
            folder = filedialog.askdirectory(title="或选择线上 AI 返回的输出目录")
            path = folder or ""
        if not path:
            return
        def run() -> None:
            result = merge_stage4_online_output(workspace, path)
            logbox = self.log_stage4_prompts if hasattr(self, "log_stage4_prompts") else None
            self._append_log(logbox, f"已合并线上输出包：{result.source}")
            self._append_log(logbox, f"复制 outputs：{len(result.copied_outputs)}；段落：{len(result.copied_paragraphs)}；audit：{len(result.merged_audit_files)}；TODO：{len(result.appended_todo_files)}")
            self._append_log(logbox, (result.progress.get("queues") or {}).get("attention_text", ""))
            if hasattr(self, "stage4_queue_status"):
                queue_summary = self._format_stage4_queue_summary(result.progress)
                self.stage4_queue_status.configure(text=queue_summary, fg=(WARNING if (result.progress.get("queues") or {}).get("needs_attention") else SUCCESS), bg=("#FFF7ED" if (result.progress.get("queues") or {}).get("needs_attention") else "#ECFDF5"))
            self._load_stage4_evidence_todo_table()
            self._refresh_stage4_summary()
        self._safe(self.log_stage4_prompts if hasattr(self, "log_stage4_prompts") else None, run)

    def _copy_stage4_prompt(self, marker: str, preferred_route: str = "") -> None:
        path = self._stage4_prompt_path(marker)
        if not path.exists():
            messagebox.showwarning("未找到提示词", f"请先生成当前章节工作区。\n缺少：{path}")
            return
        text = path.read_text(encoding="utf-8")
        if preferred_route:
            text = self._stage4_route_override(text, marker, preferred_route)
        self.clipboard_clear()
        self.clipboard_append(text)
        suffix = f"\n执行路线已固定为 {preferred_route}。" if preferred_route else ""
        messagebox.showinfo("已复制", f"已复制 {path.name}。{suffix}")

    def _stage4_route_override(self, text: str, marker: str, route: str) -> str:
        section = self.vars["step07_section"].get().strip() or "2.1"
        workspace = str(self._stage4_section_dir())
        root = self.vars["step07_stage4_outdir"].get().strip() or "runs/stage4_sections"
        step_label = "Step 8 evidence closure" if "LOCAL_EVIDENCE" in marker else "Step 9 paragraph writing" if "09_PARAGRAPH" in marker else "Stage4 collaboration"
        step8_extra = """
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
   - the section evidence-role tag: `#{section}` for core/direct evidence, or `##{section}` for context/background evidence
   - `stage4:{section}`
   - `AI补充` when the item was added as a supplement
   - `AI章节分类记录`
   - the exact normalized reference tag as a bare Zotero tag, e.g. `RE275` (Markdown citations still use `[RE275]`)
4. After the writeback/watcher/manual sync, fetch the Zotero item again and verify that the exact bare `REXXX` tag is present in the Zotero `tags` field.
5. Record the verification in Step 8 audit tables with fields or notes equivalent to: `normalized_ref=[REXXX]`, `zotero_key=...`, `zotero_reference_tag=REXXX`, `zotero_reference_tag_applied=yes`, `zotero_reference_tag_verified_at=...`, `citation_allowed_in_C=yes/no`.
6. Do not mark the citation-normalization task as fully resolved, and do not allow Step 9 to cite `[REXXX]`, unless both conditions are true: the source has been normalized in Stage4 registers/outline/report; and the corresponding Zotero item has been fetched after sync and verified to contain the exact bare `REXXX` tag.
7. If the Zotero item is synced but the bare `REXXX` tag is missing, treat this as `zotero_reference_tag_pending`, queue or apply a tag-update writeback, and leave the relevant Step 8 closure row open until verified.
8. During Step 8.5 normalization, scan all adopted online supplements and newly added papers for missing bare `REXXX` Zotero tags. Backfill missing tags before reporting `evidence_closed`.
9. Also validate section evidence-role tag spelling: use `#{section}` for core/direct evidence and `##{section}` for context/background evidence; do not let a correct RE id hide a wrong section role tag.

Important distinction: Stage4 CSV/register normalization alone is not sufficient. A paper is considered fully normalized only when the Stage4 registers, Step 8 report, paragraph outline, and Zotero item tags all agree on the same `[REXXX]` identity.
""" if "LOCAL_EVIDENCE" in marker else ""
        step9_extra = """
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
""" if "09_PARAGRAPH" in marker else ""
        override = f"""# ReviewFlow app route override — {route}

本提示词由 ReviewFlow app 主线按钮复制；本轮 {step_label} 的执行路线固定为 `{route}`。

## Route lock

- 本轮主线按 `local_mcp` 执行：ReviewFlow app、本地 ReviewFlow MCP、项目 root、Zotero、全文/library-ops 队列应在同一台 Mac 或同一可信本地环境。
- 所有项目写入必须通过本地 ReviewFlow MCP 的 `stage4_*` 白名单工具完成。
- 若下文仍出现 `Non-negotiable remote MCP write policy`、`remote_mcp`、`远端 MCP`、`远端 Mac`、`只能通过远端` 等旧模板措辞，以本段 override 为准；不要把远端 MCP 当作本轮默认路线。
- 不要改用 `local_directory`，除非用户显式复制“本地目录主线”或另行要求。
- 不要创建、复制或修改任何影子项目目录；不要绕过 MCP 直接写 Zotero 数据库、PDF、`.env.local`、密钥或任意非白名单路径。

## Hard MCP gate

正式执行前必须实际调用：

```text
stage4_get_workspace(section="{section}")
```

或：

```text
stage4_read_context(section="{section}")
```

继续执行的硬条件是返回路径精确匹配：

```text
expected_stage4_root = "{root}"
expected_workspace = "{workspace}"
```

若返回中包含 `section` 字段，也必须满足：

```text
section == "{section}"
```

若 `stage4_*` 工具不可见/不可调用、本地 MCP 不可用、调用失败、workspace 不匹配或可用性不确定，立即停止写入并输出：

```text
decision: pause_for_local_mcp
reason: local MCP unavailable or workspace mismatch
```

提示用户启动或修正 ReviewFlow app 的 `MCP -> 本地 MCP`，不得创建本地替代文件、下载包、影子 workspace 或伪造 MCP 返回结果。

{step8_extra}{step9_extra}
---

"""
        return override + text

    def _write_manifest(self, run_dir: Path, event: str, payload: dict) -> None:
        run_dir.mkdir(parents=True, exist_ok=True)
        path = run_dir / "manifest.json"
        if path.exists():
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
            except Exception:
                data = {}
        else:
            data = {}
        events = data.setdefault("events", [])
        events.append({"time": datetime.now().isoformat(timespec="seconds"), "event": event, "payload": payload})
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    def _open_path(self, path_like) -> None:
        path = Path(path_like or ".")
        if not path.exists():
            path.mkdir(parents=True, exist_ok=True) if path.suffix == "" else path.parent.mkdir(parents=True, exist_ok=True)
        target = str(path)
        try:
            if platform.system() == "Windows":
                os.startfile(target)  # type: ignore[attr-defined]
            elif platform.system() == "Darwin":
                subprocess.run(["open", target], check=False)
            else:
                subprocess.run(["xdg-open", target], check=False)
        except Exception as exc:
            messagebox.showerror("无法打开", str(exc))


def main() -> None:
    app = ReviewFlowApp()
    app.mainloop()


if __name__ == "__main__":
    main()
