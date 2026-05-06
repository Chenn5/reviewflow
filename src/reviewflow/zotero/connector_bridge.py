from __future__ import annotations

import json
import os
import secrets
import stat
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Any


DEFAULT_ENDPOINT = "http://127.0.0.1:23119/reviewflow/library-ops/apply"


@dataclass(frozen=True)
class ConnectorApplyResult:
    ok: bool
    available: bool
    message: str
    status_code: int = 0
    payload: dict[str, Any] | None = None


def bridge_token_path() -> Path:
    raw = os.environ.get("REVIEWFLOW_ZOTERO_BRIDGE_TOKEN_PATH", "")
    if raw.strip():
        return Path(raw).expanduser()
    return Path.home() / ".reviewflow" / "zotero_bridge_token"


def ensure_bridge_token() -> str:
    path = bridge_token_path()
    try:
        existing = path.read_text(encoding="utf-8").strip()
        if existing:
            return existing
    except FileNotFoundError:
        pass
    path.parent.mkdir(parents=True, exist_ok=True)
    token = secrets.token_urlsafe(32)
    path.write_text(token + "\n", encoding="utf-8")
    try:
        path.chmod(stat.S_IRUSR | stat.S_IWUSR)
    except Exception:
        pass
    return token


def apply_bundle_via_zotero_connector(
    bundle_path: str | Path,
    *,
    dry_run: bool = False,
    timeout_seconds: float = 2.0,
) -> ConnectorApplyResult:
    """Ask the ReviewFlow Zotero Connector to apply a library-ops bundle.

    This runs inside Zotero's own JavaScript context, so it avoids macOS GUI
    keystroke automation.
    """
    if os.environ.get("REVIEWFLOW_ZOTERO_CONNECTOR_BRIDGE", "1").strip() in {"0", "false", "False", "no"}:
        return ConnectorApplyResult(False, False, "ReviewFlow Zotero Connector bridge disabled by environment.")

    bundle = Path(bundle_path).expanduser().resolve()
    endpoint = os.environ.get("REVIEWFLOW_ZOTERO_CONNECTOR_ENDPOINT", DEFAULT_ENDPOINT).strip() or DEFAULT_ENDPOINT
    body = json.dumps(
        {
            "bundle_path": str(bundle),
            "token": ensure_bridge_token(),
            "token_path": str(bridge_token_path().expanduser().resolve()),
            "dry_run": bool(dry_run),
        }
    ).encode("utf-8")
    request = urllib.request.Request(
        endpoint,
        data=body,
        headers={"Content-Type": "application/json", "Accept": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=max(0.2, timeout_seconds)) as response:
            status = int(getattr(response, "status", 0) or 0)
            text = response.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as exc:
        text = exc.read().decode("utf-8", errors="replace")
        try:
            payload = json.loads(text)
        except Exception:
            payload = {"error": text}
        if exc.code == 404:
            return ConnectorApplyResult(False, False, f"ReviewFlow Zotero Connector bridge endpoint not installed: {payload.get('error') or text}", exc.code, payload)
        return ConnectorApplyResult(False, True, f"ReviewFlow Zotero Connector bridge returned HTTP {exc.code}: {payload.get('error') or text}", exc.code, payload)
    except Exception as exc:
        return ConnectorApplyResult(False, False, f"ReviewFlow Zotero Connector bridge unavailable: {exc}")

    try:
        payload = json.loads(text)
    except Exception:
        payload = {"raw": text}
    if status < 200 or status >= 300:
        return ConnectorApplyResult(False, True, f"ReviewFlow Zotero Connector bridge returned HTTP {status}: {text}", status, payload)
    summary = payload.get("summary") if isinstance(payload, dict) else {}
    try:
        errors = int((summary or {}).get("errors") or 0)
    except Exception:
        errors = 1
    if errors:
        return ConnectorApplyResult(False, True, f"ReviewFlow Zotero Connector bridge applied with {errors} error(s).", status, payload)
    total = (summary or {}).get("total")
    return ConnectorApplyResult(True, True, f"ReviewFlow Zotero Connector bridge applied bundle ({total} operation(s)).", status, payload)
