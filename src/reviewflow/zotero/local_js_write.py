from __future__ import annotations

from pathlib import Path


def build_apply_script(
    plan_json: str | Path,
    out_js: str | Path,
    *,
    dry_run: bool = False,
    note_title_default: str = "AI章节分类记录",
) -> Path:
    """Generate a Zotero Run-JavaScript script that applies a ReviewFlow update plan locally.

    The generated script runs *inside* Zotero 7 via Tools → Developer → Run JavaScript.
    It uses Zotero's local JavaScript API to update tags and notes without going
    through zotero.org. This is the default local-first write-back path.
    """
    plan_path = Path(plan_json).expanduser().resolve()
    out_path = Path(out_js).expanduser().resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    plan_path_posix = str(plan_path).replace("\\", "/")
    apply_report_path_posix = str(out_path.with_name(out_path.stem + "_report.json")).replace("\\", "/")
    script = f'''// ReviewFlow Zotero local apply script
// Generated automatically. Run inside Zotero 7: Tools -> Developer -> Run JavaScript

const REVIEWFLOW_PLAN_PATH = "{plan_path_posix}";
const REVIEWFLOW_APPLY_REPORT_PATH = "{apply_report_path_posix}";
const REVIEWFLOW_DRY_RUN = {str(bool(dry_run)).lower()};
const REVIEWFLOW_DEFAULT_NOTE_TITLE = {note_title_default!r};

function _rfString(v) {{
  if (v === null || v === undefined) return "";
  return String(v).trim();
}}

function _rfCompile(patterns) {{
  return (patterns || []).map(p => new RegExp(p));
}}

function _rfTagNames(item) {{
  const tags = item.getTags ? item.getTags() : [];
  return (tags || []).map(t => typeof t === 'string' ? t : (t && t.tag ? t.tag : "")).filter(Boolean);
}}

function _rfHasTag(item, tag) {{
  return _rfTagNames(item).includes(tag);
}}

function _rfFindItemByKey(libraryID, key) {{
  try {{
    return Zotero.Items.getByLibraryAndKey(libraryID, key);
  }} catch (e) {{
    return null;
  }}
}}

async function _rfUpsertNote(parentItem, noteCfg) {{
  const marker = _rfString(noteCfg.marker);
  const desired = _rfString(noteCfg.html);
  if (!marker || !desired) return {{ status: "skipped", key: "" }};
  const noteIDs = parentItem.getNotes ? parentItem.getNotes() : [];
  for (const noteID of noteIDs) {{
    let note = Zotero.Items.get(noteID);
    if (!note) continue;
    const html = note.getNote ? note.getNote() : "";
    if (html && html.includes(marker)) {{
      if (!REVIEWFLOW_DRY_RUN) {{
        note.setNote(desired);
        await note.saveTx();
      }}
      return {{ status: "updated", key: note.key || "" }};
    }}
  }}
  if (!REVIEWFLOW_DRY_RUN) {{
    let note = new Zotero.Item("note");
    note.libraryID = parentItem.libraryID;
    note.parentID = parentItem.id;
    note.setNote(desired);
    await note.saveTx();
    return {{ status: "created", key: note.key || "" }};
  }}
  return {{ status: "dry-run", key: "" }};
}}

async function run() {{
  const planText = await Zotero.File.getContentsAsync(REVIEWFLOW_PLAN_PATH);
  const plan = JSON.parse(planText);
  const settings = plan.settings || {{}};
  const regexes = _rfCompile(settings.remove_tag_patterns || []);
  const libraryID = Zotero.Libraries.userLibraryID;
  const report = [];

  for (const op of (plan.items || [])) {{
    const row = {{
      ref_id: _rfString(op.ref_id),
      zotero_key: _rfString(op.zotero_key),
      status: "",
      added_tags: [],
      removed_tags: [],
      note_status: "",
      message: "",
    }};
    try {{
      if (!row.zotero_key) throw new Error("missing_zotero_key");
      const item = _rfFindItemByKey(libraryID, row.zotero_key);
      if (!item) throw new Error("item_not_found");

      const oldTags = _rfTagNames(item);
      if (settings.replace_existing_classification_tags) {{
        for (const tag of oldTags) {{
          if (regexes.some(re => re.test(tag))) {{
            row.removed_tags.push(tag);
            if (!REVIEWFLOW_DRY_RUN && item.removeTag) item.removeTag(tag);
          }}
        }}
      }}

      for (const tag of (op.add_tags || [])) {{
        if (!_rfHasTag(item, tag)) {{
          row.added_tags.push(tag);
          if (!REVIEWFLOW_DRY_RUN && item.addTag) item.addTag(tag, 0);
        }}
      }}

      if (!REVIEWFLOW_DRY_RUN) {{
        await item.saveTx();
      }}

      if (op.note && op.note.enabled) {{
        const noteCfg = Object.assign({{}}, op.note);
        if (!noteCfg.title) noteCfg.title = REVIEWFLOW_DEFAULT_NOTE_TITLE;
        const res = await _rfUpsertNote(item, noteCfg);
        row.note_status = res.status;
      }} else {{
        row.note_status = "disabled";
      }}
      row.status = REVIEWFLOW_DRY_RUN ? "dry_run" : "synced";
    }} catch (e) {{
      row.status = "error";
      row.message = e && e.message ? e.message : String(e);
    }}
    report.push(row);
  }}

  const summary = {{
    total: report.length,
    ok: report.filter(r => r.status === "synced" || r.status === "dry_run").length,
    errors: report.filter(r => r.status === "error").length,
    dry_run: REVIEWFLOW_DRY_RUN,
    plan_path: REVIEWFLOW_PLAN_PATH,
  }};
  return {{ summary, report }};
}}

try {{
  const result = await run();
  await Zotero.File.putContentsAsync(REVIEWFLOW_APPLY_REPORT_PATH, JSON.stringify(result, null, 2));
  return result;
}} catch (e) {{
  const result = {{
    summary: {{
      status: "error",
      dry_run: REVIEWFLOW_DRY_RUN,
      plan_path: REVIEWFLOW_PLAN_PATH,
      apply_report_path: REVIEWFLOW_APPLY_REPORT_PATH,
    }},
    error: {{
      message: e && e.message ? e.message : String(e),
      stack: e && e.stack ? e.stack : "",
    }},
  }};
  try {{
    await Zotero.File.putContentsAsync(REVIEWFLOW_APPLY_REPORT_PATH, JSON.stringify(result, null, 2));
  }} catch (_writeErr) {{}}
  throw e;
}}
'''
    out_path.write_text(script, encoding='utf-8')
    return out_path


def build_run_instructions(plan_json: str | Path, js_path: str | Path, out_md: str | Path) -> Path:
    plan = Path(plan_json).expanduser().resolve()
    js = Path(js_path).expanduser().resolve()
    out = Path(out_md).expanduser().resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(
        f"""# ReviewFlow 本地 Zotero 写回说明

默认本地写回模式使用 **Zotero 7 Local JavaScript API**。

1. 确保 Zotero 7 正在运行。
2. 在 Zotero 中打开 `Tools → Developer → Run JavaScript`。
3. 打开下面这个脚本文件，复制全文并执行：

```text
{js}
```

4. 该脚本会读取下列计划文件：

```text
{plan}
```

5. 运行结束后，右侧会返回 `summary` 与 `report`。

如果你更想使用插件导入，项目仍保留 ReviewFlow Zotero Connector 作为备用入口。
""",
        encoding='utf-8'
    )
    return out
