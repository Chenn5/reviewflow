from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import pandas as pd
import yaml

SECTION_RE = re.compile(r"(?<!\d)(\d+(?:\.\d+)+)(?!\d)")
EMPTY = {"", "无", "none", "None", "NONE", "n/a", "N/A", "na", "NA", "null", "NULL", "nan", "NaN"}


def read_config(path: str | Path | None) -> dict[str, Any]:
    if not path:
        return {}
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(p)
    return yaml.safe_load(p.read_text(encoding="utf-8")) or {}


def read_table(path: str | Path, sheet: str | int | None = None) -> pd.DataFrame:
    p = Path(path)
    if p.suffix.lower() in {".xlsx", ".xlsm", ".xls"}:
        return pd.read_excel(p, sheet_name=sheet or 0, dtype=str).fillna("")
    if p.suffix.lower() == ".csv":
        try:
            return pd.read_csv(p, dtype=str, encoding="utf-8-sig").fillna("")
        except UnicodeDecodeError:
            return pd.read_csv(p, dtype=str, encoding="gb18030").fillna("")
    raise ValueError(f"Unsupported table format: {p.suffix}")


def pick_col(df: pd.DataFrame, aliases: list[str], required: bool = True, label: str = "column") -> str | None:
    lower = {str(c).strip().lower(): c for c in df.columns}
    for alias in aliases:
        hit = lower.get(str(alias).strip().lower())
        if hit is not None:
            return hit
    if required:
        raise ValueError(f"Cannot find {label}. Accepted aliases={aliases}. Existing columns={list(df.columns)}")
    return None


def clean_text(value: object) -> str:
    if value is None:
        return ""
    text = str(value).strip()
    if text in EMPTY:
        return ""
    return re.sub(r"\s+", " ", text)


def normalize_ref_id(value: object) -> str:
    text = clean_text(value)
    if not text:
        return ""
    m = re.search(r"RE\s*[-_]?\s*(\d{1,6})", text, re.I)
    if m:
        return f"RE{int(m.group(1)):03d}"
    if text.isdigit():
        return f"RE{int(text):03d}"
    return text.upper().replace(" ", "")


def extract_section_code(value: object) -> str | None:
    text = clean_text(value)
    m = SECTION_RE.search(text)
    return m.group(1) if m else None


def split_sections(value: object) -> list[str]:
    text = clean_text(value)
    if not text:
        return []
    out: list[str] = []
    for chunk in re.split(r"[;,；，、/\n\r]+", text):
        chunk = chunk.strip()
        if not chunk or chunk in EMPTY:
            continue
        out.append(extract_section_code(chunk) or chunk)
    seen = set()
    unique = []
    for item in out:
        if item not in seen:
            unique.append(item)
            seen.add(item)
    return unique


def parse_outline(path: str | Path) -> dict[str, str]:
    text = Path(path).read_text(encoding="utf-8")
    sections: dict[str, str] = {}
    for line in text.splitlines():
        stripped = line.strip().lstrip("-*").strip()
        m = re.match(r"^(?:#{1,6}\s*)?(\d+(?:\.\d+)+)\s+(.+?)\s*$", stripped)
        if m:
            number = m.group(1)
            title = re.sub(r"\s*\(支撑文献.*", "", m.group(2)).strip()
            sections[number] = title
    return sections


def confidence_to_float(value: object) -> float | None:
    text = clean_text(value)
    if not text:
        return None
    if text in {"高", "high", "High"}:
        return 0.9
    if text in {"中", "medium", "Medium"}:
        return 0.7
    if text in {"低", "low", "Low"}:
        return 0.4
    try:
        val = float(text.replace("%", ""))
        if val > 1:
            val /= 100.0
        return max(0.0, min(1.0, val))
    except ValueError:
        return None
