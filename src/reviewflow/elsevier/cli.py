from __future__ import annotations

import argparse
import csv
import os
from pathlib import Path

from .client import ElsevierApiError, ElsevierClient, ElsevierConfigError, write_json


def _write_csv(entries: list[dict], out: str | Path) -> Path:
    path = Path(out)
    path.parent.mkdir(parents=True, exist_ok=True)
    cols = ["source", "title", "authors", "year", "date", "publication", "doi", "eid", "scopus_id", "pii", "citedby_count", "document_type", "openaccess"]
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=cols)
        writer.writeheader()
        for e in entries:
            writer.writerow({c: e.get(c, "") for c in cols})
    return path


def main() -> None:
    parser = argparse.ArgumentParser(prog="reviewflow-elsevier")
    sub = parser.add_subparsers(dest="cmd", required=True)

    t = sub.add_parser("check-config", help="Check whether Elsevier environment variables are available.")

    s = sub.add_parser("scopus-search", help="Run a Scopus Search API query and save normalized results.")
    s.add_argument("--query", required=True)
    s.add_argument("--count", type=int, default=25)
    s.add_argument("--start", type=int, default=0)
    s.add_argument("--out", required=True)
    s.add_argument("--raw-json", default=None)

    a = sub.add_parser("scopus-abstract", help="Fetch Scopus abstract metadata by DOI/EID/Scopus ID.")
    a.add_argument("--id", required=True)
    a.add_argument("--type", default="doi", choices=["doi", "eid", "scopus_id", "pubmed_id", "pii"])
    a.add_argument("--out", required=True)

    sd = sub.add_parser("sciencedirect-search", help="Run a ScienceDirect Search API query and save normalized results.")
    sd.add_argument("--query", required=True)
    sd.add_argument("--count", type=int, default=25)
    sd.add_argument("--start", type=int, default=0)
    sd.add_argument("--out", required=True)
    sd.add_argument("--raw-json", default=None)

    ft = sub.add_parser("sciencedirect-fulltext", help="Fetch ScienceDirect full text by DOI or PII, subject to entitlements.")
    ft.add_argument("--doi", default=None)
    ft.add_argument("--pii", default=None)
    ft.add_argument("--out", required=True)
    ft.add_argument("--max-chars", type=int, default=120000)

    sup = sub.add_parser("supplement-candidates", help="Find supplemental candidates from Scopus and ScienceDirect, excluding existing DOIs.")
    sup.add_argument("--query", required=True)
    sup.add_argument("--existing-dois", default=None, help="Text/CSV file containing one DOI per line or in DOI column.")
    sup.add_argument("--max-results", type=int, default=50)
    sup.add_argument("--out", required=True)

    args = parser.parse_args()
    try:
        client = ElsevierClient()
        if args.cmd == "check-config":
            cfg = client.config
            print("OK")
            print(f"ELSEVIER_API_KEY: {'set' if cfg.api_key else 'missing'}")
            print(f"ELSEVIER_INSTTOKEN: {'set' if cfg.insttoken else 'not set'}")
            print(f"ELSEVIER_API_BASE: {cfg.api_base}")
        elif args.cmd == "scopus-search":
            res = client.scopus_search(args.query, count=args.count, start=args.start)
            out = _write_csv(res["entries"], args.out)
            if args.raw_json:
                write_json(res, args.raw_json)
            print(f"Wrote {len(res['entries'])} Scopus rows to {out}")
        elif args.cmd == "scopus-abstract":
            res = client.scopus_abstract(args.id, identifier_type=args.type)
            out = write_json(res, args.out)
            print(f"Wrote Scopus abstract metadata to {out}")
        elif args.cmd == "sciencedirect-search":
            res = client.sciencedirect_search(args.query, count=args.count, start=args.start)
            out = _write_csv(res["entries"], args.out)
            if args.raw_json:
                write_json(res, args.raw_json)
            print(f"Wrote {len(res['entries'])} ScienceDirect rows to {out}")
        elif args.cmd == "sciencedirect-fulltext":
            if not args.doi and not args.pii:
                raise SystemExit("Provide --doi or --pii")
            res = client.article_by_doi(args.doi, max_chars=args.max_chars) if args.doi else client.article_by_pii(args.pii, max_chars=args.max_chars)
            out = write_json(res, args.out)
            print(f"Wrote full-text response to {out}; raw text length={res['raw_text_length']}")
        elif args.cmd == "supplement-candidates":
            existing = _load_existing_dois(args.existing_dois) if args.existing_dois else []
            res = client.supplement_candidates(args.query, existing_dois=existing, max_results=args.max_results)
            out = write_json(res, args.out)
            print(f"Wrote {res['candidate_count']} supplemental candidate records to {out}")
    except ElsevierConfigError as exc:
        raise SystemExit(str(exc)) from exc
    except ElsevierApiError as exc:
        raise SystemExit(str(exc)) from exc


def _load_existing_dois(path: str | Path) -> list[str]:
    p = Path(path)
    text = p.read_text(encoding="utf-8", errors="ignore")
    # Works for one DOI per line and for most CSV/Excel-exported text snippets.
    pattern = re_doi()
    return sorted(set(m.group(0).strip().rstrip(".;,") for m in pattern.finditer(text)))


def re_doi():
    import re
    return re.compile(r"10\.\d{4,9}/[-._;()/:A-Z0-9]+", re.IGNORECASE)


if __name__ == "__main__":
    main()
