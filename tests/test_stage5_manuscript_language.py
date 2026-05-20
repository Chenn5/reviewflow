from __future__ import annotations

import csv
import json
import shutil
import tempfile
import unittest
from pathlib import Path

from reviewflow.stage5.manuscript_language import (
    LANGUAGE_LOGIC_CHANGE_LOG_HEADERS,
    LANGUAGE_LOGIC_ISSUE_HEADERS,
    MEANING_CHANGE_RISK_HEADERS,
    make_manuscript_language_online_pack,
    make_manuscript_language_workspace,
    merge_manuscript_language_online_output,
    refresh_manuscript_language_progress,
)
from reviewflow.stage5.manuscript_factcheck import (
    FACTCHECK_PLAN_HEADERS,
    SENTENCE_AUDIT_HEADERS,
    make_manuscript_factcheck_workspace,
    merge_manuscript_factcheck_output,
    refresh_manuscript_factcheck_progress,
)


class Stage5ManuscriptLanguageTests(unittest.TestCase):
    def test_workspace_merges_title_intro_body_and_conclusion(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            stage4 = _make_stage4_root(root)

            result = make_manuscript_language_workspace(
                stage4,
                title="Interface-Centric Design for Solid-State Batteries",
                target_journal="Energy Storage Materials",
            )
            progress = refresh_manuscript_language_progress(result.workspace)
            merged = result.merged_manuscript_file.read_text(encoding="utf-8")
            prompt = result.prompt_file.read_text(encoding="utf-8")

            self.assertEqual(result.section_count, 4)
            self.assertIn("# Interface-Centric Design for Solid-State Batteries", merged)
            self.assertLess(merged.index("## Introduction"), merged.index("## 2.1 Interphase formation"))
            self.assertLess(merged.index("## 2.2 Mechanical coupling"), merged.index("## Conclusion and outlook"))
            self.assertIn("paragraph flow", prompt)
            self.assertIn("argument continuity", prompt)
            self.assertIn("redundancy, contradiction", prompt)
            self.assertIn("terminology", prompt)
            self.assertIn("language_logic_change_log.csv", prompt)
            self.assertEqual(progress["overall_status"], "ready_for_online_language_logic_polish")

    def test_workspace_strips_non_english_headings_and_workflow_status_text(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            stage4 = root / "stage4_section"
            _make_stage4_section_with_draft(
                stage4 / "2.1",
                section="2.1",
                title="固态电解质的高通量筛选",
                special="",
                draft="""# 2.1 固态电解质的高通量筛选

This C-stage section draft assembles only completed Step 9 paragraph files P01-P06. No missing paragraph text has been invented.

## Draft status

- section: 2.1
- section_complete: true

## Completed paragraph drafts

## P01 — From one-property discovery to multi-objective solid-electrolyte screening

High-throughput screening of solid-state electrolytes should couple transport, stability, and interface compatibility [RE001].

## Remaining planned paragraphs

- Remaining planned paragraphs not assembled here: none.
""",
            )
            _make_stage4_section_with_draft(
                stage4 / "4.1",
                section="4.1",
                title="先进界面表征与结构分析",
                special="",
                draft="""# 4.1 Advanced interface characterization and structural analysis — Section draft

## Assembly status

- Completed Step 9 paragraphs assembled here: P01
- Remaining planned paragraphs not assembled here: none
- section_complete: true

## P01 — Multimodal interface characterization

Advanced characterization links local structure, chemistry, and transport across buried interfaces [RE002].
""",
            )

            result = make_manuscript_language_workspace(stage4, title="Demo Review")
            merged = result.merged_manuscript_file.read_text(encoding="utf-8")
            source_index = (result.workspace / "01_inputs" / "manuscript_source_index.csv").read_text(encoding="utf-8")

            self.assertIn("## 2.1 High-throughput screening of solid-state electrolytes", merged)
            self.assertIn("## 4.1 Advanced interface characterization and structural analysis", merged)
            self.assertIn("High-throughput screening of solid-state electrolytes", source_index)
            self.assertIn("High-throughput screening of solid-state electrolytes", merged)
            self.assertIn("Advanced characterization links local structure", merged)
            self.assertNotIn("固态电解质", merged)
            self.assertNotIn("先进界面", merged)
            self.assertNotIn("This C-stage section draft", merged)
            self.assertNotIn("No missing paragraph text", merged)
            self.assertNotIn("Draft status", merged)
            self.assertNotIn("Completed paragraph drafts", merged)
            self.assertNotIn("Assembly status", merged)
            self.assertNotIn("section_complete", merged)
            self.assertNotIn("not_yet_written", merged)
            self.assertNotRegex(merged, r"[\u4e00-\u9fff]")
            self.assertNotRegex(source_index, r"[\u4e00-\u9fff]")

    def test_online_pack_can_be_merged_into_manuscript_language_workspace(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            stage4 = _make_stage4_root(root)
            pack = make_manuscript_language_online_pack(stage4, title="Demo Review")

            self.assertTrue((pack.pack_dir / "manuscript_context" / "01_inputs" / "merged_manuscript_raw.md").exists())
            self.assertTrue((pack.output_template_dir / "03_outputs" / "manuscript_language_polished.md").exists())
            self.assertTrue((pack.output_template_dir / "05_audit" / "language_logic_change_log.csv").exists())

            returned = root / "returned_language_output"
            shutil.copytree(pack.output_template_dir, returned)
            polished = returned / "03_outputs" / "manuscript_language_polished.md"
            polished.write_text(
                "# Demo Review\n\n## Introduction\n\nSolid-state batteries require coherent interface design [RE001].\n",
                encoding="utf-8",
            )
            report = returned / "03_outputs" / "language_logic_revision_report.md"
            report.write_text("# Report\n\nTerminology was standardized.\n", encoding="utf-8")
            _write_csv(
                returned / "05_audit" / "language_logic_change_log.csv",
                LANGUAGE_LOGIC_CHANGE_LOG_HEADERS,
                [
                    {
                        "change_id": "C001",
                        "section": "Introduction",
                        "location": "Introduction paragraph 1",
                        "original_excerpt": "Interfaces are decisive.",
                        "revised_excerpt": "Solid-state batteries require coherent interface design [RE001].",
                        "change_type": "academic_style",
                        "reason": "Made the framing more precise and natural.",
                        "meaning_change_risk": "no",
                        "factcheck_needed": "no",
                        "status": "applied",
                    }
                ],
            )
            _write_csv(
                returned / "05_audit" / "meaning_change_risk_register.csv",
                MEANING_CHANGE_RISK_HEADERS,
                [
                    {
                        "risk_id": "R001",
                        "section": "Introduction",
                        "original_text": "Interfaces are decisive.",
                        "revised_text_or_location": "Introduction paragraph 1",
                        "risk_type": "overclaim_softened",
                        "why_risky": "Needs later source verification.",
                        "recommended_factcheck_action": "Prioritize in sentence-level evidence audit.",
                        "priority": "high",
                        "status": "pending",
                    }
                ],
            )
            _write_csv(
                returned / "05_audit" / "language_logic_issue_register.csv",
                LANGUAGE_LOGIC_ISSUE_HEADERS,
                [
                    {
                        "issue_id": "L001",
                        "section": "2.1",
                        "location": "paragraph 2",
                        "issue_type": "redundancy",
                        "diagnosis": "Repeated transition sentence.",
                        "suggested_revision_direction": "Merged repeated transition.",
                        "priority": "medium",
                        "status": "resolved",
                    }
                ],
            )

            merge = merge_manuscript_language_online_output(pack.workspace, returned)
            self.assertIn("03_outputs/manuscript_language_polished.md", merge.copied_markdown_outputs)
            self.assertIn("05_audit/language_logic_change_log.csv", merge.merged_csv_outputs)
            self.assertIn("05_audit/meaning_change_risk_register.csv", merge.merged_csv_outputs)
            self.assertEqual(merge.progress["overall_status"], "manuscript_language_logic_ready_for_factcheck")
            self.assertEqual(merge.progress["language_logic_change_rows"], 1)
            self.assertEqual(merge.progress["meaning_change_risk_rows"], 1)

    def test_factcheck_workspace_uses_polished_manuscript_as_source(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            stage4 = _make_stage4_root(root)
            language = make_manuscript_language_workspace(stage4, title="Demo Review")
            (language.workspace / "03_outputs" / "manuscript_language_polished.md").write_text(
                "# Demo Review\n\n## Introduction\n\nSolid-state batteries require coherent interface design [RE001]. The interface remains difficult to stabilize.\n",
                encoding="utf-8",
            )
            _write_csv(
                language.workspace / "05_audit" / "meaning_change_risk_register.csv",
                MEANING_CHANGE_RISK_HEADERS,
                [
                    {
                        "risk_id": "R001",
                        "section": "Introduction",
                        "original_text": "Solid-state batteries require coherent interface design [RE001].",
                        "revised_text_or_location": "Solid-state batteries require coherent interface design [RE001].",
                        "risk_type": "language_rewrite_may_strengthen_claim",
                        "why_risky": "Needs source verification.",
                        "recommended_factcheck_action": "Check RE001.",
                        "priority": "high",
                        "status": "pending",
                    }
                ],
            )

            factcheck = make_manuscript_factcheck_workspace(language.workspace)
            progress = refresh_manuscript_factcheck_progress(factcheck.workspace)
            inventory = factcheck.workspace / "01_inputs" / "sentence_inventory.csv"
            change_log = factcheck.workspace / "01_inputs" / "language_logic_change_log.csv"
            prompt = factcheck.prompt_file.read_text(encoding="utf-8")

            self.assertTrue(inventory.exists())
            self.assertTrue(change_log.exists())
            self.assertEqual(progress["overall_status"], "ready_for_local_sentence_factcheck")
            self.assertGreaterEqual(progress["sentence_count"], 2)
            self.assertIn("manuscript_language_polished.md", prompt)
            self.assertIn("language_logic_change_log.csv", prompt)
            self.assertIn("meaning_change_risk_register.csv", prompt)

    def test_factcheck_output_can_be_merged(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            stage4 = _make_stage4_root(root)
            language = make_manuscript_language_workspace(stage4, title="Demo Review")
            (language.workspace / "03_outputs" / "manuscript_language_polished.md").write_text(
                "# Demo Review\n\n## Introduction\n\nInterfaces can improve stability in the reported system [RE001].\n",
                encoding="utf-8",
            )
            factcheck = make_manuscript_factcheck_workspace(language.workspace)
            returned = root / "returned_factcheck"
            shutil.copytree(factcheck.workspace / "07_roundtrip" / "OUTPUT_PACKAGE_TEMPLATE", returned)
            (returned / "03_outputs" / "manuscript_factchecked.md").write_text(
                "# Demo Review\n\n## Introduction\n\nInterfaces can improve stability in the reported system [RE001].\n",
                encoding="utf-8",
            )
            (returned / "03_outputs" / "FACTCHECK_SUMMARY.md").write_text(
                "# Fact-check summary\n\nAll sentences audited.\n",
                encoding="utf-8",
            )
            _write_csv(
                returned / "03_outputs" / "factcheck_plan.csv",
                FACTCHECK_PLAN_HEADERS,
                [
                    {
                        "sentence_id": "S0001",
                        "section": "Introduction",
                        "sentence_text": "Interfaces can improve stability in the reported system [RE001].",
                        "sentence_type": "factual_claim",
                        "core_claim": "Interfaces can improve stability.",
                        "citations": "RE001",
                        "required_evidence": "RE001 abstract/full text",
                        "check_method": "citation_trace",
                        "status": "resolved",
                    }
                ],
            )
            _write_csv(
                returned / "03_outputs" / "sentence_evidence_audit.csv",
                SENTENCE_AUDIT_HEADERS,
                [
                    {
                        "sentence_id": "S0001",
                        "section": "Introduction",
                        "sentence_text": "Interfaces can improve stability in the reported system [RE001].",
                        "citations": "RE001",
                        "core_claim": "Interfaces can improve stability.",
                        "check_result": "strong_match",
                        "evidence_refs": "RE001",
                        "evidence_access": "abstract",
                        "evidence_quote_or_summary": "Abstract supports stability improvement.",
                        "requires_human_review": "no",
                        "status": "resolved",
                    }
                ],
            )

            merge = merge_manuscript_factcheck_output(factcheck.workspace, returned)
            self.assertIn("03_outputs/manuscript_factchecked.md", merge.copied_markdown_outputs)
            self.assertIn("03_outputs/factcheck_plan.csv", merge.merged_csv_outputs)
            self.assertIn("03_outputs/sentence_evidence_audit.csv", merge.merged_csv_outputs)
            self.assertEqual(merge.progress["plan_rows"], 1)
            self.assertEqual(merge.progress["overall_status"], "manuscript_factcheck_ready_for_final_copyedit")


def _make_stage4_root(root: Path) -> Path:
    stage4 = root / "stage4_sections"
    _make_stage4_section(stage4 / "1", "1", "Introduction", "introduction", "Solid-state batteries face coupled interface challenges [RE001].")
    _make_stage4_section(stage4 / "2.1", "2.1", "Interphase formation", "", "Interphase chemistry controls ion transport and parasitic reactions [RE002].")
    _make_stage4_section(stage4 / "2.2", "2.2", "Mechanical coupling", "", "Mechanical contact loss can interrupt transport pathways [RE003].")
    _make_stage4_section(stage4 / "conclusion", "conclusion", "Conclusion and outlook", "conclusion_outlook", "Future work should connect chemistry, mechanics, and cell-level validation.")
    return stage4


def _make_stage4_section(path: Path, section: str, title: str, special: str, text: str) -> None:
    (path / "03_outputs" / "09_paragraphs").mkdir(parents=True, exist_ok=True)
    manifest = {
        "workflow_step": "stage4_07_08_09_section_draft",
        "topic": "Interface-Centric Design for Solid-State Batteries",
        "section": section,
        "section_title": title,
        "writing_language": "English",
    }
    if special:
        manifest["special_section_type"] = special
    path.mkdir(parents=True, exist_ok=True)
    (path / "stage4_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    (path / "03_outputs" / "09_section_draft.md").write_text(f"# Draft\n\n{text}\n", encoding="utf-8")


def _make_stage4_section_with_draft(path: Path, *, section: str, title: str, special: str, draft: str) -> None:
    (path / "03_outputs").mkdir(parents=True, exist_ok=True)
    manifest = {
        "workflow_step": "stage4_07_08_09_section_draft",
        "topic": "Interface-Centric Design for Solid-State Batteries",
        "section": section,
        "section_title": title,
        "writing_language": "English",
    }
    if special:
        manifest["special_section_type"] = special
    path.mkdir(parents=True, exist_ok=True)
    (path / "stage4_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    (path / "03_outputs" / "09_section_draft.md").write_text(draft.strip() + "\n", encoding="utf-8")


def _write_csv(path: Path, headers: list[str], rows: list[dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        for row in rows:
            writer.writerow({h: row.get(h, "") for h in headers})


if __name__ == "__main__":
    unittest.main()
