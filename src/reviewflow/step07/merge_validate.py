from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from reviewflow.step10.common import clean_text, pick_col, read_table
from reviewflow.step10.merge_validate import read_csv_blocks_from_markdown

ANALYSIS_ALIASES = {
    "task_id": ["任务ID", "task_id", "TaskID"],
    "section": ["章节号", "section", "Section"],
    "row_no": ["总序号", "row_no", "index"],
    "ref_id": ["编号", "RE编号", "ref_id", "Reference ID"],
    "zotero_key": ["ZoteroKey", "Zotero Key", "Key", "item_key", "zotero_item_key"],
    "relation": ["关联类型", "relation", "direct_or_indirect"],
    "association": ["与子章节的关联性", "关联性", "association"],
    "evidence": ["可引用的关键论据或数据", "关键论据", "关键论据或数据", "evidence"],
    "usage": ["建议使用方式", "使用方式", "usage"],
    "confidence": ["置信度", "confidence", "score"],
    "note": ["注意事项", "备注", "note"],
}


def merge_section_outputs(inputs: list[str | Path], out_csv: str | Path) -> Path:
    frames: list[pd.DataFrame] = []
    for path in inputs:
        p = Path(path)
        if p.suffix.lower() == ".md":
            frames.extend(read_csv_blocks_from_markdown(p))
        else:
            frames.append(read_table(p))
    if not frames:
        raise ValueError("No Step 07 AI output files found.")
    merged = pd.concat(frames, ignore_index=True).fillna("")
    out = Path(out_csv)
    out.parent.mkdir(parents=True, exist_ok=True)
    merged.to_csv(out, index=False, encoding="utf-8-sig")
    return out


def validate_section_analysis(analysis_table: str | Path, manifest: str | Path | None = None) -> list[str]:
    df = read_table(analysis_table)
    ref_col = pick_col(df, ANALYSIS_ALIASES["ref_id"], label="ref_id")
    key_col = pick_col(df, ANALYSIS_ALIASES["zotero_key"], required=False, label="zotero_key")
    task_col = pick_col(df, ANALYSIS_ALIASES["task_id"], required=False, label="task_id")
    section_col = pick_col(df, ANALYSIS_ALIASES["section"], required=False, label="section")
    row_col = pick_col(df, ANALYSIS_ALIASES["row_no"], required=False, label="row_no")
    assoc_col = pick_col(df, ANALYSIS_ALIASES["association"], required=False, label="association")
    evidence_col = pick_col(df, ANALYSIS_ALIASES["evidence"], required=False, label="evidence")
    warnings: list[str] = []
    refs = [clean_text(x) for x in df[ref_col].tolist()]
    duplicate = sorted({x for x in refs if refs.count(x) > 1 and x})
    if duplicate:
        warnings.append(f"重复编号：{', '.join(duplicate[:30])}")
    if sum(1 for x in refs if not x):
        warnings.append(f"{sum(1 for x in refs if not x)} 行缺少编号。")
    if key_col:
        missing_key = sum(1 for x in df[key_col].tolist() if not clean_text(x))
        if missing_key:
            warnings.append(f"{missing_key} 行缺少 ZoteroKey。")
    else:
        warnings.append("分析表未包含 ZoteroKey。")
    if assoc_col:
        missing_assoc = sum(1 for x in df[assoc_col].tolist() if not clean_text(x))
        if missing_assoc:
            warnings.append(f"{missing_assoc} 行缺少“与子章节的关联性”。")
    if evidence_col:
        missing_evidence = sum(1 for x in df[evidence_col].tolist() if not clean_text(x))
        if missing_evidence:
            warnings.append(f"{missing_evidence} 行缺少“可引用的关键论据或数据”。")
    if manifest:
        mpath = Path(manifest)
        if not mpath.exists():
            warnings.append(f"manifest 不存在：{mpath}")
            return warnings
        data = json.loads(mpath.read_text(encoding="utf-8"))
        expected_rows = int(data.get("selected_count") or len(data.get("expected_refs", [])) or 0)
        expected_refs = [str(x).strip() for x in data.get("expected_refs", []) if str(x).strip()]
        expected_keys = data.get("expected_zotero_keys", {}) or {}
        expected_task = clean_text(data.get("run_id", ""))
        expected_section = clean_text(data.get("section", ""))
        if expected_rows and len(df) != expected_rows:
            warnings.append(f"行数不匹配：AI 输出 {len(df)} 行，任务包预期 {expected_rows} 行。")
        if expected_refs:
            got, exp = set(refs), set(expected_refs)
            missing = [r for r in expected_refs if r not in got]
            extra = [r for r in refs if r and r not in exp]
            if missing:
                warnings.append(f"缺失文献编号：{', '.join(missing[:30])}")
            if extra:
                warnings.append(f"出现任务包之外的编号：{', '.join(extra[:30])}")
        if key_col and expected_keys:
            bad = []
            for _, row in df.iterrows():
                ref = clean_text(row.get(ref_col, ""))
                got_key = clean_text(row.get(key_col, ""))
                exp_key = clean_text(expected_keys.get(ref, ""))
                if exp_key and got_key != exp_key:
                    bad.append(f"{ref}: expected {exp_key}, got {got_key}")
            if bad:
                warnings.append("ZoteroKey 与任务包不一致：" + "；".join(bad[:20]))
        if task_col and expected_task:
            values = {clean_text(x) for x in df[task_col].tolist() if clean_text(x)}
            if values and values != {expected_task}:
                warnings.append(f"任务ID不一致：预期 {expected_task}，实际 {', '.join(sorted(values))}")
        if section_col and expected_section:
            sections = {clean_text(x) for x in df[section_col].tolist() if clean_text(x)}
            if sections and sections != {expected_section}:
                warnings.append(f"章节号不一致：预期 {expected_section}，实际 {', '.join(sorted(sections))}")
        if row_col:
            nums = []
            for x in df[row_col].tolist():
                try:
                    nums.append(int(float(str(x).strip())))
                except Exception:
                    pass
            if nums and len(set(nums)) != len(nums):
                warnings.append("总序号存在重复。")
    return warnings
