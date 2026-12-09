/* SPDX-License-Identifier: Apache-2.0 */
/* Quiet UI v9.6 — Dynamic Chart, Table, JSON, Receipt & Output Solver for v11 and v06 */
(function (global) {
  'use strict';

  var V11_BASE = [
    { q: 1, y: 36.4, u: 1.1 }, { q: 2, y: 32.6, u: 1.3 }, { q: 3, y: 30.8, u: 1.4 }, { q: 4, y: 28.4, u: 1.5 },
    { q: 5, y: 27.9, u: 1.6 }, { q: 6, y: 26.2, u: 1.6 }, { q: 7, y: 26.3, u: 1.7 }, { q: 8, y: 25.1, u: 1.8 },
  ];
  var V06_BINS = [
    { x: 0.05, y: 0.06, u: 0.022 }, { x: 0.15, y: 0.16, u: 0.033 }, { x: 0.25, y: 0.24, u: 0.039 }, { x: 0.35, y: 0.36, u: 0.044 },
    { x: 0.45, y: 0.43, u: 0.045 }, { x: 0.55, y: 0.52, u: 0.046 }, { x: 0.65, y: 0.59, u: 0.045 }, { x: 0.75, y: 0.66, u: 0.043 },
    { x: 0.85, y: 0.73, u: 0.041 }, { x: 0.95, y: 0.81, u: 0.036 },
  ];
  var SVG_NS = 'http://www.w3.org/2000/svg', F8_NORM = 1 - Math.exp(-0.35 * 7);
  function setDisp(el, show) {
    if (!el) return;
    if (show) { el.removeAttribute('display'); if (el.style) el.style.display = ''; }
    else { el.setAttribute('display', 'none'); if (el.style) el.style.display = 'none'; }
  }
  function setAttrs(el, map) { for (var k in map) el.setAttribute(k, map[k]); }
  function parseBps(btn) {
    var raw = btn && btn.dataset && (btn.dataset.shock || btn.dataset.bps);
    if (raw !== undefined && raw !== '') { var n = parseInt(String(raw), 10); if (Number.isFinite(n)) return n; }
    var m = btn && String(btn.textContent || '').match(/([+-]?\d+)\s*bps/i);
    return m ? parseInt(m[1], 10) : 250;
  }
  function computeV11Data(bps, winKey, btn) {
    var q1Target = btn && btn.dataset && btn.dataset.q1 ? parseFloat(btn.dataset.q1) : NaN;
    var q8Target = btn && btn.dataset && btn.dataset.q8 ? parseFloat(btn.dataset.q8) : NaN;
    var useTarget = Number.isFinite(q8Target) && bps !== 250;
    var q1T = Number.isFinite(q1Target) ? q1Target : V11_BASE[0].y;
    var amp = 2.6 + (12.0 - 2.6) * (bps / 250);
    var modelFn = useTarget
      ? function (x) { return q1T - (q1T - q8Target) * ((1 - Math.exp(-0.35 * (x - 1))) / F8_NORM); }
      : function (x) { return 36.5 - amp * (1 - Math.exp(-0.35 * (x - 1))); };
    var span = V11_BASE[7].y - V11_BASE[0].y;
    var allPts = V11_BASE.map(function (b) {
      var y0 = 36.4 - 2.6 * ((1 - Math.exp(-0.35 * (b.q - 1))) / F8_NORM);
      var y = bps === 250 ? b.y : (useTarget
        ? Number((q1T + ((b.y - V11_BASE[0].y) / span) * (q8Target - q1T)).toFixed(1))
        : Number((y0 + (bps / 250) * (b.y - y0)).toFixed(1)));
      return { x: b.q, y: y, u: b.u, m: Number(modelFn(b.q).toFixed(1)) };
    });
    var k = String(winKey || 'all').toLowerCase();
    var pts = (k === 'zero' || k === 'empty' || k === '0') ? [] : (k === 'early' || k === 'q1-q4' ? allPts.slice(0, 4) : allPts);
    return { pts: pts, modelFn: modelFn };
  }
  function filterV06Bins(filterKey) {
    var k = String(filterKey || 'all').toLowerCase();
    if (k === 'empty' || k === 'zero') return [];
    if (k === 'high') return V06_BINS.filter(function (b) { return b.x >= 0.65 - 1e-9; });
    return k === 'sparse' ? V06_BINS.slice(0, 3) : V06_BINS.slice();
  }
  function plotGeom(svg) {
    var f = svg.querySelectorAll('rect[data-role="frame"]'), f0 = f[0], f1 = f[1];
    var x0 = f0 ? parseFloat(f0.getAttribute('x')) : 80, y0 = f0 ? parseFloat(f0.getAttribute('y')) : 26;
    var pw = f0 ? parseFloat(f0.getAttribute('width')) : 494, ph = f0 ? parseFloat(f0.getAttribute('height')) : 224;
    var ry0 = f1 ? parseFloat(f1.getAttribute('y')) : (y0 + ph + 56), rh = f1 ? parseFloat(f1.getAttribute('height')) : 72;
    return { x0: x0, y0: y0, pw: pw, ph: ph, dx0: x0 + pw * 0.035, dpw: pw * 0.93, ry0: ry0, rh: rh };
  }

  function ensureSeriesGroup(svg, doc, attr, keepCount) {
    var clipG = svg.querySelector('g[clip-path]'), host = clipG || svg, grp = host.querySelector('[' + attr + ']');
    if (!grp) {
      grp = doc.createElementNS(SVG_NS, 'g');
      grp.setAttribute(attr, '1');
      Array.prototype.slice.call(host.children, clipG ? keepCount : 0).forEach(function (el) {
        if (clipG || /^(path|polyline|polygon|circle)$/i.test(el.tagName)) grp.appendChild(el);
      });
      host.appendChild(grp);
    }
    var frames = svg.querySelectorAll('rect[data-role="frame"]'), resPairs = [], annGroups = [], seenRes = false;
    var svgKids = Array.prototype.slice.call(svg.children), clipIdx = clipG ? svgKids.indexOf(clipG) : -1;
    for (var j = 0; j < svgKids.length; j += 1) {
      var el = svgKids[j];
      if (frames[1] && el === frames[1]) { seenRes = true; continue; }
      if (!seenRes && clipIdx >= 0 && j > clipIdx) {
        var isKo = el.classList && el.classList.contains('qe-svg-knockout'), koTxt = (el.textContent || '').trim();
        if (/^(circle|line)$/i.test(el.tagName) || (isKo && (!/Regulatory|Floor|Ceiling/i.test(koTxt) || /^Q[48]\b/i.test(koTxt)))) annGroups.push(el);
      } else if (seenRes && el.tagName.toLowerCase() === 'line' && svgKids[j + 1] && svgKids[j + 1].tagName.toLowerCase() === 'circle') {
        resPairs.push([el, svgKids[j + 1]]);
      }
    }
    return { grp: grp, resPairs: resPairs, annGroups: annGroups };
  }
  function updateMarkersAndResiduals(grp, resPairs, g, pts, xMin, xMax, yMin, yMax, resFn) {
    setDisp(grp, pts.length > 0);
    var px = function (xv) { return g.dx0 + ((xv - xMin) / (xMax - xMin || 1)) * g.dpw; };
    var py = function (yv) { return Math.max(g.y0, Math.min(g.y0 + g.ph, g.y0 + g.ph - ((yv - yMin) / (yMax - yMin || 1)) * g.ph)); };
    var mNodes = Array.prototype.slice.call(grp.children).filter(function (el) {
      return (el.tagName.toLowerCase() === 'g' && el.querySelector('circle')) || el.tagName.toLowerCase() === 'circle';
    });
    for (var i = 0; i < mNodes.length; i += 1) {
      var m = mNodes[i], show = i < pts.length, wLines = [], prev = m.previousElementSibling;
      setDisp(m, show);
      for (var w = 0; w < 3 && prev && prev.tagName.toLowerCase() === 'line'; w += 1) { wLines.unshift(prev); prev = prev.previousElementSibling; }
      wLines.forEach(function (ln) { setDisp(ln, show); });
      if (!show) continue;
      var pt = pts[i], cx = px(pt.x), cy = py(pt.y), c = m.tagName.toLowerCase() === 'circle' ? m : m.querySelector('circle');
      if (c) setAttrs(c, { cx: cx.toFixed(1), cy: cy.toFixed(1) });
      if (wLines.length === 3) {
        var yHi = py(pt.y + pt.u).toFixed(1), yLo = py(pt.y - pt.u).toFixed(1), cxS = cx.toFixed(1);
        setAttrs(wLines[0], { x1: cxS, x2: cxS, y1: yHi, y2: yLo });
        setAttrs(wLines[1], { x1: (cx - 3).toFixed(1), x2: (cx + 3).toFixed(1), y1: yHi, y2: yHi });
        setAttrs(wLines[2], { x1: (cx - 3).toFixed(1), x2: (cx + 3).toFixed(1), y1: yLo, y2: yLo });
      }
    }
    var yZero = g.ry0 + g.rh * 0.5;
    for (var r = 0; r < resPairs.length; r += 1) {
      var showR = r < pts.length;
      setDisp(resPairs[r][0], showR); setDisp(resPairs[r][1], showR);
      if (!showR) continue;
      var rp = pts[r], rpx = px(rp.x).toFixed(1), rv = Math.max(-2.8, Math.min(2.8, resFn(rp)));
      var rpy = Math.max(g.ry0 + 5, Math.min(g.ry0 + g.rh - 5, g.ry0 + g.rh - ((rv + 3) / 6) * g.rh)).toFixed(1);
      setAttrs(resPairs[r][0], { x1: rpx, x2: rpx, y1: yZero.toFixed(1), y2: rpy });
      setAttrs(resPairs[r][1], { cx: rpx, cy: rpy });
    }
    return { px: px, py: py };
  }
  function updateEChartsWrap(doc, root, mutator) {
    var wrap = root ? root.querySelector('.qe-plot-wrap[data-quiet-echarts]') : null;
    if (!wrap) return;
    try {
      var payload = JSON.parse(wrap.dataset.quietEcharts || '{}');
      mutator(payload);
      wrap.dataset.quietEcharts = JSON.stringify(payload);
      delete wrap.dataset.qeMountKey;
      if (global.QuietEChartsAdapter && typeof global.QuietEChartsAdapter.refresh === 'function') global.QuietEChartsAdapter.refresh(doc);
    } catch (_err) {}
  }
  function syncCardExport(card, defaultHeaders, rows, seriesId, seriesName, pts, receipt, extra) {
    if (!card || !global.QuietCardExport || typeof global.QuietCardExport.updateBacking !== 'function') return;
    var prev = global.QuietCardExport.parsePayload ? (global.QuietCardExport.parsePayload(card) || {}) : {};
    var headers = Array.isArray(prev.headers) && prev.headers.length ? prev.headers : defaultHeaders;
    var series = [{ id: seriesId, name: seriesName, data_points: pts.map(function (p) { return { x: p.x, y: p.y, u_y: p.u }; }) }];
    var next = { headers: headers, rows: rows, series: series, receipt: receipt };
    if (extra && extra.backing_kind) next.backing_kind = extra.backing_kind;
    if (extra && extra.solver) next.solver = extra.solver;
    global.QuietCardExport.updateBacking(card, next);
  }
  function syncV11Form(doc, pts, shockLabel, winKey, btn) {
    var q1 = pts.length ? pts[0].y.toFixed(1) + '%' : '—', last = pts.length ? pts[pts.length - 1] : null, q8Pt = pts.length >= 8 ? pts[7] : null;
    var q8 = q8Pt ? q8Pt.y.toFixed(1) + '%' : (pts.length === 0 ? '—' : '— (N=' + pts.length + ')');
    var head = q8Pt ? Number((q8Pt.y - 20.0).toFixed(1)) : null;
    var headStr = head === null ? '—' : (head >= 0 ? '+' : '') + head.toFixed(1) + '%';
    var st = head === null ? 'warn' : (head < 0 ? 'err' : (head < 3.0 ? 'warn' : 'nominal'));
    var pillTxt = pts.length === 0 ? 'NO SAMPLES (N = 0)' : (head === null ? 'WARMUP (N=' + pts.length + ')' : (head < 0 ? 'FLOOR BREACH ' + headStr : (head < 3.0 ? 'TIGHT ' + headStr : 'HEADROOM ' + headStr)));
    if (winKey === 'all' && btn && btn.dataset) {
      if (btn.dataset.headroom) headStr = btn.dataset.headroom;
      if (btn.dataset.state) st = btn.dataset.state;
      if (btn.dataset.pill) pillTxt = btn.dataset.pill;
    }
    var q1El = doc.getElementById('v11-q1-val'), q8El = doc.getElementById('v11-q8-val');
    var hEl = doc.getElementById('v11-headroom-val'), pill = doc.getElementById('v11-gate-pill'), ro = doc.getElementById('v11-shock-readout');
    if (q1El) q1El.textContent = q1;
    if (q8El) q8El.textContent = q8;
    if (hEl) { hEl.textContent = headStr; hEl.setAttribute('data-tone', st === 'err' || st === 'danger' ? 'danger' : (st === 'warn' ? 'warn' : 'ok')); }
    if (pill) { pill.setAttribute('data-state', st); pill.textContent = pillTxt; }
    if (ro) {
      var lStr = last ? last.y.toFixed(1) + '%' : '—', lHead = last ? (last.y >= 20 ? '+' : '') + (last.y - 20.0).toFixed(1) + '%' : '—';
      ro.textContent = shockLabel + ' (' + winKey + '): ' + (last ? ('Q1 ' + q1 + ' -> Q' + last.x + ' ' + lStr + ' (' + (q8Pt ? headStr : lHead) + ' vs 20.0% floor).') : 'No samples in selected horizon (N = 0).');
    }
    var summary = { q1: q1, q8: q8, headroom: headStr, state: st, status: pillTxt };
    var form = doc.getElementById('v11-solver-form');
    if (!form) return summary;
    var fMap = { shock: shockLabel, shock_bps: shockLabel, rate_shock: shockLabel, horizon: winKey, window: winKey, q1: q1, q1_pct: q1, q1_drawdown_bps: q1, q8: q8, q8_pct: q8, q8_drawdown_pct: q8, headroom: headStr, headroom_pct: headStr, headroom_m: headStr, sample_count: String(pts.length), n: String(pts.length), status: pillTxt, gate: pillTxt };
    form.querySelectorAll('output[data-field-path], [data-field-path]').forEach(function (out) {
      var fp = String(out.getAttribute('data-field-path') || '').toLowerCase(), val = fMap[fp] !== undefined ? fMap[fp] : fMap[fp.split('.').pop()];
      if (val !== undefined) { out.textContent = val; if ('value' in out) out.value = val; }
    });
    return summary;
  }
  function setCurvePath(grp, proj, pairs) {
    var pEl = grp.querySelector('path'), plEl = grp.querySelector('polyline');
    if (pEl) pEl.setAttribute('d', pairs.map(function (s, idx) { return (idx ? 'L ' : 'M ') + proj.px(s[0]).toFixed(1) + ' ' + proj.py(s[1]).toFixed(1); }).join(' '));
    if (plEl) plEl.setAttribute('points', pairs.map(function (s) { return proj.px(s[0]).toFixed(1) + ',' + proj.py(s[1]).toFixed(1); }).join(' '));
  }
  function applyV11(doc, shockBtnOrNull) {
    if (!doc) return;
    var btn = shockBtnOrNull || doc.querySelector('#v11-shock-chips [aria-pressed="true"], #v11-shock-chips .is-active');
    var bps = parseBps(btn), shockLabel = (bps > 0 ? '+' : '') + bps + ' bps';
    var winSel = doc.getElementById('v11-window-select'), winKey = winSel ? String(winSel.value || 'all').toLowerCase() : 'all';
    var res = computeV11Data(bps, winKey, btn), pts = res.pts, modelFn = res.modelFn, plotRoot = doc.getElementById('v11-plot');
    var svg = plotRoot ? plotRoot.querySelector('svg[role="img"]') : null;
    if (svg) {
      var g = plotGeom(svg), st = ensureSeriesGroup(svg, doc, 'data-v11-series-group', 2);
      var proj = updateMarkersAndResiduals(st.grp, st.resPairs, g, pts, 1, 8, 15, 40, function (p) { return (p.y - p.m) / p.u; });
      if (pts.length > 0) {
        var maxQ = pts[pts.length - 1].x, samples = [];
        for (var i = 0; i < 40; i += 1) { var xv = 1 + (maxQ - 1) * (i / 39); samples.push([xv, modelFn(xv)]); }
        setCurvePath(st.grp, proj, samples);
        var polyEl = st.grp.querySelector('polygon');
        if (polyEl) {
          var up = samples.map(function (s) { return proj.px(s[0]).toFixed(1) + ',' + proj.py(s[1] * 1.04).toFixed(1); });
          var lo = samples.slice().reverse().map(function (s) { return proj.px(s[0]).toFixed(1) + ',' + proj.py(s[1] * 0.96).toFixed(1); });
          polyEl.setAttribute('points', up.concat(lo).join(' '));
        }
      }
      var ptSeq = 0;
      st.annGroups.forEach(function (a) {
        var txt = a.textContent || '', isKo = a.classList && a.classList.contains('qe-svg-knockout');
        var ptIdx = isKo ? (/Q4/i.test(txt) ? 3 : 7) : (ptSeq++ < 2 ? 3 : 7), showA = pts.length > ptIdx;
        setDisp(a, showA);
        if (!showA) return;
        var ay = proj.py(pts[ptIdx].y).toFixed(1), hdTxt = (pts[ptIdx].y >= 20 ? '+' : '') + (pts[ptIdx].y - 20.0).toFixed(1) + '%';
        if (a.tagName.toLowerCase() === 'circle') a.setAttribute('cy', ay);
        else if (a.tagName.toLowerCase() === 'line') a.setAttribute('y1', ay);
        else { var tx = a.querySelector('text'); if (tx) tx.textContent = ptIdx === 3 ? ('Q4 Mid-Horizon ' + hdTxt + ' Margin') : ('Q8 Floor Headroom ' + hdTxt); }
      });
    }
    var legP = plotRoot ? plotRoot.querySelector('.qe-leg-param') : null;
    if (legP) legP.textContent = '\u0394y = ' + shockLabel;
    var formSum = syncV11Form(doc, pts, shockLabel, winKey, btn);
    updateEChartsWrap(doc, plotRoot, function (p) {
      (p.series || []).forEach(function (sr) {
        if (sr.epistemic === 'analytical_model') {
          var mPts = [];
          if (pts.length) for (var i = 0; i < 36; i += 1) { var x = 1 + (pts[pts.length - 1].x - 1) * (i / 35); mPts.push([Number(x.toFixed(3)), Number(modelFn(x).toFixed(2))]); }
          sr.data = mPts;
          if (sr.corridor) sr.corridor = mPts.map(function (q) { return [q[0], Number(Math.max(15, q[1] * 0.96).toFixed(2)), Number(Math.min(40, q[1] * 1.04).toFixed(2))]; });
        } else sr.data = pts.map(function (pt) { return [pt.x, pt.y, pt.u]; });
      });
      if (p.residuals) p.residuals.points = pts.map(function (pt) { return [pt.x, Number(Math.max(-2.8, Math.min(2.8, (pt.y - pt.m) / pt.u)).toFixed(3))]; });
    });
    var rows = pts.map(function (pt) { return [String(pt.x), pt.y.toFixed(1), '±' + pt.u.toFixed(1), pt.m.toFixed(1)]; });
    var card = doc.querySelector('#v11-plot figure, #v11-plot .va-figure-card');
    var peakBps = pts.length ? Math.round((36.4 - Math.min.apply(null, pts.map(function (p) { return p.y; }))) * 100) : 0;
    var solver = {
      inputs: { horizon_yr: winKey === 'early' ? 1 : (winKey === 'zero' ? 0 : 2), shock_bps: bps, horizon: winKey, floor_pct: 20.0 },
      formula: 'drawdown(t) = f(shock_bps, duration_drift)',
      outputs: { peak_bps: peakBps, recovery_q: pts.length ? ('Q' + pts[pts.length - 1].x) : '—', q1_pct: formSum.q1, q8_pct: formSum.q8, headroom: formSum.headroom, status: formSum.status },
    };
    var rec = { producer: '/api/v9/treasury/drawdown-stress', schema: 'urn:quiet-ui:schema:v9:plot', backing_kind: 'solver', wired_inputs: ['shock=' + shockLabel, 'horizon=' + winKey], freshness: 'Scenario live · synced', sample_count: rows.length };
    if (card && global.QuietInspect && typeof global.QuietInspect.register === 'function') {
      global.QuietInspect.register(card, { kind: 'solver', producer: rec.producer, schema: rec.schema, wiredInputs: rec.wired_inputs, freshness: rec.freshness, sample_count: rows.length, inputs: solver.inputs, formula: solver.formula, outputs: solver.outputs });
    }
    syncCardExport(card, ['Stress Test Horizon, q / quarter', 'Portfolio Liquidity Ratio, L_ratio / %', '± u_y', 'Model'], rows, 'mc-median-liquidity', 'Monte Carlo Median Liquidity (n = 10,000)', pts, rec, { backing_kind: 'solver', solver: solver });
  }

  function applyV06(doc, btn) {
    if (!doc) return;
    var activeBtn = btn || doc.querySelector('#v06-bin-chips [data-v06-bins][aria-pressed="true"], #v06-bin-chips [data-v06-bins].is-active, #v06-bin-chips [data-v06-bins]');
    var filterKey = (activeBtn && activeBtn.getAttribute('data-v06-bins')) || 'all';
    if (btn) doc.querySelectorAll('#v06-bin-chips [data-v06-bins]').forEach(function (b) { var on = b === btn; b.classList.toggle('is-active', on); b.setAttribute('aria-pressed', on ? 'true' : 'false'); });
    var bins = filterV06Bins(filterKey), ece = bins.length ? (bins.reduce(function (s, b) { return s + Math.abs(b.x - b.y); }, 0) / bins.length) : null;
    var eceOut = doc.getElementById('v06-ece-out'), nOut = doc.getElementById('v06-n-out');
    if (eceOut) { var ev = ece === null ? '—' : ece.toFixed(3); eceOut.textContent = ev; if ('value' in eceOut) eceOut.value = ev; }
    if (nOut) { var nv = bins.length ? (bins.length * 120 + ' (' + bins.length + ' bins)') : '0 (0 bins)'; nOut.textContent = nv; if ('value' in nOut) nOut.value = nv; }
    var card = doc.getElementById('w02-v06-ai-calibration-plot') || doc.querySelector('#v06-cal figure, #v06-cal .va-figure-card');
    var svg = card ? card.querySelector('svg[role="img"]') : null;
    if (svg) {
      var g = plotGeom(svg), st = ensureSeriesGroup(svg, doc, 'data-v06-series-group', 4);
      var proj = updateMarkersAndResiduals(st.grp, st.resPairs, g, bins, 0, 1, 0, 1, function (b) { return (b.y - b.x) / b.u; });
      if (bins.length > 0) setCurvePath(st.grp, proj, bins.map(function (b) { return [b.x, b.y]; }));
      st.annGroups.forEach(function (a) { setDisp(a, bins.some(function (b) { return Math.abs(b.x - 0.85) < 1e-6; })); });
    }
    updateEChartsWrap(doc, card, function (p) {
      (p.series || []).forEach(function (sr) { if (sr.epistemic !== 'analytical_model') sr.data = bins.map(function (b) { return [b.x, b.y, b.u]; }); });
      if (p.residuals) p.residuals.points = bins.map(function (b) { return [b.x, Number(Math.max(-2.8, Math.min(2.8, (b.y - b.x) / b.u)).toFixed(3))]; });
    });
    var rows = bins.map(function (b) { return [b.x.toFixed(2), b.y.toFixed(2), '±' + b.u.toFixed(3), b.x.toFixed(2)]; });
    syncCardExport(card, ['Predicted Confidence, p_hat', 'Observed Empirical Frequency, f_obs', '± u_y', 'Model'],
      rows, 'val-bins-meas', 'Validation Cohort Bins (120/bin)', bins,
      { producer: '/api/v9/calibration/reliability-bins', schema: 'urn:quiet-ui:schema:v9:plot', backing_kind: 'dto', wired_inputs: ['bin_filter=' + filterKey], freshness: 'CLS-ROUTER-V4 · synced', sample_count: rows.length },
      { backing_kind: 'dto' });
  }

  global.QuietV11Solver = { applyV11: applyV11, applyV06: applyV06 };
})(typeof window !== 'undefined' ? window : globalThis);
