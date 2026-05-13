from __future__ import annotations

import csv
import json
import tempfile
import unittest
from pathlib import Path

from reviewflow.stage5.online_roundtrip import make_stage5_online_input_pack, merge_stage5_online_output
from reviewflow.stage5.workspace import FACT_CHECK_HEADERS, make_stage5_workspace, read_csv_rows, refresh_stage5_progress


class Stage5FactcheckPolishTests(unittest.TestCase):
    def test_local_workspace_generates_prompts_and_progress(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ws = _make_stage4_workspace(Path(tmp))

            result = make_stage5_workspace(ws, target_journal="Energy Storage Materials")
            progress = refresh_stage5_progress(ws)

            self.assertTrue(result.local_prompt_file.exists())
            self.assertTrue(result.online_prompt_file.exists())
            self.assertTrue((result.stage5_dir / "03_outputs" / "fact_checks" / "section_fact_check.csv").exists())
            self.assertTrue((result.stage5_dir / "03_outputs" / "fact_checks" / "section_factchecked_for_polish.md").exists())
            self.assertEqual(result.paragraph_count, 2)
            self.assertEqual(progress["overall_status"], "ready_for_local_factcheck")
            self.assertIn("事实核查", result.local_prompt_file.read_text(encoding="utf-8"))
            self.assertIn("language polish only", result.online_prompt_file.read_text(encoding="utf-8"))

    def test_online_pack_can_be_merged_into_stage5_workspace(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ws = _make_stage4_workspace(root)
            result = make_stage5_workspace(ws, target_journal="Joule")
            fact_csv = result.stage5_dir / "03_outputs" / "fact_checks" / "section_fact_check.csv"
            with fact_csv.open("w", encoding="utf-8-sig", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=FACT_CHECK_HEADERS)
                writer.writeheader()
                writer.writerow(
                    {
                        "sentence_id": "P01-S01",
                        "paragraph_id": "P01",
                        "original_sentence": "Interfaces improve cycling stability [RE001].",
                        "citations": "[RE001]",
                        "core_claim": "Interfaces improve cycling stability.",
                        "check_result": "强匹配",
                        "evidence_refs": "RE001",
                        "evidence_quote_or_summary": "Abstract reports improved cycling stability.",
                        "issue_type": "",
                        "recommended_fix": "",
                        "requires_human_review": "no",
                        "status": "resolved",
                    }
                )
            (result.stage5_dir / "03_outputs" / "fact_checks" / "section_factchecked_for_polish.md").write_text(
                "# Fact-checked section\n\nInterfaces improve cycling stability in the reported system [RE001].\n",
                encoding="utf-8",
            )
            progress = refresh_stage5_progress(ws)
            self.assertEqual(progress["overall_status"], "local_factcheck_done_ready_for_online_polish")

            pack = make_stage5_online_input_pack(ws, target_journal="Joule")
            self.assertTrue((pack.pack_dir / "stage5_context" / "03_outputs" / "fact_checks" / "section_factchecked_for_polish.md").exists())
            returned = root / "returned_output"
            _copy_output_template(pack.output_template_dir, returned)
            polished = returned / "03_outputs" / "revised_sections" / "section_polished.md"
            polished.parent.mkdir(parents=True, exist_ok=True)
            polished.write_text("# Polished section\n\nInterfaces improved cycling stability in the reported system [RE001].\n", encoding="utf-8")

            merge = merge_stage5_online_output(ws, returned)
            rows = read_csv_rows(merge.stage5_dir / "03_outputs" / "fact_checks" / "section_fact_check.csv")

            self.assertEqual(len(rows), 1)
            self.assertIn("03_outputs/revised_sections/section_polished.md", merge.copied_markdown_outputs)
            self.assertNotIn("03_outputs/fact_checks/section_fact_check.csv", merge.merged_csv_outputs)
            self.assertEqual(merge.progress["overall_status"], "section_stage5_ready_for_human_final_read")


def _make_stage4_workspace(root: Path) -> Path:
    ws = root / "stage4_sections" / "2.1"
    for rel in ["00_overview", "01_inputs", "03_outputs/09_paragraphs", "05_audit"]:
        (ws / rel).mkdir(parents=True, exist_ok=True)
    (ws / "stage4_manifest.json").write_text(
        json.dumps(
            {
                "workflow_step": "stage4_07_08_09_section_draft",
                "section": "2.1",
                "section_title": "Interface design",
                "writing_language": "English",
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    (ws / "stage4_progress.json").write_text(json.dumps({"overall_status": "draft_done"}), encoding="utf-8")
    (ws / "03_outputs" / "07_section_literature_analysis.md").write_text("# A\n\nRE001 supports interface design.\n", encoding="utf-8")
    (ws / "03_outputs" / "08_paragraph_outline.md").write_text("# B\n\n### P01\n- supporting_refs: [RE001]\n", encoding="utf-8")
    (ws / "03_outputs" / "09_section_draft.md").write_text(
        "# Draft\n\nInterfaces improve cycling stability [RE001]. Transport remains challenging [RE002].\n",
        encoding="utf-8",
    )
    (ws / "03_outputs" / "09_paragraphs" / "P01.md").write_text(
        "# P01\n\n## Draft paragraph\n\nInterfaces improve cycling stability [RE001].\n",
        encoding="utf-8",
    )
    (ws / "03_outputs" / "09_paragraphs" / "P02.md").write_text(
        "# P02\n\n## Draft paragraph\n\nTransport remains challenging [RE002].\n",
        encoding="utf-8",
    )
    (ws / "05_audit" / "STEP8_EVIDENCE_RESOLUTION_REPORT.md").write_text("# Evidence\n\nAll seed refs checked.\n", encoding="utf-8")
    (ws / "05_audit" / "evidence_closure_todo_register.csv").write_text("task_id,status\n", encoding="utf-8")
    (ws / "05_audit" / "human_review_checklist.md").write_text("# Checklist\n", encoding="utf-8")
    return ws


def _copy_output_template(src: Path, dest: Path) -> None:
    import shutil

    if dest.exists():
        shutil.rmtree(dest)
    shutil.copytree(src, dest)


if __name__ == "__main__":
    unittest.main()
