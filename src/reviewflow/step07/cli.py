from __future__ import annotations

import argparse

from .merge_validate import merge_section_outputs, validate_section_analysis
from .section_pack import build_section_index, make_all_section_packs, make_section_pack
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
