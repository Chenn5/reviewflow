from __future__ import annotations

import json
import os
import tempfile
import unittest
from pathlib import Path

import pandas as pd

from reviewflow.step07.stage4_mcp_io import (
    append_stage4_audit_row,
    append_stage4_zotero_writeback_plan,
    upsert_stage4_audit_row,
    write_stage4_audit_markdown,
    accept_stage4_supplement_for_draft,
    get_stage4_queue_summary,
    get_stage4_workspace,
    mark_stage4_fulltext_used,
    request_stage4_fulltext_for_draft,
    upsert_stage4_audit_row,
    write_stage4_audit_markdown,
    list_stage4_sections,
    read_stage4_context,
    read_stage4_paragraph,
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
        result = make_stage4_workspace(outline, library, classification, out, section="2.1", target_collection="Demo Collection")
        return result.section_dir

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
                )
                self.assertEqual(adopted["status"], "adopted_queued_for_zotero_watcher")
                plan_path = Path(adopted["library_ops_plan_path"])
                self.assertTrue(plan_path.exists())
                plan = json.loads(plan_path.read_text(encoding="utf-8"))
                self.assertEqual(plan["plan_type"], "ingest_candidate")
                self.assertIn("AI补充", plan["target_tags"])
                self.assertIn("AI章节分类记录", plan["note"])
                reg = (section_dir / "05_audit" / "supplement_candidate_register.csv").read_text(encoding="utf-8-sig")
                self.assertIn("adopted_by_ai", reg)
                self.assertIn("queued_for_watcher", reg)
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

                ft = request_stage4_fulltext_for_draft(
                    "2.1",
                    ref_or_doi="10.1000/demo1",
                    zotero_key="ABC123",
                    title="Solvation design",
                    paragraph_id="P01",
                    reason="Need PDF text for mechanism details.",
                )
                self.assertEqual(ft["status"], "fulltext_queued_for_watcher")
                self.assertTrue(Path(ft["plan_path"]).exists())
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
            progress_md = (section_dir / "00_overview" / "STAGE4_PROGRESS.md").read_text(encoding="utf-8")
            dashboard_md = (section_dir / "00_overview" / "STAGE4_DASHBOARD.md").read_text(encoding="utf-8")
            self.assertIn("Fulltexts needing manual supply", progress_md)
            self.assertIn("远端 Mac", progress_md)
            self.assertIn("全文自动获取失败", dashboard_md)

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


if __name__ == "__main__":
    unittest.main()
