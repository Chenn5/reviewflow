from __future__ import annotations

import json
import secrets
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def queue_root(root: str | Path | None = None) -> Path:
    p = Path(root or "runs/library_ops_queue").expanduser().resolve()
    p.mkdir(parents=True, exist_ok=True)
    return p


def plans_dir(root: str | Path | None = None) -> Path:
    p = queue_root(root) / "plans"
    p.mkdir(parents=True, exist_ok=True)
    return p


def executions_dir(root: str | Path | None = None) -> Path:
    p = queue_root(root) / "executions"
    p.mkdir(parents=True, exist_ok=True)
    return p


def in_progress_dir(root: str | Path | None = None) -> Path:
    p = queue_root(root) / "in_progress"
    p.mkdir(parents=True, exist_ok=True)
    return p


def processed_dir(root: str | Path | None = None) -> Path:
    p = queue_root(root) / "processed"
    p.mkdir(parents=True, exist_ok=True)
    return p


def failed_dir(root: str | Path | None = None) -> Path:
    p = queue_root(root) / "failed"
    p.mkdir(parents=True, exist_ok=True)
    return p


def _plan_id(plan_type: str) -> str:
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    return f"{plan_type}_{stamp}_{secrets.token_hex(3)}"


def create_plan(plan_type: str, payload: dict[str, Any], *, root: str | Path | None = None, source: str = "local", profile: str = "local") -> Path:
    plan_id = _plan_id(plan_type)
    data = {
        "schema_version": "reviewflow.library_ops_plan.v1",
        "plan_id": plan_id,
        "plan_type": plan_type,
        "created_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source": source,
        "profile": profile,
        **payload,
    }
    path = plans_dir(root) / f"{plan_id}.json"
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def load_plan(path: str | Path) -> dict[str, Any]:
    p = Path(path).expanduser().resolve()
    return json.loads(p.read_text(encoding="utf-8"))


def list_plans(*, root: str | Path | None = None, plan_type: str | None = None) -> list[Path]:
    paths = sorted(plans_dir(root).glob("*.json"))
    if not plan_type:
        return paths
    out = []
    for p in paths:
        if p.name.startswith(f"{plan_type}_"):
            out.append(p)
        else:
            try:
                if load_plan(p).get("plan_type") == plan_type:
                    out.append(p)
            except Exception:
                pass
    return out


def _unique_destination(directory: Path, name: str) -> Path:
    dest = directory / name
    if not dest.exists():
        return dest
    stem = dest.stem
    suffix = dest.suffix
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    return directory / f"{stem}_{stamp}_{secrets.token_hex(2)}{suffix}"


def claim_plan(path: str | Path, *, root: str | Path | None = None) -> Path | None:
    """Atomically move a queued plan into in_progress and return the claimed path."""
    src = Path(path).expanduser().resolve()
    if not src.exists():
        return None
    dest = _unique_destination(in_progress_dir(root), src.name)
    try:
        src.rename(dest)
    except FileNotFoundError:
        return None
    return dest


def archive_plan(path: str | Path, status: str, *, root: str | Path | None = None) -> Path:
    """Move an in-progress plan to processed/ or failed/ after consumer handling."""
    src = Path(path).expanduser().resolve()
    if status == "processed":
        directory = processed_dir(root)
    elif status == "failed":
        directory = failed_dir(root)
    else:
        raise ValueError("status must be 'processed' or 'failed'")
    dest = _unique_destination(directory, src.name)
    src.rename(dest)
    return dest
