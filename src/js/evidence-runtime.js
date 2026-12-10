/* SPDX-License-Identifier: Apache-2.0 */
/**
 * Quiet UI Pillar 2 — Progressive-Enhancement Evidence Runtime (<= 250L, zero deps).
 * Features:
 *   1. Synchronized multi-channel waveform cursor readout ([data-qe-scope="true"])
 *   2. Pedagogical Flow equation-to-visual term highlighting ([data-term])
 *   3. Spec drawer metadata & copy-JSON feedback
 */
(function (window, document) {
  'use strict';

  var docBound = false;
  var ecoBound = false;
  var destroyHookRegistered = false;
  var localController = null;
  var alive = true;
  var boundScopes = typeof WeakSet === 'function' ? new WeakSet() : null;
  var boundCopyBtns = typeof WeakSet === 'function' ? new WeakSet() : null;
  var trackedScopeEls = new Set();
  var trackedCopyBtns = new Set();
  var activeTimers = new Set();

  function getQuietEvidence() {
    var qe = window.QuietEvidence;
    return (qe && typeof qe === 'object') ? qe : null;
  }

  function acquireSignal() {
    var qe = getQuietEvidence();
    if (qe && typeof qe.getSignal === 'function') {
      var sig = qe.getSignal('evidence-runtime');
      if (sig && !sig.aborted) return sig;
    }
    if (localController && localController.signal && !localController.signal.aborted) {
      return localController.signal;
    }
    if (typeof AbortController === 'function') {
      localController = new AbortController();
      if (qe && typeof qe.registerController === 'function') {
        qe.registerController(localController);
      }
      return localController.signal;
    }
    return undefined;
  }

  function listenerOpts(sig, capture) {
    if (sig && capture) return { signal: sig, capture: true };
    if (sig) return { signal: sig };
    return capture ? true : false;
  }

  function scheduleTimer(fn, delay) {
    var id = window.setTimeout(function () {
      activeTimers.delete(id);
      fn();
    }, delay);
    activeTimers.add(id);
    return id;
  }

  function isElementBound(el, weakSet, attrName) {
    if (!el) return true;
    if (weakSet && weakSet.has(el)) return true;
    var qe = getQuietEvidence();
    if (qe && typeof qe.isMounted === 'function' && qe.isMounted(el, attrName)) return true;
    if (attrName && el.getAttribute && el.getAttribute(attrName) === '1') return true;
    return false;
  }

  function markElementBound(el, weakSet, attrName, trackedSet) {
    if (!el) return false;
    if (weakSet && weakSet.has(el)) return false;
    var qe = getQuietEvidence();
    if (qe && typeof qe.markMounted === 'function') {
      if (!qe.markMounted(el, attrName)) return false;
    } else if (attrName && el.setAttribute) {
      if (el.getAttribute && el.getAttribute(attrName) === '1') return false;
      el.setAttribute(attrName, '1');
    }
    if (weakSet) weakSet.add(el);
    if (trackedSet) trackedSet.add(typeof WeakRef === 'function' ? new WeakRef(el) : el);
    return true;
  }

  function cleanupRuntime() {
    alive = false;
    docBound = false;
    ecoBound = false;
    destroyHookRegistered = false;
    if (localController) {
      try { localController.abort(); } catch (_err) {}
      localController = null;
    }
    activeTimers.forEach(function (id) {
      try { window.clearTimeout(id); } catch (_err) {}
    });
    activeTimers.clear();
    trackedScopeEls.forEach(function (ref) {
      try {
        var el = (ref && typeof ref.deref === 'function') ? ref.deref() : ref;
        if (el && el.removeAttribute) el.removeAttribute('data-qe-scope-bound');
        if (el && el.dataset) delete el.dataset.qeScopeBound;
      } catch (_err) {}
    });
    trackedScopeEls.clear();
    trackedCopyBtns.forEach(function (ref) {
      try {
        var btn = (ref && typeof ref.deref === 'function') ? ref.deref() : ref;
        if (btn && btn.removeAttribute) btn.removeAttribute('data-qe-copy-bound');
      } catch (_err) {}
    });
    trackedCopyBtns.clear();
    if (typeof WeakSet === 'function') {
      boundScopes = new WeakSet();
      boundCopyBtns = new WeakSet();
    }
    if (document && document.documentElement && document.documentElement.dataset) {
      delete document.documentElement.dataset.qeEcoFallback;
    }
  }

  function ensureLifecycle() {
    alive = true;
    var qe = getQuietEvidence();
    var sig = acquireSignal();
    if (qe && typeof qe.onDestroy === 'function' && !destroyHookRegistered) {
      qe.onDestroy(cleanupRuntime);
      destroyHookRegistered = true;
    }
    return sig;
  }

  function findNearestSample(samples, targetT, maxGap) {
    if (!Array.isArray(samples) || samples.length === 0) return null;
    for (let i = 0; i < samples.length - 1; i++) {
      const a = samples[i];
      const b = samples[i + 1];
      if (!Array.isArray(a) || !Array.isArray(b) || a.length < 2 || b.length < 2) continue;
      const t0 = Number(a[0]);
      const t1 = Number(b[0]);
      if (targetT >= t0 && targetT <= t1) {
        if (Math.abs(targetT - t0) < 1e-6 && a[1] !== null && a[1] !== undefined) return a;
        if (Math.abs(targetT - t1) < 1e-6 && b[1] !== null && b[1] !== undefined) return b;
        if (a[1] === null || a[1] === undefined || b[1] === null || b[1] === undefined) {
          return null;
        }
        if (Number.isFinite(maxGap) && maxGap > 0 && (t1 - t0) > maxGap) {
          return null;
        }
      }
    }
    let best = null;
    let bestDt = Infinity;
    for (let i = 0; i < samples.length; i++) {
      const s = samples[i];
      if (!Array.isArray(s) || s.length < 2) continue;
      const dt = Math.abs(Number(s[0]) - targetT);
      if (dt < bestDt) {
        bestDt = dt;
        best = s;
      }
    }
    return best;
  }

  function renderScopeAtTime(svg, meta, targetT) {
    if (!Number.isFinite(meta.x0) || !Number.isFinite(meta.pw) || meta.pw <= 0) return;
    if (!Number.isFinite(meta.t_min) || !Number.isFinite(meta.t_span) || meta.t_span <= 0) return;
    const t = Math.max(meta.t_min, Math.min(meta.t_min + meta.t_span, targetT));
    const clampedX = meta.x0 + ((t - meta.t_min) / meta.t_span) * meta.pw;
    svg.dataset.qeCursorT = String(t);

    const cursorLine = svg.querySelector('.qe-live-cursor');
    if (cursorLine) {
      cursorLine.setAttribute('x1', clampedX.toFixed(1));
      cursorLine.setAttribute('x2', clampedX.toFixed(1));
      cursorLine.setAttribute('visibility', 'visible');
    }

    const wrap = svg.closest('.qe-waveform-wrap') || svg.closest('.qe-plot-wrap');
    const readout = wrap ? wrap.querySelector('.qe-scope-readout') : null;
    if (!readout) return;

    const gapLim = Number(meta.max_gap);
    const vals = (meta.channels || []).map(function (ch) {
      const cid = String((ch && ch.id) || 'CH').toUpperCase();
      const s = findNearestSample(ch && ch.samples, t, gapLim);
      if (!s || s[1] === null || s[1] === undefined) {
        return cid + ': DROPOUT';
      }
      const vStr = typeof s[1] === 'number' ? Number(s[1]).toFixed(2) : String(s[1]);
      return cid + ': ' + vStr + (ch.unit ? '\u00a0' + ch.unit : '');
    });
    readout.textContent = 't = ' + t.toFixed(2) + '\u00a0' + (meta.t_unit || '') + '  |  ' + vals.join('  |  ');
  }

  function updateScopeCursor(svg, meta, clientX) {
    const rect = svg.getBoundingClientRect();
    const vb = svg.viewBox && svg.viewBox.baseVal;
    if (!rect.width || !vb || !vb.width || !meta.pw || meta.pw <= 0) return;
    const svgX = ((clientX - rect.left) / rect.width) * vb.width;
    const clampedX = Math.max(meta.x0, Math.min(meta.x0 + meta.pw, svgX));
    const t = meta.t_min + ((clampedX - meta.x0) / meta.pw) * meta.t_span;
    renderScopeAtTime(svg, meta, t);
  }

  function clearScopeCursor(svg) {
    const cursorLine = svg.querySelector('.qe-live-cursor');
    if (cursorLine) cursorLine.setAttribute('visibility', 'hidden');
    const wrap = svg.closest('.qe-waveform-wrap') || svg.closest('.qe-plot-wrap');
    const readout = wrap ? wrap.querySelector('.qe-scope-readout') : null;
    if (readout) {
      if (readout._qeDefaultNodes && readout._qeDefaultNodes.length) {
        readout.replaceChildren.apply(readout, readout._qeDefaultNodes.map(function (n) { return n.cloneNode(true); }));
      } else if (readout.dataset.default) {
        readout.textContent = readout.dataset.default;
      }
    }
  }

  function initWaveforms(sig) {
    const opts = listenerOpts(sig);
    document.querySelectorAll('svg[data-qe-scope="true"]').forEach(function (svg) {
      if (isElementBound(svg, boundScopes, 'data-qe-scope-bound')) return;
      const wrap = svg.closest('.qe-waveform-wrap') || svg.closest('.qe-plot-wrap');
      const dataEl = wrap ? wrap.querySelector('.qe-scope-data') : null;
      const roEl = wrap ? wrap.querySelector('.qe-scope-readout') : null;
      if (roEl && !roEl._qeDefaultNodes) roEl._qeDefaultNodes = Array.from(roEl.childNodes, function (n) { return n.cloneNode(true); });
      if (!dataEl) return;
      let meta = null;
      try {
        meta = JSON.parse(dataEl.textContent || '{}');
      } catch (_err) {
        return;
      }
      if (!markElementBound(svg, boundScopes, 'data-qe-scope-bound', trackedScopeEls)) return;
      svg.dataset.qeScopeBound = '1';
      svg.addEventListener('pointermove', function (ev) { updateScopeCursor(svg, meta, ev.clientX); }, opts);
      svg.addEventListener('pointerdown', function (ev) { updateScopeCursor(svg, meta, ev.clientX); }, opts);
      svg.addEventListener('pointerleave', function () { clearScopeCursor(svg); }, opts);
      svg.addEventListener('keydown', function (ev) {
        const curT = Number(svg.dataset.qeCursorT || meta.t_min);
        const dt = Number(meta.dt);
        const step = (Number.isFinite(dt) && dt > 0 && ((meta.t_span || 1) / dt) <= 200) ? dt : ((meta.t_span || 1) / 40);
        if (ev.key === 'ArrowRight') { ev.preventDefault(); renderScopeAtTime(svg, meta, curT + step); }
        else if (ev.key === 'ArrowLeft') { ev.preventDefault(); renderScopeAtTime(svg, meta, curT - step); }
        else if (ev.key === 'Home') { ev.preventDefault(); renderScopeAtTime(svg, meta, meta.t_min); }
        else if (ev.key === 'End') { ev.preventDefault(); renderScopeAtTime(svg, meta, meta.t_min + meta.t_span); }
        else if (ev.key === 'Escape') { clearScopeCursor(svg); }
      }, opts);
    });
  }

  function setActiveTerm(scopeRoot, termKey) {
    if (!scopeRoot) return;
    scopeRoot.querySelectorAll('[data-term]').forEach(function (el) {
      if (!termKey) {
        el.classList.remove('is-term-active', 'is-term-dimmed');
      } else if (el.getAttribute('data-term') === termKey) {
        el.classList.add('is-term-active');
        el.classList.remove('is-term-dimmed');
      } else {
        el.classList.remove('is-term-active');
        el.classList.add('is-term-dimmed');
      }
    });
  }

  function initPedagogicalTerms(sig) {
    if (docBound) return;
    docBound = true;
    const opts = listenerOpts(sig);
    const resolveScope = function (ev) {
      const target = ev.target && ev.target.closest ? ev.target.closest('[data-term]') : null;
      if (!target) return null;
      return { target: target, scope: target.closest('.qe-pedagogy-scope') || target.closest('.qe-figure') || document };
    };
    document.addEventListener('pointerover', function (ev) { const r = resolveScope(ev); if (r) setActiveTerm(r.scope, r.target.getAttribute('data-term')); }, opts);
    document.addEventListener('pointerout', function (ev) { const r = resolveScope(ev); if (r) setActiveTerm(r.scope, r.scope.dataset.pinnedTerm || null); }, opts);
    document.addEventListener('click', function (ev) {
      const btn = ev.target && ev.target.closest ? ev.target.closest('button[data-term], .qe-eq-term[data-term]') : null;
      if (!btn) return;
      const scope = btn.closest('.qe-pedagogy-scope') || btn.closest('.qe-figure') || document;
      const term = btn.getAttribute('data-term');
      const next = (scope.dataset.pinnedTerm === term) ? '' : (term || '');
      if (next) scope.dataset.pinnedTerm = next;
      else delete scope.dataset.pinnedTerm;
      setActiveTerm(scope, next || null);
      scope.querySelectorAll('button[data-term], .qe-eq-term[data-term]').forEach(function (b) {
        b.setAttribute('aria-pressed', (next && b.getAttribute('data-term') === next) ? 'true' : 'false');
      });
    }, opts);
    document.addEventListener('focusin', function (ev) { const r = resolveScope(ev); if (r) setActiveTerm(r.scope, r.target.getAttribute('data-term')); }, opts);
    document.addEventListener('focusout', function (ev) { const r = resolveScope(ev); if (r) setActiveTerm(r.scope, r.scope.dataset.pinnedTerm || null); }, opts);
  }

  function copyWithFallback(txt, btn, defaultLabel, statusEl) {
    const label = defaultLabel || 'Copy JSON Spec';
    const markCopied = function (msg) {
      if (statusEl) {
        statusEl.textContent = msg;
        statusEl.classList.add('is-visible');
        scheduleTimer(function () { statusEl.classList.remove('is-visible'); statusEl.textContent = ''; }, 1800);
      } else {
        btn.textContent = msg;
        scheduleTimer(function () { btn.textContent = label; }, 1400);
      }
    };
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(txt).then(function () { markCopied('Copied'); }).catch(function () {});
      return;
    }
    const ta = document.createElement('textarea');
    ta.value = txt;
    ta.setAttribute('readonly', '');
    ta.style.cssText = 'position:fixed;opacity:0;pointer-events:none;left:-9999px';
    document.body.appendChild(ta);
    ta.select();
    try { if (document.execCommand('copy')) markCopied('Copied'); } catch (_err) {}
    document.body.removeChild(ta);
  }

  function initSpecDrawers(sig) {
    const opts = listenerOpts(sig);
    document.querySelectorAll('.qe-spec-drawer').forEach(function (dlg) {
      const pre = dlg.querySelector('pre');
      if (!pre) return;
      let btn = dlg.querySelector('.qe-copy-spec-btn');
      if (!btn) {
        btn = document.createElement('button');
        btn.type = 'button';
        btn.className = 'va-pill-btn qe-copy-spec-btn';
        btn.textContent = 'Copy JSON Spec';
        pre.parentNode.insertBefore(btn, pre);
      }
      if (isElementBound(btn, boundCopyBtns, 'data-qe-copy-bound')) return;
      if (!markElementBound(btn, boundCopyBtns, 'data-qe-copy-bound', trackedCopyBtns)) return;
      btn.addEventListener('click', function () { copyWithFallback(pre.textContent || '', btn, 'Copy JSON Spec'); }, opts);
    });
  }

  function activateEcoTabFallback(tabBtn) {
    const wrap = tabBtn && tabBtn.closest('.qe-eco-drawer');
    if (!wrap) return;
    const targetId = tabBtn.getAttribute('aria-controls');
    wrap.querySelectorAll('.qe-eco-tab[role="tab"]').forEach(function (t) {
      const on = t === tabBtn;
      t.setAttribute('aria-selected', on ? 'true' : 'false');
      t.tabIndex = on ? 0 : -1;
    });
    wrap.querySelectorAll('.qe-eco-panel[role="tabpanel"]').forEach(function (p) {
      if (p.id === targetId) p.removeAttribute('hidden');
      else p.setAttribute('hidden', 'until-found');
    });
  }

  function initEcoAndModeFallback(sig) {
    const hideUnusedModebars = function () {
      if (!alive) return;
      const hasEcharts = typeof window.echarts !== 'undefined' || (window.parent && window.parent !== window && typeof window.parent.echarts !== 'undefined');
      if (typeof window.QuietEChartsAdapter === 'undefined' && !hasEcharts) {
        document.querySelectorAll('.qe-plot-modebar').forEach(function (bar) { bar.hidden = true; });
      }
    };
    if (typeof queueMicrotask === 'function') queueMicrotask(hideUnusedModebars);
    else scheduleTimer(hideUnusedModebars, 0);
    if (typeof window.QuietEChartsAdapter !== 'undefined' || ecoBound || document.documentElement.dataset.qeEcoFallback === '1') return;
    ecoBound = true;
    document.documentElement.dataset.qeEcoFallback = '1';
    const opts = listenerOpts(sig);
    document.addEventListener('click', function (ev) {
      if (typeof window.QuietEChartsAdapter !== 'undefined') return;
      const tab = ev.target && ev.target.closest ? ev.target.closest('.qe-eco-tab[role="tab"]') : null;
      if (tab) { activateEcoTabFallback(tab); return; }
      const copyBtn = ev.target && ev.target.closest ? ev.target.closest('.qe-copy-btn') : null;
      if (copyBtn) {
        const drw = copyBtn.closest('.qe-eco-drawer');
        const pre = drw && drw.querySelector('.qe-eco-panel:not([hidden]) pre');
        if (pre) copyWithFallback(pre.textContent || '', copyBtn, copyBtn.textContent, drw.querySelector('.qe-copy-status'));
      }
    }, opts);
    document.addEventListener('keydown', function (ev) {
      if (typeof window.QuietEChartsAdapter !== 'undefined') return;
      const tab = ev.target && ev.target.closest ? ev.target.closest('.qe-eco-tab[role="tab"]') : null;
      if (!tab) return;
      const list = tab.closest('[role="tablist"]');
      const tabs = list ? Array.prototype.slice.call(list.querySelectorAll('.qe-eco-tab[role="tab"]')) : [];
      const idx = tabs.indexOf(tab);
      if (idx < 0) return;
      const nxt = ev.key === 'ArrowRight' ? (idx + 1) % tabs.length : (ev.key === 'ArrowLeft' ? (idx - 1 + tabs.length) % tabs.length : (ev.key === 'Home' ? 0 : (ev.key === 'End' ? tabs.length - 1 : -1)));
      if (nxt >= 0) { ev.preventDefault(); activateEcoTabFallback(tabs[nxt]); tabs[nxt].focus(); }
    }, opts);
    document.addEventListener('beforematch', function (ev) {
      if (typeof window.QuietEChartsAdapter !== 'undefined') return;
      const panel = ev.target && ev.target.closest ? ev.target.closest('.qe-eco-panel[role="tabpanel"]') : null;
      const tid = panel && panel.getAttribute('aria-labelledby');
      if (tid) activateEcoTabFallback(document.getElementById(tid));
    }, listenerOpts(sig, true));
  }

  function boot() {
    const sig = ensureLifecycle();
    initWaveforms(sig);
    initPedagogicalTerms(sig);
    initSpecDrawers(sig);
    initEcoAndModeFallback(sig);
  }

  if (typeof document !== 'undefined' && document) {
    if (document.readyState === 'loading') {
      document.addEventListener('DOMContentLoaded', boot, listenerOpts(ensureLifecycle()));
    } else {
      boot();
    }
  }

  window.QuietEvidenceRuntime = {
    boot: boot,
    destroy: cleanupRuntime,
    setActiveTerm: setActiveTerm,
    renderScopeAtTime: renderScopeAtTime,
    clearScopeCursor: clearScopeCursor
  };
})(window, typeof document !== 'undefined' ? document : null);
