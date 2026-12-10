/* SPDX-License-Identifier: Apache-2.0 */
/* Quiet UI Evidence Lifecycle & Series Validation Registry */
(function (global) {
  'use strict';

  var MAX_SERIES_POINTS = 100000;
  var tagControllers = new Map();
  var externalControllers = new Set();
  var attrSets = new Map();
  var anyMounted = new WeakSet();
  var refByEl = typeof WeakMap === 'function' ? new WeakMap() : null;
  var trackedRefs = new Set();
  var boundAttrs = typeof WeakMap === 'function' ? new WeakMap() : new Map();
  var teardownCallbacks = new Set();

  function getAttrSet(key) {
    var ws = attrSets.get(key);
    if (!ws) {
      ws = new WeakSet();
      attrSets.set(key, ws);
    }
    return ws;
  }

  function trackElementRef(el) {
    if (refByEl && refByEl.has(el)) return;
    if (trackedRefs.size > 512 && typeof WeakRef === 'function') {
      trackedRefs.forEach(function (r) { if (typeof r.deref === 'function' && !r.deref()) trackedRefs.delete(r); });
    }
    var ref = typeof WeakRef === 'function' ? new WeakRef(el) : el;
    trackedRefs.add(ref);
    if (refByEl) refByEl.set(el, ref);
  }

  function getSignal(tag) {
    var key = (tag === undefined || tag === null) ? 'default' : String(tag);
    var existing = tagControllers.get(key);
    if (existing && (!existing.signal || !existing.signal.aborted)) return existing.signal;
    if (typeof AbortController !== 'function') return undefined;
    var ctrl = new AbortController();
    tagControllers.set(key, ctrl);
    return ctrl.signal;
  }

  function registerController(ctrl) {
    if (ctrl && typeof ctrl.abort === 'function') externalControllers.add(ctrl);
    return ctrl;
  }

  function markMounted(el, attrName) {
    var key = attrName ? String(attrName) : 'data-mounted';
    var ws = getAttrSet(key);
    if (!el || ws.has(el) || (el.getAttribute && el.getAttribute(key) === '1')) {
      return false;
    }
    ws.add(el);
    anyMounted.add(el);
    trackElementRef(el);
    if (el.setAttribute) {
      el.setAttribute('data-mounted', '1');
      if (attrName) {
        el.setAttribute(key, '1');
        var attrs = boundAttrs.get(el);
        if (!attrs) {
          attrs = new Set();
          boundAttrs.set(el, attrs);
        }
        attrs.add(key);
      }
    }
    return true;
  }

  function isMounted(el, attrName) {
    if (!el) return false;
    if (attrName) {
      var key = String(attrName);
      var ws = attrSets.get(key);
      return Boolean((ws && ws.has(el)) || (el.getAttribute && el.getAttribute(key) === '1'));
    }
    return anyMounted.has(el) || Boolean(el.getAttribute && el.getAttribute('data-mounted') === '1');
  }

  function onDestroy(fn) {
    if (typeof fn === 'function') teardownCallbacks.add(fn);
  }

  function abortControllerSafe(ctrl) {
    try { if (ctrl && typeof ctrl.abort === 'function') ctrl.abort(); } catch (_err) {}
  }

  function destroy() {
    tagControllers.forEach(abortControllerSafe);
    externalControllers.forEach(abortControllerSafe);
    tagControllers.clear();
    externalControllers.clear();
    var callbacks = Array.from(teardownCallbacks);
    teardownCallbacks.clear();
    for (var i = 0; i < callbacks.length; i += 1) {
      try { callbacks[i](); } catch (_err) {}
    }
    trackedRefs.forEach(function (ref) {
      try {
        var el = (ref && typeof ref.deref === 'function') ? ref.deref() : ref;
        if (el && el.removeAttribute) {
          el.removeAttribute('data-mounted');
          var attrs = boundAttrs.get(el);
          if (attrs) attrs.forEach(function (attr) { el.removeAttribute(attr); });
        }
      } catch (_err) {}
    });
    trackedRefs.clear();
    anyMounted = new WeakSet();
    if (refByEl) refByEl = new WeakMap();
    boundAttrs = typeof WeakMap === 'function' ? new WeakMap() : new Map();
    attrSets.clear();
  }

  function validateSeries(series, label, maxLen) {
    var name = (label === undefined || label === null || label === '') ? 'series' : String(label);
    var limit = (typeof maxLen === 'number' && Number.isFinite(maxLen) && maxLen >= 0) ? maxLen : MAX_SERIES_POINTS;
    if (series === undefined || series === null) return [];
    if (!Array.isArray(series)) throw new TypeError(name + ' must be an array');
    if (series.length > limit) throw new RangeError(name + ' exceeds max length of ' + limit);
    var out = new Array(series.length);
    for (var i = 0; i < series.length; i += 1) {
      var v = series[i];
      if (v === null || v === undefined || typeof v === 'boolean' || typeof v === 'symbol' || (typeof v === 'string' && v.trim() === '')) {
        throw new RangeError(name + '[' + i + '] is not a finite number');
      }
      var n = Number(v);
      if (!Number.isFinite(n)) throw new RangeError(name + '[' + i + '] is not a finite number');
      out[i] = n;
    }
    return out;
  }

  var api = (global.QuietEvidence && typeof global.QuietEvidence === 'object') ? global.QuietEvidence : {};
  api.MAX_SERIES_POINTS = MAX_SERIES_POINTS;
  api.getSignal = getSignal;
  api.registerController = registerController;
  api.markMounted = markMounted;
  api.isMounted = isMounted;
  api.onDestroy = onDestroy;
  api.destroy = destroy;
  api.validateSeries = validateSeries;
  global.QuietEvidence = api;
  global.destroyQuietEvidence = destroy;
})(typeof window !== 'undefined' ? window : globalThis);
