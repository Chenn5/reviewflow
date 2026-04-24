from __future__ import annotations

import argparse
import json
from pathlib import Path

from reviewflow.fulltext import resolve_fulltext
from reviewflow.library_ops.executor import execute_plan, execute_pending
from reviewflow.library_ops.queue import create_plan, list_plans, load_plan


def main() -> None:
    parser = argparse.ArgumentParser(prog='reviewflow-library-ops', description='ReviewFlow local library ops queue: DOI fulltext resolution, proposal queue, and Zotero local apply bundles.')
    sub = parser.add_subparsers(dest='cmd', required=True)

    p = sub.add_parser('resolve-doi', help='Resolve DOI fulltext routes and candidates.')
    p.add_argument('--doi', required=True)
    p.add_argument('--title', default='')
    p.add_argument('--publisher-hint', default='')
    p.add_argument('--out', default='')

    p2 = sub.add_parser('propose-ingest', help='Create an ingest_candidate plan.')
    p2.add_argument('--title', required=True)
    p2.add_argument('--doi', default='')
    p2.add_argument('--metadata-json', default='{}')
    p2.add_argument('--target-collection', default='')
    p2.add_argument('--target-tags', default='')
    p2.add_argument('--queue-root', default='runs/library_ops_queue')

    p3 = sub.add_parser('propose-fulltext', help='Create a fulltext_fetch plan.')
    p3.add_argument('--item-key', default='')
    p3.add_argument('--doi', required=True)
    p3.add_argument('--title', default='')
    p3.add_argument('--publisher-hint', default='')
    p3.add_argument('--target-collection', default='')
    p3.add_argument('--target-tags', default='')
    p3.add_argument('--queue-root', default='runs/library_ops_queue')

    p4 = sub.add_parser('propose-tag', help='Create a tag_update plan.')
    p4.add_argument('--item-key', required=True)
    p4.add_argument('--add-tags', default='')
    p4.add_argument('--target-collection', default='')
    p4.add_argument('--note', default='')
    p4.add_argument('--queue-root', default='runs/library_ops_queue')

    p5 = sub.add_parser('list', help='List queued plan files.')
    p5.add_argument('--queue-root', default='runs/library_ops_queue')
    p5.add_argument('--plan-type', default='')

    p6 = sub.add_parser('show', help='Show one plan JSON.')
    p6.add_argument('--plan', required=True)

    p7 = sub.add_parser('execute', help='Execute one local plan: resolve/download and generate local Zotero apply bundle.')
    p7.add_argument('--plan', required=True)
    p7.add_argument('--queue-root', default='runs/library_ops_queue')
    p7.add_argument('--browser-profile-dir', default='')
    p7.add_argument('--prefer-browser', action='store_true')
    p7.add_argument('--dry-run-js', action='store_true')
    p7.add_argument('--auto-apply-zotero', action='store_true', help='On macOS, automatically inject the generated JS bundle into Zotero 7.')

    p8 = sub.add_parser('execute-pending', help='Execute pending plans in bulk.')
    p8.add_argument('--queue-root', default='runs/library_ops_queue')
    p8.add_argument('--plan-type', default='')
    p8.add_argument('--limit', type=int, default=10)
    p8.add_argument('--browser-profile-dir', default='')
    p8.add_argument('--prefer-browser', action='store_true')
    p8.add_argument('--auto-apply-zotero', action='store_true', help='On macOS, automatically inject generated JS bundles into Zotero 7.')

    args = parser.parse_args()

    if args.cmd == 'resolve-doi':
        payload = resolve_fulltext(args.doi, title=args.title, publisher_hint=args.publisher_hint)
        if args.out:
            out_path = Path(args.out)
            out_path.parent.mkdir(parents=True, exist_ok=True)
            out_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding='utf-8')
            print(f'Wrote: {args.out}')
        else:
            print(json.dumps(payload, ensure_ascii=False, indent=2))
    elif args.cmd == 'propose-ingest':
        try:
            metadata = json.loads(args.metadata_json or '{}') if args.metadata_json else {}
        except json.JSONDecodeError:
            metadata = {'raw_metadata': args.metadata_json}
        path = create_plan('ingest_candidate', {
            'title': args.title,
            'doi': args.doi,
            'metadata': metadata,
            'target_collection': args.target_collection,
            'target_tags': [x.strip() for x in args.target_tags.split(',') if x.strip()],
        }, root=args.queue_root, source='cli', profile='local')
        print(f'Created plan: {path}')
    elif args.cmd == 'propose-fulltext':
        path = create_plan('fulltext_fetch', {
            'item_key': args.item_key,
            'doi': args.doi,
            'title': args.title,
            'publisher_hint': args.publisher_hint,
            'target_collection': args.target_collection,
            'target_tags': [x.strip() for x in args.target_tags.split(',') if x.strip()],
        }, root=args.queue_root, source='cli', profile='local')
        print(f'Created plan: {path}')
    elif args.cmd == 'propose-tag':
        path = create_plan('tag_update', {
            'item_key': args.item_key,
            'add_tags': [x.strip() for x in args.add_tags.split(',') if x.strip()],
            'target_collection': args.target_collection,
            'note': args.note,
        }, root=args.queue_root, source='cli', profile='local')
        print(f'Created plan: {path}')
    elif args.cmd == 'list':
        for p in list_plans(root=args.queue_root, plan_type=args.plan_type or None):
            print(p)
    elif args.cmd == 'show':
        print(json.dumps(load_plan(args.plan), ensure_ascii=False, indent=2))
    elif args.cmd == 'execute':
        artifacts = execute_plan(args.plan, root=args.queue_root, browser_profile_dir=args.browser_profile_dir or None, prefer_browser=args.prefer_browser, dry_run_js=args.dry_run_js, auto_apply_zotero=args.auto_apply_zotero)
        print(f'Execution dir: {artifacts.execution_dir}')
        print(f'Report: {artifacts.report_json}')
        if artifacts.downloaded_file:
            print(f'Downloaded file: {artifacts.downloaded_file}')
        if artifacts.bundle_json:
            print(f'Bundle JSON: {artifacts.bundle_json}')
        if artifacts.apply_js:
            print(f'Apply JS: {artifacts.apply_js}')
        if artifacts.apply_instructions:
            print(f'Instructions: {artifacts.apply_instructions}')
        if artifacts.auto_apply_ok is not None:
            print(f'Auto apply: {artifacts.auto_apply_ok} - {artifacts.auto_apply_message}')
    elif args.cmd == 'execute-pending':
        results = execute_pending(root=args.queue_root, plan_type=args.plan_type or None, limit=args.limit, browser_profile_dir=args.browser_profile_dir or None, prefer_browser=args.prefer_browser, auto_apply_zotero=args.auto_apply_zotero)
        print(f'Executed {len(results)} plan(s).')
        for art in results:
            print(f'- {art.execution_dir}')


if __name__ == '__main__':
    main()
