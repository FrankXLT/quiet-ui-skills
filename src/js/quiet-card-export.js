/* Quiet UI v9.6.0 — Card Export (Chart/Table Toggle, Copy TSV, Copy for AI) & Civic Brief Controls */
(() => {
  if (typeof window === 'undefined' || typeof document === 'undefined' || !document || typeof document.addEventListener !== 'function' || window.__quietCardExportInit) return;
  window.__quietCardExportInit = true;
  const _qe = window.QuietEvidence;
  let _localCtrl = null;
  var sig = (_qe && typeof _qe.getSignal === 'function') ? _qe.getSignal('quiet-card-export') : undefined;
  if (!sig && typeof AbortController === 'function') {
    _localCtrl = new AbortController();
    if (_qe && typeof _qe.registerController === 'function') _qe.registerController(_localCtrl);
    sig = _localCtrl.signal;
  }
  const evOpt = sig ? { signal: sig } : undefined;
  let toggleSeq = 0;

  function writeClipboard(text) {
    if (navigator.clipboard && typeof navigator.clipboard.writeText === 'function') return navigator.clipboard.writeText(text).catch(() => fallbackCopy(text));
    return fallbackCopy(text);
  }

  function fallbackCopy(text) {
    return new Promise((resolve, reject) => {
      const prev = document.activeElement;
      const ta = document.createElement('textarea');
      try {
        ta.value = text;
        ta.setAttribute('readonly', '');
        ta.style.cssText = 'position:fixed;top:0;left:0;opacity:0;pointer-events:none';
        document.body.appendChild(ta);
        ta.focus({ preventScroll: true });
        ta.select();
        ta.setSelectionRange(0, text.length);
        if (document.execCommand('copy')) resolve();
        else reject(new Error('Clipboard copy rejected'));
      } catch (err) {
        reject(err);
      } finally {
        ta.remove();
        if (prev && typeof prev.focus === 'function') prev.focus({ preventScroll: true });
      }
    });
  }

  function announceStatus(card, label, isErr, triggerBtn) {
    if (triggerBtn && triggerBtn.classList && triggerBtn.classList.contains('va-footer-copy-link')) {
      const txtEl = triggerBtn.querySelector('.va-copy-link-label') || triggerBtn;
      clearTimeout(triggerBtn._qeBtnTimer);
      txtEl.textContent = label;
      triggerBtn.classList.toggle('is-copied', !isErr);
      triggerBtn.classList.toggle('is-error', !!isErr);
      triggerBtn._qeBtnTimer = setTimeout(() => {
        txtEl.textContent = 'Copy for AI';
        triggerBtn.classList.remove('is-copied', 'is-error');
      }, 2800);
    }
    const status = card.querySelector('.va-copy-status, .qe-copy-status');
    if (!status) return;
    toggleSeq = (toggleSeq + 1) % 2;
    status.textContent = label + (toggleSeq ? '\u00A0' : '');
    status.classList.add('is-visible');
    status.classList.toggle('is-error', !!isErr);
    clearTimeout(status._qeTimer);
    status._qeTimer = setTimeout(() => { status.classList.remove('is-visible', 'is-error'); status.textContent = ''; }, 2800);
  }

  let syncScheduled = false;
  const _cueObserver = typeof ResizeObserver === 'function'
    ? new ResizeObserver((entries) => entries.forEach((e) => e.target.classList.toggle('has-overflow', e.target.scrollWidth > e.target.clientWidth + 2)))
    : null;
  function syncScrollCues() {
    syncScheduled = false;
    document.querySelectorAll('.va-diverging-scroll').forEach((el) => {
      if (_cueObserver && !el._qeObserved) { el._qeObserved = true; _cueObserver.observe(el); }
      el.classList.toggle('has-overflow', el.scrollWidth > el.clientWidth + 2);
    });
  }
  const safeRaf = (fn) => (typeof requestAnimationFrame === 'function' ? requestAnimationFrame(fn) : setTimeout(fn, 0));
  const notifyInspect = (el) => { if (el && window.QuietInspect && typeof window.QuietInspect.notify === 'function') window.QuietInspect.notify(el); };
  function scheduleSyncScrollCues() { if (!syncScheduled) { syncScheduled = true; safeRaf(syncScrollCues); } }
  const normalizeMode = (m) => (m === 'table' || m === 'json' ? m : 'plot');
  function buildJsonSlice(p) {
    const o = p && typeof p === 'object' ? p : {};
    return { title: o.title || '', receipt: o.receipt || {}, headers: Array.isArray(o.headers) ? o.headers : [], rows: Array.isArray(o.rows) ? o.rows.slice(0, 20) : [], series: Array.isArray(o.series) ? o.series : [] };
  }
  function setCardMode(card, mode) {
    if (!card) return;
    const nextMode = normalizeMode(mode);
    const chartPanel = card.querySelector('.va-card-chart-panel');
    const tablePanel = card.querySelector('.va-card-table-panel');
    const jsonPanel = card.querySelector('.va-card-json-panel');
    if (!chartPanel || (!tablePanel && !jsonPanel) || (nextMode === 'table' && !tablePanel) || (nextMode === 'json' && !jsonPanel)) return;
    const isPlot = nextMode === 'plot';
    chartPanel.hidden = !isPlot;
    if (tablePanel) (nextMode === 'table' ? tablePanel.removeAttribute('hidden') : tablePanel.setAttribute('hidden', 'until-found'));
    if (jsonPanel) (nextMode === 'json' ? jsonPanel.removeAttribute('hidden') : jsonPanel.setAttribute('hidden', 'until-found'));
    const switcher = card.querySelector('.va-chart-table-switch');
    if (switcher) switcher.setAttribute('data-qe-mode', nextMode);
    card.querySelectorAll('[data-qe-view]').forEach((btn) => {
      const active = normalizeMode(btn.getAttribute('data-qe-view')) === nextMode;
      btn.setAttribute('aria-pressed', active ? 'true' : 'false');
      btn.classList.toggle('is-active', active);
    });
    const edToggle = card.querySelector('[data-qe-editorial-toggle]');
    if (edToggle) {
      const on = nextMode === 'table';
      edToggle.textContent = on ? 'Show plot' : 'Show data table';
      const tid = on ? chartPanel.id : (tablePanel ? tablePanel.id : '');
      if (tid) edToggle.setAttribute('aria-controls', tid);
    }
    const edJson = card.querySelector('[data-qe-editorial-json]');
    if (edJson) {
      const on = nextMode === 'json';
      edJson.textContent = on ? 'Show plot' : 'Inspect JSON';
      const jid = on ? chartPanel.id : (jsonPanel ? jsonPanel.id : '');
      if (jid) edJson.setAttribute('aria-controls', jid);
    }
    if (isPlot && window.QuietEChartsAdapter && typeof window.QuietEChartsAdapter.refresh === 'function') {
      safeRaf(() => window.QuietEChartsAdapter.refresh(card.ownerDocument || document));
    }
    scheduleSyncScrollCues();
  }
  function readPayload(card) {
    const el = card && card.querySelector ? card.querySelector('script.qe-export-payload') : null;
    if (!el) return null;
    try { return JSON.parse(el.textContent || '{}'); } catch (_err) { return null; }
  }
  document.addEventListener('beforematch', (e) => {
    const panel = e.target && e.target.closest ? e.target.closest('.va-card-table-panel, .va-card-json-panel') : null;
    if (!panel) return;
    const card = panel.closest('.va-figure-card, .qe-figure, .va-qe-card');
    if (card) setCardMode(card, panel.classList.contains('va-card-json-panel') ? 'json' : 'table');
  }, evOpt);
  document.addEventListener('click', (e) => {
    if (!e.target || typeof e.target.closest !== 'function') return;
    const viewBtn = e.target.closest('[data-qe-view]');
    if (viewBtn) {
      const card = viewBtn.closest('.va-figure-card, .qe-figure, .va-qe-card');
      if (card) setCardMode(card, viewBtn.getAttribute('data-qe-view'));
      return;
    }
    const edBtn = e.target.closest('[data-qe-editorial-toggle], [data-qe-editorial-json], [data-qe-editorial-return]');
    if (edBtn) {
      const card = edBtn.closest('.va-figure-card, .qe-figure, .va-qe-card');
      if (!card) return;
      if (edBtn.hasAttribute('data-qe-editorial-return')) {
        const fromJson = Boolean(edBtn.closest('.va-card-json-panel'));
        setCardMode(card, 'plot');
        const mainToggle = card.querySelector(fromJson ? '[data-qe-editorial-json]' : '[data-qe-editorial-toggle]');
        if (mainToggle && mainToggle.focus) mainToggle.focus();
      } else if (edBtn.hasAttribute('data-qe-editorial-json')) {
        const jp = card.querySelector('.va-card-json-panel');
        setCardMode(card, (jp && !jp.hasAttribute('hidden')) ? 'plot' : 'json');
      } else {
        const tp = card.querySelector('.va-card-table-panel');
        setCardMode(card, (tp && !tp.hasAttribute('hidden')) ? 'plot' : 'table');
      }
      return;
    }
    const copyBtn = e.target.closest('[data-qe-copy]');
    if (copyBtn) {
      const card = copyBtn.closest('.va-figure-card, .qe-figure, .va-qe-card');
      const payload = card ? readPayload(card) : null;
      if (!payload) return;
      const kind = copyBtn.getAttribute('data-qe-copy');
      const text = kind === 'ai' ? (payload.markdown || payload.tsv || '')
        : (kind === 'json' ? JSON.stringify(buildJsonSlice(payload), null, 2).replace(/</g, '\\u003c').replace(/>/g, '\\u003e') : (payload.tsv || ''));
      if (!text) return;
      const okMsg = kind === 'ai' ? 'Copied for AI' : (kind === 'json' ? 'Copied JSON' : 'Copied data');
      writeClipboard(text).then(() => announceStatus(card, okMsg, false, copyBtn), () => announceStatus(card, 'Copy failed', true, copyBtn));
      return;
    }
    const hexTile = e.target.closest('.va-hex-tile');
    if (hexTile) { activateHexTile(hexTile); return; }
    const scopeBtn = e.target.closest('[data-v22-scope]');
    if (scopeBtn) applyBriefScope(scopeBtn.closest('.va-question-brief'), scopeBtn.getAttribute('data-v22-scope'));
  }, evOpt);
  document.addEventListener('change', (e) => {
    const sel = e.target && e.target.closest ? e.target.closest('[data-v22-scope-select]') : null;
    if (sel) applyBriefScope(sel.closest('.va-question-brief'), sel.value);
  }, evOpt);
  document.addEventListener('submit', (e) => {
    if (e.target && e.target.closest && e.target.closest('.va-schema-form')) e.preventDefault();
  }, evOpt);
  document.addEventListener('keydown', (e) => {
    if (e.key !== 'Enter' && e.key !== ' ') return;
    const hexTile = e.target && e.target.closest ? e.target.closest('.va-hex-tile') : null;
    if (hexTile) { e.preventDefault(); activateHexTile(hexTile); }
  }, evOpt);
  function updateHexRing(svg, tile) {
    const ring = svg ? svg.querySelector('.va-hex-focus-ring') : null;
    if (!ring) return;
    const poly = tile ? tile.querySelector('polygon') : null;
    const pts = poly ? poly.getAttribute('points') : '';
    if (pts) { ring.setAttribute('points', pts); ring.removeAttribute('visibility'); }
    else { ring.setAttribute('points', ''); ring.setAttribute('visibility', 'hidden'); }
  }

  function syncEditorialScopeReceipt(card, scopeText) {
    if (!card || !scopeText) return;
    const scopeStr = String(scopeText);
    card.querySelectorAll('[data-receipt-field="wired_inputs"]').forEach((el) => { el.textContent = scopeStr; });
    const payloadEl = card.querySelector('script.qe-export-payload');
    const payload = readPayload(card);
    if (payload && payloadEl) {
      const prevRec = payload.receipt && typeof payload.receipt === 'object' ? payload.receipt : {};
      payload.receipt = Object.assign({}, prevRec, { wired_inputs: [scopeStr], active_scope: scopeStr });
      payloadEl.textContent = JSON.stringify(payload).replace(/</g, '\\u003c').replace(/>/g, '\\u003e');
      const jsonText = JSON.stringify(buildJsonSlice(payload), null, 2);
      card.querySelectorAll('[data-qe-json-code]').forEach((el) => { el.textContent = jsonText; });
    }
    notifyInspect(card);
  }

  function activateHexTile(tile) {
    const stage = tile.closest('.va-figure-card, .qe-figure, .va-qe-card, .va-hex-stage') || tile.parentElement;
    if (!stage) return;
    stage.querySelectorAll('.va-hex-tile.is-selected').forEach((n) => n.classList.remove('is-selected'));
    tile.classList.add('is-selected');
    updateHexRing(tile.closest('svg'), tile);
    const card = tile.closest('.va-figure-card, .qe-figure, .va-qe-card') || stage.parentElement;
    const nm = tile.getAttribute('data-state-name') || '';
    const ab = tile.getAttribute('data-state') || '';
    const ro = card ? card.querySelector('.va-hex-readout') : null;
    if (ro) {
      const fv = tile.getAttribute('data-full-value') || tile.getAttribute('data-value') || '';
      const note = tile.getAttribute('data-note') || '';
      ro.textContent = `${nm} (${ab}): ${fv}${note ? ' · ' + note : ''}`;
    }
    syncEditorialScopeReceipt(card, ab ? `state=${ab}${nm ? ` (${nm})` : ''}` : nm);
  }

  function applyBriefScope(root, scope) {
    if (!root || !scope) return;
    const sel = root.querySelector('[data-v22-scope-select]');
    if (sel && sel.value !== scope) sel.value = scope;
    root.querySelectorAll('[data-v22-scope]').forEach((b) => {
      const on = b.getAttribute('data-v22-scope') === scope;
      b.setAttribute('aria-pressed', on ? 'true' : 'false');
      b.classList.toggle('is-active', on);
    });
    const payloadEl = root.querySelector('script.v22-scope-payload');
    if (!payloadEl) return;
    let scopes = {};
    try { scopes = JSON.parse(payloadEl.textContent || '{}'); } catch (_err) { return; }
    const d = scopes[scope];
    if (!d) return;
    const lead = root.querySelector('[data-v22-lead]');
    if (lead) {
      const span = document.createElement('span');
      span.className = 'va-lead-highlight';
      span.textContent = d.lead_clause || '';
      lead.replaceChildren(span, document.createTextNode(' ' + (d.lead_rest || '')));
    }
    const stats = Array.isArray(d.callouts) ? d.callouts : [];
    root.querySelectorAll('[data-v22-callout]').forEach((box, idx) => {
      const s = stats[idx];
      if (!s) return;
      const numEl = box.querySelector('.va-callout-num');
      const descEl = box.querySelector('.va-callout-desc');
      if (numEl) numEl.textContent = s.num || '';
      if (descEl) descEl.textContent = s.desc || '';
    });
    const card = root.querySelector('[data-qe-card="v22-reading-hex-map"], .va-figure-card, .qe-figure, .va-qe-card') || root.closest('.va-figure-card, .qe-figure, .va-qe-card');
    syncEditorialScopeReceipt(card, `scope=${scope}`);
    const formProd = root.querySelector('.va-schema-form[data-producer]')?.getAttribute('data-producer') || '';
    const essays = new Set(root.querySelectorAll('#v22-reading-essay, #v22-mobility-essay, [data-backing-kind="markdown"]'));
    if (root.parentElement) root.parentElement.querySelectorAll('#v22-reading-essay, #v22-mobility-essay, [data-backing-kind="markdown"]').forEach((el) => essays.add(el));
    const pMd = root.closest('[data-backing-kind="markdown"]');
    if (pMd) essays.add(pMd);
    essays.forEach((el) => {
      const cur = (el.dataset.producer || formProd || `/api/v9/civic/${el.id || 'brief'}`).replace(/([?&])scope=[^&]*/g, '').replace(/[?&]$/, '');
      el.dataset.producer = d.producer || `${cur}${cur.includes('?') ? '&' : '?'}scope=${scope}`;
      notifyInspect(el);
    });
    if (d.focus_state) {
      const tile = Array.from(root.querySelectorAll('.va-hex-tile')).find((el) => el.getAttribute('data-state') === d.focus_state);
      if (tile) activateHexTile(tile);
    } else {
      root.querySelectorAll('.va-hex-tile.is-selected').forEach((n) => n.classList.remove('is-selected'));
      updateHexRing(root.querySelector('.va-hex-map-svg'), null);
      const ro = root.querySelector('#v22-map .va-hex-readout, .va-hex-readout');
      if (ro) {
        const msg = d.focus_summary || '';
        const idx = msg.indexOf(' · Select ');
        const sp = document.createElement('span');
        sp.className = 'va-hex-prompt';
        if (idx >= 0) { sp.textContent = msg.slice(idx); ro.replaceChildren(document.createTextNode(msg.slice(0, idx)), sp); }
        else { sp.textContent = msg || 'Select any state hex tile to inspect exact rate and bin.'; ro.replaceChildren(sp); }
      }
    }
  }

  const NUM_CELL_RE = /^[+\-\u2212±$]?\s*\d[\d,]*(?:\.\d+)?(?:\s*(?:%|pp|B|M|k|bps|V|s|ms|kW))?$/;

  function isNumericCol(rows, ci) {
    if (ci === 0) return false;
    let seen = false;
    for (let i = 0; i < rows.length; i += 1) {
      const txt = String(rows[i][ci] ?? '').trim();
      if (!txt || txt === '—') continue;
      if (!NUM_CELL_RE.test(txt)) return false;
      seen = true;
    }
    return seen;
  }

  function buildExportStrings(title, subtitle, note, source, headers, rows) {
    const tsvCell = (v) => String(v).replace(/[\t\r\n]/g, ' ');
    const mdCell = (v) => String(v).replace(/\|/g, '/').replace(/[\r\n]/g, ' ');
    const tsv = [headers.map(tsvCell).join('\t'), ...rows.map((r) => r.map(tsvCell).join('\t'))].join('\n');
    const md = [`### ${title}`];
    if (subtitle) md.push(`_${subtitle}_`);
    if (headers.length && rows.length) {
      md.push('', `| ${headers.map(mdCell).join(' | ')} |`, `| ${headers.map(() => '---').join(' | ')} |`, ...rows.map((r) => `| ${r.map(mdCell).join(' | ')} |`));
    }
    if (note) md.push(`\n**Note:** ${note}`);
    if (source) md.push(`**Source:** ${source}`);
    return { tsv, markdown: md.join('\n') };
  }

  function rebuildCardTable(cardEl, headers, rows, title) {
    const table = cardEl.querySelector('.va-card-table-panel table.qe-table, table.qe-table');
    if (!table) return;
    const cap = table.querySelector('caption');
    if (cap && title) cap.textContent = title;
    const numCols = headers.map((_, ci) => isNumericCol(rows, ci));
    const thead = table.querySelector('thead') || table.appendChild(document.createElement('thead'));
    const tbody = table.querySelector('tbody') || table.appendChild(document.createElement('tbody'));
    const hRow = document.createElement('tr');
    headers.forEach((h, ci) => {
      const th = document.createElement('th');
      th.setAttribute('scope', 'col');
      if (numCols[ci]) th.className = 'num';
      th.textContent = h;
      hRow.appendChild(th);
    });
    thead.replaceChildren(hRow);
    tbody.replaceChildren(...rows.map((r) => {
      const tr = document.createElement('tr');
      r.forEach((c, ci) => {
        const cell = document.createElement(ci === 0 ? 'th' : 'td');
        if (ci === 0) cell.setAttribute('scope', 'row');
        else { if (numCols[ci]) cell.className = 'num'; if (headers[ci] !== undefined) cell.setAttribute('data-label', headers[ci]); }
        cell.textContent = c;
        tr.appendChild(cell);
      });
      return tr;
    }));
  }

  function updateCardBacking(cardEl, next) {
    if (!cardEl || !next || typeof next !== 'object') return null;
    const prev = readPayload(cardEl) || {};
    const headers = Array.isArray(next.headers) ? next.headers.map((h) => String(h ?? '')) : (Array.isArray(prev.headers) ? prev.headers : []);
    const rows = Array.isArray(next.rows)
      ? next.rows.map((r) => (Array.isArray(r) ? r.map((c) => (c === null || c === undefined || c === '' ? '—' : String(c))) : []))
      : (Array.isArray(prev.rows) ? prev.rows : []);
    const title = String((next.title !== undefined ? next.title : prev.title) || 'Quiet Evidence Figure');
    const subtitle = String((next.subtitle !== undefined ? next.subtitle : prev.subtitle) || '');
    const note = String((next.note !== undefined ? next.note : prev.note) || '');
    const source = String((next.source !== undefined ? next.source : prev.source) || '');
    const series = next.series !== undefined ? next.series : (prev.series !== undefined ? prev.series : []);
    const pRec = prev.receipt && typeof prev.receipt === 'object' ? prev.receipt : {};
    const nRec = next.receipt && typeof next.receipt === 'object' ? next.receipt : {};
    const wiredRaw = nRec.wired_inputs !== undefined ? nRec.wired_inputs : pRec.wired_inputs;
    const wiredInputs = Array.isArray(wiredRaw) ? wiredRaw.map(String) : (wiredRaw ? [String(wiredRaw)] : ['static spec']);
    const rawCount = nRec.sample_count !== undefined && nRec.sample_count !== null ? Number(nRec.sample_count) : rows.length;
    const count = Number.isFinite(rawCount) ? rawCount : rows.length;
    const backingKind = String(nRec.backing_kind ?? next.backing_kind ?? pRec.backing_kind ?? cardEl.dataset?.backingKind ?? '').trim();
    const receipt = {
      producer: String(nRec.producer ?? next.producer ?? pRec.producer ?? cardEl.dataset?.producer ?? 'compile_evidence.py'),
      schema: String(nRec.schema ?? next.schema ?? pRec.schema ?? cardEl.dataset?.schema ?? '$schema'),
      wired_inputs: wiredInputs,
      freshness: String(nRec.freshness ?? pRec.freshness ?? 'Build snapshot'),
      sample_count: count,
    };
    if (backingKind) receipt.backing_kind = backingKind;
    if (cardEl.dataset) {
      if (nRec.producer !== undefined || next.producer !== undefined) cardEl.dataset.producer = receipt.producer;
      if (nRec.schema !== undefined || next.schema !== undefined) cardEl.dataset.schema = receipt.schema;
      if (nRec.backing_kind !== undefined || next.backing_kind !== undefined) cardEl.dataset.backingKind = backingKind;
    }
    const { tsv, markdown } = buildExportStrings(title, subtitle, note, source, headers, rows);
    const merged = { title, subtitle, note, source, tsv, markdown, headers, rows, series, receipt };
    const solver = next.solver !== undefined ? next.solver : prev.solver;
    const markdownDoc = next.markdown_doc !== undefined ? next.markdown_doc : prev.markdown_doc;
    if (solver && typeof solver === 'object') merged.solver = solver;
    if (typeof markdownDoc === 'string') merged.markdown_doc = markdownDoc;
    let payloadEl = cardEl.querySelector('script.qe-export-payload');
    if (!payloadEl) {
      payloadEl = Object.assign(document.createElement('script'), { type: 'application/json', className: 'qe-export-payload' });
      cardEl.appendChild(payloadEl);
    }
    payloadEl.textContent = JSON.stringify(merged).replace(/</g, '\\u003c').replace(/>/g, '\\u003e');
    rebuildCardTable(cardEl, headers, rows, title);
    cardEl.querySelectorAll('[data-qe-row-count]').forEach((el) => { el.textContent = `N = ${count} rows`; });
    const fields = { producer: receipt.producer, schema: receipt.schema, wired_inputs: wiredInputs.join(', '), freshness_count: `${receipt.freshness} · N = ${count}` };
    if (cardEl.querySelector('.va-connection-receipt, [data-qe-receipt], [data-receipt-field]')) {
      Object.keys(fields).forEach((k) => cardEl.querySelectorAll(`[data-receipt-field="${k}"]`).forEach((el) => { el.textContent = fields[k]; }));
    }
    const jsonEls = cardEl.querySelectorAll('[data-qe-json-code]');
    if (jsonEls.length) {
      const jsonText = JSON.stringify(buildJsonSlice(merged), null, 2);
      jsonEls.forEach((el) => { el.textContent = jsonText; });
    }
    const warmupMin = typeof next.warmup_min === 'number' && next.warmup_min >= 0 ? next.warmup_min : 10;
    const stateMsg = count === 0 ? 'No matching records (N = 0)' : (count < warmupMin ? `Warming up — ${count} samples collected` : '');
    cardEl.querySelectorAll('.va-receipt-state, [data-qe-state-msg]').forEach((el) => {
      el.textContent = stateMsg;
      if (stateMsg) el.removeAttribute('hidden'); else el.setAttribute('hidden', '');
      el.classList.toggle('is-empty', count === 0);
      el.classList.toggle('is-warmup', count > 0 && count < warmupMin);
    });
    scheduleSyncScrollCues();
    notifyInspect(cardEl);
    return merged;
  }

  window.QuietCardExport = { setMode: setCardMode, updateBacking: updateCardBacking, parsePayload: readPayload };
  if (typeof window.addEventListener === 'function') window.addEventListener('resize', scheduleSyncScrollCues, sig ? { passive: true, signal: sig } : { passive: true });
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', scheduleSyncScrollCues, evOpt);
  else scheduleSyncScrollCues();
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(scheduleSyncScrollCues);
  const obsRoot = document.body || document.documentElement;
  var _cueMo = (typeof MutationObserver === 'function' && obsRoot) ? new MutationObserver(scheduleSyncScrollCues) : null;
  if (_cueMo) _cueMo.observe(obsRoot, { childList: true, subtree: true });
  if (_qe && typeof _qe.onDestroy === 'function') {
    _qe.onDestroy(() => {
      if (_cueObserver && typeof _cueObserver.disconnect === 'function') _cueObserver.disconnect();
      if (_cueMo && typeof _cueMo.disconnect === 'function') _cueMo.disconnect();
      if (_localCtrl && typeof _localCtrl.abort === 'function') { try { _localCtrl.abort(); } catch (_e) {} }
      if (typeof document.querySelectorAll === 'function') document.querySelectorAll('.va-diverging-scroll').forEach((el) => { delete el._qeObserved; });
      window.__quietCardExportInit = false;
    });
  }
})();
