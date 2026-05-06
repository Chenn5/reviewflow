from __future__ import annotations

import csv
import json
import os
import tempfile
import zipfile
from pathlib import Path

import pandas as pd

from reviewflow.step07.stage4_online_roundtrip import make_stage4_online_input_pack, merge_stage4_online_output
from reviewflow.step07.stage4_workspace import make_stage4_workspace


def _workspace(root: Path) -> Path:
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
    return make_stage4_workspace(outline, library, classification, out, section="2.1").section_dir


def test_online_pack_contains_prompt_and_output_template() -> None:
    with tempfile.TemporaryDirectory() as td:
        ws = _workspace(Path(td))
        result = make_stage4_online_input_pack(ws, phase="AB")
        assert result.zip_file.exists()
        assert "AB" in result.zip_file.name
        with zipfile.ZipFile(result.zip_file) as zf:
            names = set(zf.namelist())
        assert "README_UPLOAD_TO_ONLINE_AI.md" in names
        assert any(name.endswith("ONLINE_AI_PROMPT_SECTION_2.1_AB.md") for name in names)
        assert "OUTPUT_PACKAGE_TEMPLATE/05_audit/online_todo_register.csv" in names
        assert "OUTPUT_PACKAGE_TEMPLATE/05_audit/evidence_closure_todo_register.csv" in names
        prompt = result.prompt_file.read_text(encoding="utf-8")
        assert "[ONLINE_SUPP:DOI]" in prompt
        assert "LOCAL_AI_TODO.md" in prompt
        assert "core_direct_adopt" in prompt
        assert "建议进入本地 Step 8 证据闭环队列" in prompt
        assert "不表示本地已查重、已入 Zotero、已读全文或已可在正文中正式引用" in prompt
        assert "sciencedirect_mcp_api_first" in prompt
        assert "research-article-prioritized" in prompt
        assert "publication_type" in prompt
        with zipfile.ZipFile(result.zip_file) as zf:
            supp_header = zf.read("OUTPUT_PACKAGE_TEMPLATE/05_audit/supplement_candidate_register.csv").decode("utf-8-sig").splitlines()[0]
            ft_header = zf.read("OUTPUT_PACKAGE_TEMPLATE/05_audit/fulltext_request_register.csv").decode("utf-8-sig").splitlines()[0]
        assert "fulltext_requirement" in supp_header
        assert "must_fetch_before_step9" in supp_header
        assert "publication_type" in supp_header
        assert "research_article_priority" in supp_header
        assert "route_policy" in ft_header
        assert "manual_supply_instruction" in ft_header


def test_merge_online_output_copies_outputs_and_todos() -> None:
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        ws = _workspace(root)
        out = root / "online_output"
        (out / "03_outputs" / "09_paragraphs").mkdir(parents=True)
        (out / "05_audit").mkdir(parents=True)
        (out / "06_zotero_writeback").mkdir(parents=True)
        (out / "03_outputs" / "07_section_literature_analysis.md").write_text("# A\n\nOnline analysis [RE001].\n", encoding="utf-8")
        (out / "03_outputs" / "08_paragraph_outline.md").write_text("# B\n\n### P01\n- supporting_refs: [RE001]\n", encoding="utf-8")
        (out / "03_outputs" / "09_paragraphs" / "P01.md").write_text("# P01\n\n## Evidence check\n- decision: pause_for_local_evidence\n", encoding="utf-8")
        with (out / "05_audit" / "online_todo_register.csv").open("w", encoding="utf-8-sig", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=["todo_id", "paragraph_id", "todo_type", "target_ref_or_doi", "status"])
            writer.writeheader()
            writer.writerow({"todo_id": "T001", "paragraph_id": "P01", "todo_type": "fulltext_fetch", "target_ref_or_doi": "10.1000/demo1", "status": "online_todo_need_local_fulltext"})
        with (out / "05_audit" / "supplement_candidate_register.csv").open("w", encoding="utf-8-sig", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=["candidate_id", "paragraph_id", "title", "doi", "source", "decision", "status", "core_relevance", "directness", "fulltext_requirement", "must_fetch_before_step9", "support_claim"])
            writer.writeheader()
            writer.writerow({
                "candidate_id": "SUPP:10.1016/j.demo.2024.01.001",
                "paragraph_id": "P01",
                "title": "Elsevier core solvation paper",
                "doi": "10.1016/j.demo.2024.01.001",
                "source": "online_ai",
                "decision": "core_direct_adopt",
                "status": "needs_local_mcp_sync",
                "core_relevance": "core",
                "directness": "direct",
                "fulltext_requirement": "required_before_step9",
                "must_fetch_before_step9": "yes",
                "support_claim": "Core mechanism claim.",
            })
        (out / "05_audit" / "LOCAL_AI_TODO.md").write_text("# TODO\n\n- Fetch fulltext for RE001.\n", encoding="utf-8")
        (out / "06_zotero_writeback" / "zotero_stage4_writeback_plan.jsonl").write_text(json.dumps({"action": "ingest_candidate", "doi": "10.2000/supp"}, ensure_ascii=False) + "\n", encoding="utf-8")
        zip_path = root / "online_output.zip"
        with zipfile.ZipFile(zip_path, "w") as zf:
            for p in out.rglob("*"):
                if p.is_file():
                    zf.write(p, p.relative_to(out))

        result = merge_stage4_online_output(ws, zip_path)
        assert "03_outputs/07_section_literature_analysis.md" in result.copied_outputs
        assert "03_outputs/09_paragraphs/P01.md" in result.copied_paragraphs
        assert "05_audit/online_todo_register.csv" in result.merged_audit_files
        assert result.progress["queues"]["pending_work"]["pending_online_local_todos"] >= 1
        todo_text = (ws / "05_audit" / "LOCAL_AI_TODO.md").read_text(encoding="utf-8")
        assert "Fetch fulltext" in todo_text
        assert "Post-merge guard" in todo_text
        assert "AUTO:SUPP_SYNC" in todo_text
        a_text = (ws / "03_outputs" / "07_section_literature_analysis.md").read_text(encoding="utf-8")
        assert "Post-merge online supplement guard" in a_text
        fulltext_reg = (ws / "05_audit" / "fulltext_request_register.csv").read_text(encoding="utf-8-sig")
        assert "10.1016/j.demo.2024.01.001" in fulltext_reg
        assert "sciencedirect_mcp_api_first_then_resolver_queue_then_browser" in fulltext_reg
        assert "10.2000/supp" in (ws / "06_zotero_writeback" / "zotero_stage4_writeback_plan.jsonl").read_text(encoding="utf-8")
