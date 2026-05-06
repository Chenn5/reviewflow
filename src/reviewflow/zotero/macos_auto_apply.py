from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class AutoApplyResult:
    ok: bool
    method: str
    message: str
    exit_code: int = 0
    stdout: str = ""
    stderr: str = ""


def auto_apply_js_in_zotero(js_path: str | Path) -> AutoApplyResult:
    path = Path(js_path).expanduser().resolve()
    if not path.exists():
        return AutoApplyResult(False, "local-js", f"JS file not found: {path}")
    return AutoApplyResult(
        False,
        "disabled",
        "Legacy GUI auto-apply has been removed. Use the ReviewFlow Zotero Connector bridge for automatic Zotero writeback.",
    )


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="reviewflow-zotero-autoapply",
        description="Legacy command retained for compatibility; automatic writeback now uses the ReviewFlow Zotero Connector bridge.",
    )
    parser.add_argument("--js", required=True, help="Path to local_apply_bundle.js")
    args = parser.parse_args()
    result = auto_apply_js_in_zotero(args.js)
    payload = {
        "ok": result.ok,
        "method": result.method,
        "message": result.message,
        "exit_code": result.exit_code,
        "stdout": result.stdout,
        "stderr": result.stderr,
    }
    print(json.dumps(payload, ensure_ascii=False))


if __name__ == "__main__":
    main()
