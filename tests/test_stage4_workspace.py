from pathlib import Path
import json
import tempfile
import unittest

import pandas as pd

from reviewflow.step07.stage4_workspace import make_stage4_workspace, refresh_stage4_progress


class Stage4WorkspaceTest(unittest.TestCase):
    def test_make_stage4_workspace_writes_prompt_outputs_and_audit_files(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            outline = root / "outline.md"
            outline.write_text(
                "# Demo review\n\n## 2.1 Solvation structure\n## 2.2 Interface chemistry\n",
                encoding="utf-8",
            )
            library = root / "library.csv"
            pd.DataFrame(
                [
                    {
                        "number": 1,
                        "ZoteroKey": "ABC123",
                        "相关性等级": "A",
                        "Publication Year": "2024",
                        "Author": "Li et al.",
                        "Title": "Solvation design for zinc batteries",
                        "Publication Title": "Journal A",
                        "DOI": "10.1000/demo1",
                        "Abstract Note": "This paper studies solvation structure and interfacial reactions.",
                    },
                    {
                        "number": 2,
                        "ZoteroKey": "DEF456",
                        "相关性等级": "B",
                        "Publication Year": "2023",
                        "Author": "Wang et al.",
                        "Title": "Electrolyte additives and interfaces",
                        "Publication Title": "Journal B",
                        "DOI": "10.1000/demo2",
                        "Abstract Note": "This paper provides indirect evidence for solvation regulation.",
                    },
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
                    },
                    {
                        "编号": "RE002",
                        "ZoteroKey": "DEF456",
                        "最直接相关章节": "2.2",
                        "间接相关章节": "2.1",
                        "核心贡献与应用点": "Indirect interface evidence.",
                        "置信度": "0.7",
                        "分类理由": "Useful as supporting evidence.",
                    },
                ]
            ).to_csv(classification, index=False, encoding="utf-8-sig")

            result = make_stage4_workspace(
                outline,
                library,
                classification,
                root / "stage4",
                section="2.1",
                topic="Demo review topic",
                min_paragraph_refs=3,
                target_collection="Demo Collection",
            )

            self.assertEqual(result.selected_count, 2)
            self.assertTrue(result.master_prompt_file.exists())
            self.assertTrue((result.section_dir / "03_outputs" / "07_section_literature_analysis.md").exists())
            self.assertTrue((result.section_dir / "03_outputs" / "09_paragraphs" / "Pxx_TEMPLATE.md").exists())
            self.assertTrue((result.section_dir / "05_audit" / "evidence_gap_register.csv").exists())
            self.assertTrue((result.section_dir / "05_audit" / "STEP8_EVIDENCE_RESOLUTION_REPORT.md").exists())
            self.assertTrue((result.section_dir / "06_zotero_writeback" / "zotero_stage4_writeback_plan_template.jsonl").exists())
            manifest = json.loads(result.manifest_file.read_text(encoding="utf-8"))
            self.assertEqual(manifest["workflow_step"], "stage4_07_08_09_section_draft")
            self.assertIn("local_mcp_execution", manifest["prompts"])
            self.assertIn("local_directory_execution", manifest["prompts"])
            self.assertIn("collaboration_skill", manifest["prompts"])
            self.assertIn("local_directory", manifest["stage4_mcp_file_tools"]["execution_routes"])
            prompt = result.master_prompt_file.read_text(encoding="utf-8")
            self.assertIn("zotero_fetch", prompt)
            self.assertIn("scopus_search", prompt)
            self.assertIn("论点萃取", prompt)
            self.assertIn("remote MCP write policy", prompt)
            self.assertIn("local_directory", prompt)
            self.assertIn("Step 8", prompt)
            self.assertIn("ScienceDirect", prompt)
            self.assertIn("stage4_upsert_audit_row", prompt)
            resolver_prompt = (result.section_dir / "02_ai_prompts" / "SECTION_2.1_LOCAL_EVIDENCE_RESOLVER_PROMPT.md").read_text(encoding="utf-8")
            self.assertIn("task_type → actions / tools / completion criteria", resolver_prompt)
            self.assertIn("evidence_closure_todo_register.csv` 是 Step 8 的**总待办视图**", resolver_prompt)
            self.assertIn("不要直接编辑这张表", resolver_prompt)
            self.assertIn("fulltext_fetch_or_read", resolver_prompt)
            self.assertIn("resolve_fulltext_path", resolver_prompt)
            self.assertIn("Crossref", resolver_prompt)
            self.assertIn("browser_download_fulltext_for_plan", resolver_prompt)
            self.assertIn("stage4_mark_fulltext_used", resolver_prompt)
            self.assertIn("execution_route=local_mcp", resolver_prompt)
            self.assertIn("App mainline execution route", resolver_prompt)
            self.assertIn("Step 8 Zotero reference-tag writeback hard gate", resolver_prompt)
            self.assertIn("zotero_reference_tag_applied=yes", resolver_prompt)
            self.assertIn("zotero_reference_tag_verified_at", resolver_prompt)
            self.assertIn("zotero_reference_tag_pending", resolver_prompt)
            step09_prompt = (result.section_dir / "02_ai_prompts" / "SECTION_2.1_09_PARAGRAPH_WRITING_PROMPT_TEMPLATE.md").read_text(encoding="utf-8")
            self.assertIn("execution_route=local_mcp", step09_prompt)
            self.assertIn("Citation evidence gate", step09_prompt)
            self.assertIn("Citation Evidence Matrix", step09_prompt)
            local_mcp_prompt = (result.section_dir / "02_ai_prompts" / "SECTION_2.1_LOCAL_MCP_EXECUTION_PROMPT.md").read_text(encoding="utf-8")
            self.assertIn("local_mcp 路线", local_mcp_prompt)
            local_dir_prompt = (result.section_dir / "02_ai_prompts" / "SECTION_2.1_LOCAL_DIRECTORY_EXECUTION_PROMPT.md").read_text(encoding="utf-8")
            self.assertIn("local_directory 路线", local_dir_prompt)
            self.assertIn("reviewflow-step07 stage4-progress", local_dir_prompt)
            skill_prompt = (result.section_dir / "02_ai_prompts" / "SECTION_2.1_STAGE4_COLLABORATION_SKILL.md").read_text(encoding="utf-8")
            self.assertIn("Execution routes", skill_prompt)
            self.assertIn("Step 9 hard boundary", skill_prompt)
            progress = refresh_stage4_progress(result.section_dir)
            self.assertEqual(progress["overall_status"], "not_started")

    def test_refresh_stage4_progress_parses_markdown_dashboard(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            outline = root / "outline.md"
            outline.write_text("# Demo review\n\n## 2.1 Solvation structure\n", encoding="utf-8")
            library = root / "library.csv"
            pd.DataFrame(
                [
                    {
                        "number": 1,
                        "ZoteroKey": "ABC123",
                        "Title": "Solvation design",
                        "DOI": "10.1000/demo1",
                        "Abstract Note": "Solvation evidence.",
                    },
                    {
                        "number": 2,
                        "ZoteroKey": "DEF456",
                        "Title": "Interface design",
                        "DOI": "10.1000/demo2",
                        "Abstract Note": "Interface evidence.",
                    },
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
                        "置信度": "0.9",
                    },
                    {
                        "编号": "RE002",
                        "ZoteroKey": "DEF456",
                        "最直接相关章节": "2.1",
                        "间接相关章节": "",
                        "置信度": "0.8",
                    },
                ]
            ).to_csv(classification, index=False, encoding="utf-8-sig")
            result = make_stage4_workspace(outline, library, classification, root / "stage4", section="2.1")
            section_dir = result.section_dir

            (section_dir / "03_outputs" / "07_section_literature_analysis.md").write_text(
                """# A

| ref_id | sufficiency | action_needed |
|---|---|---|
| RE001 | 摘要足够 | none |
| RE002 | 需全文 | fetch PDF |
""",
                encoding="utf-8",
            )
            (section_dir / "03_outputs" / "08_paragraph_outline.md").write_text(
                """# B

### P01: Solvation shell
- core_claim: Solvation shell controls zinc behavior.
- supporting_refs: [RE001], [RE002]
- evidence_sufficiency: sufficient
- action_before_writing: none

### P02: Missing fulltext
- core_claim: Quantitative mechanism needs fulltext.
- supporting_refs: [RE002]
- evidence_sufficiency: needs_local_fulltext
- action_before_writing: fetch fulltext
""",
                encoding="utf-8",
            )
            (section_dir / "03_outputs" / "09_paragraphs" / "P01.md").write_text(
                """# P01 — Solvation shell

## Evidence check
- decision: write
- supporting_refs: [RE001], [RE002]

## Draft paragraph
Confirmed paragraph [RE001] [RE002].
""",
                encoding="utf-8",
            )
            (section_dir / "03_outputs" / "09_section_draft.md").write_text(
                "# Draft\n\nDraft text with normalized [RE001] and unresolved [ONLINE_SUPP:10.1000/new].\n",
                encoding="utf-8",
            )
            (section_dir / "05_audit" / "LOCAL_AI_TODO.md").write_text(
                "# Local AI TODO\n\n## Imported TODOs\n\n- [ ] Normalize ONLINE_SUPP citation.\n",
                encoding="utf-8",
            )
            (section_dir / "05_audit" / "human_review_checklist.md").write_text(
                "# Checklist\n\n- [x] A checked.\n- [ ] C citations checked.\n",
                encoding="utf-8",
            )

            progress = refresh_stage4_progress(section_dir)
            dashboard = progress["dashboard"]
            self.assertGreaterEqual(dashboard["output_completion_percent"], 50)
            self.assertEqual(dashboard["literature_analysis"]["needs_fulltext_or_pdf"], 1)
            self.assertEqual(dashboard["paragraph_outline"]["paragraph_count"], 2)
            self.assertEqual(dashboard["paragraph_outline"]["needs_attention_paragraphs"], 1)
            self.assertEqual(dashboard["section_draft"]["draft_citations"]["online_supp_refs"], 1)
            self.assertEqual(dashboard["local_todo"]["open"], 1)
            self.assertEqual(dashboard["human_review_checklist"]["open"], 1)
            self.assertTrue((section_dir / "00_overview" / "STAGE4_DASHBOARD.md").exists())


if __name__ == "__main__":
    unittest.main()
