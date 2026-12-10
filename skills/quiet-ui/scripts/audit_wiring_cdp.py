#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""WF-11 Pass 3: Live Headless Chrome CDP Causal Perturbation & Layout Audit."""

from __future__ import annotations

import functools
import os
import sys
import threading
import time
import urllib.parse
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

if (_sd := str(Path(__file__).resolve().parent)) not in sys.path:
    sys.path.insert(0, _sd)
from audit_security_guards import (  # noqa: E402
    JS_SECURITY_HELPERS, configure_driver_timeouts, resolve_chrome_flags,
    sanitize_finding_text, validate_url_target,
)

_SKIP_DIRS = frozenset({".git", "node_modules", "__pycache__", ".venv", "venv"})
_VIEWPORT_HEIGHTS = {390: 844, 900: 900, 1440: 900}
_LOAD_SETTLE_SEC = 0.28
_RESIZE_SETTLE_SEC = 0.14
_PERTURB_SETTLE_SEC = 0.08
_RESET_SETTLE_SEC = 0.05

_WIRING_LAYOUT_JS = JS_SECURITY_HELPERS + "\n" + r"""
const _BORDER_LEAK_PX = 0.05, _HIDDEN_HEIGHT_LEAK_PX = 1.0, _TABLE_SCROLL_TOL_PX = 2;
const vw = Number(arguments[0] || window.innerWidth || 1440), errs = [];
const isVis = (el, cs) => {
  if (!el || !cs || cs.display === 'none' || cs.visibility === 'hidden' || parseFloat(cs.opacity || '1') === 0) return false;
  const r = el.getBoundingClientRect();
  return r.width > 0.5 && r.height > 0.5;
};
const notHiddenAnc = (el, win) => {
  for (let p = el; p && p.nodeType === 1; p = p.parentElement) {
    if (p.hasAttribute('hidden') || p.classList.contains('hidden') || win.getComputedStyle(p).display === 'none') return false;
  }
  return true;
};
function auditDocWiring(doc, win, curVw, ctxTag) {
  for (const card of doc.querySelectorAll('.va-figure-card, .qe-figure, .va-qe-card')) {
    if (card.closest('.va-xray-root, .va-xray-popover') || !notHiddenAnc(card, win) || !isVis(card, win.getComputedStyle(card))) continue;
    const bui = _qeSanitize(card.dataset.backingUi || '', 32).toLowerCase();
    const cid = _qeSanitize(card.id || card.getAttribute('data-qe-card') || 'figure-card') || 'figure-card';
    const payloadEl = card.querySelector('script.qe-export-payload');
    let payloadObj = null;
    if (payloadEl) {
      try {
        payloadObj = JSON.parse(payloadEl.textContent || '');
        if (!payloadObj || typeof payloadObj !== 'object' || Array.isArray(payloadObj)) {
          errs.push(`[PLOT_TABLE_JSON_MISMATCH${ctxTag}] @${curVw}px: card '${cid}' invalid .qe-export-payload JSON`);
          payloadObj = null;
        }
      } catch (_e) {
        errs.push(`[PLOT_TABLE_JSON_MISMATCH${ctxTag}] @${curVw}px: card '${cid}' invalid .qe-export-payload JSON`);
        payloadObj = null;
      }
    }
    if (bui === 'none') {
      if (card.querySelector('.va-card-actions, [data-qe-view], .va-card-table-panel, .va-card-json-panel, .va-connection-receipt')) {
        errs.push(`[ANTI_RETROFIT_CHROME_LEAK${ctxTag}] @${curVw}px: card '${cid}' has backing-ui='none' with tab/action/table/json/receipt chrome`);
      }
      if (payloadObj && Array.isArray(payloadObj.rows) && payloadObj.receipt && !card.querySelector('[data-qe-truncated]') && !card.hasAttribute('data-qe-truncated')) {
        const sc = Number(payloadObj.receipt.sample_count);
        if (Number.isFinite(sc) && sc >= 0 && sc !== payloadObj.rows.length) errs.push(`[PLOT_TABLE_JSON_MISMATCH${ctxTag}] @${curVw}px: card '${cid}' rows=${payloadObj.rows.length} vs sample_count=${sc}`);
      }
      continue;
    }
    const hasJsonView = Boolean(card.querySelector('[data-qe-view="json"]'));
    const hasReceipt = Boolean(card.querySelector('.va-connection-receipt'));
    const isTabsMode = bui === 'tabs' || (!bui && (hasJsonView || hasReceipt));
    const isTableMode = bui === 'table' || (!bui && Boolean(card.querySelector('[data-qe-view="table"]')) && !hasJsonView && !hasReceipt);
    const truncEl = card.querySelector('[data-qe-truncated]') || (card.hasAttribute('data-qe-truncated') ? card : null);
    const rawT = truncEl ? String(truncEl.getAttribute('data-qe-truncated') || '').trim() : '';
    const cap = rawT && /^\d+$/.test(rawT) ? parseInt(rawT, 10) : NaN;
    if (isTabsMode) {
      for (const key of ['producer', 'schema', 'wired_inputs', 'freshness_count']) {
        const fld = card.querySelector(`[data-receipt-field="${key}"]`);
        if (!fld || !(fld.textContent || '').trim()) errs.push(`[INCOMPLETE_CONNECTION_RECEIPT${ctxTag}] @${curVw}px: card '${cid}' missing '${key}'`);
      }
      const tbl = card.querySelector('.va-card-table-panel table') || card.querySelector('table'), codeEl = card.querySelector('[data-qe-json-code]');
      if (tbl && codeEl) {
        let sc = NaN;
        try { const p = JSON.parse(codeEl.textContent || '{}'); sc = Number(p && p.receipt ? p.receipt.sample_count : NaN); } catch (_e) {}
        const trCount = tbl.querySelectorAll('tbody tr').length;
        let ok = Number.isFinite(sc) && sc >= 0 && trCount === sc;
        if (!ok && Number.isFinite(sc) && truncEl) ok = Number.isFinite(cap) ? trCount === Math.min(sc, cap) : (trCount > 0 && trCount <= sc);
        if (!ok) errs.push(`[PLOT_TABLE_JSON_MISMATCH${ctxTag}] @${curVw}px: card '${cid}' tbody tr=${trCount} vs sample_count=${sc}`);
      }
    } else if (bui === 'export') {
      if (card.querySelector('[data-qe-view], .va-card-table-panel, .va-card-json-panel, .va-connection-receipt')) {
        errs.push(`[ANTI_RETROFIT_CHROME_LEAK${ctxTag}] @${curVw}px: card '${cid}' has backing-ui='export' with tab/table/json/receipt chrome`);
      }
      if (payloadObj && Array.isArray(payloadObj.rows) && payloadObj.receipt && !truncEl) {
        const sc = Number(payloadObj.receipt.sample_count);
        if (Number.isFinite(sc) && sc >= 0 && sc !== payloadObj.rows.length) errs.push(`[PLOT_TABLE_JSON_MISMATCH${ctxTag}] @${curVw}px: card '${cid}' rows=${payloadObj.rows.length} vs sample_count=${sc}`);
      }
    } else if (isTableMode) {
      if (hasJsonView || hasReceipt || card.querySelector('.va-card-json-panel')) {
        errs.push(`[ANTI_RETROFIT_CHROME_LEAK${ctxTag}] @${curVw}px: card '${cid}' has backing-ui='table' with json/receipt chrome`);
      }
      const tbl = card.querySelector('.va-card-table-panel table');
      if (payloadObj) {
        const rowsN = Array.isArray(payloadObj.rows) ? payloadObj.rows.length : NaN;
        if (Number.isFinite(rowsN) && rowsN > 0 && !tbl) {
          errs.push(`[PLOT_TABLE_JSON_MISMATCH${ctxTag}] @${curVw}px: card '${cid}' backing-ui='table' missing .va-card-table-panel for ${rowsN} rows`);
        } else if (tbl) {
          const trCount = tbl.querySelectorAll('tbody tr').length;
          let ok = Number.isFinite(rowsN) && trCount === rowsN;
          if (!ok && Number.isFinite(rowsN) && truncEl) ok = Number.isFinite(cap) ? trCount === Math.min(rowsN, cap) : (trCount > 0 && trCount <= rowsN);
          if (!ok) errs.push(`[PLOT_TABLE_JSON_MISMATCH${ctxTag}] @${curVw}px: card '${cid}' tbody tr=${trCount} vs payload.rows=${rowsN}`);
        }
      }
    }
  }
  for (const panel of doc.querySelectorAll('[hidden="until-found"]')) {
    if (panel.closest('template, pre, code, .va-xray-root, .va-xray-popover') || (panel.parentElement && !notHiddenAnc(panel.parentElement, win))) continue;
    const cs = win.getComputedStyle(panel);
    if (cs.display === 'none') continue;
    const btw = parseFloat(cs.borderTopWidth || '0'), h = panel.getBoundingClientRect().height;
    if (btw > _BORDER_LEAK_PX || h > _HIDDEN_HEIGHT_LEAK_PX) errs.push(`[HIDDEN_UNTIL_FOUND_BORDER_LEAK${ctxTag}] @${curVw}px: borderTop=${btw.toFixed(1)}px height=${h.toFixed(1)}px`);
  }
  if (curVw >= 1280) {
    for (const wrap of doc.querySelectorAll('.va-workbench-panes .va-table-wrap, .va-workbench-panes .v24-table-scroll')) {
      if (wrap.closest('.va-xray-root, .va-xray-popover') || !notHiddenAnc(wrap, win) || !isVis(wrap, win.getComputedStyle(wrap))) continue;
      const tbl = wrap.querySelector('table');
      if (tbl && wrap.clientWidth > 0 && tbl.scrollWidth > wrap.clientWidth + _TABLE_SCROLL_TOL_PX) errs.push(`[DESKTOP_TABLE_HORIZONTAL_SCROLL${ctxTag}] @${curVw}px: scrollWidth=${tbl.scrollWidth} > clientWidth=${wrap.clientWidth}`);
    }
  }
  for (const card of doc.querySelectorAll('.va-workbench-panes .va-pane .va-card')) {
    if (card.closest('.va-xray-root, .va-xray-popover') || !notHiddenAnc(card, win) || !isVis(card, win.getComputedStyle(card))) continue;
    const cs = win.getComputedStyle(card), btw = parseFloat(cs.borderTopWidth || '0');
    const otherZero = ['Right', 'Bottom', 'Left'].every((s) => parseFloat(cs['border' + s + 'Width'] || '0') <= _BORDER_LEAK_PX);
    const sibHair = btw > 0 && otherZero && card.previousElementSibling && card.previousElementSibling.matches('.va-card, .w2-card');
    if ((!sibHair && btw > _BORDER_LEAK_PX) || (cs.boxShadow && cs.boxShadow !== 'none')) errs.push(`[NESTED_WORKBENCH_CARD_BORDER${ctxTag}] @${curVw}px: .va-pane .va-card borderTop=${_qeSanitize(cs.borderTopWidth, 24)} boxShadow=${_qeSanitize(cs.boxShadow, 48)}`);
  }
  for (const wb of doc.querySelectorAll('.va-workbench-panes[data-sheet-open="true"]')) {
    if (!notHiddenAnc(wb, win) || !isVis(wb, win.getComputedStyle(wb))) continue;
    const sheet = wb.querySelector('.va-reflow-sheet');
    if (!sheet) continue;
    let modal = false;
    try { modal = sheet.matches(':modal'); } catch (_e) {}
    const bcs = win.getComputedStyle(sheet, '::backdrop');
    const hasBd = modal && bcs && bcs.display !== 'none' && bcs.backgroundColor !== 'rgba(0, 0, 0, 0)' && bcs.backgroundColor !== 'transparent';
    const scrim = [...wb.querySelectorAll('[class*="scrim"], [class*="backdrop"]')].some((s) => isVis(s, win.getComputedStyle(s)));
    if (modal || hasBd || scrim) errs.push(`[MODAL_SCRIM_BLOCKING_WORKBENCH${ctxTag}] @${curVw}px: open .va-reflow-sheet blocks workbench`);
  }
}
auditDocWiring(document, window, vw, '');
const portal = document.getElementById('va-stage-portal');
if (portal && isVis(portal, window.getComputedStyle(portal))) {
  try {
    const fdoc = portal.contentDocument, fwin = portal.contentWindow || window;
    if (fdoc && fdoc.documentElement) { const fw = Math.round(portal.clientWidth || vw); auditDocWiring(fdoc, fwin, fw > 0 ? fw : vw, ' iframe#va-stage-portal'); }
  } catch (_err) {}
}
return errs;
"""

_WIRING_PERTURB_JS = JS_SECURITY_HELPERS + "\n" + r"""
const action = arguments[0], argA = arguments[1], argB = arguments[2];
const SCOPED_SEL = '[data-wf11-perturb], #v11-shock-chips button[aria-pressed="false"], #v06-bin-chips button[aria-pressed="false"], #v26-growth, [data-v24-filter="critical"], [data-v22-scope-select]';
const inXrayUi = (el) => Boolean(el.closest('.va-xray-popover') || el.matches('.va-xray-pill, .va-xray-close, .va-xray-copy') || (el.closest('.va-xray-root') && el.id !== 'va-xray-btn'));
const notHidden = (el, win) => { for (let p = el; p && p.nodeType === 1; p = p.parentElement) if (p.hasAttribute('hidden') || p.classList.contains('hidden') || win.getComputedStyle(p).display === 'none') return false; return true; };
function getTargets() {
  const list = [{ doc: document, win: window, tag: '' }], portal = document.getElementById('va-stage-portal');
  if (portal && notHidden(portal, window)) { try { if (portal.contentDocument && portal.contentDocument.documentElement) list.push({ doc: portal.contentDocument, win: portal.contentWindow || window, tag: ' iframe#va-stage-portal' }); } catch (_e) {} }
  return list;
}
function discoverControls(doc, win) {
  const seen = new Set(), seenGrp = new Set(), out = [];
  for (const el of doc.querySelectorAll(SCOPED_SEL)) {
    if (seen.has(el) || inXrayUi(el) || !notHidden(el, win) || el.disabled || el.getAttribute('aria-disabled') === 'true') continue;
    const r = el.getBoundingClientRect();
    if (r.width <= 0.5 || r.height <= 0.5) continue;
    if (el.matches('#v11-shock-chips button[aria-pressed="false"], #v06-bin-chips button[aria-pressed="false"]')) { if (seenGrp.has(el.parentElement)) continue; seenGrp.add(el.parentElement); }
    seen.add(el); out.push(el);
  }
  return out;
}
function snapScope(ctrl, doc, win) {
  const scope = ctrl.closest('.va-figure-card, .qe-figure, .va-qe-card, .va-workbench-panes, .va-stage, main') || doc.body;
  const plotParts = [], tblParts = [], txtParts = [];
  let hasPlot = false, hasTable = false, svgCount = 0, pathLen = 0;
  for (const svg of scope.querySelectorAll('svg')) {
    if (!notHidden(svg, win) || svg.closest('.va-xray-root, .va-xray-popover')) continue;
    hasPlot = true; svgCount += 1;
    const ds = [...svg.querySelectorAll('path[d]')].map((p) => p.getAttribute('d') || '').join('|');
    pathLen += ds.length;
    const pts = [...svg.querySelectorAll('polyline[points], polygon[points]')].map((p) => p.getAttribute('points') || '').join('|');
    plotParts.push(`S:${svg.innerHTML.length}:${ds}:${pts}`);
  }
  for (const cvs of scope.querySelectorAll('canvas')) {
    if (!notHidden(cvs, win) || cvs.closest('.va-xray-root, .va-xray-popover')) continue;
    hasPlot = true; let d = ''; try { d = cvs.toDataURL(); } catch (_e) {}
    plotParts.push(`C:${cvs.width}x${cvs.height}:${d}`);
  }
  for (const tbl of scope.querySelectorAll('table')) {
    if (tbl.closest('template, pre, code, .va-xray-root, .va-xray-popover')) continue;
    hasTable = true;
    const allTr = [...tbl.querySelectorAll('tbody tr')];
    const visTr = allTr.filter((tr) => !tr.hasAttribute('hidden') && !tr.classList.contains('hidden') && win.getComputedStyle(tr).display !== 'none');
    tblParts.push(`T:${allTr.length}:${visTr.length}:${visTr.map((tr) => [...tr.cells].map((c) => (c.textContent || '').trim()).join('\t')).join('\n')}`);
  }
  const tw = doc.createTreeWalker(scope, win.NodeFilter ? win.NodeFilter.SHOW_TEXT : 4);
  for (let n = tw.nextNode(); n; n = tw.nextNode()) {
    const pe = n.parentElement;
    if (pe && !pe.closest('script, style, template, .va-xray-root, .va-xray-popover') && notHidden(pe, win)) {
      const s = (n.nodeValue || '').trim();
      if (s) txtParts.push(s);
    }
  }
  const rc = [...scope.querySelectorAll('[data-qe-row-count]')].filter((e) => !e.closest('.va-xray-root, .va-xray-popover')).map((e) => (e.textContent || '').trim()).join('|');
  const jsonEls = [...scope.querySelectorAll('[data-qe-json-code]')].filter((e) => !e.closest('.va-xray-root, .va-xray-popover'));
  const recEls = [...scope.querySelectorAll('[data-qe-receipt], .va-connection-receipt')].filter((e) => !e.closest('.va-xray-root, .va-xray-popover'));
  const recSig = recEls.map((r) => [...r.querySelectorAll('[data-receipt-field]')].map((f) => `${f.getAttribute('data-receipt-field')}=${(f.textContent || '').trim()}`).join('|')).join('||');
  const payEls = [...scope.querySelectorAll('script.qe-export-payload')].filter((e) => !e.closest('.va-xray-root, .va-xray-popover'));
  const payloadSig = payEls.map((e) => (e.textContent || '').trim()).join('\n');
  const outEls = [...scope.querySelectorAll('output, [data-field-path]')].filter((e) => e !== ctrl && !e.closest('.va-xray-root, .va-xray-popover'));
  const outputSig = outEls.map((e) => `${(e.textContent || '').trim()}:${'value' in e && e.value !== undefined ? String(e.value) : ''}`).join('|');
  const cards = [...scope.querySelectorAll('.va-figure-card, .qe-figure, .va-qe-card')].filter((c) => !c.closest('.va-xray-root, .va-xray-popover'));
  const scopeBui = (scope.dataset && scope.dataset.backingUi ? scope.dataset.backingUi : '').trim().toLowerCase();
  const isNoneUi = scopeBui === 'none' || (cards.length > 0 && cards.every((c) => (c.dataset.backingUi || '').trim().toLowerCase() === 'none')) || (!hasTable && !jsonEls.length && !recEls.length);
  return { hasPlot, hasTable, hasPayload: payEls.length > 0, hasOutput: outEls.length > 0, hasJson: jsonEls.length > 0, hasReceipt: recEls.length > 0, isNoneUi, svgCount, pathLen, textSig: txtParts.join('|'), plotSig: plotParts.join('||'), tableSig: tblParts.join('||') + '::' + rc, jsonSig: jsonEls.map((e) => (e.textContent || '').trim()).join('\n'), receiptSig: recSig, payloadSig, outputSig };
}
function triggerPerturb(ctrl, doc, win) {
  const tag = (ctrl.tagName || '').toUpperCase();
  if (tag === 'SELECT') {
    const idx = [...ctrl.options].findIndex((o, i) => i !== ctrl.selectedIndex && !o.disabled);
    if (idx < 0) return null;
    const st = { kind: 'select', ctrl, origIdx: ctrl.selectedIndex, origVal: ctrl.value };
    ctrl.selectedIndex = idx; ctrl.dispatchEvent(new win.Event('change', { bubbles: true })); return st;
  }
  if (tag === 'INPUT') {
    const typ = (ctrl.type || 'text').toLowerCase();
    if (typ === 'checkbox' || typ === 'radio') {
      const grp = typ === 'radio' && ctrl.name ? doc.querySelector(`input[type="radio"][name="${ctrl.name}"]:checked`) : null;
      const st = { kind: 'check', ctrl, origChecked: ctrl.checked, origRadio: grp };
      ctrl.click(); return st;
    }
    const st = { kind: 'input', ctrl, origVal: ctrl.value };
    if (typ === 'range' || typ === 'number') {
      const mn = parseFloat(ctrl.min || '0'), mx = parseFloat(ctrl.max || '100'), step = parseFloat(ctrl.step || '1') || 1, cur = parseFloat(ctrl.value || '0');
      ctrl.value = ctrl.dataset.wf11Value !== undefined ? ctrl.dataset.wf11Value : (cur + step <= mx ? String(cur + step) : String(cur - step >= mn ? cur - step : mx));
    } else ctrl.value = ctrl.dataset.wf11Value !== undefined ? ctrl.dataset.wf11Value : (ctrl.value ? '' : 'critical');
    ctrl.dispatchEvent(new win.Event('input', { bubbles: true })); ctrl.dispatchEvent(new win.Event('change', { bubbles: true })); return st;
  }
  const grp = ctrl.closest('[role="group"], .v9-filter-bar, .w2-filter-bar') || ctrl.parentElement;
  const origBtn = grp ? [...grp.querySelectorAll('button[aria-pressed="true"], [data-v24-filter][aria-pressed="true"]')].find((b) => b !== ctrl) : null;
  const st = { kind: 'button', ctrl, origBtn, origPressed: ctrl.getAttribute('aria-pressed') };
  ctrl.click(); return st;
}
function resetPerturb(st, win) {
  if (!st) return;
  if (st.kind === 'select') { st.ctrl.selectedIndex = st.origIdx; st.ctrl.value = st.origVal; st.ctrl.dispatchEvent(new win.Event('change', { bubbles: true })); }
  else if (st.kind === 'input') { st.ctrl.value = st.origVal; st.ctrl.dispatchEvent(new win.Event('input', { bubbles: true })); st.ctrl.dispatchEvent(new win.Event('change', { bubbles: true })); }
  else if (st.kind === 'check') { if (st.origRadio && st.origRadio !== st.ctrl) st.origRadio.click(); else if (st.ctrl.checked !== st.origChecked) st.ctrl.click(); }
  else if (st.kind === 'button') { if (st.origBtn) st.origBtn.click(); else if (st.ctrl.getAttribute('aria-pressed') !== st.origPressed) st.ctrl.click(); }
}
const targets = getTargets();
if (action === 'discover') {
  const items = [];
  targets.forEach((t, ti) => {
    const cleanTag = _qeSanitize(t.tag, 32);
    discoverControls(t.doc, t.win).forEach((el, ci) => items.push({
      ti,
      ci,
      tag: cleanTag ? ' ' + cleanTag : '',
      label: _qeSanitize(el.id || el.getAttribute('aria-label') || el.textContent || el.tagName, 32),
    }));
  });
  return items;
}
if (action === 'perturb') {
  const t = targets[argA], ctrl = t ? discoverControls(t.doc, t.win)[argB] : null;
  if (!ctrl) return null;
  const before = snapScope(ctrl, t.doc, t.win), st = triggerPerturb(ctrl, t.doc, t.win);
  if (!st) return null;
  window.__wf11Pending = { t, ctrl, before, st }; return { ok: true };
}
if (action === 'verify_reset') {
  const p = window.__wf11Pending; window.__wf11Pending = null;
  if (!p) return null;
  const after = snapScope(p.ctrl, p.t.doc, p.t.win);
  resetPerturb(p.st, p.t.win);
  const plotMut = after.plotSig !== p.before.plotSig, tblMut = after.tableSig !== p.before.tableSig;
  const jsonMut = after.jsonSig !== p.before.jsonSig, recMut = after.receiptSig !== p.before.receiptSig;
  const payMut = after.payloadSig !== p.before.payloadSig, outMut = after.outputSig !== p.before.outputSig;
  const txtMut = after.textSig !== p.before.textSig;
  const tjMut = tblMut && (!p.before.hasJson || jsonMut) && (!p.before.hasReceipt || recMut);
  const hasStruct = p.before.hasPlot || p.before.hasPayload || p.before.hasOutput || p.before.hasTable;
  const ok = p.before.isNoneUi
    ? (plotMut || payMut || outMut || tblMut || (!hasStruct && txtMut))
    : (p.before.hasPlot ? (plotMut || tjMut) : (p.before.hasTable && p.before.hasJson && p.before.hasReceipt ? tjMut : (tblMut || jsonMut || recMut || payMut || outMut)));
  return { ok };
}
return null;
"""


class _SafeHTTPHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args: Any, directory: str, **kwargs: Any) -> None:
        super().__init__(*args, directory=directory, **kwargs)

    def translate_path(self, path: str) -> str:
        out, root = Path(super().translate_path(path)).resolve(), Path(self.directory).resolve()
        return str(out) if out.is_relative_to(root) else str(root / "__forbidden__")

    def log_message(self, format: str, *args: Any) -> None:
        return


def _build_driver(no_chrome_sandbox: bool = False) -> Any:
    """Create headless Chromium WebDriver with SwiftShader rendering flags."""
    from selenium import webdriver
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.chrome.service import Service

    opts = Options()
    if os.environ.get("CHROME_BIN"):
        opts.binary_location = os.environ["CHROME_BIN"]
    for arg in resolve_chrome_flags(no_chrome_sandbox=no_chrome_sandbox):
        opts.add_argument(arg)
    driver_bin = os.environ.get("CHROMEDRIVER_BIN")
    driver = webdriver.Chrome(service=Service(executable_path=driver_bin), options=opts) if driver_bin else webdriver.Chrome(options=opts)
    configure_driver_timeouts(driver)
    return driver


def _discover_html_files(target_path: Path) -> list[Path]:
    if target_path.is_file():
        return [target_path] if target_path.suffix.lower() in {".html", ".htm"} else []
    if not target_path.is_dir():
        return []
    return [p for p in sorted(target_path.rglob("*.html")) if not (set(p.parts) & _SKIP_DIRS)]


def probe_causal_perturbation(driver: Any, url: str, vw: int) -> list[str]:
    """Perturb scoped WF-11 controls and assert Plot, Payload, Output, or Table+JSON+Receipt mutation."""
    errs: list[str] = []
    safe_url = sanitize_finding_text(url, max_len=240)
    for item in driver.execute_script(_WIRING_PERTURB_JS, "discover") or []:
        if not driver.execute_script(_WIRING_PERTURB_JS, "perturb", item["ti"], item["ci"]):
            continue
        time.sleep(_PERTURB_SETTLE_SEC)
        verdict = driver.execute_script(_WIRING_PERTURB_JS, "verify_reset")
        time.sleep(_RESET_SETTLE_SEC)
        if verdict and not verdict.get("ok"):
            raw_tag = sanitize_finding_text(item.get("tag", ""), max_len=32)
            tag_suffix = f" {raw_tag}" if raw_tag else ""
            label = sanitize_finding_text(item.get("label", ""), max_len=48)
            errs.append(
                f"[{safe_url}] [CAUSAL_PERTURBATION_NOOP{tag_suffix}] @{vw}px: "
                f"control '{label}' had no Plot, Payload, Output, or Table+JSON+Receipt mutation"
            )
    return errs


def _audit_url(driver: Any, url: str, ordered_vps: tuple[int, ...], allow_showcase_chrome: bool) -> list[str]:
    errs: list[str] = []
    safe_url = sanitize_finding_text(url, max_len=240)
    driver.get(url)
    time.sleep(_LOAD_SETTLE_SEC)
    perturb_vps = {ordered_vps[0], ordered_vps[-1], 1440, 390}
    for vw in ordered_vps:
        vh = _VIEWPORT_HEIGHTS.get(vw, 900)
        driver.execute_cdp_cmd("Emulation.setDeviceMetricsOverride", {"width": vw, "height": vh, "deviceScaleFactor": 1, "mobile": vw < 600})
        time.sleep(_RESIZE_SETTLE_SEC)
        errs.extend(f"[{safe_url}] {sanitize_finding_text(e, max_len=240)}" for e in (driver.execute_script(_WIRING_LAYOUT_JS, vw, allow_showcase_chrome) or []))
        if vw in perturb_vps:
            errs.extend(probe_causal_perturbation(driver, url, vw))
    return errs


def _audit_urls(
    urls: list[str],
    viewports: tuple[int, ...],
    allow_showcase_chrome: bool,
    *,
    allow_remote_url: bool = False,
    no_chrome_sandbox: bool = False,
) -> list[str]:
    safe_urls: list[str] = []
    for url in urls:
        try:
            safe_urls.append(validate_url_target(url, allow_remote=allow_remote_url))
        except ValueError as exc:
            return [f"[FETCH_ERROR] {sanitize_finding_text(url, 96)}: {sanitize_finding_text(exc, 120)}"]
    if not safe_urls:
        return []
    ordered_vps = tuple(sorted(set(viewports), reverse=True)) or (1440, 900, 390)
    driver = _build_driver(no_chrome_sandbox=no_chrome_sandbox)
    errs: list[str] = []
    try:
        for url in safe_urls:
            errs.extend(_audit_url(driver, url, ordered_vps, allow_showcase_chrome))
    finally:
        driver.quit()
    return errs


def run_wiring_cdp(
    target: str,
    html_files: list[Path] | None = None,
    *,
    viewports: tuple[int, ...] = (390, 900, 1440),
    allow_showcase_chrome: bool = False,
    allow_remote_url: bool = False,
    no_chrome_sandbox: bool = False,
) -> list[str]:
    """Run WF-11 Pass 3 live Chrome CDP layout, receipt & causal perturbation checks."""
    if target.startswith(("http://", "https://")):
        return _audit_urls(
            [target], viewports, allow_showcase_chrome,
            allow_remote_url=allow_remote_url, no_chrome_sandbox=no_chrome_sandbox,
        )
    root = Path(target).resolve()
    files = html_files if html_files is not None else _discover_html_files(root)
    if not files:
        return []
    serve_dir = root.parent if root.is_file() else root
    srv = ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(_SafeHTTPHandler, directory=str(serve_dir)))
    srv.daemon_threads = True
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        base = f"http://127.0.0.1:{srv.server_address[1]}"
        urls = [f"{base}/{urllib.parse.quote(Path(f).resolve().relative_to(serve_dir).as_posix(), safe='/')}" for f in files]
        return _audit_urls(
            urls, viewports, allow_showcase_chrome,
            allow_remote_url=allow_remote_url, no_chrome_sandbox=no_chrome_sandbox,
        )
    finally:
        srv.shutdown()
        srv.server_close()


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit("Usage: audit_wiring_cdp.py <html_file_or_dir_or_url>")
    issues = run_wiring_cdp(sys.argv[1])
    for issue in issues:
        print(issue)
    raise SystemExit(1 if issues else 0)
