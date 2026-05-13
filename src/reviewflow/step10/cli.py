from __future__ import annotations

import argparse
import sys
from pathlib import Path

from reviewflow.zotero.local_api import test_local_api, write_status_report
from reviewflow.zotero.update_plan import make_update_plan
from reviewflow.zotero.local_sync import make_local_write_bundle
from reviewflow.stage5.cli import add_stage5_subparsers, handle_stage5_args

from .merge_validate import merge_ai_outputs, validate_ai_table
from .promptpack import make_promptpack
from .zotero_sync import sync_zotero


def _default_plan_paths(out: str | None, ai_table: str) -> tuple[str, str, str]:
    if out:
        out_path = Path(out)
        json_path = out_path if out_path.suffix.lower() == ".json" else out_path.with_suffix(".json")
    else:
        json_path = Path(ai_table).with_name("step06_zotero_update_plan.json")
    return (
        str(json_path),
        str(json_path.with_name(json_path.stem + "_preview.html")),
        str(json_path.with_name(json_path.stem + "_report.csv")),
    )


def main() -> None:
    parser = argparse.ArgumentParser(prog=Path(sys.argv[0]).name)
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("make-promptpack", help="Generate GPT Pro classification promptpack from outline + literature library.")
    p.add_argument("--outline", required=True)
    p.add_argument("--library", required=True)
    p.add_argument("--outdir", required=True)
    p.add_argument("--sheet", default=None)
    p.add_argument("--batch-size", type=int, default=50)
    p.add_argument("--topic", default=None)
    p.add_argument("--single-upload", action="store_true", default=True, help="Generate one self-contained upload file for GPT Pro. Default: on.")
    p.add_argument("--no-fallback-batches", action="store_true", help="Do not generate old batch prompts.")

    m = sub.add_parser("merge-ai", help="Merge GPT Pro batch CSV/Markdown outputs into one CSV.")
    m.add_argument("--inputs", nargs="+", required=True)
    m.add_argument("--out", required=True)

    v = sub.add_parser("validate-ai", help="Validate GPT Pro classification table.")
    v.add_argument("--ai-table", required=True)
    v.add_argument("--outline", default=None)
    v.add_argument("--manifest", default=None, help="Optional step06_manifest.json for completeness checks.")

    lp = sub.add_parser("test-local-zotero", help="Test Zotero 7 local HTTP API connection. Read-only.")
    lp.add_argument("--base-url", default="http://localhost:23119/api")
    lp.add_argument("--out", default="runs/zotero_local_api_status.json")
    lp.add_argument("--limit", type=int, default=5)

    plan = sub.add_parser("make-zotero-plan", help="Generate zotero_update_plan.json for the local Zotero 7 connector plugin.")
    plan.add_argument("--ai-table", required=True)
    plan.add_argument("--config", default=None)
    plan.add_argument("--out-json", required=True)
    plan.add_argument("--out-preview", default=None)
    plan.add_argument("--out-report", default=None)

    s = sub.add_parser("sync-zotero", help="Prepare or sync GPT Pro classification table back to Zotero.")
    s.add_argument("--ai-table", required=True)
    s.add_argument("--config", default=None)
    s.add_argument("--out", default=None)
    s.add_argument("--dry-run", action="store_true")
    s.add_argument("--mode", choices=["local-api", "plugin-backup", "web-api"], default="local-api", help="local-api: generate local-first bundle (plan + JS apply script + preview + local status); plugin-backup: generate JSON for Zotero plugin; web-api: write via Zotero Web API.")
    s.add_argument("--local-api-base-url", default="http://localhost:23119/api")
    s.add_argument("--skip-success-report", default="", help="Existing Web API sync report CSV. Rows already marked synced are skipped; error/missing rows still run.")

    add_stage5_subparsers(sub)

    args = parser.parse_args()
    if handle_stage5_args(args):
        return
    if args.cmd == "make-promptpack":
        out = make_promptpack(args.outline, args.library, args.outdir, sheet=args.sheet, batch_size=args.batch_size, topic=args.topic, single_upload=args.single_upload, fallback_batches=not args.no_fallback_batches)
        print(f"Promptpack written to: {out}")
    elif args.cmd == "merge-ai":
        out = merge_ai_outputs(args.inputs, args.out)
        print(f"Merged AI output: {out}")
    elif args.cmd == "validate-ai":
        warnings = validate_ai_table(args.ai_table, outline=args.outline, manifest=args.manifest)
        if warnings:
            print("Validation warnings:")
            for w in warnings:
                print(f"- {w}")
            raise SystemExit(1)
        print("OK")
    elif args.cmd == "test-local-zotero":
        status = test_local_api(args.base_url, limit=args.limit)
        out = write_status_report(status, args.out)
        print(status.message)
        if status.sample_titles:
            print("Sample items:")
            for title in status.sample_titles:
                print(f"- {title}")
        print(f"Status report written to: {out}")
        if not status.ok:
            raise SystemExit(1)
    elif args.cmd == "make-zotero-plan":
        out = make_update_plan(args.ai_table, args.out_json, config_path=args.config, out_preview=args.out_preview, out_report=args.out_report)
        print(f"Zotero local-plugin update plan written to: {out}")
    elif args.cmd == "sync-zotero":
        if args.mode == "local-api":
            out_json, out_preview, out_report = _default_plan_paths(args.out, args.ai_table)
            bundle = make_local_write_bundle(
                args.ai_table,
                config_path=args.config,
                out_json=out_json,
                out_preview=out_preview,
                out_report=out_report,
                local_api_base_url=args.local_api_base_url,
            )
            print("Local-first mode: Python did not write directly through zotero.org.")
            print(f"Update plan: {bundle['update_plan_json']}")
            print(f"Preview HTML: {bundle['preview_html']}")
            print(f"CSV report: {bundle['report_csv']}")
            print(f"Local apply JS: {bundle['local_apply_js']}")
            print(f"Run instructions: {bundle['local_apply_instructions']}")
            print(f"Local API status: {bundle['local_api_status_json']}")
            print("Next step: open Zotero 7 → Tools → Developer → Run JavaScript, and run the generated *_local_apply.js file.")
        elif args.mode == "plugin-backup":
            out_json, out_preview, out_report = _default_plan_paths(args.out, args.ai_table)
            out = make_update_plan(args.ai_table, out_json, config_path=args.config, out_preview=out_preview, out_report=out_report)
            print("Plugin-backup mode: generated JSON plan for ReviewFlow Zotero Connector.")
            print(f"Update plan: {out}")
            print(f"Preview HTML: {out_preview}")
            print(f"CSV report: {out_report}")
        else:
            out = sync_zotero(
                args.ai_table,
                args.config,
                args.out or "sync_report.csv",
                dry_run=args.dry_run,
                skip_success_report=args.skip_success_report or None,
            )
            print(f"Web API sync report written to: {out}")
            try:
                import pandas as pd

                df = pd.read_csv(out)
                if "status" in df.columns:
                    counts = df["status"].fillna("").astype(str).value_counts().to_dict()
                    summary = ", ".join(f"{key}={counts[key]}" for key in sorted(counts) if key)
                    if summary:
                        print(f"Summary: {summary}")
            except Exception as exc:
                print(f"Summary unavailable: {exc}")


if __name__ == "__main__":
    main()
