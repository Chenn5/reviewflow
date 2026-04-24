from __future__ import annotations

from pathlib import Path
import json
import re
import pandas as pd

from .common import parse_outline, read_table, pick_col, clean_text, split_sections

ALIASES = {
    "task_id": ["任务ID", "task_id", "TaskID"],
    "row_no": ["总序号", "批内序号", "row_no", "index"],
    "ref_id": ["编号", "RE编号", "ref_id", "Reference ID"],
    "zotero_key": ["ZoteroKey", "Zotero Key", "Key", "item_key", "zotero_item_key"],
    "direct": ["最直接相关章节", "直接相关章节", "direct_section", "primary_section"],
    "indirect": ["间接相关章节", "次要相关章节", "indirect_section", "secondary_section"],
    "contribution": ["核心贡献与应用点", "核心贡献", "contribution"],
    "confidence": ["置信度", "confidence", "score"],
    "reason": ["分类理由", "判断依据", "reason", "evidence"],
}


def merge_ai_outputs(inputs: list[str | Path], out_csv: str | Path) -> Path:
    frames: list[pd.DataFrame] = []
    for path in inputs:
        p = Path(path)
        if p.suffix.lower() == ".md":
            frames.extend(read_csv_blocks_from_markdown(p))
        else:
            frames.append(read_table(p))
    if not frames:
        raise ValueError("No AI output files found.")
    merged = pd.concat(frames, ignore_index=True).fillna("")
    out = Path(out_csv)
    out.parent.mkdir(parents=True, exist_ok=True)
    merged.to_csv(out, index=False, encoding="utf-8-sig")
    return out


def read_csv_blocks_from_markdown(path: Path) -> list[pd.DataFrame]:
    text = path.read_text(encoding="utf-8")
    blocks = re.findall(r"```(?:csv)?\s*(.*?)```", text, flags=re.S | re.I)
    dfs = []
    for block in blocks:
        from io import StringIO
        block = block.strip()
        if block:
            dfs.append(pd.read_csv(StringIO(block), dtype=str).fillna(""))
    dfs.extend(read_markdown_tables(text))
    return dfs


def read_markdown_tables(text: str) -> list[pd.DataFrame]:
    """Parse simple GitHub-flavored Markdown tables from GPT fallback output."""
    tables: list[pd.DataFrame] = []
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        if not _looks_like_table_row(lines[i]):
            i += 1
            continue
        start = i
        block: list[str] = []
        while i < len(lines) and _looks_like_table_row(lines[i]):
            block.append(lines[i])
            i += 1
        if len(block) >= 3 and _looks_like_separator_row(block[1]):
            headers = _split_markdown_row(block[0])
            rows = [_split_markdown_row(line) for line in block[2:]]
            normalized_rows = [row for row in rows if len(row) == len(headers)]
            if headers and normalized_rows and _has_required_step06_columns(headers):
                tables.append(pd.DataFrame(normalized_rows, columns=headers).fillna(""))
        if i == start:
            i += 1
    return tables


def _looks_like_table_row(line: str) -> bool:
    stripped = line.strip()
    return stripped.startswith("|") and stripped.endswith("|") and stripped.count("|") >= 2


def _looks_like_separator_row(line: str) -> bool:
    cells = _split_markdown_row(line)
    return bool(cells) and all(re.fullmatch(r":?-{3,}:?", cell.strip()) for cell in cells)


def _split_markdown_row(line: str) -> list[str]:
    stripped = line.strip().strip("|")
    return [cell.replace("\\|", "|").strip() for cell in re.split(r"(?<!\\)\|", stripped)]


def _has_required_step06_columns(headers: list[str]) -> bool:
    normalized = {header.strip().lower() for header in headers}
    return all(
        any(alias.strip().lower() in normalized for alias in ALIASES[key])
        for key in ("ref_id", "direct")
    )


def validate_ai_table(ai_table: str | Path, outline: str | Path | None = None, manifest: str | Path | None = None) -> list[str]:
    df = read_table(ai_table)
    ref_col = pick_col(df, ALIASES["ref_id"], label="ref_id")
    direct_col = pick_col(df, ALIASES["direct"], label="direct")
    indirect_col = pick_col(df, ALIASES["indirect"], required=False, label="indirect")
    key_col = pick_col(df, ALIASES["zotero_key"], required=False, label="zotero_key")
    row_no_col = pick_col(df, ALIASES["row_no"], required=False, label="row_no")
    task_col = pick_col(df, ALIASES["task_id"], required=False, label="task_id")

    warnings: list[str] = []
    refs = [clean_text(x) for x in df[ref_col].tolist()]
    duplicate = sorted({x for x in refs if refs.count(x) > 1 and x})
    if duplicate:
        warnings.append(f"重复编号：{', '.join(duplicate[:20])}")
    blank_refs = sum(1 for x in refs if not x)
    if blank_refs:
        warnings.append(f"{blank_refs} 行缺少编号。")

    if key_col:
        missing_key = sum(1 for x in df[key_col].tolist() if not clean_text(x))
        if missing_key:
            warnings.append(f"{missing_key} 行缺少 ZoteroKey，后续需要 library-map 或 DOI/Title 匹配。")
    else:
        warnings.append("AI表未包含 ZoteroKey，建议重新要求 GPT Pro 输出 ZoteroKey 列。")

    if outline:
        sections = parse_outline(outline)
        valid = set(sections)
        for _, row in df.iterrows():
            ref = clean_text(row.get(ref_col, ""))
            for code in split_sections(row.get(direct_col, "")) + split_sections(row.get(indirect_col, "") if indirect_col else ""):
                if code and code != "无" and code not in valid:
                    warnings.append(f"{ref}: 章节号 {code} 不在 outline 中。")

    if manifest:
        manifest_path = Path(manifest)
        if manifest_path.exists():
            data = json.loads(manifest_path.read_text(encoding="utf-8"))
            expected_refs = [str(x).strip() for x in data.get("expected_refs", []) if str(x).strip()]
            expected_rows = int(data.get("expected_rows") or len(expected_refs) or 0)
            expected_keys = data.get("expected_zotero_keys", {}) or {}
            expected_task = clean_text(data.get("run_id", ""))
            if expected_rows and len(df) != expected_rows:
                warnings.append(f"行数不匹配：AI 输出 {len(df)} 行，任务包预期 {expected_rows} 行。")
            if expected_refs:
                got_set = set(refs)
                expected_set = set(expected_refs)
                missing = [r for r in expected_refs if r not in got_set]
                extra = [r for r in refs if r and r not in expected_set]
                if missing:
                    warnings.append(f"缺失文献编号：{', '.join(missing[:30])}")
                if extra:
                    warnings.append(f"出现任务包之外的编号：{', '.join(extra[:30])}")
            if key_col and expected_keys:
                bad_keys = []
                for _, row in df.iterrows():
                    ref = clean_text(row.get(ref_col, ""))
                    got_key = clean_text(row.get(key_col, ""))
                    exp_key = clean_text(expected_keys.get(ref, ""))
                    if exp_key and got_key != exp_key:
                        bad_keys.append(f"{ref}: expected {exp_key}, got {got_key}")
                if bad_keys:
                    warnings.append("ZoteroKey 与任务包不一致：" + "；".join(bad_keys[:20]))
            if task_col and expected_task:
                task_values = {clean_text(x) for x in df[task_col].tolist() if clean_text(x)}
                if task_values and task_values != {expected_task}:
                    warnings.append(f"任务ID不一致：预期 {expected_task}，实际 {', '.join(sorted(task_values))}")
            if row_no_col and expected_rows:
                nums = []
                for x in df[row_no_col].tolist():
                    try:
                        nums.append(int(float(str(x).strip())))
                    except Exception:
                        pass
                if nums:
                    missing_nums = [str(i) for i in range(1, expected_rows + 1) if i not in set(nums)]
                    if missing_nums:
                        warnings.append(f"总序号缺失：{', '.join(missing_nums[:30])}")
        else:
            warnings.append(f"manifest 不存在：{manifest_path}")
    return warnings
