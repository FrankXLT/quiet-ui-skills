/* SPDX-License-Identifier: Apache-2.0 */
/* Quiet UI v9.7.0 Wave 2 — Live Card Backing & Schema Form Lockstep Sync (v24/v25/v26 & S52/S53) */
(function (global) {
  'use strict';

  var V25_SPANS = [
    ['CLS-Alpha Shore Landing', '0 km', '0 m', '1120 mA', '0.4 dB', '26.0 dB', 'NOMINAL', 'shelf'],
    ['Span S1 / Repeater R1', '68 km', '-110 m', '420 mA', '13.6 dB', '24.2 dB', 'NOMINAL', 'shelf'],
    ['Span S2 / Repeater R2', '140 km', '-180 m', '430 mA', '14.1 dB', '22.9 dB', 'NOMINAL', 'shelf'],
    ['Span S3 / Repeater R3', '210 km', '-420 m', '425 mA', '13.8 dB', '21.8 dB', 'NOMINAL', 'shelf'],
    ['Branching Unit BU-03', '240 km', '-760 m', '390 mA', '6.1 dB', '20.9 dB', 'NOMINAL', 'branch'],
    ['Span S4 / Repeater R4', '302 km', '-1180 m', '435 mA', '14.4 dB', '20.1 dB', 'NOMINAL', 'branch'],
    ['Span S5 (+4.8 dB) / R5', '362 km', '-1420 m', '510 mA', '19.2 dB', '16.4 dB', 'WARN', 'fault'],
    ['Span S6 / Repeater R6', '440 km', '-2940 m', '440 mA', '14.2 dB', '17.3 dB', 'NOMINAL', 'deep'],
    ['Span S7 / Repeater R7', '515 km', '-3680 m', '438 mA', '14.0 dB', '17.8 dB', 'NOMINAL', 'deep'],
    ['Span S8 / R8 -> CLS-Bravo', '640 km', '0 m', '432 mA', '13.9 dB', '18.2 dB', 'NOMINAL', 'deep'],
  ];

  function findCard(root, selectors) {
    var base = root || (typeof document !== 'undefined' ? document : null);
    if (!base) return null;
    for (var i = 0; i < selectors.length; i += 1) {
      if (base.matches && base.matches(selectors[i])) return base;
      var hit = base.querySelector ? base.querySelector(selectors[i]) : null;
      if (hit) return hit;
    }
    if (typeof document !== 'undefined' && base !== document && base.querySelector) {
      return base.querySelector('.va-figure-card[data-qe-card], .qe-figure[data-qe-card]');
    }
    return null;
  }

  function pushBacking(card, next) {
    if (!card || !global.QuietCardExport || typeof global.QuietCardExport.updateBacking !== 'function') return null;
    return global.QuietCardExport.updateBacking(card, next);
  }

  function pad2(n) { return n < 10 ? '0' + n : String(n); }

  function windowLabel(idx) {
    var m0 = idx * 5, m1 = (idx + 1) * 5;
    return m1 >= 60 ? '14:55–15:00Z' : '14:' + pad2(m0) + '–14:' + pad2(m1) + 'Z';
  }

  function buildV24RowsFromDom(visList, isS52) {
    if (isS52) {
      return visList.map(function (tr) {
        var crit = tr.getAttribute('data-v24-cat') === 'critical' ? '1' : '0';
        return [tr.getAttribute('data-ev-ts') || '', '1', crit, tr.getAttribute('data-ev-sev') || 'NOMINAL'];
      });
    }
    var wins = [];
    for (var i = 0; i < 12; i += 1) wins.push({ matched: 0, critical: 0 });
    visList.forEach(function (tr) {
      var b = parseInt(tr.getAttribute('data-v24-bucket') || '0', 10);
      var wi = Math.max(0, Math.min(11, Math.floor((Number.isFinite(b) ? b : 0) / 2)));
      wins[wi].matched += 1;
      if (tr.getAttribute('data-v24-cat') === 'critical') wins[wi].critical += 1;
    });
    var rows = [];
    wins.forEach(function (w, idx) {
      if (w.matched > 0) {
        rows.push([windowLabel(idx), String(w.matched), String(w.critical), w.critical > 0 ? 'CRITICAL (' + w.critical + ')' : 'NOMINAL']);
      }
    });
    return rows;
  }

  function buildV24RowsFromCounts(bucketCounts, visCount) {
    var rows = [];
    if (Array.isArray(bucketCounts)) {
      if (bucketCounts.length === 24) {
        for (var wi = 0; wi < 12; wi += 1) {
          var a = bucketCounts[wi * 2] || {}, b = bucketCounts[wi * 2 + 1] || {};
          var m = (typeof a === 'number' ? a : Number(a.matched || 0)) + (typeof b === 'number' ? b : Number(b.matched || 0));
          var c = (typeof a === 'number' ? 0 : Number(a.critical || 0)) + (typeof b === 'number' ? 0 : Number(b.critical || 0));
          if (m > 0) rows.push([windowLabel(wi), String(m), String(c), c > 0 ? 'CRITICAL (' + c + ')' : 'NOMINAL']);
        }
      } else {
        bucketCounts.forEach(function (item, idx) {
          var m = typeof item === 'number' ? item : Number(item && (item.matched || item.count) || 0);
          var c = typeof item === 'number' ? 0 : Number(item && item.critical || 0);
          var lbl = (item && (item.window || item.label)) || windowLabel(idx);
          if (m > 0) rows.push([String(lbl), String(m), String(c), c > 0 ? 'CRITICAL (' + c + ')' : 'NOMINAL']);
        });
      }
    } else if (bucketCounts && typeof bucketCounts === 'object') {
      Object.keys(bucketCounts).forEach(function (k) {
        var entry = bucketCounts[k];
        var m = typeof entry === 'number' ? entry : Number(entry && (entry.matched || entry.count) || 0);
        var c = typeof entry === 'number' ? 0 : Number(entry && entry.critical || 0);
        if (m > 0) rows.push([String(k), String(m), String(c), c > 0 ? 'CRITICAL (' + c + ')' : 'NOMINAL']);
      });
    }
    if (!rows.length && visCount > 0) {
      var n = Math.min(12, visCount);
      for (var i = 0; i < n; i += 1) rows.push([windowLabel(i), '1', '0', 'NOMINAL']);
    }
    return rows;
  }

  function syncV24(root, state) {
    var st = state || {};
    var card = findCard(root, ['[data-qe-card="v24-triage-histogram"]', '[data-qe-card="s52-triage-histogram"]']);
    if (!card) return null;
    var visList = Array.isArray(st.visibleRows) ? st.visibleRows : [];
    var visCount = Array.isArray(st.visibleRows) ? visList.length : Math.max(0, Number(st.visibleRows || 0));
    var isS52 = card.getAttribute('data-qe-card') === 's52-triage-histogram' || (root && root.getAttribute && root.getAttribute('data-v24-scope') === 'bench');
    var totalCount = Number(st.totalRows || (isS52 ? 12 : 48));
    var rows = visCount === 0 ? [] : (visList.length ? buildV24RowsFromDom(visList, isS52) : buildV24RowsFromCounts(st.bucketCounts, visCount));
    var sev = st.sevFilter || 'all';
    var q = String(st.query || '').trim();
    var bkt = st.activeBucket === undefined || st.activeBucket === null || st.activeBucket === '' ? 'all' : String(st.activeBucket);
    var res = pushBacking(card, {
      backing_kind: 'dto',
      headers: ['Window', 'Matched Events', 'Critical', 'Status'],
      rows: rows,
      series: [{ id: 'triage-volume', name: 'Matched Events', data_points: rows.map(function (r) { return { x: r[0], y: Number(r[1]) || 0, critical: Number(r[2]) || 0 }; }) }],
      receipt: {
        producer: '/api/v9/incidents/triage-stream',
        schema: 'urn:quiet-ui:schema:v9:triage-histogram',
        backing_kind: 'dto',
        wired_inputs: ['severity=' + sev, 'bucket=' + bkt, 'search=' + (q || 'none')],
        freshness: visCount + '/' + totalCount + ' events · live',
        sample_count: rows.length,
      },
    });
    if (global.QuietInspect) {
      var tblScope = (root && root.querySelector) ? root : (typeof document !== 'undefined' ? document : null);
      var tblEl = tblScope ? (tblScope.querySelector('.v24-table-scroll[data-backing-kind="table"]') || tblScope.querySelector('[data-backing-kind="table"]')) : null;
      if (tblEl) {
        if (typeof global.QuietInspect.register === 'function' && (visList.length > 0 || visCount === 0)) {
          var tblDom = tblEl.querySelector('table');
          var hdrs = tblDom ? Array.prototype.map.call(tblDom.querySelectorAll('thead th'), function (th) { return (th.textContent || '').trim(); }) : [];
          var visRows = visList.map(function (tr) { return Array.prototype.map.call(tr.cells, function (c) { return (c.textContent || '').trim(); }); });
          global.QuietInspect.register(tblEl, {
            kind: 'table',
            producer: tblEl.getAttribute('data-producer') || '/api/v9/incidents/triage-stream',
            schema: tblEl.getAttribute('data-schema') || 'urn:quiet-ui:schema:v9:triage-events',
            wiredInputs: ['severity=' + sev, 'bucket=' + bkt, 'search=' + (q || 'none')],
            freshness: visCount + '/' + totalCount + ' events · live',
            sample_count: visCount,
            headers: hdrs,
            rows: visRows,
          });
        }
        if (typeof global.QuietInspect.notify === 'function') global.QuietInspect.notify(tblEl);
      }
    }
    return res;
  }

  function syncV25(root, spanFilter) {
    var card = findCard(root, ['[data-qe-card="v25-subsea-spans"]']);
    if (!card) return null;
    var grp = String(spanFilter || 'all');
    var matched = V25_SPANS.filter(function (row) { return grp === 'all' || row[7] === grp; });
    var rows = matched.map(function (row) { return row.slice(0, 7); });
    return pushBacking(card, {
      backing_kind: 'table',
      headers: ['Node / Span', 'Dist.', 'Depth', 'Pump Current', 'Span Loss', 'OSNR', 'Status'],
      rows: rows,
      series: [{ id: 'osnr-margin', name: 'Channel OSNR (dB)', data_points: matched.map(function (r) { return { x: parseInt(r[1], 10), y: parseFloat(r[5]), label: r[0] }; }) }],
      receipt: {
        producer: '/api/v9/subsea/bathymetry-spans',
        schema: 'urn:quiet-ui:schema:v9:bathymetry-spans',
        backing_kind: 'table',
        wired_inputs: ['span_group=' + grp],
        freshness: grp === 'all' ? 'Wet-plant live · 10/10 spans' : 'Filtered span · ' + rows.length + '/10',
        sample_count: rows.length,
      },
    });
  }

  function validateSeries(series, label) {
    if (global.QuietEvidence && typeof global.QuietEvidence.validateSeries === 'function') {
      return global.QuietEvidence.validateSeries(series, label, 100000);
    }
    if (series === undefined || series === null) return [];
    var name = label || 'series';
    if (!Array.isArray(series)) throw new TypeError(name + ' must be an array');
    if (series.length > 100000) throw new RangeError(name + ' exceeds max length of 100000');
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

  function syncV26SchemaOutputs(root, params, cap) {
    var p = params || {};
    validateSeries(p.seriesA, 'seriesA');
    var sB = validateSeries(p.seriesB, 'seriesB');
    if (p.seriesC !== undefined && p.seriesC !== null) validateSeries(p.seriesC, 'seriesC');
    if (!root || !root.querySelectorAll) return;
    var crossTxt = p.crossoverMonth !== null && p.crossoverMonth !== undefined ? 'Month ' + p.crossoverMonth : 'No crossover';
    var totB = sB.length > 36 ? '$' + Number(sB[36]).toFixed(2) + 'M' : undefined;
    var runwayTxt = String(p.runway !== undefined ? p.runway : 24) + ' mo';
    var runwayBTxt = p.runwayB !== undefined ? String(p.runwayB) + ' mo' : undefined;
    var savingsTxt;
    if (p.savings !== undefined && p.savings !== '') {
      savingsTxt = typeof p.savings === 'number'
        ? (p.savings >= 0 ? 'Saves $' + p.savings.toFixed(2) + 'M vs PayGo' : 'Costs +$' + Math.abs(p.savings).toFixed(2) + 'M vs PayGo')
        : String(p.savings);
    }
    var map = {
      crossover_month: crossTxt,
      crossover: crossTxt,
      winner: String(p.winner || ''),
      gate_state: String(p.gateState || ''),
      growth_pct: String(p.growth !== undefined ? p.growth : 25) + '%',
      commit_pct: String(p.commit !== undefined ? p.commit : 60) + '%',
      runway_floor_mo: runwayTxt,
      runway_b_mo: runwayBTxt,
      runway_b: runwayBTxt,
      total_b_m: totB,
      total_b_musd: totB,
      total_b: totB,
      cap_m: '$' + cap.toFixed(2) + 'M',
    };
    if (savingsTxt !== undefined) map.savings = savingsTxt;
    root.querySelectorAll('.va-schema-form output[data-field-path], .va-schema-form [data-field-path]').forEach(function (out) {
      var fp = String(out.getAttribute('data-field-path') || '').toLowerCase();
      var val = map[fp] !== undefined ? map[fp] : map[fp.split('.').pop()];
      if (val !== undefined) {
        out.textContent = val;
        if ('value' in out) out.value = val;
      }
    });
  }

  function syncV26(root, params) {
    var p = params || {};
    var cap = Number.isFinite(Number(p.capM)) ? Number(p.capM) : 5.20;
    syncV26SchemaOutputs(root, p, cap);
    var card = findCard(root, [
      '[data-qe-card="v26-trade-space"]',
      '[data-qe-card="s53-trade-space"]',
      '[data-qe-card="v26-tradespace-curves"]',
      '[data-qe-card="s53-tradespace-curves"]',
    ]);
    if (!card) return null;
    var runway = p.runway !== undefined ? Number(p.runway) : 24;
    var growth = p.growth !== undefined ? Number(p.growth) : 25;
    var commit = p.commit !== undefined ? Number(p.commit) : 60;
    var sA = validateSeries(p.seriesA, 'seriesA');
    var sB = validateSeries(p.seriesB, 'seriesB');
    var sC = p.seriesC !== undefined && p.seriesC !== null ? validateSeries(p.seriesC, 'seriesC') : [];
    var isS53 = card.getAttribute('data-qe-card') === 's53-trade-space';
    var months = runway <= 0 ? [] : (runway < 12 ? [0, 3, 6, 9, 12] : [0, 3, 6, 9, 12, 15, 18, 21, 24, 27, 30, 33, 36]);
    var rows = months.map(function (m) {
      var va = Number(sA[m] || 0), vb = Number(sB[m] || 0), vc = Number(sC[m] || 0);
      var headroom = vb <= cap ? 'Within Cap (+$' + (cap - vb).toFixed(2) + 'M)' : 'Over Cap (+$' + (vb - cap).toFixed(2) + 'M)';
      return ['M' + m, '$' + va.toFixed(2) + 'M', '$' + vb.toFixed(2) + 'M', '$' + vc.toFixed(2) + 'M', headroom];
    });
    var producer = isS53 ? '/api/v9/infra/tradespace-crossover' : '/api/v9/capacity/trade-space';
    var schema = isS53 ? 'urn:quiet-ui:schema:v9:tradespace-solver' : 'urn:quiet-ui:schema:v9:trade-space';
    var totB = sB.length > 36 ? Number(Number(sB[36]).toFixed(2)) : null;
    var headroomVal = totB !== null ? Number((cap - totB).toFixed(2)) : (p.headroom !== undefined ? p.headroom : null);
    var solver = {
      inputs: { growth_pct: growth, commit_pct: commit, runway_floor_mo: runway, cap_m: cap },
      formula: 'spend(m, g, c) = upfront(c) + sum_t(base * (1 + g)^(t/12) * mult(c)); headroom = cap_m - spend_b(36)',
      outputs: { winner: String(p.winner || ''), crossover_month: p.crossoverMonth !== undefined ? p.crossoverMonth : null, total_b_musd: totB, headroom: headroomVal, runway_b_mo: p.runwayB !== undefined ? Number(p.runwayB) : null, gate_state: String(p.gateState || '') },
    };
    if (p.utilization !== undefined) solver.inputs.utilization = p.utilization;
    if (p.latency_ms !== undefined) solver.outputs.latency_ms = p.latency_ms;
    var wired = ['growth=' + growth + '%', 'commit=' + commit + '%', 'runway=' + runway + 'mo'];
    var fresh = 'Solver live · ' + String(p.winner || p.gateState || 'synced');
    if (global.QuietInspect && typeof global.QuietInspect.register === 'function') {
      global.QuietInspect.register(card, { kind: 'solver', producer: producer, schema: schema, wiredInputs: wired, freshness: fresh, sample_count: rows.length, inputs: solver.inputs, formula: solver.formula, outputs: solver.outputs });
    }
    return pushBacking(card, {
      backing_kind: 'solver',
      solver: solver,
      headers: ['Checkpoint', 'Option A PayGo', 'Option B Hybrid', 'Option C Colo', 'Cap Headroom (B)'],
      rows: rows,
      series: [
        { id: 'option-a-paygo', name: 'Option A PayGo ($M)', data_points: months.map(function (m) { return { x: m, y: Number(Number(sA[m] || 0).toFixed(3)) }; }) },
        { id: 'option-b-hybrid', name: 'Option B Hybrid ($M)', data_points: months.map(function (m) { return { x: m, y: Number(Number(sB[m] || 0).toFixed(3)) }; }) },
        { id: 'option-c-colo', name: 'Option C Colo ($M)', data_points: months.map(function (m) { return { x: m, y: Number(Number(sC[m] || 0).toFixed(3)) }; }) },
      ],
      receipt: {
        producer: producer,
        schema: schema,
        backing_kind: 'solver',
        wired_inputs: wired,
        freshness: fresh,
        sample_count: rows.length,
      },
    });
  }

  global.QuietWave2Backing = { syncV24: syncV24, syncV25: syncV25, syncV26: syncV26 };
})(typeof window !== 'undefined' ? window : globalThis);
