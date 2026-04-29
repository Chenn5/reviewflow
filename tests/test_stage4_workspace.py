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
            self.assertTrue((result.section_dir / "06_zotero_writeback" / "zotero_stage4_writeback_plan_template.jsonl").exists())
            manifest = json.loads(result.manifest_file.read_text(encoding="utf-8"))
            self.assertEqual(manifest["workflow_step"], "stage4_07_08_09_section_draft")
            prompt = result.master_prompt_file.read_text(encoding="utf-8")
            self.assertIn("zotero_fetch", prompt)
            self.assertIn("scopus_search", prompt)
            self.assertIn("论点萃取", prompt)
            progress = refresh_stage4_progress(result.section_dir)
            self.assertEqual(progress["overall_status"], "not_started")


if __name__ == "__main__":
    unittest.main()
