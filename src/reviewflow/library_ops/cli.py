from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
from urllib.parse import urlsplit

from reviewflow.fulltext import resolve_fulltext
from reviewflow.fulltext.browser_downloader import (
    BrowserFulltextDownloader,
    browser_cdp_status,
    browser_session_enabled,
    browser_session_open_doi,
    browser_session_open_logins,
    browser_session_status,
    default_browser_cdp_port,
    default_browser_cdp_url,
    download_from_attached_browser,
    ensure_browser_session,
    open_debug_browser,
    open_publisher_login,
)
from reviewflow.library_ops.executor import attach_manual_pdf_to_zotero, apply_existing_execution, consume_pending_once, execute_plan, execute_pending, watch_pending
from reviewflow.library_ops.queue import create_plan, list_plans, load_plan


def _env_target_collection() -> str:
    return os.environ.get("REVIEWFLOW_TARGET_COLLECTION") or os.environ.get("REVIEWFLOW_ZOTERO_COLLECTION") or ""


def _refresh_stage4_for_consumer_results(results) -> None:
    """Refresh Stage4 workspaces affected by completed watcher plans.

    Stage4 plans embed `stage4.workspace` in their payload. When the watcher or
    consume-pending finishes a plan, refreshing the workspace reconciles
    supplement/fulltext/writeback registers and closes the canonical evidence
    TODO table without waiting for a separate manual refresh.
    """
    workspaces: set[str] = set()
    for res in results:
        for path in [getattr(res, "archived_plan", None), getattr(res, "plan_path", None)]:
            if not path:
                continue
            try:
                payload = json.loads(Path(path).read_text(encoding="utf-8"))
            except Exception:
                continue
            stage4 = payload.get("stage4") if isinstance(payload, dict) else None
            if isinstance(stage4, dict) and stage4.get("workspace"):
                workspaces.add(str(stage4.get("workspace")))
    for workspace in sorted(workspaces):
        try:
            from reviewflow.step07.stage4_workspace import refresh_stage4_progress
            progress = refresh_stage4_progress(workspace)
            closure = progress.get("evidence_closure") or {}
            print(f"  refreshed Stage4: {workspace} · {closure.get('status', 'unknown')} · pending {closure.get('evidence_pending_total', '?')}")
        except Exception as exc:
            print(f"  Stage4 refresh skipped for {workspace}: {type(exc).__name__}: {exc}")


def _print_consumer_results(results) -> None:
    print(f"Handled {len(results)} plan(s).")
    for res in results:
        suffix = f" - {res.message}" if res.message else ""
        archive = f" -> {res.archived_plan}" if res.archived_plan else ""
        print(f"- {res.status}: {res.plan_id}{archive}{suffix}")
    _refresh_stage4_for_consumer_results(results)


def _browser_timeout_default() -> int:
    try:
        return int(os.environ.get("REVIEWFLOW_BROWSER_DOWNLOAD_TIMEOUT_MS", "120000"))
    except ValueError:
        return 120000


def _browser_cdp_port_default() -> int:
    return default_browser_cdp_port()


def _browser_cdp_url_default() -> str:
    return default_browser_cdp_url()


def _session_cdp_url(explicit: str = "", use_session: bool = False) -> str | None:
    if explicit:
        return explicit
    if use_session or browser_session_enabled():
        return _browser_cdp_url_default()
    return None


def _parse_publishers(value: str) -> list[str]:
    return [x.strip() for x in (value or "").split(",") if x.strip()]


def _port_from_cdp_url(url: str) -> int:
    try:
        return int(urlsplit(url or "").port or _browser_cdp_port_default())
    except Exception:
        return _browser_cdp_port_default()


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
    p2.add_argument('--publisher-hint', default='')
    p2.add_argument('--landing-url', default='')
    p2.add_argument('--candidate-url', action='append', default=[])
    p2.add_argument('--metadata-json', default='{}')
    p2.add_argument('--target-collection', default='')
    p2.add_argument('--target-tags', default='')
    p2.add_argument('--no-browser-fallback', action='store_true')
    p2.add_argument('--queue-root', default='runs/library_ops_queue')

    p3 = sub.add_parser('propose-fulltext', help='Create a fulltext_fetch plan.')
    p3.add_argument('--item-key', default='')
    p3.add_argument('--doi', required=True)
    p3.add_argument('--title', default='')
    p3.add_argument('--publisher-hint', default='')
    p3.add_argument('--landing-url', default='')
    p3.add_argument('--candidate-url', action='append', default=[])
    p3.add_argument('--target-collection', default='')
    p3.add_argument('--target-tags', default='')
    p3.add_argument('--no-browser-fallback', action='store_true')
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
    p7.add_argument('--browser-channel', default=os.environ.get('REVIEWFLOW_BROWSER_CHANNEL', ''))
    p7.add_argument('--browser-timeout-ms', type=int, default=_browser_timeout_default())
    p7.add_argument('--no-interactive-login', action='store_true')
    p7.add_argument('--headless-browser', action='store_true')
    p7.add_argument('--prefer-browser', action='store_true')
    p7.add_argument('--browser-cdp-url', default='', help='Attach to an already-open debug browser, e.g. http://127.0.0.1:9224.')
    p7.add_argument('--use-browser-session', action='store_true', help='Use the configured ReviewFlow browser session CDP URL.')
    p7.add_argument('--dry-run-js', action='store_true')
    p7.add_argument('--auto-apply-zotero', action='store_true', help='Apply the generated bundle through the ReviewFlow Zotero Connector bridge.')

    p8 = sub.add_parser('execute-pending', help='Execute pending plans in bulk.')
    p8.add_argument('--queue-root', default='runs/library_ops_queue')
    p8.add_argument('--plan-type', default='')
    p8.add_argument('--limit', type=int, default=10)
    p8.add_argument('--browser-profile-dir', default='')
    p8.add_argument('--browser-channel', default=os.environ.get('REVIEWFLOW_BROWSER_CHANNEL', ''))
    p8.add_argument('--browser-timeout-ms', type=int, default=_browser_timeout_default())
    p8.add_argument('--no-interactive-login', action='store_true')
    p8.add_argument('--headless-browser', action='store_true')
    p8.add_argument('--prefer-browser', action='store_true')
    p8.add_argument('--browser-cdp-url', default='', help='Attach to an already-open debug browser, e.g. http://127.0.0.1:9224.')
    p8.add_argument('--use-browser-session', action='store_true', help='Use the configured ReviewFlow browser session CDP URL.')
    p8.add_argument('--auto-apply-zotero', action='store_true', help='Apply generated bundles through the ReviewFlow Zotero Connector bridge.')

    p9 = sub.add_parser('consume-pending', help='Claim pending plans once, execute them, and archive processed/failed plans.')
    p9.add_argument('--queue-root', default='runs/library_ops_queue')
    p9.add_argument('--plan-type', default='')
    p9.add_argument('--limit', type=int, default=10)
    p9.add_argument('--browser-profile-dir', default='')
    p9.add_argument('--browser-channel', default=os.environ.get('REVIEWFLOW_BROWSER_CHANNEL', ''))
    p9.add_argument('--browser-timeout-ms', type=int, default=_browser_timeout_default())
    p9.add_argument('--no-interactive-login', action='store_true')
    p9.add_argument('--headless-browser', action='store_true')
    p9.add_argument('--prefer-browser', action='store_true')
    p9.add_argument('--browser-cdp-url', default='', help='Attach to an already-open debug browser, e.g. http://127.0.0.1:9224.')
    p9.add_argument('--use-browser-session', action='store_true', help='Use the configured ReviewFlow browser session CDP URL.')
    p9.add_argument('--auto-apply-zotero', action='store_true', help='Apply generated bundles through the ReviewFlow Zotero Connector bridge.')
    p9.add_argument('--dry-run-js', action='store_true')
    p9.add_argument('--allow-browser-fallback', action='store_true', help='Allow automatic browser/institutional-login fallback. Disabled by default for unattended consumers.')
    p9.add_argument('--require-target-collection', default=_env_target_collection(), help='Require this exact target collection before auto execution. Defaults to REVIEWFLOW_TARGET_COLLECTION/REVIEWFLOW_ZOTERO_COLLECTION.')
    p9.add_argument('--allow-missing-target-collection', action='store_true', help='Permit auto execution without a target_collection. Use only for manual/local trusted queues.')

    p10 = sub.add_parser('watch', help='Continuously consume library-ops queue plans for local Zotero auto-sync.')
    p10.add_argument('--queue-root', default='runs/library_ops_queue')
    p10.add_argument('--plan-type', default='')
    p10.add_argument('--limit', type=int, default=10)
    p10.add_argument('--interval', type=float, default=5.0)
    p10.add_argument('--max-iterations', type=int, default=0, help='Stop after this many polling loops. 0 means run forever.')
    p10.add_argument('--browser-profile-dir', default='')
    p10.add_argument('--browser-channel', default=os.environ.get('REVIEWFLOW_BROWSER_CHANNEL', ''))
    p10.add_argument('--browser-timeout-ms', type=int, default=_browser_timeout_default())
    p10.add_argument('--no-interactive-login', action='store_true')
    p10.add_argument('--headless-browser', action='store_true')
    p10.add_argument('--prefer-browser', action='store_true')
    p10.add_argument('--browser-cdp-url', default='', help='Attach to an already-open debug browser, e.g. http://127.0.0.1:9224.')
    p10.add_argument('--use-browser-session', action='store_true', help='Use the configured ReviewFlow browser session CDP URL.')
    p10.add_argument('--auto-apply-zotero', action='store_true', help='Apply generated bundles through the ReviewFlow Zotero Connector bridge.')
    p10.add_argument('--dry-run-js', action='store_true')
    p10.add_argument('--allow-browser-fallback', action='store_true', help='Allow automatic browser/institutional-login fallback. Disabled by default for unattended consumers.')
    p10.add_argument('--require-target-collection', default=_env_target_collection(), help='Require this exact target collection before auto execution. Defaults to REVIEWFLOW_TARGET_COLLECTION/REVIEWFLOW_ZOTERO_COLLECTION.')
    p10.add_argument('--allow-missing-target-collection', action='store_true', help='Permit auto execution without a target_collection. Use only for manual/local trusted queues.')
    p10.add_argument('--ignore-existing', action='store_true', help='Ignore plans that already existed when the watcher started.')

    p11 = sub.add_parser('browser-login', help='Open a local persistent browser on a publisher login page.')
    p11.add_argument('--publisher', required=True, choices=['springer', 'nature', 'wiley', 'acs', 'rsc', 'aaas_science', 'generic'])
    p11.add_argument('--browser-profile-dir', default=os.environ.get('REVIEWFLOW_BROWSER_PROFILE_DIR', ''))
    p11.add_argument('--browser-channel', default=os.environ.get('REVIEWFLOW_BROWSER_CHANNEL', ''))
    p11.add_argument('--browser-timeout-ms', type=int, default=_browser_timeout_default())
    p11.add_argument('--headless-browser', action='store_true')

    p12 = sub.add_parser('browser-download', help='Download full text for one DOI using the local persistent browser profile.')
    p12.add_argument('--doi', required=True)
    p12.add_argument('--title', default='')
    p12.add_argument('--publisher-hint', default='auto')
    p12.add_argument('--landing-url', default='')
    p12.add_argument('--candidate-url', action='append', default=[])
    p12.add_argument('--out-dir', required=True)
    p12.add_argument('--browser-profile-dir', default=os.environ.get('REVIEWFLOW_BROWSER_PROFILE_DIR', ''))
    p12.add_argument('--browser-channel', default=os.environ.get('REVIEWFLOW_BROWSER_CHANNEL', ''))
    p12.add_argument('--browser-timeout-ms', type=int, default=_browser_timeout_default())
    p12.add_argument('--no-interactive-login', action='store_true')
    p12.add_argument('--headless-browser', action='store_true')
    p12.add_argument('--out', default='')

    p13 = sub.add_parser('browser-debug-open', help='Open a visible Chrome/Edge window with localhost CDP for manual login and later attach-download.')
    p13.add_argument('--publisher', default='', choices=['', 'springer', 'nature', 'wiley', 'acs', 'rsc', 'aaas_science', 'generic'])
    p13.add_argument('--doi', default='')
    p13.add_argument('--url', default='')
    p13.add_argument('--browser-profile-dir', default=os.environ.get('REVIEWFLOW_BROWSER_PROFILE_DIR', ''))
    p13.add_argument('--browser-channel', default=os.environ.get('REVIEWFLOW_BROWSER_CHANNEL', ''))
    p13.add_argument('--cdp-port', type=int, default=_browser_cdp_port_default())
    p13.add_argument('--wait-seconds', type=float, default=5.0)

    p14 = sub.add_parser('browser-attach-download', help='Download a PDF by attaching to an already-open CDP browser that the user logged into.')
    p14.add_argument('--doi', required=True)
    p14.add_argument('--title', default='')
    p14.add_argument('--publisher-hint', default='auto')
    p14.add_argument('--landing-url', default='')
    p14.add_argument('--candidate-url', action='append', default=[])
    p14.add_argument('--out-dir', required=True)
    p14.add_argument('--cdp-url', default=_browser_cdp_url_default())
    p14.add_argument('--browser-timeout-ms', type=int, default=_browser_timeout_default())
    p14.add_argument('--out', default='')

    p15 = sub.add_parser('browser-cdp-status', help='Check whether a local debug browser CDP endpoint is reachable.')
    p15.add_argument('--cdp-url', default=_browser_cdp_url_default())

    p16 = sub.add_parser('browser-session', help='Manage the reusable ReviewFlow browser session for institution login and fulltext downloads.')
    p16.add_argument('action', choices=['start', 'status', 'open-logins', 'open-doi'])
    p16.add_argument('--doi', default='')
    p16.add_argument('--publisher', default='', choices=['', 'springer', 'nature', 'wiley', 'acs', 'rsc', 'aaas_science', 'generic'])
    p16.add_argument('--publishers', default='wiley,acs,rsc,aaas_science,springer,nature')
    p16.add_argument('--url', default='')
    p16.add_argument('--browser-profile-dir', default=os.environ.get('REVIEWFLOW_BROWSER_PROFILE_DIR', ''))
    p16.add_argument('--browser-channel', default=os.environ.get('REVIEWFLOW_BROWSER_CHANNEL', ''))
    p16.add_argument('--cdp-port', type=int, default=0)
    p16.add_argument('--cdp-url', default=_browser_cdp_url_default())
    p16.add_argument('--open-logins', action='store_true', help='When starting, also open publisher login tabs.')
    p16.add_argument('--browser-timeout-ms', type=int, default=_browser_timeout_default())

    p17 = sub.add_parser('apply-execution', help='Apply an existing library-ops execution bundle to Zotero without re-downloading.')
    p17.add_argument('--plan-id', required=True)
    p17.add_argument('--queue-root', default='runs/library_ops_queue')
    p17.add_argument('--dry-run-js', action='store_true')

    p18 = sub.add_parser('attach-pdf', help='Validate and attach a user-supplied main-article PDF to a Zotero item.')
    p18.add_argument('--pdf', required=True)
    p18.add_argument('--doi', default='')
    p18.add_argument('--title', default='')
    p18.add_argument('--item-key', default='')
    p18.add_argument('--target-collection', default='')
    p18.add_argument('--target-tags', default='')
    p18.add_argument('--queue-root', default='runs/library_ops_queue')
    p18.add_argument('--dry-run-js', action='store_true')
    p18.add_argument('--auto-apply-zotero', action='store_true', default=True)
    p18.add_argument('--no-auto-apply-zotero', dest='auto_apply_zotero', action='store_false')
    p18.add_argument('--out', default='')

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
            'publisher_hint': args.publisher_hint,
            'landing_url': args.landing_url,
            'candidate_urls': [x for x in args.candidate_url if x],
            'browser_fallback': not args.no_browser_fallback,
            'metadata': metadata,
            'target_collection': args.target_collection,
            'target_tags': [x.strip() for x in args.target_tags.split(',') if x.strip()],
        }, root=args.queue_root, source='cli', profile='local')
        print(f'Created plan: {path}')
    elif args.cmd == 'propose-fulltext':
        resolution = resolve_fulltext(args.doi, title=args.title, publisher_hint=args.publisher_hint)
        candidate_urls = [x for x in args.candidate_url if x] or list(resolution.get('browser_candidate_urls') or [])
        path = create_plan('fulltext_fetch', {
            'item_key': args.item_key,
            'doi': resolution.get('doi') or args.doi,
            'title': args.title or resolution.get('title') or '',
            'publisher_hint': args.publisher_hint or resolution.get('publisher_route') or resolution.get('publisher') or '',
            'landing_url': args.landing_url or resolution.get('browser_landing_url') or resolution.get('landing_url') or '',
            'candidate_urls': candidate_urls,
            'browser_fallback': not args.no_browser_fallback,
            'target_collection': args.target_collection,
            'target_tags': [x.strip() for x in args.target_tags.split(',') if x.strip()],
            'resolution_snapshot': resolution,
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
        artifacts = execute_plan(
            args.plan,
            root=args.queue_root,
            browser_profile_dir=args.browser_profile_dir or None,
            browser_channel=args.browser_channel or None,
            browser_timeout_ms=args.browser_timeout_ms,
            headless_browser=args.headless_browser,
            interactive_login=not args.no_interactive_login,
            prefer_browser=args.prefer_browser,
            browser_cdp_url=_session_cdp_url(args.browser_cdp_url, args.use_browser_session),
            dry_run_js=args.dry_run_js,
            auto_apply_zotero=args.auto_apply_zotero,
        )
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
        results = execute_pending(
            root=args.queue_root,
            plan_type=args.plan_type or None,
            limit=args.limit,
            browser_profile_dir=args.browser_profile_dir or None,
            browser_channel=args.browser_channel or None,
            browser_timeout_ms=args.browser_timeout_ms,
            headless_browser=args.headless_browser,
            interactive_login=not args.no_interactive_login,
            prefer_browser=args.prefer_browser,
            browser_cdp_url=_session_cdp_url(args.browser_cdp_url, args.use_browser_session),
            auto_apply_zotero=args.auto_apply_zotero,
        )
        print(f'Executed {len(results)} plan(s).')
        for art in results:
            print(f'- {art.execution_dir}')
    elif args.cmd == 'consume-pending':
        results = consume_pending_once(
            root=args.queue_root,
            plan_type=args.plan_type or None,
            limit=args.limit,
            browser_profile_dir=args.browser_profile_dir or None,
            browser_channel=args.browser_channel or None,
            browser_timeout_ms=args.browser_timeout_ms,
            headless_browser=args.headless_browser,
            interactive_login=not args.no_interactive_login,
            prefer_browser=args.prefer_browser,
            browser_cdp_url=_session_cdp_url(args.browser_cdp_url, args.use_browser_session),
            auto_apply_zotero=args.auto_apply_zotero,
            dry_run_js=args.dry_run_js,
            allow_browser_fallback=args.allow_browser_fallback,
            require_target_collection=not args.allow_missing_target_collection,
            required_target_collection=args.require_target_collection,
        )
        _print_consumer_results(results)
    elif args.cmd == 'watch':
        print(f"Watching {Path(args.queue_root).expanduser()} every {args.interval:g}s. Press Ctrl-C to stop.", flush=True)
        results = watch_pending(
            root=args.queue_root,
            plan_type=args.plan_type or None,
            limit=args.limit,
            interval_seconds=args.interval,
            max_iterations=args.max_iterations or None,
            browser_profile_dir=args.browser_profile_dir or None,
            browser_channel=args.browser_channel or None,
            browser_timeout_ms=args.browser_timeout_ms,
            headless_browser=args.headless_browser,
            interactive_login=not args.no_interactive_login,
            prefer_browser=args.prefer_browser,
            browser_cdp_url=_session_cdp_url(args.browser_cdp_url, args.use_browser_session),
            auto_apply_zotero=args.auto_apply_zotero,
            dry_run_js=args.dry_run_js,
            allow_browser_fallback=args.allow_browser_fallback,
            require_target_collection=not args.allow_missing_target_collection,
            required_target_collection=args.require_target_collection,
            ignore_existing=args.ignore_existing,
            on_results=_print_consumer_results,
        )
        if not results:
            print("Handled 0 plan(s).")
    elif args.cmd == 'browser-login':
        payload = open_publisher_login(
            args.publisher,
            profile_dir=args.browser_profile_dir or None,
            browser_channel=args.browser_channel or None,
            headless=args.headless_browser,
            timeout_ms=args.browser_timeout_ms,
        )
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        if not payload.get("ok"):
            raise SystemExit(1)
    elif args.cmd == 'browser-download':
        out_dir = Path(args.out_dir).expanduser().resolve()
        downloads = out_dir / "downloads"
        downloader = BrowserFulltextDownloader(
            profile_dir=args.browser_profile_dir or os.environ.get("REVIEWFLOW_BROWSER_PROFILE_DIR") or str(Path.home() / ".reviewflow/.reviewflow-playwright"),
            downloads_dir=str(downloads),
            browser_channel=args.browser_channel or None,
            headless=args.headless_browser,
            timeout_ms=args.browser_timeout_ms,
        )
        result = downloader.download_by_doi(
            args.doi,
            title=args.title or None,
            publisher_hint=args.publisher_hint or None,
            landing_url=args.landing_url or None,
            candidate_urls=[x for x in args.candidate_url if x],
            interactive_login=not args.no_interactive_login,
        )
        payload = result.to_dict()
        report_path = Path(args.out).expanduser().resolve() if args.out else out_dir / "browser_download_result.json"
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        print(f"Wrote: {report_path}")
        if not result.ok:
            raise SystemExit(1)
    elif args.cmd == 'browser-debug-open':
        payload = open_debug_browser(
            publisher=args.publisher or None,
            doi=args.doi or None,
            url=args.url or None,
            profile_dir=args.browser_profile_dir or None,
            browser_channel=args.browser_channel or None,
            cdp_port=args.cdp_port,
            wait_seconds=args.wait_seconds,
        )
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        if not payload.get("ok"):
            raise SystemExit(1)
    elif args.cmd == 'browser-attach-download':
        out_dir = Path(args.out_dir).expanduser().resolve()
        downloads = out_dir / "downloads"
        downloads.mkdir(parents=True, exist_ok=True)
        result = download_from_attached_browser(
            cdp_url=args.cdp_url,
            downloads_dir=downloads,
            doi=args.doi,
            title=args.title or None,
            publisher_hint=args.publisher_hint or None,
            landing_url=args.landing_url or None,
            candidate_urls=[x for x in args.candidate_url if x],
            timeout_ms=args.browser_timeout_ms,
        )
        payload = result.to_dict()
        report_path = Path(args.out).expanduser().resolve() if args.out else out_dir / "browser_attach_download_result.json"
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        print(f"Wrote: {report_path}")
        if not result.ok:
            raise SystemExit(1)
    elif args.cmd == 'browser-cdp-status':
        payload = browser_cdp_status(args.cdp_url)
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        if not payload.get("ok"):
            raise SystemExit(1)
    elif args.cmd == 'browser-session':
        if args.action == 'status':
            payload = browser_session_status(
                args.cdp_url,
                profile_dir=args.browser_profile_dir or None,
                browser_channel=args.browser_channel or None,
            )
        elif args.action == 'start':
            payload = ensure_browser_session(
                profile_dir=args.browser_profile_dir or None,
                browser_channel=args.browser_channel or None,
                cdp_port=args.cdp_port or _port_from_cdp_url(args.cdp_url),
                start_url=args.url or None,
                publisher=args.publisher or None,
                doi=args.doi or None,
                open_login_publishers=_parse_publishers(args.publishers) if args.open_logins else None,
                timeout_ms=args.browser_timeout_ms,
            )
        elif args.action == 'open-logins':
            status = browser_session_status(
                args.cdp_url,
                profile_dir=args.browser_profile_dir or None,
                browser_channel=args.browser_channel or None,
            )
            if not status.get("ok"):
                ensure_browser_session(
                    profile_dir=args.browser_profile_dir or None,
                    browser_channel=args.browser_channel or None,
                    cdp_port=args.cdp_port or _port_from_cdp_url(args.cdp_url),
                    timeout_ms=args.browser_timeout_ms,
                )
            payload = browser_session_open_logins(
                _parse_publishers(args.publishers),
                cdp_url=args.cdp_url,
                timeout_ms=args.browser_timeout_ms,
            )
        elif args.action == 'open-doi':
            if not args.doi:
                raise SystemExit("--doi is required for browser-session open-doi")
            status = browser_session_status(
                args.cdp_url,
                profile_dir=args.browser_profile_dir or None,
                browser_channel=args.browser_channel or None,
            )
            if not status.get("ok"):
                ensure_browser_session(
                    profile_dir=args.browser_profile_dir or None,
                    browser_channel=args.browser_channel or None,
                    cdp_port=args.cdp_port or _port_from_cdp_url(args.cdp_url),
                    doi=args.doi,
                    publisher=args.publisher or None,
                    timeout_ms=args.browser_timeout_ms,
                )
            payload = browser_session_open_doi(
                args.doi,
                publisher_hint=args.publisher or None,
                landing_url=args.url or None,
                cdp_url=args.cdp_url,
                timeout_ms=args.browser_timeout_ms,
            )
        else:  # pragma: no cover
            raise SystemExit(f"unknown browser-session action: {args.action}")
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        if not payload.get("ok"):
            raise SystemExit(1)
    elif args.cmd == 'apply-execution':
        payload = apply_existing_execution(args.plan_id, root=args.queue_root, dry_run_js=args.dry_run_js)
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        if not payload.get("auto_apply_ok"):
            raise SystemExit(1)
    elif args.cmd == 'attach-pdf':
        payload = attach_manual_pdf_to_zotero(
            pdf_path=args.pdf,
            root=args.queue_root,
            doi=args.doi,
            title=args.title,
            item_key=args.item_key,
            target_collection=args.target_collection,
            target_tags=[x.strip() for x in args.target_tags.split(',') if x.strip()],
            dry_run_js=args.dry_run_js,
            auto_apply_zotero=args.auto_apply_zotero,
        )
        if args.out:
            out_path = Path(args.out).expanduser().resolve()
            out_path.parent.mkdir(parents=True, exist_ok=True)
            out_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        if payload.get("status") == "failed":
            raise SystemExit(1)


if __name__ == '__main__':
    main()
