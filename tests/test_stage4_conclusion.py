from __future__ import annotations

import csv
import json
import os
import sqlite3
import tempfile
from pathlib import Path
from unittest.mock import patch

from reviewflow.step07.stage4_conclusion import (
    CONCLUSION_MERGED_BODY_MD,
    collect_stage4_conclusion_review_candidates,
    make_stage4_conclusion_workspace,
    prepare_stage4_conclusion_inputs,
    queue_stage4_conclusion_reviews,
    select_stage4_conclusion_exemplars,
    _clean_stage4_body_text,
    _extract_conclusion_outlook_section,
    _extract_exemplar_conclusion_text,
    _write_exemplar_conclusion_files,
)
from reviewflow.step07.stage4_online_roundtrip import make_stage4_online_input_pack


class FakeConclusionElsevierClient:
    def scopus_search(self, query: str, count: int = 25, start: int = 0):
        return {
            "query": query,
            "entries": [
                {
                    "title": "Top review with strong outlook",
                    "authors": "A. Author",
                    "year": "2025",
                    "date": "2025-01-01",
                    "publication": "Nature Reviews Materials",
                    "doi": "10.1000/conclusion-review-1",
                    "eid": "2-s2.0-c1",
                    "citedby_count": "100",
                    "document_type": "Review",
                    "source": "scopus",
                },
                {
                    "title": "Chemical review with closing synthesis",
                    "authors": "B. Author",
                    "year": "2024",
                    "date": "2024-01-01",
                    "publication": "Chemical Reviews",
                    "doi": "10.1000/conclusion-review-2",
                    "eid": "2-s2.0-c2",
                    "citedby_count": "80",
                    "document_type": "Review",
                    "source": "scopus",
                },
            ][:count],
        }

    def article_by_doi(self, doi: str, max_chars: int = 180000):
        return {
            "text": (
                "Abstract\nSummary.\n\n"
                "1. Introduction\nOpening.\n\n"
                "6. Conclusions and outlook\n"
                + (f"Example conclusion and future perspective text for {doi}. " * 45)
                + "\n\n"
                "Acknowledgements\nThanks."
            )
        }

    def scopus_abstract(self, identifier: str, identifier_type: str = "doi", view: str = "FULL"):
        return {
            "abstracts-retrieval-response": {
                "coredata": {
                    "dc:title": f"Full metadata for {identifier}",
                    "dc:description": f"Full Scopus abstract for {identifier}.",
                    "prism:doi": identifier if identifier_type == "doi" else "",
                    "prism:coverDate": "2025-01-01",
                    "prism:publicationName": "Nature Reviews Materials",
                },
                "authors": {"author": [{"ce:given-name": "Alice", "ce:surname": "Author"}]},
            }
        }


class ShortConclusionElsevierClient:
    def article_by_doi(self, doi: str, max_chars: int = 180000):
        return {
            "text": (
                "Abstract\nSummary.\n\n"
                "6. Concluding Remarks and Perspective\n"
                "Too short.\n\n"
                "Acknowledgments\nThanks."
            )
        }


class RaisingConclusionClient:
    def article_by_doi(self, doi: str, max_chars: int = 180000):
        raise AssertionError("prepare_conclusion_inputs should reuse existing exemplar files without re-extracting")


def _outline(path: Path) -> Path:
    out = path / "outline.md"
    out.write_text(
        "# Review topic\n\n"
        "1 Introduction\n\n"
        "2 Body\n\n"
        "2.1 Interface design\n\n"
        "2.2 Transport mechanisms\n\n"
        "最后一章 结论与展望\n",
        encoding="utf-8",
    )
    return out


def _body_workspace(
    root: Path,
    section: str,
    title: str,
    *,
    draft: str,
    polished: str = "",
    factchecked: str = "",
    paragraphs: dict[str, str] | None = None,
) -> Path:
    ws = root / section
    (ws / "03_outputs" / "09_paragraphs").mkdir(parents=True, exist_ok=True)
    (ws / "03_outputs").mkdir(exist_ok=True)
    manifest = {
        "workflow_step": "stage4_07_08_09_section_draft",
        "section": section,
        "section_title": title,
        "writing_language": "English",
    }
    (ws / "stage4_manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    (ws / "03_outputs" / "09_section_draft.md").write_text(draft, encoding="utf-8")
    if polished:
        target = ws / "10_factcheck_polish" / "03_outputs" / "revised_sections"
        target.mkdir(parents=True, exist_ok=True)
        (target / "section_polished.md").write_text(polished, encoding="utf-8")
    if factchecked:
        target = ws / "10_factcheck_polish" / "03_outputs" / "fact_checks"
        target.mkdir(parents=True, exist_ok=True)
        (target / "section_factchecked_for_polish.md").write_text(factchecked, encoding="utf-8")
    for pid, text in (paragraphs or {}).items():
        (ws / "03_outputs" / "09_paragraphs" / f"{pid}.md").write_text(text, encoding="utf-8")
    return ws


def _zotero_index(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(path))
    try:
        conn.executescript(
            """
            CREATE TABLE items (
                key TEXT PRIMARY KEY,
                title TEXT,
                authors TEXT,
                year TEXT,
                date TEXT,
                publication TEXT,
                doi TEXT,
                url TEXT,
                abstract TEXT,
                item_type TEXT,
                date_added TEXT,
                date_modified TEXT,
                raw_json TEXT
            );
            CREATE TABLE item_tags (item_key TEXT, tag TEXT);
            CREATE TABLE item_collections (item_key TEXT, collection_key TEXT, collection_name TEXT);
            """
        )
        rows = [
            (
                "ZOT1",
                "Review with closing outlook",
                "A. Author",
                "2025",
                "2025-01-01",
                "Nature Reviews Materials",
                "10.1000/zotero-review-1",
                "",
                "A review article discussing challenges and future perspectives.",
                "journalArticle",
            ),
            (
                "ZOT2",
                "Survey with conclusions and perspectives",
                "B. Author",
                "2024",
                "2024-01-01",
                "Chemical Reviews",
                "10.1000/zotero-review-2",
                "",
                "This survey reviews the field and ends with perspectives.",
                "journalArticle",
            ),
            (
                "ZOT3",
                "Original experimental paper",
                "C. Author",
                "2024",
                "2024-01-01",
                "Journal",
                "10.1000/original",
                "",
                "An original article.",
                "journalArticle",
            ),
        ]
        conn.executemany(
            "INSERT INTO items(key,title,authors,year,date,publication,doi,url,abstract,item_type,date_added,date_modified,raw_json) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
            [row + ("", "", "{}") for row in rows],
        )
        conn.executemany(
            "INSERT INTO item_tags(item_key, tag) VALUES (?, ?)",
            [("ZOT1", "RE010"), ("ZOT1", "review"), ("ZOT2", "review"), ("ZOT3", "original")],
        )
        conn.commit()
    finally:
        conn.close()


def test_conclusion_workspace_prepare_merges_body_and_exemplars() -> None:
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        outline = _outline(root)
        stage4_root = root / "runs" / "stage4_sections"
        _body_workspace(
            stage4_root,
            "2.1",
            "Interface design",
            draft="# Draft\n\nStage4 draft should be superseded.",
            polished="# Polished\n\nInterfaces establish the design principles used by the review.",
        )
        _body_workspace(
            stage4_root,
            "2.2",
            "Transport mechanisms",
            draft="# Draft\n\nTransport limitations motivate future investigation.",
        )
        exemplars = root / "exemplars"
        exemplars.mkdir()
        (exemplars / "example_conclusion.md").write_text("A model conclusion and outlook.", encoding="utf-8")

        ws = make_stage4_conclusion_workspace(outline, stage4_root).section_dir
        result = prepare_stage4_conclusion_inputs(ws, exemplar_dir=exemplars)

        assert result.body_section_count == 2
        merged = (ws / CONCLUSION_MERGED_BODY_MD).read_text(encoding="utf-8")
        assert "Interfaces establish the design principles" in merged
        assert "Stage4 draft should be superseded" not in merged
        assert "Transport limitations motivate future investigation" in merged
        assert (ws / "01_inputs" / "CONCLUSION_exemplar_conclusions" / "example_conclusion.md").exists()

        step8_prompt = ws / "02_ai_prompts" / "SECTION_conclusion_LOCAL_EVIDENCE_RESOLVER_PROMPT.md"
        step9_prompt = ws / "02_ai_prompts" / "SECTION_conclusion_09_PARAGRAPH_WRITING_PROMPT_TEMPLATE.md"
        assert "Conclusion/Outlook Step 8 override" in step8_prompt.read_text(encoding="utf-8")
        assert "Conclusion/Outlook Step 9 override" in step9_prompt.read_text(encoding="utf-8")


def test_conclusion_merge_keeps_real_step9_draft_and_removes_status_block() -> None:
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        outline = _outline(root)
        stage4_root = root / "runs" / "stage4_sections"
        draft = (
            "# 2.1 Interface design\n\n"
            "This C-stage section draft assembles only completed Step 9 paragraph files P01-P02. No missing paragraph text has been invented.\n\n"
            "Draft status:\n"
            "- completed_paragraphs: P01, P02\n"
            "- remaining_paragraphs: P03\n"
            "- section_complete: false\n\n"
            "## Completed paragraph drafts\n\n"
            "### P01 -- Stable interfaces\n\n"
            "Interfaces establish the stable design rules used throughout the review [RE001].\n\n"
            "### P02 -- Transport limits\n\n"
            "Transport limitations motivate the later outlook without adding new facts [RE002].\n"
        )
        _body_workspace(stage4_root, "2.1", "Interface design", draft=draft)

        ws = make_stage4_conclusion_workspace(outline, stage4_root).section_dir
        result = prepare_stage4_conclusion_inputs(ws)

        assert result.body_section_count == 1
        merged = (ws / CONCLUSION_MERGED_BODY_MD).read_text(encoding="utf-8")
        assert "Interfaces establish the stable design rules" in merged
        assert "Transport limitations motivate the later outlook" in merged
        assert "Draft status" not in merged
        assert "This C-stage section draft assembles" not in merged
        assert "No missing paragraph text has been invented" not in merged
        assert "completed_paragraphs" not in merged
        assert "remaining_paragraphs" not in merged
        assert "section_complete" not in merged
        assert "Completed paragraph drafts" not in merged
        assert "_Source:" not in merged
        assert "source_type:" not in merged

        rows = list(csv.DictReader((ws / "01_inputs" / "CONCLUSION_body_source_index.csv").open(encoding="utf-8-sig")))
        assert rows[0]["source_type"] == "stage4_section_draft"
        assert int(rows[0]["char_count"]) == len(_clean_stage4_body_text(draft))

        jsonl_row = json.loads((ws / "01_inputs" / "CONCLUSION_body_source_index.jsonl").read_text(encoding="utf-8").splitlines()[0])
        assert jsonl_row["source_type"] == "stage4_section_draft"
        assert int(jsonl_row["char_count"]) == len(_clean_stage4_body_text(draft))


def test_conclusion_merge_prefers_stage5_factchecked_over_stage4_draft() -> None:
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        outline = _outline(root)
        stage4_root = root / "runs" / "stage4_sections"
        _body_workspace(
            stage4_root,
            "2.2",
            "Transport mechanisms",
            draft="# Draft\n\nStage4 draft fallback should not be used.",
            factchecked="# Factchecked\n\nFactchecked transport mechanisms are ready for conclusion grounding.",
        )

        ws = make_stage4_conclusion_workspace(outline, stage4_root).section_dir
        prepare_stage4_conclusion_inputs(ws)

        merged = (ws / CONCLUSION_MERGED_BODY_MD).read_text(encoding="utf-8")
        assert "Factchecked transport mechanisms are ready" in merged
        assert "Stage4 draft fallback should not be used" not in merged
        rows = list(csv.DictReader((ws / "01_inputs" / "CONCLUSION_body_source_index.csv").open(encoding="utf-8-sig")))
        assert rows[0]["source_type"] == "stage5_factchecked_section"
        assert int(rows[0]["char_count"]) == len("# Factchecked\n\nFactchecked transport mechanisms are ready for conclusion grounding.")


def test_conclusion_merge_skips_empty_scaffold_drafts() -> None:
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        outline = _outline(root)
        stage4_root = root / "runs" / "stage4_sections"
        _body_workspace(
            stage4_root,
            "2.1",
            "Interface design",
            draft="# 2.1 Interface design\n\n等待 AI 输出。\n",
            paragraphs={
                "P01": (
                    "# P01 -- Interface design\n\n"
                    "## Evidence check\n\n"
                    "- decision: pause_for_local_evidence\n\n"
                    "## Draft paragraph\n\n"
                    "Not written because evidence is not closed.\n\n"
                    "## Audit notes\n\n"
                    "- waiting for fulltext\n"
                )
            },
        )
        _body_workspace(
            stage4_root,
            "2.2",
            "Transport mechanisms",
            draft="# 2.2 Transport mechanisms\n\nCompleted transport body paragraph for the conclusion source.",
        )

        ws = make_stage4_conclusion_workspace(outline, stage4_root).section_dir
        result = prepare_stage4_conclusion_inputs(ws)

        assert result.body_section_count == 1
        merged = (ws / CONCLUSION_MERGED_BODY_MD).read_text(encoding="utf-8")
        assert "Completed transport body paragraph" in merged
        assert "Interface design" not in merged
        assert "Not written because evidence is not closed" not in merged
        rows = list(csv.DictReader((ws / "01_inputs" / "CONCLUSION_body_source_index.csv").open(encoding="utf-8-sig")))
        assert [row["section"] for row in rows] == ["2.2"]


def test_conclusion_online_pack_auto_prepares_special_prompt() -> None:
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        outline = _outline(root)
        stage4_root = root / "runs" / "stage4_sections"
        _body_workspace(
            stage4_root,
            "2.1",
            "Interface design",
            draft="# Draft\n\nCompleted body section for conclusion grounding.",
        )
        ws = make_stage4_conclusion_workspace(outline, stage4_root).section_dir

        pack = make_stage4_online_input_pack(ws, phase="AB")

        prompt_text = pack.prompt_file.read_text(encoding="utf-8")
        assert "Conclusion/outlook special section" in prompt_text
        assert "AB contract" in prompt_text
        assert "范文只用于结构和语气，不能作为当前综述事实证据" in prompt_text
        assert "CONCLUSION_PREP_SUMMARY.json" in prompt_text
        assert "CONCLUSION_EXEMPLAR_SELECTION.json" in prompt_text
        assert "Exemplar Blueprint Table" in prompt_text
        assert "Outlook Basis Matrix" in prompt_text
        assert "AB 阶段不要在 `09_paragraphs/P*.md` 或 `09_section_draft.md` 写正式结论段落" in prompt_text
        assert (pack.pack_dir / "section_context" / CONCLUSION_MERGED_BODY_MD).exists()
        summary = pack.pack_dir / "section_context" / "01_inputs" / "CONCLUSION_PREP_SUMMARY.json"
        assert summary.exists()


def test_conclusion_queue_select_prepare_extracts_ai_exemplars() -> None:
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        outline = _outline(root)
        stage4_root = root / "runs" / "stage4_sections"
        os.environ["REVIEWFLOW_STAGE4_ROOT"] = str(stage4_root)
        os.environ["REVIEWFLOW_PLAN_QUEUE_DIR"] = str(root / "queue")
        os.environ["REVIEWFLOW_ZOTERO_INDEX_PATH"] = str(root / "zotero_index.sqlite")
        try:
            _body_workspace(
                stage4_root,
                "2.1",
                "Interface design",
                draft="# Draft\n\nCompleted body section for conclusion grounding.",
            )
            ws = make_stage4_conclusion_workspace(outline, stage4_root).section_dir
            queue_prompt = ws / "02_ai_prompts" / "SECTION_conclusion_CONCLUSION_REVIEW_QUEUE_MCP_PROMPT.md"
            assert queue_prompt.exists()
            queue_text = queue_prompt.read_text(encoding="utf-8")
            assert "stage4_queue_conclusion_reviews" in queue_text
            assert "stage4_select_conclusion_exemplars" in queue_text
            assert "stage4_prepare_conclusion_inputs" in queue_text
            assert "CONCLUSION_exemplar_conclusions" in queue_text
            assert "mineru-markdown" in queue_text
            assert "必须先使用本地 `mineru-markdown`" in queue_text
            assert "不得把直接 PDF text 抽取结果标记为最终成功范文" in queue_text
            assert "Summary and Perspective" in queue_text
            assert "PDF" in queue_text and "Markdown" in queue_text
            reselect_prompt = ws / "02_ai_prompts" / "SECTION_conclusion_CONCLUSION_EXEMPLAR_RESELECT_MCP_PROMPT.md"
            reselect_text = reselect_prompt.read_text(encoding="utf-8")
            assert "不要重新检索 Scopus" in reselect_text
            assert "stage4_prepare_conclusion_inputs" in reselect_text
            assert "mineru-markdown" in reselect_text
            assert "必须优先使用本地 `mineru-markdown`" in reselect_text
            assert "不得把直接 Zotero PDF text" in reselect_text

            queued = queue_stage4_conclusion_reviews(
                ws,
                scopus_query="DOCTYPE(re)",
                max_reviews=2,
                client=FakeConclusionElsevierClient(),
            )
            assert queued.review_count == 2
            assert (ws / "01_inputs" / "CONCLUSION_review_library.csv").exists()
            assert (ws / "01_inputs" / "CONCLUSION_REVIEW_QUEUE_SUMMARY.json").exists()

            selection = select_stage4_conclusion_exemplars(
                ws,
                selections_json=json.dumps(
                    [
                        {"doi": "10.1000/conclusion-review-2", "reason": "Best closing synthesis.", "narrative_function": "summary-to-closing synthesis"},
                        {"doi": "10.1000/conclusion-review-1", "reason": "Best outlook structure.", "narrative_function": "challenge-to-future-perspectives"},
                    ]
                ),
                rationale="These reviews provide complementary ending structures.",
            )
            assert selection.selected_count == 2
            assert (ws / "01_inputs" / "CONCLUSION_EXEMPLAR_SELECTION.json").exists()

            result = prepare_stage4_conclusion_inputs(
                ws,
                client=FakeConclusionElsevierClient(),
            )
            assert result.body_section_count == 1
            assert len(result.exemplar_files) == 2
            exemplar_text = result.exemplar_files[0].read_text(encoding="utf-8")
            assert "10.1000/conclusion-review-2" in exemplar_text
            assert "Best closing synthesis." in exemplar_text
            assert "Example conclusion and future perspective text" in exemplar_text

            plan = json.loads((root / "queue" / "plans" / f"{queued.library_ops_plan_ids[0]}.json").read_text(encoding="utf-8"))
            assert "AI结论范文综述" in plan["target_tags"]
            assert "stage4:conclusion_outlook" in plan["target_tags"]
        finally:
            os.environ.pop("REVIEWFLOW_STAGE4_ROOT", None)
            os.environ.pop("REVIEWFLOW_PLAN_QUEUE_DIR", None)
            os.environ.pop("REVIEWFLOW_ZOTERO_INDEX_PATH", None)


def test_conclusion_extracts_concluding_remarks_and_perspective_heading() -> None:
    text = (
        "Abstract\nOpening.\n\n"
        "6. Concluding Remarks and Perspective\n"
        "This review closes with a structured summary and outlook.\n\n"
        "Acknowledgments\nThanks."
    )
    extracted = _extract_conclusion_outlook_section(text)
    assert "structured summary and outlook" in extracted
    assert "Acknowledgments" not in extracted


def test_conclusion_extract_keeps_roman_outlook_items_until_author_info() -> None:
    text = (
        "6. Advanced Characterization Techniques\nEarlier text.\n\n"
        "7. Summary and Perspective\n"
        "In summary, this review closes with the field-level synthesis.\n\n"
        "I. First future direction keeps interface-aware screening in the ending.\n\n"
        "II. Second future direction keeps quantitative mechanism separation.\n\n"
        "AUTHOR INFORMATION\n"
        "Corresponding Authors\n"
        "Author metadata should not be included."
    )
    extracted = _extract_conclusion_outlook_section(text)
    assert "field-level synthesis" in extracted
    assert "First future direction" in extracted
    assert "Second future direction" in extracted
    assert "AUTHOR INFORMATION" not in extracted
    assert "Author metadata" not in extracted


def test_conclusion_extract_removes_pdf_headers_and_footers() -> None:
    text = (
        "7. Summary and Perspective\n"
        "The original ending paragraph should remain.\n"
        "Chemical Reviews pubs.acs.org/CR Review\n"
        "https://dx.doi.org/10.1021/example\n"
        "Chem. Rev. 2020, 120, 6878-6933\n"
        "6921\n\n"
        "I. The first outlook item should also remain.\n\n"
        "AUTHOR INFORMATION\nMetadata."
    )
    extracted = _extract_conclusion_outlook_section(text)
    assert "The original ending paragraph should remain" in extracted
    assert "The first outlook item should also remain" in extracted
    assert "pubs.acs.org" not in extracted
    assert "dx.doi.org" not in extracted
    assert "Chem. Rev." not in extracted
    assert "6921" not in extracted


def test_conclusion_extract_supports_mineru_markdown_headings() -> None:
    text = (
        "# Article Title\n\n"
        "## 5. Prior Section\n"
        "Earlier text.\n\n"
        "## 6. Concluding Remarks and Perspective\n"
        "MinerU markdown conclusion paragraph should be extracted.\n\n"
        "Future-facing paragraph should also be retained.\n\n"
        "## ACKNOWLEDGMENTS\n"
        "Funding text should not be included.\n"
    )
    extracted = _extract_conclusion_outlook_section(text)
    assert "MinerU markdown conclusion paragraph" in extracted
    assert "Future-facing paragraph" in extracted
    assert "ACKNOWLEDGMENTS" not in extracted
    assert "Funding text" not in extracted


def test_conclusion_zotero_pdf_text_requires_mineru_markdown() -> None:
    pdf_text = (
        "Abstract\nOpening.\n\n"
        "## 7. Summary and Perspective\n"
        + ("Direct Zotero PDF text conclusion should not be accepted as final exemplar. " * 30)
        + "\n\n## Author Information\nMetadata."
    )
    with patch("reviewflow.step07.stage4_conclusion.fetch_item_context") as fetch:
        fetch.return_value = {"attachments": [{"pdf_text": pdf_text}]}
        text, status = _extract_exemplar_conclusion_text(
            {"zotero_key": "ZOT1", "title": "Local PDF review"},
            client=None,
            fetch_fulltext=True,
        )

    assert text == ""
    assert "zotero_pdf_text_found_mineru_markdown_required" in status


def test_prepare_conclusion_preserves_existing_exemplar_when_new_extract_is_truncated() -> None:
    with tempfile.TemporaryDirectory() as td:
        ws = Path(td)
        out_dir = ws / "01_inputs" / "CONCLUSION_exemplar_conclusions"
        out_dir.mkdir(parents=True)
        existing = out_dir / "EXEMPLAR_1_REX_conclusion.md"
        usable_text = (
            "# Exemplar conclusion/outlook 1: REX\n\n"
            "- Extraction status: repaired_from_existing_zotero_pdf\n\n"
            "## Future perspectives\n\n"
            + ("A complete repaired exemplar paragraph with useful outlook structure. " * 30)
        )
        existing.write_text(usable_text, encoding="utf-8")

        rows = [{
            "ref_id": "REX",
            "doi": "10.1000/short",
            "title": "Short extracted review",
            "publication": "Review Journal",
            "year": "2026",
            "exemplar_selection_reason": "Useful structure.",
            "exemplar_narrative_function": "Outlook structure.",
        }]

        files = _write_exemplar_conclusion_files(
            ws,
            rows,
            client=ShortConclusionElsevierClient(),
            fetch_fulltext=True,
        )

        assert files == [existing]
        assert existing.read_text(encoding="utf-8") == usable_text
        todo_text = (ws / "05_audit" / "online_todo_register.csv").read_text(encoding="utf-8-sig")
        assert "reuse_existing_exemplar_file_no_reextract" in todo_text
        assert "resolved" in todo_text


def test_prepare_conclusion_replaces_structural_paraphrase_with_original_extract() -> None:
    with tempfile.TemporaryDirectory() as td:
        ws = Path(td)
        out_dir = ws / "01_inputs" / "CONCLUSION_exemplar_conclusions"
        out_dir.mkdir(parents=True)
        existing = out_dir / "EXEMPLAR_1_REX_conclusion.md"
        paraphrase = (
            "# Exemplar conclusion/outlook 1: REX\n\n"
            "- Extraction status: manually_repaired_from_existing_zotero_ft_cache\n"
            "- Source note: This file is a cleaned structural paraphrase for conclusion/outlook style only.\n\n"
            "## Summary and Perspective (Structural Sample)\n\n"
            "### 1. Recap the reviewed field through the governing bottleneck\n\n"
            + ("This structural paraphrase should not be reused as original exemplar text. " * 35)
            + "\n\n## Takeaway for the Current Conclusion/Outlook Draft\n"
            "Use this exemplar only as a sequence of moves.\n"
        )
        existing.write_text(paraphrase, encoding="utf-8")

        rows = [{
            "ref_id": "REX",
            "doi": "10.1000/replaced",
            "title": "Paraphrased exemplar",
            "publication": "Review Journal",
            "year": "2026",
            "exemplar_selection_reason": "Needs original ending.",
            "exemplar_narrative_function": "Original conclusion section.",
        }]

        files = _write_exemplar_conclusion_files(
            ws,
            rows,
            client=FakeConclusionElsevierClient(),
            fetch_fulltext=True,
        )

        assert files == [existing]
        updated = existing.read_text(encoding="utf-8")
        assert "Example conclusion and future perspective text for 10.1000/replaced" in updated
        assert "Structural Sample" not in updated
        assert "structural paraphrase" not in updated.casefold()


def test_prepare_conclusion_reuses_existing_ai_exemplar_without_reextracting() -> None:
    with tempfile.TemporaryDirectory() as td:
        ws = Path(td)
        out_dir = ws / "01_inputs" / "CONCLUSION_exemplar_conclusions"
        out_dir.mkdir(parents=True)
        existing = out_dir / "EXEMPLAR_1_REX_conclusion.md"
        usable_text = (
            "# Exemplar conclusion/outlook 1: REX\n\n"
            "- Extraction status: reextracted_from_existing_zotero_pdf_after_mineru_conversion\n\n"
            "## Conclusion/Outlook Text\n\n"
            "## Future perspectives\n\n"
            + ("A local AI/MinerU repaired exemplar conclusion paragraph that must not be overwritten. " * 30)
        )
        existing.write_text(usable_text, encoding="utf-8")

        rows = [{
            "ref_id": "REX",
            "doi": "10.1000/reuse",
            "title": "Already prepared exemplar",
            "publication": "Review Journal",
            "year": "2026",
            "exemplar_selection_reason": "Already selected.",
            "exemplar_narrative_function": "Already extracted.",
        }]

        files = _write_exemplar_conclusion_files(
            ws,
            rows,
            client=RaisingConclusionClient(),
            fetch_fulltext=True,
        )

        assert files == [existing]
        assert existing.read_text(encoding="utf-8") == usable_text
        todo_text = (ws / "05_audit" / "online_todo_register.csv").read_text(encoding="utf-8-sig")
        assert "reuse_existing_exemplar_file_no_reextract" in todo_text


def test_conclusion_collects_existing_zotero_reviews_without_ingest_plans() -> None:
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        outline = _outline(root)
        stage4_root = root / "runs" / "stage4_sections"
        index_path = root / "zotero_index.sqlite"
        _zotero_index(index_path)
        os.environ["REVIEWFLOW_STAGE4_ROOT"] = str(stage4_root)
        os.environ["REVIEWFLOW_PLAN_QUEUE_DIR"] = str(root / "queue")
        os.environ["REVIEWFLOW_ZOTERO_INDEX_PATH"] = str(index_path)
        try:
            ws = make_stage4_conclusion_workspace(outline, stage4_root).section_dir
            collected = collect_stage4_conclusion_review_candidates(
                ws,
                zotero_query="outlook perspectives",
                max_reviews=10,
                index_path=index_path,
            )
            assert collected.review_count == 2
            assert collected.library_ops_plan_ids == []
            csv_text = collected.review_library_csv.read_text(encoding="utf-8-sig")
            assert "Review with closing outlook" in csv_text
            assert "Survey with conclusions and perspectives" in csv_text
            assert "Original experimental paper" not in csv_text
            assert not (root / "queue" / "plans").exists()

            selection = select_stage4_conclusion_exemplars(
                ws,
                dois_csv="10.1000/zotero-review-1,10.1000/zotero-review-2",
                rationale="Existing Zotero reviews with complementary endings.",
            )
            assert selection.selected_count == 2
            payload = json.loads((ws / "01_inputs" / "CONCLUSION_EXEMPLAR_SELECTION.json").read_text(encoding="utf-8"))
            assert payload["selected_exemplars"][0]["doi"] == "10.1000/zotero-review-1"
        finally:
            os.environ.pop("REVIEWFLOW_STAGE4_ROOT", None)
            os.environ.pop("REVIEWFLOW_PLAN_QUEUE_DIR", None)
            os.environ.pop("REVIEWFLOW_ZOTERO_INDEX_PATH", None)
