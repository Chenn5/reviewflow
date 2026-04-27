from __future__ import annotations

import csv
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import pandas as pd

from reviewflow.step10.merge_validate import merge_ai_outputs, validate_ai_table
from reviewflow.step10.promptpack import make_promptpack
from reviewflow.step10.zotero_sync import resolve_zotero_web_api_config


class Step10WorkflowTests(unittest.TestCase):
    def test_zotero_web_api_config_supports_nested_and_env_values(self) -> None:
        config = {
            "zotero": {
                "web_api": {
                    "library_type": "group",
                    "library_id": "12345",
                    "api_key": "abc",
                }
            }
        }
        with patch.dict("os.environ", {}, clear=True):
            resolved = resolve_zotero_web_api_config(config)
        self.assertEqual(resolved.library_type, "group")
        self.assertEqual(resolved.library_id, "12345")
        self.assertEqual(resolved.api_key, "abc")

    def test_markdown_table_output_can_be_merged_and_validated(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            outline = root / "outline.md"
            outline.write_text("# Demo\n\n2.1 Interface design\n2.2 Transport mechanisms\n", encoding="utf-8")
            ai_md = root / "gpt_output.md"
            ai_md.write_text(
                """
| 任务ID | 总序号 | 编号 | ZoteroKey | Zotero快速定位标识 | 最直接相关章节 | 间接相关章节 | 核心贡献与应用点 | 置信度 | 分类理由 |
|---|---:|---|---|---|---|---|---|---:|---|
| STEP10_TEST | 1 | RE001 | ABC12345 | Solid electrolyte Smith 2024 | 2.1 | 2.2 | Supports interface design discussion. | 0.91 | Abstract discusses interface design. |
| STEP10_TEST | 2 | RE002 | DEF67890 | Ion transport Lee 2023 | 2.2 | 无 | Supports transport mechanism discussion. | 0.88 | Abstract focuses on ion transport. |
""".strip(),
                encoding="utf-8",
            )
            merged = root / "merged.csv"

            merge_ai_outputs([ai_md], merged)
            df = pd.read_csv(merged, dtype=str)

            self.assertEqual(len(df), 2)
            self.assertEqual(df.loc[0, "编号"], "RE001")
            self.assertEqual(validate_ai_table(merged, outline=outline), [])

    def test_promptpack_generates_manifest_and_single_upload(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            outline = root / "outline.md"
            library = root / "library.csv"
            outdir = root / "run"
            outline.write_text("# Demo Review\n\n2.1 Interface design\n", encoding="utf-8")
            with library.open("w", encoding="utf-8-sig", newline="") as f:
                writer = csv.DictWriter(
                    f,
                    fieldnames=["number", "Key", "Title", "Abstract Note", "Author", "Publication Year", "相关性等级"],
                )
                writer.writeheader()
                writer.writerow(
                    {
                        "number": "1",
                        "Key": "ABC12345",
                        "Title": "Machine learning for solid electrolyte interfaces",
                        "Abstract Note": "This paper studies data-driven interface design for solid-state batteries.",
                        "Author": "Smith, J.",
                        "Publication Year": "2024",
                        "相关性等级": "A",
                    }
                )

            result = make_promptpack(outline, library, outdir, batch_size=50)

            self.assertEqual(result, outdir)
            self.assertTrue((outdir / "upload_to_gpt" / "STEP06_FULL_UPLOAD_TO_GPT_PRO.md").exists())
            self.assertTrue((outdir / "upload_to_gpt" / "STEP06_FULL_UPLOAD_TO_GPT_PRO.zip").exists())
            self.assertTrue((outdir / "step06_manifest.json").exists())
            self.assertTrue((outdir / "ai_classification_output_template.csv").exists())


if __name__ == "__main__":
    unittest.main()
