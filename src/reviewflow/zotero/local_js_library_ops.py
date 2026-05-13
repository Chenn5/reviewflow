from __future__ import annotations

from pathlib import Path


def build_library_ops_apply_script(bundle_json: str | Path, out_js: str | Path, *, dry_run: bool = False) -> Path:
    bundle = Path(bundle_json).expanduser().resolve()
    out = Path(out_js).expanduser().resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    template = r'''// ReviewFlow local library-ops apply script
// Legacy diagnostic artifact. Watcher auto-writeback uses the ReviewFlow Zotero Connector bridge.
const REVIEWFLOW_BUNDLE_PATH = "__BUNDLE_PATH__";
const REVIEWFLOW_APPLY_REPORT_PATH = "__REPORT_PATH__";
const REVIEWFLOW_DRY_RUN = __DRY_RUN__;

function _rfString(v) { return v === null || v === undefined ? "" : String(v).trim(); }

function _rfReadJSON(path) {
  return Zotero.File.getContentsAsync(path).then(text => JSON.parse(text));
}

function _rfFile(path) {
  return Zotero.File.pathToFile(path);
}

function _rfFindItemByKey(libraryID, key) {
  try { return Zotero.Items.getByLibraryAndKey(libraryID, key); } catch (e) { return null; }
}

async function _rfFindByDOI(libraryID, doi) {
  const q = _rfString(doi);
  if (!q) return null;
  const s = new Zotero.Search();
  s.libraryID = libraryID;
  s.addCondition('DOI', 'is', q);
  const ids = await s.search();
  if (ids && ids.length) return Zotero.Items.get(ids[0]);
  return null;
}

async function _rfEnsureItem(libraryID, op) {
  if (op.item_key) {
    const existing = _rfFindItemByKey(libraryID, op.item_key);
    if (existing) {
      await _rfFillMissingMetadata(existing, op.desired || {});
      return existing;
    }
  }
  if (op.doi) {
    const byDOI = await _rfFindByDOI(libraryID, op.doi);
    if (byDOI) {
      await _rfFillMissingMetadata(byDOI, op.desired || {});
      return byDOI;
    }
  }
  if (op.action !== 'ensure_item') {
    throw new Error('item_not_found:' + (op.item_key || op.doi || op.title || 'unknown'));
  }

  const desired = op.desired || {};
  let item = new Zotero.Item(desired.itemType || 'journalArticle');
  item.libraryID = libraryID;
  const fields = desired.fields || {};
  for (const [field, value] of Object.entries(fields)) {
    if (_rfString(value)) {
      try { item.setField(field, _rfString(value)); } catch (e) {}
    }
  }
  if (Array.isArray(desired.creators) && desired.creators.length) {
    try { item.setCreators(desired.creators); } catch (e) {}
  }
  if (!REVIEWFLOW_DRY_RUN) {
    await item.saveTx();
  }
  return item;
}

async function _rfFillMissingMetadata(item, desired) {
  if (!item || !desired) return false;
  let changed = false;
  const fields = desired.fields || {};
  for (const [field, value] of Object.entries(fields)) {
    const text = _rfString(value);
    if (!text) continue;
    let current = "";
    try { current = _rfString(item.getField(field)); } catch (e) {}
    if (!current) {
      try {
        if (!REVIEWFLOW_DRY_RUN) item.setField(field, text);
        changed = true;
      } catch (e) {}
    }
  }
  if (Array.isArray(desired.creators) && desired.creators.length) {
    let currentCreators = [];
    try { currentCreators = item.getCreators ? item.getCreators() : []; } catch (e) {}
    if (!currentCreators || !currentCreators.length) {
      try {
        if (!REVIEWFLOW_DRY_RUN) item.setCreators(desired.creators);
        changed = true;
      } catch (e) {}
    }
  }
  if (changed && !REVIEWFLOW_DRY_RUN) await item.saveTx();
  return changed;
}

function _rfCacheItem(itemCache, op, item) {
  for (const key of [item && item.key, op.item_key, op.doi, op.title]) {
    const k = _rfString(key);
    if (k) itemCache.set(k, item);
  }
}

function _rfTagNames(item) {
  const tags = item.getTags ? item.getTags() : [];
  return (tags || []).map(t => typeof t === 'string' ? t : (t && t.tag ? t.tag : '')).filter(Boolean);
}

async function _rfAddTags(item, tags) {
  const existing = new Set(_rfTagNames(item));
  const added = [];
  for (const tag of (tags || [])) {
    const t = _rfString(tag);
    if (t && !existing.has(t)) {
      added.push(t);
      if (!REVIEWFLOW_DRY_RUN) item.addTag(t);
      existing.add(t);
    }
  }
  if (added.length && !REVIEWFLOW_DRY_RUN) await item.saveTx();
  return added;
}

function _rfCollectionPath(collection) {
  const names = [];
  let current = collection;
  while (current) {
    names.unshift(_rfString(current.name));
    current = current.parentID ? Zotero.Collections.get(current.parentID) : null;
  }
  return names.filter(Boolean).join('/');
}

async function _rfResolveCollection(libraryID, collectionRef) {
  const ref = _rfString(collectionRef);
  if (!ref) return null;
  const library = Zotero.Libraries.get(libraryID);
  if (library && library.waitForDataLoad) {
    await library.waitForDataLoad('collection');
  }
  const keyRef = ref.startsWith('key:') ? ref.slice(4).trim() : '';
  const collections = Zotero.Collections.getByLibrary(libraryID, true, false) || [];
  for (const collection of collections) {
    if (_rfString(collection.key) === ref || (keyRef && _rfString(collection.key) === keyRef)) {
      return collection;
    }
  }
  const wantedPath = ref.split('/').map(x => x.trim()).filter(Boolean).join('/');
  const matches = collections.filter(collection => {
    const name = _rfString(collection.name);
    if (name === ref) return true;
    return wantedPath && _rfCollectionPath(collection) === wantedPath;
  });
  if (matches.length === 1) return matches[0];
  if (!matches.length) {
    throw new Error('target_collection_not_found:' + ref);
  }
  throw new Error('target_collection_ambiguous:' + ref + ' => ' + matches.map(_rfCollectionPath).join('; '));
}

async function _rfAddToCollection(item, collectionRef) {
  const collection = await _rfResolveCollection(item.libraryID, collectionRef);
  if (!collection) return { status: 'skipped', details: '' };
  const current = item.getCollections ? item.getCollections(true) : [];
  if (current.includes(collection.id)) {
    return { status: 'already_present', details: _rfCollectionPath(collection) + ' (' + collection.key + ')' };
  }
  if (!REVIEWFLOW_DRY_RUN) {
    item.addToCollection(collection.id);
    await item.saveTx();
  }
  return { status: REVIEWFLOW_DRY_RUN ? 'dry_run' : 'added_to_collection', details: _rfCollectionPath(collection) + ' (' + collection.key + ')' };
}

async function _rfUpsertNote(parentItem, noteCfg) {
  const marker = _rfString(noteCfg.marker);
  const desired = _rfString(noteCfg.html);
  if (!marker || !desired) return { status: 'skipped', key: '' };
  const noteIDs = parentItem.getNotes ? parentItem.getNotes() : [];
  for (const noteID of noteIDs) {
    let note = Zotero.Items.get(noteID);
    if (!note) continue;
    const html = note.getNote ? note.getNote() : '';
    if (html && html.includes(marker)) {
      if (!REVIEWFLOW_DRY_RUN) {
        note.setNote(desired);
        await note.saveTx();
      }
      return { status: 'updated', key: note.key || '' };
    }
  }
  if (!REVIEWFLOW_DRY_RUN) {
    let note = new Zotero.Item('note');
    note.libraryID = parentItem.libraryID;
    note.parentID = parentItem.id;
    note.setNote(desired);
    await note.saveTx();
    return { status: 'created', key: note.key || '' };
  }
  return { status: 'dry-run', key: '' };
}

function _rfCompactDoi(doi) {
  return _rfString(doi).toLowerCase().replace(/^https?:\/\/(?:dx\.)?doi\.org\//, '').replace(/^doi:\s*/, '').replace(/[^a-z0-9]+/g, '');
}

function _rfBasename(path) {
  const p = _rfString(path);
  if (!p) return "";
  try {
    if (typeof PathUtils !== "undefined" && PathUtils.filename) return PathUtils.filename(p);
  } catch (e) {}
  const parts = p.split(/[\\/]/).filter(Boolean);
  return parts.length ? parts[parts.length - 1] : p;
}

async function _rfAttachFile(parentItem, filePath, title, sha256, doi) {
  const p = _rfString(filePath);
  if (!p) return { status: 'skipped', key: '' };
  const hashTag = _rfString(sha256) ? 'reviewflow:sha256:' + _rfString(sha256) : '';
  const doiCompact = _rfCompactDoi(doi);
  const doiTag = doiCompact ? 'reviewflow:doi:' + doiCompact : '';
  const existingChildren = parentItem.getAttachments ? parentItem.getAttachments() : [];
  for (const childID of existingChildren) {
    const child = Zotero.Items.get(childID);
    if (!child) continue;
    const cpath = _rfString(child.getField && child.getField('path'));
    const ctitle = _rfString(child.getField && child.getField('title'));
    const childTags = new Set(_rfTagNames(child));
    if (hashTag && childTags.has(hashTag)) {
      return { status: 'already_present', key: child.key || '', warning: 'duplicate_sha256' };
    }
    if (doiTag && childTags.has(doiTag)) {
      return { status: 'already_present', key: child.key || '', warning: 'duplicate_doi' };
    }
    if (doiCompact) {
      const childHay = (cpath + ' ' + ctitle + ' ' + _rfString(child.getField && child.getField('filename'))).toLowerCase().replace(/[^a-z0-9]+/g, '');
      if (childHay.includes(doiCompact)) {
        return { status: 'already_present', key: child.key || '', warning: 'duplicate_doi_filename' };
      }
    }
    if (cpath.endsWith(_rfBasename(p)) || (title && ctitle === _rfString(title))) {
      return { status: 'already_present', key: child.key || '' };
    }
  }
  if (REVIEWFLOW_DRY_RUN) return { status: 'dry-run', key: '' };
  const file = _rfFile(p);
  const att = await Zotero.Attachments.importFromFile({ file, libraryID: parentItem.libraryID, parentItemID: parentItem.id, title: _rfString(title) || _rfBasename(p) });
  if (att && (hashTag || doiTag)) {
    if (hashTag) att.addTag(hashTag);
    if (doiTag) att.addTag(doiTag);
    await att.saveTx();
  }
  return { status: 'attached', key: att && att.key ? att.key : '' };
}

async function run() {
  const bundle = await _rfReadJSON(REVIEWFLOW_BUNDLE_PATH);
  const libraryID = Zotero.Libraries.userLibraryID;
  const report = [];
  const itemCache = new Map();
  for (const op of (bundle.operations || [])) {
    const row = { action: op.action, item_key: _rfString(op.item_key), doi: _rfString(op.doi), status: '', details: '' };
    try {
      let item = null;
      if (op.action === 'ensure_item') {
        item = await _rfEnsureItem(libraryID, op);
        row.item_key = item.key || row.item_key;
        _rfCacheItem(itemCache, op, item);
        row.status = REVIEWFLOW_DRY_RUN ? 'dry_run' : 'ensured';
      } else {
        item = itemCache.get(op.item_key || op.doi || op.title) || await _rfEnsureItem(libraryID, op);
        row.item_key = item.key || row.item_key;
        _rfCacheItem(itemCache, op, item);
        if (op.action === 'add_tags') {
          const added = await _rfAddTags(item, op.add_tags || []);
          row.status = REVIEWFLOW_DRY_RUN ? 'dry_run' : 'tagged';
          row.details = added.join(';');
        } else if (op.action === 'add_to_collection') {
          const res = await _rfAddToCollection(item, op.target_collection || '');
          row.status = res.status;
          row.details = res.details || '';
        } else if (op.action === 'upsert_note') {
          const res = await _rfUpsertNote(item, op.note || {});
          row.status = res.status;
          row.details = res.key || '';
        } else if (op.action === 'attach_pdf') {
          const res = await _rfAttachFile(item, op.file_path || '', op.title_override || op.title || 'Full text PDF', op.sha256 || '', op.doi || '');
          row.status = res.status;
          row.details = [res.key || '', res.warning || ''].filter(Boolean).join(';');
        } else {
          row.status = 'skipped';
        }
      }
    } catch (e) {
      row.status = 'error';
      row.details = e && e.message ? e.message : String(e);
    }
    report.push(row);
  }
  return { summary: { total: report.length, ok: report.filter(r => r.status !== 'error').length, errors: report.filter(r => r.status === 'error').length, dry_run: REVIEWFLOW_DRY_RUN }, report };
}

const result = await run();
try {
  await Zotero.File.putContentsAsync(REVIEWFLOW_APPLY_REPORT_PATH, JSON.stringify(result, null, 2));
} catch (e) {}
return result;
'''
    report = out.with_name("local_apply_report.json")
    script = (
        template
        .replace('__BUNDLE_PATH__', str(bundle).replace('\\', '/'))
        .replace('__REPORT_PATH__', str(report).replace('\\', '/'))
        .replace('__DRY_RUN__', str(bool(dry_run)).lower())
    )
    out.write_text(script, encoding='utf-8')
    return out


def build_library_ops_instructions(bundle_json: str | Path, js_path: str | Path, out_md: str | Path) -> Path:
    bundle = Path(bundle_json).expanduser().resolve()
    js = Path(js_path).expanduser().resolve()
    out = Path(out_md).expanduser().resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(
        f"""# ReviewFlow 本地 library ops 执行说明

默认执行路径：ReviewFlow Zotero Connector bridge（watcher 自动写回）。

1. 打开 Zotero 7，并确认 ReviewFlow Zotero Connector 已启用。
2. 让 watcher 或 `apply-execution --auto-apply-zotero` 写回下列 bundle。
3. 旁路诊断脚本路径：

```text
{js}
```

4. 该脚本会读取下列 bundle：

```text
{bundle}
```

5. 返回值会包含 summary 和逐条 report。

说明：
- 这是 ReviewFlow 当前默认的本地优先写入路径；不需要 Zotero Web API key。
- 如果你仍希望使用 ReviewFlow Connector 插件，可把 bundle 中的信息转换成备用导入计划。
""",
        encoding='utf-8',
    )
    return out
