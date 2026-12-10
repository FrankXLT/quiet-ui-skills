/* SPDX-License-Identifier: Apache-2.0 */
/* Developer Backing Inspector (X-Ray) — Zero-Dep Dormant Overlay */
(function (window, document) {
  'use strict';
  if (typeof window === 'undefined' || typeof document === 'undefined') return;
  if (window.__quietInspectInit) return; window.__quietInspectInit = true;
  let globalsBound = false;
  function evOpts() { const s = window.QuietEvidence && typeof window.QuietEvidence.getSignal === 'function' ? window.QuietEvidence.getSignal('quiet-inspect') : undefined; return s ? { signal: s } : undefined; }

  const TARGET_SEL = '.va-figure-card, .qe-figure, .va-qe-card, .va-schema-form, [data-backing-kind]';
  const KIND_LABELS = { dto: 'DTO', table: 'Table Rows', markdown: 'Markdown', form: 'Form Fields', solver: 'Solver Map' };
  const registry = new WeakMap();
  let active = false, selectedEl = null, lastReport = null, rootEl = null, popEl = null, uiRefs = null, statusTimer = 0, priorFocus = null;

  function safeAttr(el, k) { return el && typeof el.getAttribute === 'function' ? el.getAttribute(k) : null; }
  function isLocalLoc(loc) {
    const p = String((loc && loc.protocol) || '').toLowerCase(), h = String((loc && loc.hostname) || '').toLowerCase();
    return Boolean(loc) && (p === 'file:' || h === 'localhost' || h === '127.0.0.1' || h === '::1' || h === '[::1]' || h.endsWith('.local') || h.endsWith('.lan'));
  }
  function canUseHotkey() {
    if (isLocalLoc(window.location) || (document.documentElement && document.documentElement.hasAttribute('data-quiet-inspect-enabled'))) return true;
    try {
      if (window.parent && window.parent !== window) {
        const pd = window.parent.document;
        return Boolean(pd && pd.documentElement && pd.documentElement.hasAttribute('data-quiet-inspect-enabled')) || isLocalLoc(window.parent.location);
      }
    } catch (_e) { return false; }
    return false;
  }
  function getParentOriginInfo() {
    try {
      if (!window.parent || window.parent === window) return null;
      const pLoc = window.parent.location, po = String((pLoc && pLoc.origin) || ''), isFile = String((pLoc && pLoc.protocol) || '').toLowerCase() === 'file:';
      return { target: isFile ? '*' : (po && po !== 'null' ? po : ''), origin: po, isFile: isFile };
    } catch (_e) { return null; }
  }
  function shouldAutoActivate() {
    try { if (window.location && new URLSearchParams(window.location.search || '').get('quiet_inspect') === '1') return true; } catch (_e) {}
    return safeAttr(document.documentElement, 'data-quiet-inspect') === '1' || safeAttr(document.body, 'data-quiet-inspect') === '1';
  }
  function mk(tag, cls, text) {
    const el = document.createElement(tag);
    if (cls) el.className = cls;
    if (text !== undefined) el.textContent = text;
    return el;
  }
  function setAttrs(el, map) { Object.keys(map).forEach(function (k) { el.setAttribute(k, map[k]); }); return el; }
  function writeClipboard(text) {
    if (navigator.clipboard && typeof navigator.clipboard.writeText === 'function') return navigator.clipboard.writeText(text).catch(function () { return writeClipboardFallback(text); });
    return writeClipboardFallback(text);
  }
  function writeClipboardFallback(text) {
    return new Promise(function (resolve, reject) {
      const prev = document.activeElement, ta = mk('textarea');
      try {
        ta.value = text; ta.setAttribute('readonly', ''); ta.style.cssText = 'position:fixed;top:0;left:0;opacity:0;pointer-events:none';
        document.body.appendChild(ta); ta.focus({ preventScroll: true }); ta.select();
        if (document.execCommand('copy')) resolve(); else reject(new Error('copy rejected'));
      } catch (err) { reject(err); } finally { ta.remove(); if (prev && prev.focus) prev.focus({ preventScroll: true }); }
    });
  }
  function readPayload(el) { const s = el.querySelector('script.qe-export-payload'); if (!s) return null; try { return JSON.parse(s.textContent || '{}'); } catch (_e) { return null; } }
  function readReceiptDom(el) {
    const map = {};
    el.querySelectorAll('.va-connection-receipt [data-receipt-field]').forEach(function (dd) { map[dd.getAttribute('data-receipt-field')] = (dd.textContent || '').trim(); });
    return map;
  }
  function readTableDom(el) {
    const tbl = el.querySelector('table');
    if (!tbl) return { headers: [], rows: [] };
    return {
      headers: Array.from(tbl.querySelectorAll('thead th')).map(function (th) { return (th.textContent || '').trim(); }),
      rows: Array.from(tbl.querySelectorAll('tbody tr')).filter(function (tr) { return !tr.hidden && !tr.closest('[hidden]'); })
        .map(function (tr) { return Array.from(tr.cells).map(function (td) { return (td.textContent || '').trim(); }); }),
    };
  }
  function readFormState(formEl) {
    const inputs = {}, outputs = {};
    if (!formEl) return { inputs: inputs, outputs: outputs };
    const inNodes = formEl.querySelectorAll('input[data-field-path], select[data-field-path], textarea[data-field-path]');
    (inNodes.length ? inNodes : formEl.querySelectorAll('input, select, textarea')).forEach(function (c) {
      const t = (c.type || '').toLowerCase(), key = c.getAttribute('data-field-path') || c.name || c.id;
      if (!key || t === 'hidden' || t === 'submit' || t === 'button' || t === 'reset') return;
      inputs[key] = { value: (t === 'checkbox' || t === 'radio') ? Boolean(c.checked) : c.value, validity: typeof c.checkValidity === 'function' ? (c.validity.valid ? 'valid' : (c.validationMessage || 'invalid')) : 'ok' };
    });
    const outNodes = formEl.querySelectorAll('output[data-field-path], [data-field-path]:not(input):not(select):not(textarea)');
    (outNodes.length ? outNodes : formEl.querySelectorAll('output[name], output[id]')).forEach(function (o) {
      const key = o.getAttribute('data-field-path') || o.getAttribute('name') || o.id;
      if (key) outputs[key] = ('value' in o && o.value !== '' ? String(o.value) : (o.textContent || '').trim());
    });
    return { inputs: inputs, outputs: outputs };
  }
  function extractMarkdownBody(el) {
    const seen = new Set(), lines = [];
    el.querySelectorAll('.va-prose h1, .va-prose h2, .va-prose h3, .va-prose p, .va-prose li, [data-v22-finding], h2, h3, p').forEach(function (n) {
      if (seen.has(n)) return;
      seen.add(n);
      const txt = (n.textContent || '').replace(/\s+/g, ' ').trim(), tag = n.tagName.toLowerCase();
      if (txt) lines.push(tag === 'h1' ? '# ' + txt : (tag === 'h2' ? '## ' + txt : (tag === 'h3' ? '### ' + txt : (tag === 'li' ? '- ' + txt : txt))));
    });
    return lines.join('\n\n') || (el.textContent || '').replace(/\s+/g, ' ').trim().slice(0, 800);
  }
  function formatTableText(headers, rows) {
    if (!headers.length && !rows.length) return '(empty table — 0 rows)';
    const cols = Math.max(headers.length, rows[0] ? rows[0].length : 0), preview = rows.slice(0, 12), widths = new Array(cols).fill(3);
    const clip = function (s) { const t = String(s == null ? '' : s); return t.length > 28 ? t.slice(0, 27) + '…' : t; };
    [headers].concat(preview).forEach(function (r) { for (let i = 0; i < cols; i++) widths[i] = Math.min(28, Math.max(widths[i], clip(r[i] || '').length)); });
    const fmt = function (r) { return widths.map(function (w, i) { return clip(r[i] || '').padEnd(w, ' '); }).join(' | '); };
    const out = headers.length ? [fmt(headers), widths.map(function (w) { return '-'.repeat(w); }).join('-|-')] : [];
    preview.forEach(function (r) { out.push(fmt(r)); });
    if (rows.length > 12) out.push('... (+' + (rows.length - 12) + ' more rows)');
    out.push('Total rows: ' + rows.length);
    return out.join('\n');
  }
  const FORMATTERS = {
    markdown: function (ctx) { return '---\nproducer: ' + ctx.producer + '\nschema: ' + ctx.schema + '\nscope: ' + ctx.wiredInputs + '\n---\n\n' + (ctx.reg.markdown || (ctx.payload && (ctx.payload.markdown_doc || ctx.payload.markdown)) || extractMarkdownBody(ctx.el)); },
    form: function (ctx) { return JSON.stringify({ producer: ctx.producer, schema: ctx.schema, inputs: ctx.formData.inputs, outputs: ctx.formData.outputs }, null, 2); },
    solver: function (ctx) { return JSON.stringify({ kind: 'solver', producer: ctx.producer, schema: ctx.schema, inputs: ctx.reg.inputs || ctx.formData.inputs, parameters: ctx.reg.parameters || ctx.wiredList, formula: ctx.reg.formula || (ctx.payload && ctx.payload.formula) || '', outputs: ctx.reg.outputs || ctx.formData.outputs, form_state: ctx.formData }, null, 2); },
    table: function (ctx) { return formatTableText(ctx.headers, ctx.rows); },
    dto: function (ctx) {
      const dto = Object.assign({ title: ctx.title, producer: ctx.producer, schema: ctx.schema, wired_inputs: ctx.wiredList, freshness: ctx.fresh, sample_count: ctx.count }, ctx.reg.dto || {});
      if (ctx.headers.length) dto.headers = ctx.headers;
      if (ctx.rows.length) dto.rows = ctx.rows.slice(0, 15);
      if (ctx.payload && Array.isArray(ctx.payload.series) && ctx.payload.series.length) dto.series = ctx.payload.series;
      return JSON.stringify(dto, null, 2);
    },
  };
  function extractBacking(el) {
    const reg = registry.get(el) || {}, ds = el.dataset || {}, payload = readPayload(el), recDom = readReceiptDom(el);
    const rawKind = reg.kind || ds.backingKind || (payload && payload.receipt && payload.receipt.backing_kind) || (el.matches('.va-schema-form') ? 'form' : (ds.qeModality === 'table' ? 'table' : 'dto'));
    const kind = KIND_LABELS[rawKind] ? rawKind : 'dto', rec = (payload && payload.receipt) || {};
    const formHost = el.matches('.va-schema-form') ? el : (el.querySelector('.va-schema-form') || el.closest('.va-schema-form'));
    const formData = readFormState(formHost), domTbl = readTableDom(el);
    const headers = reg.headers || (payload && Array.isArray(payload.headers) && payload.headers.length ? payload.headers : domTbl.headers);
    const rows = reg.rows || (payload && Array.isArray(payload.rows) && payload.rows.length ? payload.rows : domTbl.rows);
    const pHost = el.closest('[data-producer]'), sHost = el.closest('[data-schema]');
    const producer = String(reg.producer || ds.producer || rec.producer || recDom.producer || (pHost && pHost.dataset.producer) || 'inline-dom');
    const schema = String(reg.schema || ds.schema || rec.schema || recDom.schema || (sHost && sHost.dataset.schema) || 'urn:quiet-ui:schema:v9:inline');
    const wiredRaw = reg.wiredInputs || reg.wired_inputs || rec.wired_inputs || recDom.wired_inputs;
    const wiredList = Array.isArray(wiredRaw) ? wiredRaw.map(String) : (wiredRaw ? [String(wiredRaw)] : Object.keys(formData.inputs));
    const wiredInputs = wiredList.length ? wiredList.join(', ') : 'static spec';
    const fbCnt = rows.length || (Object.keys(formData.inputs).length + Object.keys(formData.outputs).length);
    const rCnt = reg.sample_count != null && reg.sample_count !== '' ? Number(reg.sample_count) : NaN, cCnt = rec.sample_count != null && rec.sample_count !== '' ? Number(rec.sample_count) : NaN;
    const count = Number.isFinite(rCnt) ? rCnt : (Number.isFinite(cCnt) ? cCnt : fbCnt), fresh = String(reg.freshness || rec.freshness || recDom.freshness_count || 'live DOM');
    const titleEl = el.querySelector('h1, h2, h3, .qe-fig-title, .w2-card-title, caption');
    const title = String(reg.title || ds.title || (payload && payload.title) || (titleEl && titleEl.textContent.trim()) || el.getAttribute('aria-label') || el.id || ds.qeCard || 'Inspected Target');
    const codeText = FORMATTERS[kind]({ el: el, reg: reg, payload: payload, formData: formData, headers: headers, rows: rows, producer: producer, schema: schema, wiredList: wiredList, wiredInputs: wiredInputs, fresh: fresh, count: count, title: title });
    return { kind: kind, badge: KIND_LABELS[kind], title: title, producer: producer, schema: schema, schemaAndKind: schema + ' · ' + kind, wiredInputs: wiredInputs, freshnessAndCount: /N\s*=/.test(fresh) ? fresh : (fresh + ' · N = ' + count), codeText: codeText };
  }
  function flashCopyStatus(statusEl, msg, warn) {
    if (warn) statusEl.setAttribute('data-state', 'warn'); else statusEl.removeAttribute('data-state');
    statusEl.textContent = msg;
    statusTimer = window.setTimeout(function () { statusEl.removeAttribute('data-state'); statusEl.textContent = '\u00A0'; }, 1800);
  }
  function ensureOverlay() {
    if (rootEl && popEl) return;
    const o = evOpts();
    rootEl = mk('div', 'va-xray-root');
    const pill = setAttrs(mk('button', 'va-xray-pill'), { type: 'button', 'aria-pressed': 'true' }), dot = setAttrs(mk('span', 'va-xray-dot'), { 'aria-hidden': 'true' });
    pill.append(dot, document.createTextNode('Dev X-Ray · Click card (Esc)'));
    pill.addEventListener('click', function () { setActive(false, false); }, o);
    rootEl.appendChild(pill);
    popEl = setAttrs(mk('aside', 'va-xray-popover'), { popover: 'manual', role: 'dialog', 'aria-label': 'Developer Backing Inspector' });
    const hdr = mk('div', 'va-xray-hdr'), hdrMain = mk('div', 'va-xray-hdr-main'), badge = mk('span', 'va-xray-badge'), tWrap = mk('div', 'va-xray-title-wrap'), titleEl = mk('strong', 'va-xray-title');
    tWrap.append(mk('span', 'va-xray-kicker', 'Developer Backing Inspector'), titleEl); hdrMain.append(badge, tWrap);
    const closeBtn = setAttrs(mk('button', 'va-xray-close', '×'), { type: 'button', 'aria-label': 'Close Developer Backing Inspector' });
    closeBtn.addEventListener('click', closePopover, o); hdr.append(hdrMain, closeBtn);
    const dl = mk('dl', 'va-xray-receipt'), ddMap = {};
    [['producer', 'Producer'], ['schemaAndKind', 'Schema & Kind'], ['wiredInputs', 'Wired Inputs'], ['freshnessAndCount', 'Freshness & Count']].forEach(function (pair) {
      const box = mk('div'), dd = mk('dd', '', '—'); ddMap[pair[0]] = dd; box.append(mk('dt', '', pair[1]), dd); dl.appendChild(box);
    });
    const pre = setAttrs(mk('pre', 'va-xray-code'), { tabindex: '0', role: 'region', 'aria-label': 'Backing source preview' }), code = mk('code');
    pre.appendChild(code);
    const foot = mk('div', 'va-xray-foot'), copyBtn = setAttrs(mk('button', 'va-xray-copy', 'Copy Backing'), { type: 'button' }), status = setAttrs(mk('span', 'va-xray-status', '\u00A0'), { role: 'status', 'aria-live': 'polite' });
    copyBtn.addEventListener('click', function () { if (!lastReport) return; clearTimeout(statusTimer); writeClipboard(lastReport.codeText).then(function () { flashCopyStatus(status, 'Copied!', false); }, function () { flashCopyStatus(status, 'Copy failed', true); }); }, o);
    foot.append(copyBtn, status); popEl.append(hdr, dl, pre, foot); document.body.append(rootEl, popEl);
    uiRefs = { badge: badge, title: titleEl, ddMap: ddMap, code: code, status: status, closeBtn: closeBtn };
  }
  function syncTabTargets(on) {
    if (!document || typeof document.querySelectorAll !== 'function') return;
    if (on) document.querySelectorAll(TARGET_SEL).forEach(function (el) { if (!el.hasAttribute('tabindex')) setAttrs(el, { tabindex: '0', 'data-xray-tab': '1' }); });
    else document.querySelectorAll('[data-xray-tab="1"]').forEach(function (el) { el.removeAttribute('data-xray-tab'); el.removeAttribute('tabindex'); });
  }
  function isPopoverOpen() { return Boolean(popEl && (popEl.getAttribute('data-open') === 'true' || (popEl.matches && popEl.matches(':popover-open')))); }
  function positionPopover(el, ev) {
    if (!popEl || window.innerWidth <= 520) return;
    const r = el.getBoundingClientRect(), pr = popEl.getBoundingClientRect(), pw = pr.width || Math.min(440, window.innerWidth - 24), ph = pr.height || Math.min(360, window.innerHeight - 24);
    const hasPtr = ev && typeof ev.clientX === 'number' && (ev.clientX > 0 || ev.clientY > 0);
    const rawX = hasPtr ? ev.clientX + 12 : r.left, rawY = hasPtr ? ev.clientY + 12 : ((r.bottom + 8 + ph <= window.innerHeight - 12) ? (r.bottom + 8) : (r.top - ph - 8));
    popEl.style.setProperty('--va-xray-x', Math.round(Math.max(12, Math.min(rawX, Math.max(12, window.innerWidth - pw - 12)))) + 'px');
    popEl.style.setProperty('--va-xray-y', Math.round(Math.max(12, Math.min(rawY, Math.max(12, window.innerHeight - ph - 12)))) + 'px');
  }
  function renderReport(report) {
    if (!uiRefs) return;
    uiRefs.badge.textContent = report.badge; uiRefs.title.textContent = report.title;
    Object.keys(uiRefs.ddMap).forEach(function (k) { uiRefs.ddMap[k].textContent = report[k]; });
    uiRefs.code.textContent = report.codeText;
  }
  function closePopover() {
    clearTimeout(statusTimer); statusTimer = 0;
    if (selectedEl) { selectedEl.removeAttribute('data-xray-selected'); selectedEl = null; }
    if (popEl) { popEl.removeAttribute('data-open'); try { if (typeof popEl.hidePopover === 'function' && popEl.matches(':popover-open')) popEl.hidePopover(); } catch (_e) {} }
    const pf = priorFocus; priorFocus = null;
    if (pf && pf.isConnected && typeof pf.focus === 'function') { try { pf.focus({ preventScroll: true }); } catch (_e) {} }
  }
  function inspect(el, ev) {
    if (!el || el.nodeType !== 1 || !el.isConnected) return null;
    if (selectedEl && !selectedEl.isConnected) closePopover();
    const act = document.activeElement;
    if (!isPopoverOpen() || (act && (!popEl || !popEl.contains(act)))) priorFocus = act;
    if (!active) setActive(true, false);
    ensureOverlay();
    if (selectedEl && selectedEl !== el) selectedEl.removeAttribute('data-xray-selected');
    selectedEl = el; selectedEl.setAttribute('data-xray-selected', '1');
    lastReport = extractBacking(el); renderReport(lastReport); popEl.setAttribute('data-open', 'true');
    try { if (typeof popEl.showPopover === 'function' && !popEl.matches(':popover-open')) popEl.showPopover(); } catch (_e) {}
    positionPopover(el, ev);
    if (uiRefs && uiRefs.closeBtn && typeof uiRefs.closeBtn.focus === 'function') uiRefs.closeBtn.focus({ preventScroll: true });
    return lastReport;
  }
  function setActive(on, fromMessage) {
    const next = Boolean(on), changed = next !== active;
    active = next;
    if (next) {
      bindGlobals();
      if (document.documentElement) document.documentElement.setAttribute('data-quiet-inspect-active', '1');
      ensureOverlay();
      if (selectedEl && !selectedEl.isConnected) closePopover();
      syncTabTargets(true);
    } else {
      closePopover(); syncTabTargets(false);
      if (document.documentElement) document.documentElement.removeAttribute('data-quiet-inspect-active');
      if (rootEl) { rootEl.remove(); rootEl = null; }
      if (popEl) { popEl.remove(); popEl = null; }
      uiRefs = null;
    }
    if (changed && !fromMessage) {
      const pi = getParentOriginInfo();
      if (pi && pi.target) try { window.parent.postMessage({ type: 'quiet:xray', active: active }, pi.target); } catch (_e) {}
    }
    return active;
  }
  function register(el, spec) {
    if (!el || el.nodeType !== 1) return;
    const s = spec && typeof spec === 'object' ? Object.assign({}, spec) : {};
    registry.set(el, s);
    if (el.dataset) {
      if (s.kind && !el.dataset.backingKind) el.dataset.backingKind = s.kind;
      if (s.producer && !el.dataset.producer) el.dataset.producer = s.producer;
      if (s.schema && !el.dataset.schema) el.dataset.schema = s.schema;
    }
    if (active && !el.hasAttribute('tabindex')) setAttrs(el, { tabindex: '0', 'data-xray-tab': '1' });
    notify(el);
  }
  function notify(el) {
    if (selectedEl && !selectedEl.isConnected) { closePopover(); return null; }
    if (!active || !selectedEl || !el || !isPopoverOpen()) return null;
    if (el !== selectedEl && !(selectedEl.contains && selectedEl.contains(el)) && !(el.contains && el.contains(selectedEl))) return null;
    lastReport = extractBacking(selectedEl); renderReport(lastReport);
    return lastReport;
  }
  function bindGlobals() {
    if (globalsBound) return; globalsBound = true; const o = evOpts();
    if (document && typeof document.addEventListener === 'function') {
      document.addEventListener('click', function (e) {
        if (!active || !e.target || typeof e.target.closest !== 'function' || e.target.closest('.va-xray-root, .va-xray-popover')) return;
        const target = e.target.closest(TARGET_SEL), ctrl = e.target.closest('button, a, input, select, textarea, label, summary, [role="tab"], [role="button"]');
        if (ctrl && ctrl !== target) return; if (target) inspect(target, e);
      }, o);
      document.addEventListener('keydown', function (e) {
        if (e.altKey && e.shiftKey && !e.ctrlKey && !e.metaKey && (e.code === 'KeyI' || String(e.key || '').toLowerCase() === 'i')) {
          if (canUseHotkey()) { e.preventDefault(); setActive(!active, false); }
        } else if (active && e.key === 'Escape') {
          if (document.querySelector('dialog[open]')) return;
          e.preventDefault(); if (isPopoverOpen()) closePopover(); else setActive(false, false);
        } else if (active && (e.key === 'Enter' || e.key === ' ') && e.target && typeof e.target.matches === 'function' && e.target.matches('[data-xray-tab="1"]')) {
          e.preventDefault(); inspect(e.target, e);
        }
      }, o);
    }
    if (typeof window.addEventListener === 'function') window.addEventListener('message', function (ev) {
      if (!ev || !ev.data || ev.data.type !== 'quiet:xray') return;
      const pi = getParentOriginInfo(), loc = window.location || {};
      if (!pi || ev.source !== window.parent) return;
      if (!(loc.protocol === 'file:' || pi.isFile || (pi.origin && pi.origin !== 'null' && ev.origin === pi.origin))) return;
      setActive(Boolean(ev.data.active), true);
    }, o);
  }
  function boot() { bindGlobals(); if (document && typeof document.createElement === 'function' && shouldAutoActivate()) setActive(true, true); }
  if (document && document.readyState === 'loading' && typeof document.addEventListener === 'function') document.addEventListener('DOMContentLoaded', boot, evOpts()); else boot();
  if (window.QuietEvidence && typeof window.QuietEvidence.onDestroy === 'function') window.QuietEvidence.onDestroy(function () { window.__quietInspectInit = false; globalsBound = false; setActive(false, true); });

  window.QuietInspect = {
    setActive: function (on) { return setActive(on, false); }, isActive: function () { return active; },
    toggle: function () { return setActive(!active, false); }, inspect: function (el) { return inspect(el); },
    closePopover: closePopover, register: register, notify: notify,
    getLastReport: function () { return lastReport; }, canUseHotkey: canUseHotkey,
  };
})(window, document);
