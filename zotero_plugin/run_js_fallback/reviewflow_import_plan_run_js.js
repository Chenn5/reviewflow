// ReviewFlow Zotero Connector fallback for Zotero 7
//
// 用法：
// 1. 在 Zotero 中打开 Tools → Developer → Run JavaScript
// 2. 修改下面的 PLAN_PATH 为 step10_zotero_update_plan.json 的绝对路径
// 3. 粘贴整个脚本并运行
//
// 注意：此脚本与插件一样，只读取 ReviewFlow 生成的 JSON，并写入 tags + child note。
// 它不连接公网，不连接 ChatGPT，不直接修改 sqlite。

const PLAN_PATH = "/ABSOLUTE/PATH/TO/step10_zotero_update_plan.json";

async function readPlan(path) {
  const text = await IOUtils.readUTF8(path);
  const plan = JSON.parse(text);
  if (!plan || plan.schema_version !== "reviewflow.zotero_update_plan.v1" || !Array.isArray(plan.items)) {
    throw new Error("不是有效的 ReviewFlow Zotero update plan。");
  }
  return plan;
}

function getLibraryIDs() {
  const ids = [];
  try { if (Zotero.Libraries && Zotero.Libraries.userLibraryID) ids.push(Zotero.Libraries.userLibraryID); } catch (_) {}
  try {
    if (Zotero.Groups && Zotero.Groups.getAll) {
      for (const group of Zotero.Groups.getAll()) if (group && group.libraryID) ids.push(group.libraryID);
    }
  } catch (_) {}
  return Array.from(new Set(ids));
}

async function findItemByKey(key) {
  key = (key || "").trim();
  if (!key) return null;
  for (const libraryID of getLibraryIDs()) {
    try {
      const item = Zotero.Items.getByLibraryAndKeyAsync
        ? await Zotero.Items.getByLibraryAndKeyAsync(libraryID, key)
        : Zotero.Items.getByLibraryAndKey(libraryID, key);
      if (item) return item;
    } catch (_) {}
  }
  return null;
}

async function upsertChildNote(parentItem, marker, html) {
  const childIDs = parentItem.getNotes ? parentItem.getNotes() : [];
  for (const childID of childIDs) {
    const child = Zotero.Items.get(childID);
    if (!child) continue;
    const note = child.getNote ? child.getNote() : "";
    if (marker && note && note.includes(marker)) {
      child.setNote(html);
      await child.saveTx();
      return child;
    }
  }
  const noteItem = new Zotero.Item("note");
  noteItem.libraryID = parentItem.libraryID;
  noteItem.parentID = parentItem.id;
  noteItem.setNote(html);
  await noteItem.saveTx();
  return noteItem;
}

function tagList(item) {
  try { return item.getTags().map(t => t.tag).filter(Boolean); } catch (_) { return []; }
}

function tagDiff(currentTags, desiredTags, removePatterns, replaceExisting) {
  const removed = [];
  const kept = [];
  for (const tag of currentTags || []) {
    if (replaceExisting && removePatterns.some(re => re.test(tag))) removed.push(tag);
    else kept.push(tag);
  }
  const toAdd = [];
  const seen = new Set(kept);
  for (const tag of desiredTags || []) {
    if (tag && !seen.has(tag)) { toAdd.push(tag); seen.add(tag); }
  }
  return { removed, toAdd };
}

async function main() {
  const plan = await readPlan(PLAN_PATH);
  const settings = plan.settings || {};
  const replaceExisting = settings.replace_existing_classification_tags !== false;
  const patterns = (settings.remove_tag_patterns || [
    "^RE\\d+",
    "^#{1,2}\\d+(?:\\.\\d+)+$",
    "^AI分类待复核$",
    "^无关$"
  ]).map(p => new RegExp(p));

  const report = {
    schema_version: "reviewflow.zotero_plugin_report.v1",
    mode: "run_js_fallback_applied",
    generated_at: new Date().toISOString(),
    counts: { total: 0, updated: 0, skipped: 0, errors: 0, tags_added: 0, tags_removed: 0, notes_upserted: 0 },
    rows: []
  };

  for (const entry of plan.items || []) {
    const row = {
      row_index: entry.row_index || null,
      ref_id: entry.ref_id || "",
      zotero_key: (entry.zotero_key || "").trim(),
      title: entry.title || "",
      status: "updated",
      message: "",
      added_tags: [],
      removed_tags: [],
      note_key: ""
    };
    report.counts.total += 1;
    try {
      if (!row.zotero_key) throw new Error("missing zotero_key");
      const item = await findItemByKey(row.zotero_key);
      if (!item) throw new Error("item not found by key");
      if (item.isAttachment && item.isAttachment()) throw new Error("key points to attachment, not parent item");

      const diff = tagDiff(tagList(item), entry.add_tags || [], patterns, replaceExisting);
      for (const tag of diff.removed) item.removeTag(tag);
      for (const tag of entry.add_tags || []) if (tag && typeof tag === "string") item.addTag(tag);
      await item.saveTx();

      row.added_tags = diff.toAdd;
      row.removed_tags = diff.removed;
      report.counts.tags_added += diff.toAdd.length;
      report.counts.tags_removed += diff.removed.length;

      if (entry.note && entry.note.enabled !== false && entry.note.html) {
        const note = await upsertChildNote(item, entry.note.marker, entry.note.html);
        row.note_key = note && note.key ? note.key : "";
        report.counts.notes_upserted += 1;
      }
      report.counts.updated += 1;
    } catch (err) {
      row.status = "error";
      row.message = err && err.message ? err.message : String(err);
      report.counts.skipped += 1;
      report.counts.errors += 1;
    }
    report.rows.push(row);
  }

  const reportPath = PLAN_PATH.replace(/\.json$/i, "_run_js_report.json");
  await IOUtils.writeUTF8(reportPath, JSON.stringify(report, null, 2));
  return `ReviewFlow fallback completed.
Updated: ${report.counts.updated}
Skipped: ${report.counts.skipped}
Errors: ${report.counts.errors}
Report: ${reportPath}`;
}

return await main();
