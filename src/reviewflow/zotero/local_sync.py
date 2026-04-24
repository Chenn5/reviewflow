from __future__ import annotations

from pathlib import Path

from reviewflow.zotero.local_api import DEFAULT_BASE_URL, test_local_api, write_status_report
from reviewflow.zotero.local_js_write import build_apply_script, build_run_instructions
from reviewflow.zotero.update_plan import make_update_plan


def make_local_write_bundle(
    ai_table: str | Path,
    *,
    config_path: str | Path | None = None,
    out_json: str | Path,
    out_preview: str | Path | None = None,
    out_report: str | Path | None = None,
    out_js: str | Path | None = None,
    out_instructions: str | Path | None = None,
    out_status: str | Path | None = None,
    local_api_base_url: str = DEFAULT_BASE_URL,
    js_dry_run: bool = False,
) -> dict[str, Path]:
    """Generate all artifacts required for default local-first Zotero write-back."""
    out_json = Path(out_json)
    out_json.parent.mkdir(parents=True, exist_ok=True)
    preview = Path(out_preview) if out_preview else out_json.with_name(out_json.stem + '_preview.html')
    report = Path(out_report) if out_report else out_json.with_name(out_json.stem + '_report.csv')
    js_path = Path(out_js) if out_js else out_json.with_name(out_json.stem + '_local_apply.js')
    instructions = Path(out_instructions) if out_instructions else out_json.with_name(out_json.stem + '_run_in_zotero.md')
    status_path = Path(out_status) if out_status else out_json.with_name(out_json.stem + '_local_api_status.json')

    update_plan = make_update_plan(
        ai_table,
        out_json,
        config_path=config_path,
        out_preview=preview,
        out_report=report,
        source_label='step06_ai_classification',
    )
    build_apply_script(update_plan, js_path, dry_run=js_dry_run)
    build_run_instructions(update_plan, js_path, instructions)
    status = test_local_api(local_api_base_url)
    write_status_report(status, status_path)
    return {
        'update_plan_json': out_json,
        'preview_html': preview,
        'report_csv': report,
        'local_apply_js': js_path,
        'local_apply_instructions': instructions,
        'local_api_status_json': status_path,
    }
