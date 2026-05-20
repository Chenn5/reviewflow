from __future__ import annotations

import csv
import shutil
import tempfile
import unittest
import zipfile
from pathlib import Path

from reviewflow.step11.figures import (
    FIGURE_INVENTORY_HEADERS,
    PERMISSION_HEADERS,
    SOURCE_IMAGE_HEADERS,
    make_figure_strategy_online_pack,
    make_figure_workspace,
    merge_figure_output,
    refresh_figure_progress,
)


class Step11FigureWorkflowTests(unittest.TestCase):
    def test_workspace_generation_and_merge_progress(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            manuscript = root / "manuscript.md"
            manuscript.write_text(
                "# Interface Review\n\nInterfaces need visual synthesis and source-grounded evidence [RE001].\n",
                encoding="utf-8",
            )
            examples = root / "figure_examples.md"
            examples.write_text(
                "# Figure Example Digest\n\n## Example Review 1\n\n### Figure Map\n\n| Figure | Article position | Caption gist |\n|---|---|---|\n| Figure 1 | Introduction | Overview roadmap |\n| Figure 2 | Body | Mechanism comparison |\n",
                encoding="utf-8",
            )
            refs = root / "refs.csv"
            _write_csv(
                refs,
                ["ref_id", "doi", "title", "zotero_key", "notes"],
                [{"ref_id": "RE001", "doi": "10.1000/demo", "title": "Demo source", "zotero_key": "ABC123", "notes": ""}],
            )
            materials = root / "example_materials"
            (materials / "example_review_1" / "figures").mkdir(parents=True)
            (materials / "example_review_1" / "paper.pdf").write_bytes(b"%PDF-1.4 demo")
            (materials / "example_review_1" / "figures" / "figure_1.png").write_bytes(b"\x89PNG\r\n\x1a\n")
            (materials / "example_review_1" / "captions.md").write_text("# Captions\n\nFigure 1. Overview roadmap.\n", encoding="utf-8")

            result = make_figure_workspace(
                outdir=root / "11_figures",
                manuscript=manuscript,
                figure_examples=examples,
                figure_example_materials=materials,
                reference_map=refs,
                title="Interface Review",
                target_journal="Demo Journal",
            )

            progress = refresh_figure_progress(result.workspace)
            digest_prompt = result.example_digest_prompt_file.read_text(encoding="utf-8")
            strategy_prompt = result.strategy_prompt_file.read_text(encoding="utf-8")
            roadmap_prompt = result.roadmap_prompt_file.read_text(encoding="utf-8")

            self.assertEqual(progress["overall_status"], "ready_for_strategy_analysis")
            self.assertIn("配图范文包", digest_prompt)
            self.assertIn("figure_examples.md", digest_prompt)
            self.assertIn("example_review_materials", digest_prompt)
            self.assertIn("tmp 图片", digest_prompt)
            self.assertIn("不要重复裁图", digest_prompt)
            self.assertIn("不要只产出 Markdown", digest_prompt)
            self.assertIn("Interface Review", strategy_prompt)
            self.assertIn("Demo Journal", strategy_prompt)
            self.assertIn("不做基于我论文全文的逐图定位", strategy_prompt)
            self.assertIn("论文全文", roadmap_prompt)
            self.assertIn("manuscript_for_figures.md", roadmap_prompt)
            self.assertIn("figure_inventory.csv", roadmap_prompt)
            self.assertEqual(progress["example_material_files"], 3)
            self.assertTrue((result.workspace / "01_inputs" / "example_review_materials" / "example_review_1" / "paper.pdf").exists())
            self.assertTrue((result.workspace / "01_inputs" / "example_review_materials" / "example_review_1" / "figures" / "figure_1.png").exists())
            self.assertTrue((result.workspace / "01_inputs" / "example_review_materials" / "EXAMPLE_MATERIALS_INDEX.md").exists())
            self.assertTrue((result.workspace / "07_roundtrip" / "OUTPUT_PACKAGE_TEMPLATE" / "01_inputs" / "figure_examples.md").exists())
            self.assertTrue((result.workspace / "07_roundtrip" / "OUTPUT_PACKAGE_TEMPLATE").exists())

            returned = root / "returned_figure_output"
            shutil.copytree(result.workspace / "07_roundtrip" / "OUTPUT_PACKAGE_TEMPLATE", returned)
            (returned / "03_outputs" / "figure_strategy_report.md").write_text(
                "# Strategy\n\nUse one original overview and one source-grounded composite figure.\n",
                encoding="utf-8",
            )
            (returned / "03_outputs" / "figure_execution_roadmap.md").write_text(
                "# Roadmap\n\nFigure 1: original overview. Figure 2: cite RE001.\n",
                encoding="utf-8",
            )
            (returned / "03_outputs" / "figure_captions.md").write_text(
                "# Captions\n\nFigure 1. Interface overview.\n\nFigure 2. Evidence from RE001.\n",
                encoding="utf-8",
            )
            _write_csv(
                returned / "05_audit" / "figure_inventory.csv",
                FIGURE_INVENTORY_HEADERS,
                [
                    {
                        "figure_id": "F1",
                        "planned_location": "Introduction",
                        "proposed_title": "Interface overview",
                        "strategic_function": "opening roadmap",
                        "recommendation": "original",
                        "asset_path": "draft_layouts/F1.png",
                        "caption_status": "done",
                        "layout_status": "done",
                        "permission_status": "not_required",
                        "status": "ready",
                    }
                ],
            )
            _write_csv(
                returned / "05_audit" / "source_image_register.csv",
                SOURCE_IMAGE_HEADERS,
                [
                    {
                        "asset_id": "A1",
                        "figure_id": "F1",
                        "asset_type": "original schematic",
                        "local_path": "draft_layouts/F1.png",
                        "copyright_status": "not_required",
                    }
                ],
            )
            _write_csv(
                returned / "05_audit" / "permission_register.csv",
                PERMISSION_HEADERS,
                [
                    {
                        "permission_id": "P1",
                        "figure_id": "F1",
                        "reuse_type": "original",
                        "permission_required": "no",
                        "permission_status": "not_required",
                    }
                ],
            )

            merge = merge_figure_output(result.workspace, returned)

            self.assertIn("03_outputs/figure_execution_roadmap.md", merge.copied_markdown_outputs)
            self.assertIn("05_audit/figure_inventory.csv", merge.merged_csv_outputs)
            self.assertEqual(merge.progress["overall_status"], "figures_ready_for_submission_check")
            self.assertEqual(merge.progress["figure_rows"], 1)
            self.assertEqual(merge.progress["open_permissions"], 0)

    def test_strategy_online_pack_contains_safe_inputs_and_output_template(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            manuscript = root / "manuscript.md"
            manuscript.write_text("# Demo Review\n\nThe manuscript is ready for figures [RE001].\n", encoding="utf-8")
            examples = root / "figure_examples.md"
            examples.write_text(
                "# Figure Example Digest\n\n## Example Review 1\n\n### Figure Map\n\n| Figure | Article position | Caption gist |\n|---|---|---|\n| Figure 1 | Introduction | Overview roadmap |\n",
                encoding="utf-8",
            )
            refs = root / "refs.csv"
            _write_csv(
                refs,
                ["ref_id", "doi", "title", "zotero_key", "notes"],
                [{"ref_id": "RE001", "doi": "10.1000/demo", "title": "Demo source", "zotero_key": "ABC123", "notes": ""}],
            )
            pdf = root / "example_review.pdf"
            pdf.write_bytes(b"%PDF-1.4 demo")
            result = make_figure_workspace(
                outdir=root / "11_figures",
                manuscript=manuscript,
                figure_examples=examples,
                reference_map=refs,
                figure_example_materials=pdf,
            )
            materials_dir = result.workspace / "01_inputs" / "example_review_materials" / "example_review_1"
            (materials_dir / "figures").mkdir(parents=True, exist_ok=True)
            (materials_dir / "figures" / "figure_1.png").write_bytes(b"\x89PNG\r\n\x1a\n")
            (materials_dir / "captions.md").write_text("# Captions\n\nFigure 1. Overview roadmap.\n", encoding="utf-8")

            pack = make_figure_strategy_online_pack(result.workspace)

            self.assertTrue(pack.zip_file.exists())
            self.assertTrue(pack.prompt_file.exists())
            self.assertNotIn("WITH_MANUSCRIPT", pack.zip_file.name)
            with zipfile.ZipFile(pack.zip_file) as zf:
                names = set(zf.namelist())
                manifest = zf.read("online_pack_manifest.json").decode("utf-8")
                readme = zf.read("00_README_FIGURE_STRATEGY_ONLINE.md").decode("utf-8")
            self.assertNotIn("01_inputs/manuscript_for_figures.md", names)
            self.assertIn("01_inputs/figure_examples.md", names)
            self.assertIn("01_inputs/target_journal_figure_requirements.md", names)
            self.assertIn("02_ai_prompts/FIGURE_STRATEGY_ANALYSIS_PROMPT.md", names)
            self.assertIn("OUTPUT_PACKAGE_TEMPLATE/03_outputs/figure_strategy_report.md", names)
            self.assertIn("online_pack_manifest.json", names)
            self.assertNotIn("01_inputs/example_review_materials/example_review_1/paper.pdf", names)
            self.assertNotIn("01_inputs/example_review_materials/example_review_1/figures/figure_1.png", names)
            self.assertIn('"include_manuscript": false', manifest)
            self.assertIn("Your full manuscript", readme)
            self.assertNotIn("manuscript_for_figures.md", readme)

            pack_with_images = make_figure_strategy_online_pack(result.workspace, include_example_images=True)

            self.assertIn("WITH_IMAGES", pack_with_images.zip_file.name)
            self.assertNotIn("WITH_MANUSCRIPT", pack_with_images.zip_file.name)
            with zipfile.ZipFile(pack_with_images.zip_file) as zf:
                image_names = set(zf.namelist())
                image_manifest = zf.read("online_pack_manifest.json").decode("utf-8")
            self.assertNotIn("01_inputs/manuscript_for_figures.md", image_names)
            self.assertIn("01_inputs/example_review_materials/example_review_1/figures/figure_1.png", image_names)
            self.assertIn("01_inputs/example_review_materials/example_review_1/captions.md", image_names)
            self.assertIn("01_inputs/example_review_materials/EXAMPLE_MATERIALS_INDEX.md", image_names)
            self.assertNotIn("01_inputs/example_review_materials/example_review_1/paper.pdf", image_names)
            self.assertIn('"include_manuscript": false', image_manifest)

            calibration_pack = make_figure_strategy_online_pack(result.workspace, include_example_images=True, include_manuscript=True)
            self.assertIn("WITH_MANUSCRIPT_AND_IMAGES", calibration_pack.zip_file.name)
            with zipfile.ZipFile(calibration_pack.zip_file) as zf:
                calibration_names = set(zf.namelist())
                calibration_manifest = zf.read("online_pack_manifest.json").decode("utf-8")
            self.assertIn("01_inputs/manuscript_for_figures.md", calibration_names)
            self.assertIn('"include_manuscript": true', calibration_manifest)

    def test_pdf_only_material_source_is_persisted_for_local_ai(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            manuscript = root / "manuscript.md"
            manuscript.write_text("# Demo Review\n\nThe manuscript is ready for figures [RE001].\n", encoding="utf-8")
            refs = root / "refs.csv"
            _write_csv(
                refs,
                ["ref_id", "doi", "title", "zotero_key", "notes"],
                [{"ref_id": "RE001", "doi": "10.1000/demo", "title": "Demo source", "zotero_key": "ABC123", "notes": ""}],
            )
            pdf = root / "example_review.pdf"
            pdf.write_bytes(b"%PDF-1.4 demo")

            result = make_figure_workspace(
                outdir=root / "11_figures",
                manuscript=manuscript,
                reference_map=refs,
                figure_example_materials=pdf,
            )
            progress = refresh_figure_progress(result.workspace)
            digest_prompt = result.example_digest_prompt_file.read_text(encoding="utf-8")

            self.assertEqual(progress["example_material_files"], 1)
            self.assertTrue((result.workspace / "01_inputs" / "example_review_materials" / "example_review_1" / "paper.pdf").exists())
            self.assertIn("从零整理模式", digest_prompt)
            self.assertIn("Figure 预览图", digest_prompt)

    def test_merge_output_can_include_generated_example_images_package(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            manuscript = root / "manuscript.md"
            manuscript.write_text("# Demo Review\n\nThe manuscript is ready for figures [RE001].\n", encoding="utf-8")
            refs = root / "refs.csv"
            _write_csv(
                refs,
                ["ref_id", "doi", "title", "zotero_key", "notes"],
                [{"ref_id": "RE001", "doi": "10.1000/demo", "title": "Demo source", "zotero_key": "ABC123", "notes": ""}],
            )
            result = make_figure_workspace(outdir=root / "11_figures", manuscript=manuscript, reference_map=refs)

            returned = root / "returned_digest_with_images"
            (returned / "01_inputs" / "example_review_materials" / "example_review_1" / "figures").mkdir(parents=True)
            (returned / "01_inputs" / "example_review_materials" / "example_review_1" / "figures" / "figure_01.png").write_bytes(b"\x89PNG\r\n\x1a\n")
            (returned / "01_inputs" / "example_review_materials" / "example_review_1" / "captions.md").write_text(
                "# Captions\n\nFigure 1. Overview roadmap.\n",
                encoding="utf-8",
            )
            (returned / "01_inputs" / "figure_examples.md").write_text(
                "# Figure Example Digest\n\n## Example Review 1\n\n### Figure Map\n\n| Figure | Article position | Caption gist |\n|---|---|---|\n| Figure 1 | Introduction | Overview roadmap |\n",
                encoding="utf-8",
            )

            merge = merge_figure_output(result.workspace, returned)

            self.assertIn("01_inputs/example_review_materials/", merge.copied_markdown_outputs)
            self.assertIn("01_inputs/figure_examples.md", merge.copied_markdown_outputs)
            self.assertTrue((result.workspace / "01_inputs" / "example_review_materials" / "example_review_1" / "figures" / "figure_01.png").exists())
            self.assertTrue((result.workspace / "01_inputs" / "example_review_materials" / "EXAMPLE_MATERIALS_INDEX.md").exists())
            self.assertEqual(merge.progress["overall_status"], "ready_for_strategy_analysis")
            self.assertGreaterEqual(merge.progress["example_material_files"], 2)

    def test_local_ai_can_return_figure_example_digest_as_input(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            manuscript = root / "manuscript.md"
            manuscript.write_text("# Demo Review\n\nThe manuscript is ready for figure planning [RE001].\n", encoding="utf-8")
            refs = root / "refs.csv"
            _write_csv(
                refs,
                ["ref_id", "doi", "title", "zotero_key", "notes"],
                [{"ref_id": "RE001", "doi": "10.1000/demo", "title": "Demo source", "zotero_key": "ABC123", "notes": ""}],
            )

            result = make_figure_workspace(outdir=root / "11_figures", manuscript=manuscript, reference_map=refs)
            progress = refresh_figure_progress(result.workspace)
            self.assertEqual(progress["overall_status"], "missing_required_inputs")
            self.assertIn("figure_examples", progress["missing_inputs"])
            self.assertIn("FIGURE_EXAMPLE_DIGEST_PROMPT.md", progress["next_actions"][0])

            returned = root / "returned_digest"
            (returned / "01_inputs").mkdir(parents=True)
            (returned / "01_inputs" / "figure_examples.md").write_text(
                "# Figure Example Digest\n\n## Example Review 1\n\n### Figure Map\n\n| Figure | Article position | Caption gist |\n|---|---|---|\n| Figure 1 | Introduction | Overview roadmap |\n",
                encoding="utf-8",
            )

            merge = merge_figure_output(result.workspace, returned)

            self.assertIn("01_inputs/figure_examples.md", merge.copied_markdown_outputs)
            self.assertEqual(merge.progress["overall_status"], "ready_for_strategy_analysis")
            self.assertFalse(merge.progress["missing_inputs"])

    def test_markdown_reference_map_counts_as_ready_input(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            manuscript = root / "manuscript.md"
            manuscript.write_text("# Demo\n\nThe review cites a mapped source [RE001].\n", encoding="utf-8")
            examples = root / "examples.md"
            examples.write_text(
                "# Figure Example Digest\n\n## Example Review 1\n\n### Figure Map\n\n| Figure | Article position | Caption gist |\n|---|---|---|\n| Figure 1 | Introduction | Opening framework |\n",
                encoding="utf-8",
            )
            refs = root / "refs.md"
            refs.write_text("# References\n\n- [RE001] Demo source, DOI: 10.1000/demo\n", encoding="utf-8")

            result = make_figure_workspace(
                outdir=root / "11_figures",
                manuscript=manuscript,
                figure_examples=examples,
                reference_map=refs,
            )
            progress = refresh_figure_progress(result.workspace)

            self.assertEqual(progress["overall_status"], "ready_for_strategy_analysis")
            self.assertFalse(progress["missing_inputs"])
            self.assertTrue((result.workspace / "01_inputs" / "reference_id_map.md").exists())


def _write_csv(path: Path, headers: list[str], rows: list[dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=headers, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow({key: row.get(key, "") for key in headers})
