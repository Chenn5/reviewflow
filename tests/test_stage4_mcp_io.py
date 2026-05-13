from __future__ import annotations

import json
import os
import tempfile
import unittest
from pathlib import Path

import pandas as pd

from reviewflow.mcp.research_gateway import _stage4_call
from reviewflow.step07.stage4_mcp_io import (
    append_stage4_audit_row,
    append_stage4_zotero_writeback_plan,
    upsert_stage4_audit_row,
    write_stage4_audit_markdown,
    accept_stage4_supplement_for_draft,
    get_stage4_queue_summary,
    get_stage4_workspace,
    mark_stage4_fulltext_used,
    mark_stage4_supplement_manually_synced,
    request_stage4_fulltext_for_draft,
    upsert_stage4_audit_row,
    write_stage4_audit_markdown,
    list_stage4_sections,
    read_stage4_context,
    read_stage4_paragraph,
    refresh_stage4_section_progress,
    stage4_root,
    stage4_status_summary,
    write_stage4_output,
    write_stage4_paragraph,
)
from reviewflow.step07.stage4_workspace import make_stage4_workspace


class Stage4McpIoTest(unittest.TestCase):
    def _workspace(self, root: Path) -> Path:
        outline = root / "outline.md"
        outline.write_text("# Demo\n\n## 2.1 Solvation structure\n## 2.2 Interface chemistry\n", encoding="utf-8")
        library = root / "library.csv"
        pd.DataFrame(
            [
                {
                    "number": 1,
                    "ZoteroKey": "ABC123",
                    "Title": "Solvation design",
                    "DOI": "10.1000/demo1",
                    "Abstract Note": "This paper studies solvation structure.",
                }
            ]
        ).to_csv(library, index=False, encoding="utf-8-sig")
        classification = root / "classification.csv"
        pd.DataFrame(
            [
                {
                    "编号": "RE001",
                    "ZoteroKey": "ABC123",
                    "最直接相关章节": "2.1",
                    "间接相关章节": "",
                    "核心贡献与应用点": "Direct solvation evidence.",
                    "置信度": "0.9",
                    "分类理由": "Directly about solvation.",
                }
            ]
        ).to_csv(classification, index=False, encoding="utf-8-sig")
        out = root / "runs" / "stage4_sections"
        os.environ["REVIEWFLOW_STAGE4_ROOT"] = str(out)
        os.environ["REVIEWFLOW_ZOTERO_INDEX_PATH"] = str(root / "missing_zotero_index.sqlite")
        result = make_stage4_workspace(outline, library, classification, out, section="2.1", target_collection="Demo Collection")
        return result.section_dir

    def test_stage4_root_reads_shared_env_when_process_env_missing(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            old_home = os.environ.get("HOME")
            old_stage4_root = os.environ.pop("REVIEWFLOW_STAGE4_ROOT", None)
            try:
                home = Path(td) / "home"
                env_dir = home / ".reviewflow"
                env_dir.mkdir(parents=True)
                expected = Path(td) / "app_selected_stage4_sections"
                (env_dir / ".env.local").write_text(f"export REVIEWFLOW_STAGE4_ROOT='{expected}'\n", encoding="utf-8")
                os.environ["HOME"] = str(home)

                summary = stage4_status_summary()
                self.assertEqual(stage4_root(), expected.resolve())
                self.assertEqual(summary["stage4_root"], str(expected.resolve()))
                self.assertEqual(summary["stage4_root_raw"], str(expected))
                self.assertIn("shared_env:", summary["stage4_root_source"])
            finally:
                if old_home is None:
                    os.environ.pop("HOME", None)
                else:
                    os.environ["HOME"] = old_home
                if old_stage4_root is None:
                    os.environ.pop("REVIEWFLOW_STAGE4_ROOT", None)
                else:
                    os.environ["REVIEWFLOW_STAGE4_ROOT"] = old_stage4_root

    def test_stage4_mcp_io_writes_only_whitelisted_workspace_files(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            section_dir = self._workspace(root)
            workspace = get_stage4_workspace("2.1")
            self.assertEqual(workspace["section"], "2.1")
            self.assertIn("A_literature_analysis", workspace["write_output_aliases"])
            self.assertTrue(read_stage4_context("2.1", max_chars=10000)["files"])

            written = write_stage4_output("2.1", "A_literature_analysis", "# A\n\nDone.")
            self.assertEqual(written["status"], "written")
            self.assertEqual(written["progress"]["outputs"]["07_section_literature_analysis"], "done")
            self.assertTrue((section_dir / "03_outputs" / "07_section_literature_analysis.md").exists())
            self.assertTrue(written["backup_path"])

            paragraph = write_stage4_paragraph("2.1", "1", "# P01\n\nDraft paragraph.")
            self.assertEqual(paragraph["relative_path"], "03_outputs/09_paragraphs/P01.md")
            self.assertTrue((section_dir / "03_outputs" / "09_paragraphs" / "P01.md").exists())
            self.assertIn("Draft paragraph", read_stage4_paragraph("2.1", "P01")["text"])

            audit = append_stage4_audit_row("2.1", "evidence_gap_register", {"paragraph_id": "P01", "core_claim": "claim", "status": "open", "extra_col": "kept"})
            self.assertEqual(audit["status"], "appended")
            audit_text = (section_dir / "05_audit" / "evidence_gap_register.csv").read_text(encoding="utf-8-sig")
            self.assertIn("extra_col", audit_text)

            zotero = append_stage4_zotero_writeback_plan("2.1", {"action": "tag", "doi": "10.1000/demo1"})
            self.assertEqual(zotero["relative_path"], "06_zotero_writeback/zotero_stage4_writeback_plan.jsonl")
            line = (section_dir / zotero["relative_path"]).read_text(encoding="utf-8").strip()
            self.assertEqual(json.loads(line)["section"], "2.1")

            sections = list_stage4_sections()
            self.assertEqual(sections[0]["section"], "2.1")


    def test_stage8_audit_upsert_and_markdown_write_update_progress(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            section_dir = self._workspace(root)
            first = upsert_stage4_audit_row(
                "2.1",
                "online_todo_register",
                {
                    "todo_id": "TODO-001",
                    "paragraph_id": "P01",
                    "todo_type": "online_supp_sync",
                    "target_ref_or_doi": "10.1016/demo",
                    "title": "Online supplement",
                    "reason": "Need local Zotero sync",
                    "required_local_tool": "stage4_accept_supplement_for_draft",
                    "status": "open",
                },
            )
            self.assertEqual(first["status"], "upserted")
            self.assertEqual(get_stage4_queue_summary("2.1")["online_local_todos"]["open"], 1)

            resolved = upsert_stage4_audit_row(
                "2.1",
                "online_todo_register",
                {
                    "todo_id": "TODO-001",
                    "status": "resolved",
                    "resolved_by": "remote_mcp_step8",
                },
                key_fields_csv="todo_id",
            )
            self.assertEqual(resolved["row_count"], 1)
            summary = get_stage4_queue_summary("2.1")
            self.assertEqual(summary["online_local_todos"]["open"], 0)
            self.assertEqual(summary["online_local_todos"]["resolved"], 1)

            report = write_stage4_audit_markdown(
                "2.1",
                "step8_report",
                "# Step 8 evidence resolution report\n\n- Step 8 only; no C paragraph written.\n- ScienceDirect route: MCP/API first.",
            )
            self.assertEqual(report["status"], "written")
            text = (section_dir / "05_audit" / "STEP8_EVIDENCE_RESOLUTION_REPORT.md").read_text(encoding="utf-8")
            self.assertIn("MCP/API first", text)

    def test_ai_acceptance_queues_zotero_sync_and_fulltext(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            section_dir = self._workspace(root)
            os.environ["REVIEWFLOW_PLAN_QUEUE_DIR"] = str(root / "library_ops_queue")
            try:
                adopted = accept_stage4_supplement_for_draft(
                    "2.1",
                    paragraph_id="P01",
                    title="Supplemental solvation paper",
                    doi="10.2000/supp1",
                    why_needed="Adds a missing recent mechanism paper.",
                    support_claim="Supports solvation-shell restructuring mechanism.",
                    evidence_access="abstract",
                    mcp_query="solvation shell zinc electrolyte",
                    directness="direct",
                    core_relevance="core",
                    tags_csv="#section,stage4:section,custom_supp_tag",
                )
                self.assertEqual(adopted["status"], "adopted_queued_for_zotero_watcher")
                plan_path = Path(adopted["library_ops_plan_path"])
                self.assertTrue(plan_path.exists())
                plan = json.loads(plan_path.read_text(encoding="utf-8"))
                self.assertEqual(plan["plan_type"], "ingest_candidate")
                self.assertIn("AI补充", plan["target_tags"])
                self.assertIn("#2.1", plan["target_tags"])
                self.assertIn("stage4:2.1", plan["target_tags"])
                self.assertIn("custom_supp_tag", plan["target_tags"])
                self.assertIn(adopted["normalized_ref_id"], plan["target_tags"])
                self.assertNotIn(f"[{adopted['normalized_ref_id']}]", plan["target_tags"])
                self.assertNotIn("2.1", plan["target_tags"])
                self.assertNotIn("section:2.1", plan["target_tags"])
                self.assertNotIn("#section", plan["target_tags"])
                self.assertNotIn("##section", plan["target_tags"])
                self.assertNotIn("stage4:section", plan["target_tags"])
                self.assertIn("AI章节分类记录", plan["note"])
                reg = (section_dir / "05_audit" / "supplement_candidate_register.csv").read_text(encoding="utf-8-sig")
                self.assertIn("adopted_by_ai", reg)
                self.assertIn("queued_for_watcher", reg)
                self.assertIn("zotero_reference_tag", reg)
                zplan = (section_dir / "06_zotero_writeback" / "zotero_stage4_writeback_plan.jsonl").read_text(encoding="utf-8")
                self.assertIn(adopted["library_ops_plan_id"], zplan)
                summary = get_stage4_queue_summary("2.1")
                self.assertEqual(summary["supplement_candidates"]["used_in_current_draft_pending_zotero"], 1)

                processed = Path(os.environ["REVIEWFLOW_PLAN_QUEUE_DIR"]) / "processed"
                processed.mkdir(parents=True, exist_ok=True)
                processed_plan = processed / plan_path.name
                plan_path.rename(processed_plan)
                processed_plan.with_suffix(processed_plan.suffix + ".status.json").write_text(
                    json.dumps({"status": "processed", "auto_apply_ok": True}),
                    encoding="utf-8",
                )
                synced_summary = get_stage4_queue_summary("2.1")
                self.assertEqual(synced_summary["supplement_candidates"]["synced"], 1)
                self.assertEqual(synced_summary["zotero_writeback"]["synced_or_applied"], 1)
                self.assertTrue((section_dir / "05_audit" / "evidence_closure_todo_register.csv").exists())
                self.assertGreaterEqual(synced_summary["evidence_closure_todos"]["total"], 1)

                ft = request_stage4_fulltext_for_draft(
                    "2.1",
                    ref_or_doi="10.1000/demo1",
                    zotero_key="ABC123",
                    title="Solvation design",
                    paragraph_id="P01",
                    reason="Need PDF text for mechanism details.",
                    tags_csv="#section,stage4:section,custom_tag",
                )
                self.assertEqual(ft["status"], "fulltext_queued_for_watcher")
                self.assertTrue(Path(ft["plan_path"]).exists())
                ft_plan = json.loads(Path(ft["plan_path"]).read_text(encoding="utf-8"))
                self.assertIn("##2.1", ft_plan["target_tags"])
                self.assertIn("stage4:2.1", ft_plan["target_tags"])
                self.assertIn("RE001", ft_plan["target_tags"])
                self.assertIn("custom_tag", ft_plan["target_tags"])
                self.assertNotIn("2.1", ft_plan["target_tags"])
                self.assertNotIn("section:2.1", ft_plan["target_tags"])
                self.assertNotIn("#section", ft_plan["target_tags"])
                self.assertNotIn("##section", ft_plan["target_tags"])
                self.assertNotIn("stage4:section", ft_plan["target_tags"])
                self.assertIn("route_policy", ft)
                self.assertIn("manual_supply_instruction", ft)
                mark = mark_stage4_fulltext_used(
                    "2.1",
                    request_id=ft["request_id"],
                    ref_or_doi="10.1000/demo1",
                    zotero_key="ABC123",
                    paragraph_id="P01",
                    evidence_access="pdf_text",
                    resolved_file_or_note="zotero_pdf_snippet",
                )
                self.assertEqual(mark["status"], "marked_used_in_current_draft")
                fulltext_reg = (section_dir / "05_audit" / "fulltext_request_register.csv").read_text(encoding="utf-8-sig")
                self.assertIn("used_in_current_draft", fulltext_reg)
                self.assertIn("zotero_pdf_snippet", fulltext_reg)
            finally:
                os.environ.pop("REVIEWFLOW_PLAN_QUEUE_DIR", None)

    def test_indirect_relation_tag_does_not_match_direct_substring(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            self._workspace(root)
            os.environ["REVIEWFLOW_PLAN_QUEUE_DIR"] = str(root / "library_ops_queue")
            try:
                adopted = accept_stage4_supplement_for_draft(
                    "2.1",
                    paragraph_id="P02",
                    title="Background screening dataset",
                    doi="10.2000/context1",
                    why_needed="Adds background context for screening benchmarks.",
                    support_claim="Context only.",
                    relation_to_section="indirect",
                    core_relevance="supporting",
                    directness="indirect",
                    tags_csv="#section,section:2.1,custom_context_tag",
                )
                plan = json.loads(Path(adopted["library_ops_plan_path"]).read_text(encoding="utf-8"))
                self.assertIn("##2.1", plan["target_tags"])
                self.assertNotIn("#2.1", plan["target_tags"])
                self.assertNotIn("2.1", plan["target_tags"])
                self.assertNotIn("section:2.1", plan["target_tags"])
                self.assertNotIn("#section", plan["target_tags"])
                self.assertIn("custom_context_tag", plan["target_tags"])
            finally:
                os.environ.pop("REVIEWFLOW_PLAN_QUEUE_DIR", None)

    def test_supplement_ref_id_allocation_scans_all_stage4_sections(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            section_dir = self._workspace(root)
            os.environ["REVIEWFLOW_PLAN_QUEUE_DIR"] = str(root / "library_ops_queue")
            try:
                other_audit = section_dir.parent / "3.1_existing" / "05_audit"
                other_audit.mkdir(parents=True, exist_ok=True)
                (other_audit / "supplement_candidate_register.csv").write_text(
                    "\ufeffcandidate_id,normalized_ref_id,title,doi,zotero_key,status\n"
                    "SUPP:10.9999/used,RE278,Already used elsewhere,10.9999/used,USEDKEY,used_in_current_draft\n",
                    encoding="utf-8",
                )

                adopted = accept_stage4_supplement_for_draft(
                    "2.1",
                    paragraph_id="P01",
                    title="Globally new supplement",
                    doi="10.2000/global-new",
                    why_needed="Checks global numbering.",
                    support_claim="Prevents section-local RE reuse.",
                    directness="direct",
                    core_relevance="core",
                )

                self.assertEqual(adopted["normalized_ref_id"], "RE279")
                plan = json.loads(Path(adopted["library_ops_plan_path"]).read_text(encoding="utf-8"))
                self.assertIn("RE279", plan["target_tags"])
                self.assertNotIn("[RE279]", plan["target_tags"])
                registry = section_dir.parent / "GLOBAL_RE_REGISTRY.csv"
                self.assertTrue(registry.exists())
                registry_text = registry.read_text(encoding="utf-8-sig")
                self.assertIn("RE279", registry_text)
                self.assertIn("10.2000/global-new", registry_text)
            finally:
                os.environ.pop("REVIEWFLOW_PLAN_QUEUE_DIR", None)

    def test_supplement_ref_id_reuses_global_registry_for_same_doi(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            section_dir = self._workspace(root)
            os.environ["REVIEWFLOW_PLAN_QUEUE_DIR"] = str(root / "library_ops_queue")
            try:
                (section_dir.parent / "GLOBAL_RE_REGISTRY.csv").write_text(
                    "\ufeffref_id,doi,title,zotero_key,origin_section,assigned_at,status\n"
                    "RE275,10.2000/reuse,Previously adopted supplement,,2.1,2026-05-12T00:00:00,active\n",
                    encoding="utf-8",
                )

                adopted = accept_stage4_supplement_for_draft(
                    "2.1",
                    paragraph_id="P01",
                    title="Previously adopted supplement",
                    doi="10.2000/reuse",
                    why_needed="Checks duplicate reuse.",
                    support_claim="Reuses global mapping.",
                    directness="direct",
                    core_relevance="core",
                )

                self.assertEqual(adopted["normalized_ref_id"], "RE275")
                plan = json.loads(Path(adopted["library_ops_plan_path"]).read_text(encoding="utf-8"))
                self.assertIn("RE275", plan["target_tags"])
            finally:
                os.environ.pop("REVIEWFLOW_PLAN_QUEUE_DIR", None)

    def test_supplement_ref_id_ignores_free_text_re_mentions_as_identity(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            section_dir = self._workspace(root)
            os.environ["REVIEWFLOW_PLAN_QUEUE_DIR"] = str(root / "library_ops_queue")
            try:
                other_audit = section_dir.parent / "3.1_existing" / "05_audit"
                other_audit.mkdir(parents=True, exist_ok=True)
                (other_audit / "supplement_candidate_register.csv").write_text(
                    "\ufeffcandidate_id,title,doi,why_needed,status\n"
                    "SUPP:10.2000/free-text,Free text supplement,10.2000/free-text,"
                    "Compared against seed refs RE278 and RE254,used_in_current_draft\n",
                    encoding="utf-8",
                )

                adopted = accept_stage4_supplement_for_draft(
                    "2.1",
                    paragraph_id="P01",
                    title="Free text supplement",
                    doi="10.2000/free-text",
                    why_needed="Checks that prose mentions are not formal identities.",
                    support_claim="Should allocate a formal supplement id.",
                    directness="direct",
                    core_relevance="core",
                )

                self.assertEqual(adopted["normalized_ref_id"], "RE279")
                self.assertEqual(adopted["global_re_registry"]["status"], "assigned_new_global_ref")
                registry_text = (section_dir.parent / "GLOBAL_RE_REGISTRY.csv").read_text(encoding="utf-8-sig")
                self.assertIn("RE279", registry_text)
                self.assertIn("10.2000/free-text", registry_text)
            finally:
                os.environ.pop("REVIEWFLOW_PLAN_QUEUE_DIR", None)

    def test_supplement_ref_id_reuse_conflicts_when_ref_bound_to_other_doi(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            section_dir = self._workspace(root)
            os.environ["REVIEWFLOW_PLAN_QUEUE_DIR"] = str(root / "library_ops_queue")
            try:
                (section_dir.parent / "GLOBAL_RE_REGISTRY.csv").write_text(
                    "\ufeffref_id,doi,title,zotero_key,origin_section,assigned_at,status\n"
                    "RE206,10.1039/d4ta08189g,New supplement,OLDKEY,2.1,2026-05-12T00:00:00,active\n",
                    encoding="utf-8",
                )
                other_audit = section_dir.parent / "3.1_existing" / "05_audit"
                other_audit.mkdir(parents=True, exist_ok=True)
                (other_audit / "supplement_candidate_register.csv").write_text(
                    "\ufeffcandidate_id,normalized_ref_id,title,doi,zotero_key,status\n"
                    "SUPP:10.1038/s41467-025-57259-x,RE206,New supplement,"
                    "10.1038/s41467-025-57259-x,NEWKEY,used_in_current_draft\n",
                    encoding="utf-8",
                )

                with self.assertRaisesRegex(ValueError, r"RE206.*10\.1039/d4ta08189g"):
                    accept_stage4_supplement_for_draft(
                        "2.1",
                        paragraph_id="P01",
                        title="New supplement",
                        doi="10.1038/s41467-025-57259-x",
                        why_needed="Checks reverse conflict validation.",
                        support_claim="Must not reuse a bound RE id.",
                        directness="direct",
                        core_relevance="core",
                    )
            finally:
                os.environ.pop("REVIEWFLOW_PLAN_QUEUE_DIR", None)

    def test_step8_failed_fulltext_is_visible_in_progress(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            section_dir = self._workspace(root)
            upsert_stage4_audit_row(
                "2.1",
                "fulltext_request_register",
                {
                    "request_id": "FT:10.1016/demo",
                    "ref_or_doi": "10.1016/demo",
                    "title": "ScienceDirect missing paper",
                    "paragraph_id": "P01",
                    "status": "failed_needs_manual_supply",
                    "failure_reason": "subscription_required",
                    "manual_supply_instruction": "请在远端 Mac 的 Zotero 对应条目手动添加 PDF，或把 PDF 放到远端 MCP 可读位置后重跑 Step 8。",
                    "blocking_level": "blocks_step9",
                    "route_policy": "sciencedirect_mcp_api_first_then_zotero_then_browser",
                    "used_in_current_draft": "no",
                },
                key_fields_csv="request_id,ref_or_doi",
            )
            report = write_stage4_audit_markdown(
                "2.1",
                "step8_report",
                "# Step 8 evidence resolution report\n\n- FT:10.1016/demo failed_needs_manual_supply.",
            )
            self.assertEqual(report["status"], "written")
            summary = get_stage4_queue_summary("2.1")
            self.assertEqual(summary["pending_work"]["failed_fulltext_manual_supply"], 1)
            self.assertEqual(summary["fulltext_requests"]["failed_needs_manual_supply"], 1)
            progress = refresh_stage4_section_progress("2.1")
            closure = progress["evidence_closure"]
            self.assertEqual(closure["status"], "evidence_open")
            self.assertEqual(closure["evidence_pending_total"], 1)
            self.assertTrue(closure["manual_fulltext_supply_needed"])
            self.assertTrue(any("人工补充" in action for action in closure["remaining_actions"]))
            progress_md = (section_dir / "00_overview" / "STAGE4_PROGRESS.md").read_text(encoding="utf-8")
            dashboard_md = (section_dir / "00_overview" / "STAGE4_DASHBOARD.md").read_text(encoding="utf-8")
            self.assertIn("Fulltexts needing manual supply", progress_md)
            self.assertIn("远端 Mac", progress_md)
            self.assertIn("全文自动获取失败", dashboard_md)

    def test_manual_supplement_sync_closes_canonical_todo(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            section_dir = self._workspace(root)
            upsert_stage4_audit_row(
                "2.1",
                "supplement_candidate_register",
                {
                    "candidate_id": "SUPP:10.3000/manual",
                    "paragraph_id": "P01",
                    "title": "Manual synced research article",
                    "doi": "10.3000/manual",
                    "publication_type": "original_research_article",
                    "study_type": "experimental",
                    "research_article_priority": "preferred_research_article",
                    "decision": "core_direct_adopt",
                    "status": "used_in_current_draft",
                    "zotero_sync_status": "queued_for_watcher",
                    "blocking_level": "blocks_step9",
                },
                key_fields_csv="candidate_id,doi,title",
            )
            summary_before = get_stage4_queue_summary("2.1")
            assert summary_before["evidence_closure_todos"]["open"] >= 1
            payload = mark_stage4_supplement_manually_synced(
                "2.1",
                candidate_id="SUPP:10.3000/manual",
                doi="10.3000/manual",
                zotero_key="ZOTMAN",
                title="Manual synced research article",
                paragraph_id="P01",
                sync_note="User added the item, section tag, and AI章节分类记录 in remote Zotero.",
            )
            self.assertEqual(payload["status"], "manual_zotero_synced_recorded")
            summary_after = get_stage4_queue_summary("2.1")
            self.assertEqual(summary_after["supplement_candidates"]["synced"], 1)
            todo_csv = (section_dir / "05_audit" / "evidence_closure_todo_register.csv").read_text(encoding="utf-8-sig")
            self.assertIn("resolved", todo_csv)
            self.assertIn("manual", todo_csv)

    def test_zotero_writeback_ledger_closes_when_matching_supplement_is_verified(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            section_dir = self._workspace(root)
            append_stage4_zotero_writeback_plan(
                "2.1",
                {
                    "plan_id": "ZP-2.1-OS01",
                    "status": "needs_local_step8_mcp_zotero_sync",
                    "target": {
                        "doi": "10.1021/acs.chemmater.3c02841",
                        "title": "High-Throughput Screening of Li Solid-State Electrolytes with Bond Valence Methods and Machine Learning",
                    },
                },
            )
            upsert_stage4_audit_row(
                "2.1",
                "supplement_candidate_register",
                {
                    "candidate_id": "OS01",
                    "doi": "10.1021/acs.chemmater.3c02841",
                    "title": "High-throughput screening of Li solid-state electrolytes with bond valence methods and machine learning",
                    "status": "manual_zotero_synced",
                    "zotero_sync_status": "manual_synced",
                    "zotero_key": "JTVJ3C6M",
                    "publication_type": "original_research_article",
                },
                key_fields_csv="candidate_id,doi,title",
            )

            summary = get_stage4_queue_summary("2.1")
            self.assertEqual(summary["zotero_writeback"]["pending"], 0)
            self.assertEqual(summary["zotero_writeback"]["synced_or_applied"], 1)
            todo_csv = (section_dir / "05_audit" / "evidence_closure_todo_register.csv").read_text(encoding="utf-8-sig")
            self.assertIn("ZWB:ZP-2.1-OS01", todo_csv)
            self.assertIn("watcher_or_verified_register", todo_csv)

    def test_write_token_blocks_writes_when_configured(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            self._workspace(root)
            os.environ["REVIEWFLOW_STAGE4_WRITE_TOKEN"] = "secret"
            try:
                with self.assertRaises(PermissionError):
                    write_stage4_output("2.1", "A_literature_analysis", "blocked")
                ok = write_stage4_output("2.1", "A_literature_analysis", "ok", auth_token="secret")
                self.assertEqual(ok["status"], "written")
            finally:
                os.environ.pop("REVIEWFLOW_STAGE4_WRITE_TOKEN", None)

    def test_mcp_wrapper_returns_stage4_diagnostic_instead_of_raising(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            os.environ["REVIEWFLOW_STAGE4_ROOT"] = str(root / "missing_stage4_sections")
            payload = _stage4_call("stage4_get_workspace", get_stage4_workspace, "2.1", section="2.1")
            self.assertFalse(payload["ok"])
            self.assertEqual(payload["error_type"], "FileNotFoundError")
            self.assertEqual(payload["requested_section"], "2.1")
            self.assertFalse(payload["stage4"]["stage4_root_exists"])
            self.assertIn("expected_workspace", payload)


if __name__ == "__main__":
    unittest.main()
