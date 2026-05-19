from __future__ import annotations

import argparse

from .merge_validate import merge_section_outputs, validate_section_analysis
from .section_pack import build_section_index, make_all_section_packs, make_section_pack
from .stage4_workspace import build_stage4_index, make_all_stage4_workspaces, make_stage4_workspace, refresh_stage4_progress, register_stage4_manual_fulltext_pdf, register_stage4_manual_supplement_sync
from .stage4_online_roundtrip import make_stage4_online_input_pack, merge_stage4_online_output
from .stage4_introduction import make_stage4_introduction_workspace, prepare_stage4_introduction_inputs, queue_stage4_introduction_reviews
from .stage4_conclusion import (
    collect_stage4_conclusion_review_candidates,
    make_stage4_conclusion_workspace,
    prepare_stage4_conclusion_inputs,
    queue_stage4_conclusion_reviews,
    select_stage4_conclusion_exemplars,
)
from reviewflow.zotero.library_export import export_zotero_library_table
from reviewflow.elsevier.client import ElsevierClient, write_json


def main() -> None:
    parser = argparse.ArgumentParser(prog="reviewflow-step07")
    sub = parser.add_subparsers(dest="cmd", required=True)

    idx = sub.add_parser("list-sections", help="Count direct/indirect papers for every outline section.")
    idx.add_argument("--outline", required=True)
    idx.add_argument("--library", required=True)
    idx.add_argument("--classification", required=True)
    idx.add_argument("--out", default="runs/section_materials/section_materials_index.csv")
    idx.add_argument("--sheet", default=None)
    idx.add_argument("--direct-only", action="store_true")

    p = sub.add_parser("make-section-pack", help="Generate a GPT Pro upload pack for one target section.")
    p.add_argument("--outline", required=True)
    p.add_argument("--library", required=True)
    p.add_argument("--classification", required=True)
    p.add_argument("--section", required=True, help="Target section code, e.g. 2.1. Use 'all' for all x.x sections.")
    p.add_argument("--outdir", required=True)
    p.add_argument("--sheet", default=None)
    p.add_argument("--direct-only", action="store_true")
    p.add_argument("--max-papers", type=int, default=80, help="Max papers in the single upload pack. 0 means no limit.")
    p.add_argument("--batch-size", type=int, default=50)
    p.add_argument("--min-confidence", type=float, default=None)
    p.add_argument("--topic", default=None)

    m = sub.add_parser("merge-section-ai", help="Merge Step 07 GPT Pro analysis CSV/Markdown outputs.")
    m.add_argument("--inputs", nargs="+", required=True)
    m.add_argument("--out", required=True)

    v = sub.add_parser("validate-section-ai", help="Validate Step 07 section analysis table.")
    v.add_argument("--analysis-table", required=True)
    v.add_argument("--manifest", default=None)

    sw = sub.add_parser("make-stage4-workspace", help="Generate a Stage 4 MCP+Zotero workspace for section-level 07/08/09 drafting.")
    sw.add_argument("--outline", required=True)
    sw.add_argument("--library", required=True)
    sw.add_argument("--classification", required=True)
    sw.add_argument("--section", required=True, help="Target section code, e.g. 2.1. Use 'all' for all x.x sections.")
    sw.add_argument("--outdir", required=True, help="Root output directory, e.g. runs/stage4_sections")
    sw.add_argument("--sheet", default=None)
    sw.add_argument("--direct-only", action="store_true")
    sw.add_argument("--max-papers", type=int, default=120, help="Max seed papers per section. 0 means no limit.")
    sw.add_argument("--min-confidence", type=float, default=None)
    sw.add_argument("--topic", default=None)
    sw.add_argument("--writing-language", default="English")
    sw.add_argument("--min-paragraph-refs", type=int, default=4)
    sw.add_argument("--mcp-profile", default="local_or_public")
    sw.add_argument("--target-collection", default=None)

    iw = sub.add_parser("make-stage4-introduction-workspace", help="Generate a Stage 4 special-section workspace for introduction drafting.")
    iw.add_argument("--outline", required=True)
    iw.add_argument("--library", required=True)
    iw.add_argument("--outdir", required=True, help="Root output directory, e.g. runs/stage4_sections")
    iw.add_argument("--section", default="1", help="Introduction section code. Default: 1")
    iw.add_argument("--section-title", default="Introduction")
    iw.add_argument("--sheet", default=None)
    iw.add_argument("--topic", default=None)
    iw.add_argument("--writing-language", default="English")
    iw.add_argument("--min-paragraph-refs", type=int, default=5)
    iw.add_argument("--mcp-profile", default="local_or_public")
    iw.add_argument("--target-collection", default=None)

    cw = sub.add_parser("make-stage4-conclusion-workspace", help="Generate a Stage 4 special-section workspace for conclusion/outlook drafting.")
    cw.add_argument("--outline", required=True)
    cw.add_argument("--outdir", required=True, help="Root output directory, e.g. runs/stage4_sections")
    cw.add_argument("--section", default="conclusion", help="Conclusion/outlook section code. Default: conclusion")
    cw.add_argument("--section-title", default="Conclusion and outlook")
    cw.add_argument("--topic", default=None)
    cw.add_argument("--writing-language", default="English")
    cw.add_argument("--min-paragraph-refs", type=int, default=0)
    cw.add_argument("--mcp-profile", default="local_or_public")
    cw.add_argument("--target-collection", default=None)

    sp = sub.add_parser("stage4-progress", help="Refresh progress status for one Stage 4 section workspace.")
    sp.add_argument("--workspace", required=True)

    smp = sub.add_parser("stage4-register-manual-fulltext-pdf", help="Record a manually supplied PDF as attached, pending AI fulltext read.")
    smp.add_argument("--workspace", required=True)
    smp.add_argument("--pdf", required=True)
    smp.add_argument("--request-id", default="")
    smp.add_argument("--ref-or-doi", default="")
    smp.add_argument("--zotero-key", default="")
    smp.add_argument("--title", default="")
    smp.add_argument("--paragraph-id", default="")
    smp.add_argument("--library-ops-plan-id", default="")
    smp.add_argument("--attach-report", default="")

    sms = sub.add_parser("stage4-register-manual-supplement-sync", help="Record a supplemental literature item manually synced into remote Zotero, pending any required fulltext read.")
    sms.add_argument("--workspace", required=True)
    sms.add_argument("--candidate-id", default="")
    sms.add_argument("--doi", default="")
    sms.add_argument("--zotero-key", default="")
    sms.add_argument("--title", default="")
    sms.add_argument("--paragraph-id", default="")
    sms.add_argument("--sync-note", default="")
    sms.add_argument("--human-reviewer", default="human")

    si = sub.add_parser("stage4-index", help="Refresh the Stage 4 all-section progress index.")
    si.add_argument("--outline", required=True)
    si.add_argument("--library", required=True)
    si.add_argument("--classification", required=True)
    si.add_argument("--outdir", required=True)
    si.add_argument("--sheet", default=None)
    si.add_argument("--direct-only", action="store_true")

    op = sub.add_parser("stage4-make-online-pack", help="Create a section-level upload package for an online AI that cannot call MCP.")
    op.add_argument("--workspace", required=True, help="Stage4 section workspace, e.g. runs/stage4_sections/2.1")
    op.add_argument("--phase", default="AB", help="A, B, AB, C0, C, or PARAGRAPH. Recommended default: AB.")
    op.add_argument("--outdir", default=None, help="Optional output directory. Default: <workspace>/07_online_roundtrip")
    op.add_argument("--skip-introduction-prep", action="store_true", help="For introduction workspaces, do not auto-refresh missing Scopus/review-library prep files.")
    op.add_argument("--refresh-introduction-prep", action="store_true", help="For introduction workspaces, force Scopus/review-library prep before packaging.")
    op.add_argument("--introduction-query", default="", help="Optional Scopus query override for introduction prep.")
    op.add_argument("--max-introduction-reviews", type=int, default=80, help="Maximum top-review records to retrieve for introduction prep; capped at 100.")
    op.add_argument("--introduction-body-root", default=None, help="Optional Stage4 body-section root to merge. Default: sibling directory of the introduction workspace.")
    op.add_argument("--skip-conclusion-prep", action="store_true", help="For conclusion/outlook workspaces, do not auto-refresh merged body/exemplar prep files.")
    op.add_argument("--refresh-conclusion-prep", action="store_true", help="For conclusion/outlook workspaces, force merged body/exemplar prep before packaging.")
    op.add_argument("--conclusion-body-root", default=None, help="Optional Stage4 body-section root to merge for conclusion/outlook prep.")
    op.add_argument("--conclusion-exemplar-dir", default=None, help="Optional directory containing .md/.txt conclusion/outlook exemplars to copy in.")

    ip = sub.add_parser("stage4-prepare-introduction", help="Prepare introduction online-pack inputs: merged full library, top-review corpus, exemplar intros, and merged body draft.")
    ip.add_argument("--workspace", required=True)
    ip.add_argument("--query", default="", help="Optional Scopus query override.")
    ip.add_argument("--max-reviews", type=int, default=80)
    ip.add_argument("--body-root", default=None)
    ip.add_argument("--target-collection", default=None)
    ip.add_argument("--no-fetch-exemplar-fulltext", action="store_true")

    iq = sub.add_parser("stage4-queue-introduction-reviews", help="Search introduction top reviews and queue Zotero/library-ops sync plans only.")
    iq.add_argument("--workspace", required=True)
    iq.add_argument("--query", default="", help="Optional AI-generated Scopus query.")
    iq.add_argument("--max-reviews", type=int, default=80)
    iq.add_argument("--target-collection", default=None)

    cp = sub.add_parser("stage4-prepare-conclusion", help="Prepare conclusion/outlook online-pack inputs: merged body draft and exemplar conclusion files.")
    cp.add_argument("--workspace", required=True)
    cp.add_argument("--body-root", default=None)
    cp.add_argument("--exemplar-dir", default=None, help="Optional directory containing .md/.txt exemplar conclusion/outlook sections to copy in.")
    cp.add_argument("--no-prefer-stage5", action="store_true", help="Use Stage4 drafts before Step10 factchecked/polished outputs when merging body sections.")
    cp.add_argument("--no-fetch-exemplar-fulltext", action="store_true")

    cc = sub.add_parser("stage4-collect-conclusion-reviews", help="Collect existing Zotero review candidates for conclusion/outlook exemplars; creates no Zotero ingest plans.")
    cc.add_argument("--workspace", required=True)
    cc.add_argument("--query", default="", help="Optional topic/query hint used to rank existing Zotero review candidates.")
    cc.add_argument("--max-reviews", type=int, default=80)
    cc.add_argument("--collection", default=None)
    cc.add_argument("--index-path", default=None)

    cq = sub.add_parser("stage4-queue-conclusion-reviews", help="Search conclusion/outlook top reviews and queue Zotero/library-ops sync plans only.")
    cq.add_argument("--workspace", required=True)
    cq.add_argument("--query", default="", help="Optional AI-generated Scopus query.")
    cq.add_argument("--max-reviews", type=int, default=80)
    cq.add_argument("--target-collection", default=None)

    cs = sub.add_parser("stage4-select-conclusion-exemplars", help="Record exactly two AI-selected conclusion/outlook exemplar reviews.")
    cs.add_argument("--workspace", required=True)
    cs.add_argument("--selections-json", default="", help="JSON list/object containing selected exemplars by doi/ref_id/title.")
    cs.add_argument("--dois", default="", help="Comma-separated DOI fallback for two selected exemplars.")
    cs.add_argument("--rationale", default="")
    cs.add_argument("--selector", default="AI")

    zl = sub.add_parser("stage4-sync-zotero-library", help="Rebuild Zotero metadata index and export a current Step07/Stage4 library table.")
    zl.add_argument("--out", required=True, help="Output .xlsx or .csv path for the refreshed library table.")
    zl.add_argument("--collection", default="", help="Optional Zotero collection key or name to limit the export.")
    zl.add_argument("--source", default="auto", choices=["auto", "web_api", "local_api"], help="Zotero source used to rebuild the local metadata index.")
    zl.add_argument("--include-untagged", action="store_true", help="Include Zotero items without a bare RExxx tag. Not recommended for Stage4 writing.")
    zl.add_argument("--allow-duplicate-ref-ids", action="store_true", help="Write the table even if multiple Zotero items carry the same bare RExxx tag.")
    zl.add_argument("--index-path", default=None)

    om = sub.add_parser("stage4-merge-online-output", help="Merge an online AI returned zip/folder into a Stage4 section workspace.")
    om.add_argument("--workspace", required=True, help="Stage4 section workspace, e.g. runs/stage4_sections/2.1")
    om.add_argument("--input", required=True, help="Online AI returned .zip file or directory")

    sup = sub.add_parser("supplement-candidates", help="Use Elsevier Scopus/ScienceDirect to find supplemental candidates for a section.")
    sup.add_argument("--query", required=True, help="Scopus/ScienceDirect query for the target section.")
    sup.add_argument("--existing-dois", default=None, help="Optional text/CSV file containing existing DOIs to exclude.")
    sup.add_argument("--max-results", type=int, default=50)
    sup.add_argument("--out", required=True)

    args = parser.parse_args()
    if args.cmd == "list-sections":
        out = build_section_index(args.outline, args.library, args.classification, args.out, sheet=args.sheet, include_indirect=not args.direct_only)
        print(f"Section index written to: {out}")
    elif args.cmd == "make-section-pack":
        if args.section.strip().lower() == "all":
            results = make_all_section_packs(args.outline, args.library, args.classification, args.outdir, sheet=args.sheet, include_indirect=not args.direct_only, max_papers=args.max_papers, batch_size=args.batch_size, min_confidence=args.min_confidence, topic=args.topic)
            print(f"Generated {len(results)} section packs in: {args.outdir}")
            for r in results:
                print(f"- {r.section}: {r.selected_count}/{r.candidate_count} papers -> {r.upload_file}")
        else:
            r = make_section_pack(args.outline, args.library, args.classification, args.outdir, section=args.section, sheet=args.sheet, include_indirect=not args.direct_only, max_papers=args.max_papers, batch_size=args.batch_size, min_confidence=args.min_confidence, topic=args.topic)
            print(f"Section pack written to: {r.section_dir}")
            print(f"Upload file: {r.upload_file}")
            print(f"Expected GPT Pro result: {r.section_dir / 'outputs' / r.expected_result_file}")
            print(f"Selected/candidate/omitted: {r.selected_count}/{r.candidate_count}/{r.omitted_count}")
    elif args.cmd == "merge-section-ai":
        out = merge_section_outputs(args.inputs, args.out)
        print(f"Merged Step 07 AI output: {out}")
    elif args.cmd == "validate-section-ai":
        warnings = validate_section_analysis(args.analysis_table, manifest=args.manifest)
        if warnings:
            print("Validation warnings:")
            for w in warnings:
                print(f"- {w}")
            raise SystemExit(1)
        print("OK")

    elif args.cmd == "make-stage4-workspace":
        common = dict(
            outline_path=args.outline,
            library_path=args.library,
            classification_path=args.classification,
            outdir=args.outdir,
            sheet=args.sheet,
            include_indirect=not args.direct_only,
            max_papers=args.max_papers,
            min_confidence=args.min_confidence,
            topic=args.topic,
            writing_language=args.writing_language,
            min_paragraph_refs=args.min_paragraph_refs,
            mcp_profile=args.mcp_profile,
            target_collection=args.target_collection,
        )
        if args.section.strip().lower() == "all":
            results = make_all_stage4_workspaces(**common)
            print(f"Generated {len(results)} Stage 4 section workspaces in: {args.outdir}")
            for r in results:
                print(f"- {r.section}: {r.selected_count}/{r.candidate_count} seed papers -> {r.master_prompt_file}")
        else:
            r = make_stage4_workspace(section=args.section, **common)
            print(f"Stage 4 workspace written to: {r.section_dir}")
            print(f"AI master prompt: {r.master_prompt_file}")
            print(f"Manifest: {r.manifest_file}")
            print(f"Selected/candidate/omitted: {r.selected_count}/{r.candidate_count}/{r.omitted_count}")

    elif args.cmd == "make-stage4-introduction-workspace":
        r = make_stage4_introduction_workspace(
            args.outline,
            args.library,
            args.outdir,
            section=args.section,
            section_title=args.section_title,
            sheet=args.sheet,
            topic=args.topic,
            writing_language=args.writing_language,
            min_paragraph_refs=args.min_paragraph_refs,
            mcp_profile=args.mcp_profile,
            target_collection=args.target_collection,
        )
        print(f"Stage 4 introduction workspace written to: {r.section_dir}")
        print(f"AI master prompt: {r.master_prompt_file}")
        print(f"Manifest: {r.manifest_file}")
        print("Next: run stage4-prepare-introduction or stage4-make-online-pack, which auto-prepares if needed.")

    elif args.cmd == "make-stage4-conclusion-workspace":
        r = make_stage4_conclusion_workspace(
            args.outline,
            args.outdir,
            section=args.section,
            section_title=args.section_title,
            topic=args.topic,
            writing_language=args.writing_language,
            min_paragraph_refs=args.min_paragraph_refs,
            mcp_profile=args.mcp_profile,
            target_collection=args.target_collection,
        )
        print(f"Stage 4 conclusion/outlook workspace written to: {r.section_dir}")
        print(f"AI master prompt: {r.master_prompt_file}")
        print(f"Manifest: {r.manifest_file}")
        print("Next: run stage4-prepare-conclusion or stage4-make-online-pack, which auto-prepares if needed.")

    elif args.cmd == "stage4-progress":
        progress = refresh_stage4_progress(args.workspace)
        print(f"Stage 4 progress: {progress.get('overall_status')}")
        for name, status in (progress.get("outputs") or {}).items():
            print(f"- {name}: {status}")
        queues = progress.get("queues") or {}
        if queues:
            print(f"Queue: {queues.get('attention_text')}")
            pending = queues.get("pending_work") or {}
            for name, count in pending.items():
                print(f"- {name}: {count}")

    elif args.cmd == "stage4-register-manual-fulltext-pdf":
        payload = register_stage4_manual_fulltext_pdf(
            args.workspace,
            pdf_path=args.pdf,
            request_id=args.request_id,
            ref_or_doi=args.ref_or_doi,
            zotero_key=args.zotero_key,
            title=args.title,
            paragraph_id=args.paragraph_id,
            library_ops_plan_id=args.library_ops_plan_id,
            attach_report=args.attach_report,
        )
        print(f"Manual PDF registered: {payload.get('request_id')}")
        closure = (payload.get("progress") or {}).get("evidence_closure") or {}
        if closure:
            print(f"Evidence closure: {closure.get('status')} · pending {closure.get('evidence_pending_total')}")

    elif args.cmd == "stage4-register-manual-supplement-sync":
        payload = register_stage4_manual_supplement_sync(
            args.workspace,
            candidate_id=args.candidate_id,
            doi=args.doi,
            zotero_key=args.zotero_key,
            title=args.title,
            paragraph_id=args.paragraph_id,
            sync_note=args.sync_note,
            human_reviewer=args.human_reviewer,
        )
        print(f"Manual supplemental literature sync registered: {payload.get('candidate_id')}")
        closure = (payload.get("progress") or {}).get("evidence_closure") or {}
        if closure:
            print(f"Evidence closure: {closure.get('status')} · pending {closure.get('evidence_pending_total')}")

    elif args.cmd == "stage4-index":
        out = build_stage4_index(args.outline, args.library, args.classification, args.outdir, sheet=args.sheet, include_indirect=not args.direct_only)
        print(f"Stage 4 section index written to: {out}")

    elif args.cmd == "stage4-make-online-pack":
        prep_flag = False if args.skip_introduction_prep else (True if args.refresh_introduction_prep else None)
        conclusion_prep_flag = False if args.skip_conclusion_prep else (True if args.refresh_conclusion_prep else None)
        result = make_stage4_online_input_pack(
            args.workspace,
            phase=args.phase,
            outdir=args.outdir,
            prepare_introduction=prep_flag,
            introduction_query=args.introduction_query,
            max_introduction_reviews=args.max_introduction_reviews,
            introduction_body_root=args.introduction_body_root,
            prepare_conclusion=conclusion_prep_flag,
            conclusion_body_root=args.conclusion_body_root,
            conclusion_exemplar_dir=args.conclusion_exemplar_dir,
        )
        print(f"Online AI input pack written to: {result.zip_file}")
        print(f"Unzipped pack dir: {result.pack_dir}")
        print(f"Prompt: {result.prompt_file}")
        print(f"Output template: {result.output_template_dir}")

    elif args.cmd == "stage4-prepare-introduction":
        result = prepare_stage4_introduction_inputs(
            args.workspace,
            scopus_query=args.query,
            max_reviews=args.max_reviews,
            body_root=args.body_root,
            target_collection=args.target_collection,
            fetch_exemplar_fulltext=not args.no_fetch_exemplar_fulltext,
        )
        print(f"Introduction prep complete: {result.review_count} review records")
        print(f"Combined library: {result.combined_library_csv}")
        print(f"Combined library index: {result.combined_library_md}")
        for p in result.combined_library_context_files:
            print(f"Combined library context: {p}")
        print(f"Review-only library: {result.review_library_csv}")
        print(f"Merged body: {result.merged_body_file}")
        for p in result.exemplar_files:
            print(f"Exemplar introduction: {p}")
        print(f"Library-ops plans queued: {len(result.library_ops_plan_ids)}")
        print(f"Summary: {result.summary_file}")

    elif args.cmd == "stage4-queue-introduction-reviews":
        result = queue_stage4_introduction_reviews(
            args.workspace,
            scopus_query=args.query,
            max_reviews=args.max_reviews,
            target_collection=args.target_collection,
        )
        print(f"Introduction review queue complete: {result.review_count} review records")
        print(f"Review-only library: {result.review_library_csv}")
        print(f"Library-ops plans queued for watcher: {len(result.library_ops_plan_ids)}")
        for plan_id in result.library_ops_plan_ids:
            print(f"- plan: {plan_id}")
        print(f"Summary: {result.summary_file}")

    elif args.cmd == "stage4-prepare-conclusion":
        result = prepare_stage4_conclusion_inputs(
            args.workspace,
            body_root=args.body_root,
            exemplar_dir=args.exemplar_dir,
            prefer_stage5=not args.no_prefer_stage5,
            fetch_exemplar_fulltext=not args.no_fetch_exemplar_fulltext,
        )
        print(f"Conclusion/outlook prep complete: {result.body_section_count} body sections")
        print(f"Merged body: {result.merged_body_file}")
        print(f"Body source index: {result.body_source_index_csv}")
        print(f"Exemplar files: {len(result.exemplar_files)}")
        for p in result.exemplar_files:
            print(f"Exemplar conclusion/outlook: {p}")
        print(f"Summary: {result.summary_file}")

    elif args.cmd == "stage4-collect-conclusion-reviews":
        result = collect_stage4_conclusion_review_candidates(
            args.workspace,
            zotero_query=args.query,
            max_reviews=args.max_reviews,
            collection=args.collection,
            index_path=args.index_path,
        )
        print(f"Existing Zotero conclusion/outlook review candidates: {result.review_count}")
        print(f"Review library: {result.review_library_csv}")
        print("Library-ops plans queued for watcher: 0")
        print(f"Summary: {result.summary_file}")

    elif args.cmd == "stage4-queue-conclusion-reviews":
        result = queue_stage4_conclusion_reviews(
            args.workspace,
            scopus_query=args.query,
            max_reviews=args.max_reviews,
            target_collection=args.target_collection,
        )
        print(f"Conclusion/outlook review queue complete: {result.review_count} review records")
        print(f"Review-only library: {result.review_library_csv}")
        print(f"Library-ops plans queued for watcher: {len(result.library_ops_plan_ids)}")
        for plan_id in result.library_ops_plan_ids:
            print(f"- plan: {plan_id}")
        print(f"Summary: {result.summary_file}")

    elif args.cmd == "stage4-select-conclusion-exemplars":
        result = select_stage4_conclusion_exemplars(
            args.workspace,
            selections_json=args.selections_json,
            dois_csv=args.dois,
            rationale=args.rationale,
            selector=args.selector,
        )
        print(f"Conclusion/outlook exemplar selection complete: {result.selected_count} selected")
        print(f"Selection file: {result.selection_file}")
        for row in result.selected_rows:
            print(f"- {row.get('ref_id', '')} {row.get('doi', '')} {row.get('title', '')}")

    elif args.cmd == "stage4-sync-zotero-library":
        result = export_zotero_library_table(
            args.out,
            collection=args.collection,
            source=args.source,
            require_re_tag=not args.include_untagged,
            fail_on_duplicate_ref_ids=not args.allow_duplicate_ref_ids,
            index_path=args.index_path,
        )
        print(f"Zotero library table exported: {result.output_file}")
        print(f"Rows: {result.row_count}")
        print(f"Skipped without RE tag: {result.skipped_without_re_tag}")
        print(f"Report: {result.report_file}")
        if result.index_status:
            print(f"Index source: {result.index_status.get('source')} · indexed items: {result.index_status.get('indexed_items')}")

    elif args.cmd == "stage4-merge-online-output":
        result = merge_stage4_online_output(args.workspace, args.input)
        print(f"Merged online output from: {result.source}")
        print(f"Extracted copy: {result.extract_dir}")
        print(f"Outputs copied: {len(result.copied_outputs)}")
        for rel in result.copied_outputs:
            print(f"- output: {rel}")
        print(f"Paragraphs copied: {len(result.copied_paragraphs)}")
        for rel in result.copied_paragraphs:
            print(f"- paragraph: {rel}")
        print(f"Audit CSVs merged: {len(result.merged_audit_files)}")
        for rel in result.merged_audit_files:
            print(f"- audit: {rel}")
        print(f"TODO files appended: {len(result.appended_todo_files)}")
        print(f"Stage 4 progress: {result.progress.get('overall_status')}")
        queues = result.progress.get("queues") or {}
        if queues:
            print(f"Queue: {queues.get('attention_text')}")

    elif args.cmd == "supplement-candidates":
        existing = _load_existing_dois(args.existing_dois) if args.existing_dois else []
        client = ElsevierClient()
        res = client.supplement_candidates(args.query, existing_dois=existing, max_results=args.max_results)
        out = write_json(res, args.out)
        print(f"Supplemental candidates written to: {out}")
        print(f"Candidate count: {res.get('candidate_count')}")


def _load_existing_dois(path):
    import re
    from pathlib import Path
    text = Path(path).read_text(encoding="utf-8", errors="ignore")
    return sorted(set(x.group(0).strip().rstrip(".;,") for x in re.finditer(r"10\.\d{4,9}/[-._;()/:A-Z0-9]+", text, flags=re.I)))


if __name__ == "__main__":
    main()
