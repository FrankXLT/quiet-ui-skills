# SPDX-License-Identifier: Apache-2.0
"""Quiet UI v9.9.0 tests: WF-11 wiring, schema contract, provenance receipts, and live CDP perturbation."""

from __future__ import annotations

import json
import os
import shutil
import sys
import tempfile
import time
import unittest
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
EVIDENCE_SCRIPTS = REPO_ROOT / "skills" / "quiet-evidence" / "scripts"
AUDITOR_SCRIPTS = REPO_ROOT / "skills" / "quiet-ui" / "scripts"
for _p in (str(EVIDENCE_SCRIPTS), str(AUDITOR_SCRIPTS)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from audit_wiring_contract import audit_wiring  # noqa: E402
from audit_wiring_static import audit_wiring_static  # noqa: E402
from compile_evidence import compile_spec  # noqa: E402

_V11_SCHEMA = {
    "$id": "urn:quiet-ui:v11:treasury", "type": "object", "required": ["summary"],
    "properties": {"summary": {"type": "object", "required": ["status", "peak_bps"], "properties": {"status": {"type": "string"}, "peak_bps": {"type": "number"}}}},
}


def _has_chrome() -> bool:
    return bool(shutil.which("chromium") or shutil.which("google-chrome") or os.environ.get("CHROME_BIN"))


def _build_positive_v11_html(sample_count: int, warmup_note: str) -> str:
    rows = [[f"Q{i + 1}", -20 * (i + 1)] for i in range(sample_count)]
    trs = "".join(f'<tr><th scope="row">Q{i + 1}</th><td class="num">{-20 * (i + 1)}</td></tr>' for i in range(sample_count))
    payload = json.dumps({"headers": ["Quarter", "Drawdown (bps)"], "rows": rows, "receipt": {"sample_count": sample_count}})
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>v11 Grounded</title></head><body>
<main><form class="va-schema-form" data-schema="urn:quiet-ui:v11:treasury" data-producer="QuietV11Solver">
  <output name="status" data-field-path="summary.status">{warmup_note}</output>
  <output name="peak_bps" data-field-path="summary.peak_bps">-240</output>
  <figure class="va-figure-card" id="v11-plot">
    <div class="va-card-actions" role="toolbar">
      <button type="button" data-qe-view="plot" aria-pressed="true" onclick="switchView('plot')">Plot</button>
      <button type="button" data-qe-view="table" aria-pressed="false" onclick="switchView('table')">Table</button>
      <button type="button" data-qe-view="json" aria-pressed="false" onclick="switchView('json')">JSON</button>
    </div>
    <input type="range" id="v11-shock" min="0" max="400" value="100" oninput="updateShock(this.value)">
    <div class="va-card-chart-panel"><svg viewBox="0 0 640 200" role="img"><path id="v11-path" d="M20 40 L320 90 L620 150"/><text x="16" y="20">Drawdown (bps)</text></svg></div>
    <div class="va-card-table-panel" hidden="until-found"><div class="va-panel-body"><table><thead><tr><th>Quarter</th><th class="num">Drawdown (bps)</th></tr></thead><tbody>{trs}</tbody></table></div></div>
    <div class="va-card-json-panel" hidden="until-found"><div class="va-panel-body"><dl class="va-connection-receipt">
      <dt>Producer</dt><dd data-receipt-field="producer">QuietV11Solver</dd><dt>Schema</dt><dd data-receipt-field="schema">urn:quiet-ui:v11:treasury</dd>
      <dt>Wired inputs</dt><dd data-receipt-field="wired_inputs">shock=100 bps, N={sample_count}</dd><dt>Freshness</dt><dd data-receipt-field="freshness_count">{warmup_note} (N={sample_count})</dd>
    </dl><pre><code data-qe-json-code>{payload}</code></pre></div></div>
    <script type="application/json" class="qe-export-payload">{payload}</script>
  </figure></form></main>
<script>
function switchView(v) {{ document.body.dataset.view = v; }}
function updateShock(v) {{ const p = document.getElementById('v11-path'); if (p) p.setAttribute('d', 'M20 40 L320 ' + (50 + Number(v) / 4) + ' L620 160'); }}
</script></body></html>"""


def _build_negative_static_html() -> str:
    bad_payload = json.dumps({"rows": [[1], [2], [3]], "receipt": {"sample_count": 99}})
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Negative Wiring</title></head><body>
<header class="va-topbar"><input type="search" placeholder="Filter all views"></header>
<main><div class="va-pane">
    <div class="va-toolbar-joined"><button type="button" onclick="realAction()">Sync</button><button type="button" onclick="realAction()">Sync</button></div>
    <button type="button" class="va-btn-primary" onclick="realAction()">Apply</button><button type="button" class="va-btn-primary" onclick="realAction()">Commit</button>
    <button type="button" onclick="doesNotExist()">Broken</button><button type="button" id="empty-listener">Noop</button>
    <select aria-label="Window"><option value="p">Pending implementation</option></select><button type="button" onclick="realAction()">Coming soon</button>
  </div>
  <form class="va-schema-form" data-schema="urn:quiet-ui:v11:treasury" data-producer="BadSolver">
    <output name="bad_out" data-field-path="summary.missing_key">0</output><output name="peak_bps" data-field-path="summary.peak_bps">-100</output>
  </form>
  <figure class="va-figure-card" id="bad-unit-and-receipt">
    <button type="button" data-qe-view="plot">Plot</button>
    <svg viewBox="0 0 240 120" role="img"><path d="M0 10 L180 60"/><text x="12" y="18">Value</text></svg>
    <div class="va-card-table-panel"><table><tbody><tr><td>1</td></tr></tbody></table></div>
    <script type="application/json" class="qe-export-payload">{{"rows":[[1]],"receipt":{{"sample_count":1}}}}</script>
  </figure>
  <figure class="va-figure-card" id="bad-mismatch">
    <button type="button" data-qe-view="plot">Plot</button>
    <div class="va-card-table-panel"><table><tbody><tr><td>1</td></tr><tr><td>2</td></tr><tr><td>3</td></tr></tbody></table></div>
    <div class="va-card-json-panel"><dl class="va-connection-receipt"><dd data-receipt-field="producer">P</dd><dd data-receipt-field="schema">S</dd><dd data-receipt-field="wired_inputs">W</dd><dd data-receipt-field="freshness_count">3</dd></dl></div>
    <script type="application/json" class="qe-export-payload">{bad_payload}</script>
  </figure></main>
<script>function realAction() {{ document.body.dataset.clicked = '1'; }}
document.getElementById('empty-listener').addEventListener('click', () => {{}});</script></body></html>"""


def _build_hardcoded_svg_html() -> str:
    return """<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Hardcoded SVG</title></head><body>
<main><section class="va-pane"><input type="range" min="0" max="100" value="40" oninput="noopUpdate(this.value)">
  <svg viewBox="0 0 240 120" role="img"><path d="M10 90 L220 20"/><text x="12" y="18">Load (MW)</text></svg>
</section></main><script>function noopUpdate(v) { window.__lastShock = v; }</script></body></html>"""


class TestV990StaticAndContractGates(unittest.TestCase):
    """Pure-stdlib WF-11 Pass 1/2 negative codes, positive grounded fixtures, and compile_spec receipt checks."""

    def test_negative_static_and_contract_fixtures(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            td = Path(tmp)
            sch, bad, svg_bad = td / "schema.json", td / "bad.html", td / "hardcoded_svg.html"
            sch.write_text(json.dumps(_V11_SCHEMA), encoding="utf-8")
            bad.write_text(_build_negative_static_html(), encoding="utf-8")
            svg_bad.write_text(_build_hardcoded_svg_html(), encoding="utf-8")
            joined = "\n".join(audit_wiring_static([bad], schema_path=sch))
            for code in (
                "[DEAD_CONTROL_HANDLER]", "[PLACEBO_DUPLICATE_CONTROL]", "[STUB_PLACEHOLDER_OPTION]",
                "[UNSCOPED_CONTROL_FILTER]", "[MULTI_PRIMARY_BUTTON_PANE]", "[UNITLESS_GENERIC_AXIS]",
                "[SCHEMA_FIELD_DRIFT]", "[SCHEMA_REQUIRED_FIELD_DROPPED]", "[INCOMPLETE_CONNECTION_RECEIPT]", "[PLOT_TABLE_JSON_MISMATCH]",
            ):
                self.assertIn(code, joined, f"Missing {code} in:\n{joined}")
            self.assertIn("doesNotExist()", joined)
            self.assertIn("empty/no-op addEventListener", joined)
            self.assertIn("[HARDCODED_INTERACTIVE_SVG]", "\n".join(audit_wiring_static([svg_bad])))

    def test_positive_grounded_v11_fixtures_and_compile_spec(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            td = Path(tmp)
            sch = td / "schema.json"
            sch.write_text(json.dumps(_V11_SCHEMA), encoding="utf-8")
            for n, note in ((12, "Full 12-quarter sample"), (4, "Warming up — 4 samples collected")):
                fp = td / f"v11_n{n}.html"
                fp.write_text(_build_positive_v11_html(n, note), encoding="utf-8")
                res = audit_wiring(fp, schema=sch)
                self.assertTrue(res["ok"], res["findings"])
                self.assertEqual(res["findings"], [])
        v11_spec = REPO_ROOT / "content/corpora/04-civic-finance-and-stem-learning/evidence/v11_treasury_drawdown_plot.json"
        frag_none = compile_spec(v11_spec, rigor="L3", medium="m3")
        for marker in ('data-backing-ui="none"', "qe-export-payload", "data-producer"):
            self.assertIn(marker, frag_none)
        for forbidden in ("va-connection-receipt", "data-qe-view"):
            self.assertNotIn(forbidden, frag_none)
        frag = compile_spec(v11_spec, rigor="L3", medium="m3", backing_ui="tabs")
        for marker in ("va-connection-receipt", 'data-qe-view="plot"', 'data-qe-view="table"', 'data-qe-view="json"', 'data-receipt-field="producer"', 'data-receipt-field="schema"', 'data-receipt-field="wired_inputs"', 'data-receipt-field="freshness_count"', 'hidden="until-found"><div class="va-panel-body"'):
            self.assertIn(marker, frag)


class TestV990LiveWiringAndProvenanceCDP(unittest.TestCase):
    """Live Chrome CDP tests for negative facade violations, v11/v06/v22/v24-v26 & S52/S53 wiring, and viewports."""

    def _require_or_skip(self) -> None:
        if os.environ.get("QUIET_SKIP_CDP") == "1":
            self.skipTest("QUIET_SKIP_CDP=1")
        try:
            import selenium  # noqa: F401
        except ImportError:
            if os.environ.get("QUIET_REQUIRE_CDP") == "1":
                raise AssertionError("QUIET_REQUIRE_CDP=1 requires selenium")
            self.skipTest("selenium not installed")
        if not _has_chrome():
            if os.environ.get("QUIET_REQUIRE_CDP") == "1":
                raise AssertionError("QUIET_REQUIRE_CDP=1 requires Chromium/Chrome")
            self.skipTest("Chrome/Chromium absent")

    def _assert_no_doc_overflow(self, driver: Any, label: str, in_frame: bool = False) -> None:
        ov = driver.execute_script(
            "const docOv=document.documentElement.scrollWidth>window.innerWidth+1;"
            "const f=arguments[0]?document.getElementById('va-stage-portal'):null;"
            "const fOv=f&&f.contentDocument?f.contentDocument.documentElement.scrollWidth>f.clientWidth+1:false;"
            "return {docOv, fOv};",
            in_frame,
        )
        self.assertFalse(ov["docOv"] or ov["fOv"], f"{label} overflow: {ov}")

    def _assert_3stop_receipt_and_table_fit(self, driver: Any, scope_sel: str = "") -> None:
        res = driver.execute_script(
            """
            const root = arguments[0] ? document.querySelector(arguments[0]) : document;
            if (!root) return { err: 'missing scope ' + arguments[0] };
            const cards = [...root.querySelectorAll('.va-figure-card, .qe-figure')].filter(c => c.querySelector('[data-qe-view]'));
            if (!cards.length) return { err: 'no 3-stop figure cards in ' + (arguments[0] || 'view') };
            for (const c of cards) {
              const cid = c.id || 'card';
              for (const v of ['plot', 'table', 'json']) {
                if (!c.querySelector(`[data-qe-view="${v}"]`)) return { err: `${cid} missing view ${v}` };
              }
              c.querySelector('[data-qe-view="json"]').click();
              const rc = c.querySelector('.va-connection-receipt');
              if (!rc) return { err: `${cid} missing .va-connection-receipt` };
              for (const k of ['producer', 'schema', 'wired_inputs', 'freshness_count']) {
                const el = rc.querySelector(`[data-receipt-field="${k}"]`);
                if (!el || !(el.textContent || '').trim()) return { err: `${cid} empty receipt ${k}` };
              }
              c.querySelector('[data-qe-view="table"]').click();
              const tp = c.querySelector('.va-card-table-panel');
              if (!tp || tp.hasAttribute('hidden')) return { err: `${cid} table panel did not open` };
              c.querySelector('[data-qe-view="plot"]').click();
            }
            for (const w of root.querySelectorAll('.va-table-wrap, .v24-table-scroll')) {
              const cs = getComputedStyle(w);
              if (cs.display === 'none' || w.closest('[hidden]')) continue;
              const tbl = w.querySelector('table');
              if (tbl && w.clientWidth > 0 && tbl.scrollWidth > w.clientWidth + 2) {
                return { err: `desktop table overflow ${tbl.scrollWidth}>${w.clientWidth}` };
              }
            }
            return { ok: true, count: cards.length };
            """,
            scope_sel,
        )
        self.assertTrue(res and res.get("ok"), res)

    def _check_v11_cdp(self, driver: Any, root_url: str, set_vp: Any) -> None:
        set_vp(driver, 1440, 900, 1)
        driver.get(f"{root_url}/quiet-ui-showcase.html?world=04-civic-finance-and-stem-learning&view=v11-treasury-stress-test-solver&theme=white")
        time.sleep(0.35)
        self._assert_no_doc_overflow(driver, "v11@1440", in_frame=True)
        driver.switch_to.frame("va-stage-portal")
        self._assert_3stop_receipt_and_table_fit(driver, "#v11-plot")
        mut = driver.execute_script(
            """
            const fig = document.getElementById('v11-plot');
            const snap = () => ({
              p: [...fig.querySelectorAll('svg path[d]')].map(e => e.getAttribute('d')).join('|'),
              t: [...fig.querySelectorAll('.va-card-table-panel tbody td, .va-card-table-panel tbody th')].map(e => e.textContent.trim()).join('|'),
              j: (fig.querySelector('[data-qe-json-code]')?.textContent || '').trim(),
              w: (fig.querySelector('[data-receipt-field="wired_inputs"]')?.textContent || '').trim()
            });
            const before = snap();
            const chips = [...document.querySelectorAll('#v11-shock-chips button')];
            const origChip = chips.find(b => b.getAttribute('aria-pressed') === 'true') || chips[0];
            const shock400 = chips.find(b => /350|400/.test(b.textContent || '')) || chips[chips.length - 1];
            shock400.click();
            const after = snap();
            const sel = document.getElementById('v11-window-select');
            const origWin = sel.value;
            sel.value = 'early'; sel.dispatchEvent(new Event('change', { bubbles: true }));
            const earlyTxt = document.body.textContent || '', earlyJ = fig.querySelector('[data-qe-json-code]')?.textContent || '';
            const earlyQ8 = (document.getElementById('v11-q8-val')?.textContent || '').trim();
            const floorVis = [...fig.querySelectorAll('svg text')].some(t => /Regulatory Liquidity Floor/i.test(t.textContent || '') && getComputedStyle(t).display !== 'none' && getComputedStyle(t.parentElement || t).display !== 'none');
            sel.value = 'zero'; sel.dispatchEvent(new Event('change', { bubbles: true }));
            const zeroTxt = document.body.textContent || '', zeroJ = fig.querySelector('[data-qe-json-code]')?.textContent || '';
            sel.value = origWin; sel.dispatchEvent(new Event('change', { bubbles: true }));
            if (origChip) origChip.click();
            return { before, after, earlyTxt, earlyJ, earlyQ8, floorVis, zeroTxt, zeroJ };
            """
        )
        self.assertNotEqual(mut["before"]["p"], mut["after"]["p"], "v11 SVG path d remained frozen")
        self.assertNotEqual(mut["before"]["t"], mut["after"]["t"])
        self.assertNotEqual(mut["before"]["j"], mut["after"]["j"])
        self.assertNotEqual(mut["before"]["w"], mut["after"]["w"])
        self.assertIn("Warming up", mut["earlyTxt"])
        self.assertIn("4 samples collected", mut["earlyTxt"])
        self.assertEqual(json.loads(mut["earlyJ"])["receipt"]["sample_count"], 4)
        self.assertIn("—", mut["earlyQ8"])
        self.assertNotIn("28.4%", mut["earlyQ8"])
        self.assertNotIn("%", mut["earlyQ8"])
        self.assertTrue(mut["floorVis"], "Regulatory Liquidity Floor label missing or hidden on early")
        self.assertIn("N = 0", mut["zeroTxt"])
        self.assertEqual(json.loads(mut["zeroJ"])["receipt"]["sample_count"], 0)
        driver.switch_to.default_content()

    def _check_v06_and_v22_cdp(self, driver: Any, root_url: str) -> None:
        driver.get(f"{root_url}/quiet-ui-showcase.html?world=02-cloud-cyber-and-ai-ops&view=v06-ai-drift-and-lineage-ide&theme=white")
        time.sleep(0.35)
        driver.switch_to.frame("va-stage-portal")
        v06 = driver.execute_script(
            """
            const fig = document.getElementById('w02-v06-ai-calibration-plot');
            const btns = [...document.querySelectorAll('#v06-bin-chips button')];
            const sparse = btns.find(b => /sparse/i.test((b.dataset.v06Bins || b.dataset.v06Mode || '') + ' ' + b.textContent));
            const allBtn = btns.find(b => /all/i.test((b.dataset.v06Bins || b.dataset.v06Mode || '') + ' ' + b.textContent)) || btns[0];
            sparse.click();
            const sparseTxt = (fig.closest('section, article, .va-pane') || fig).textContent || '';
            const sparseSc = JSON.parse(fig.querySelector('[data-qe-json-code]').textContent).receipt.sample_count;
            allBtn.click();
            const rows = [...fig.querySelectorAll('.va-card-table-panel tbody tr')];
            const firstBin = (rows[0]?.querySelector('th, td')?.textContent || '').trim();
            return { sparseTxt, sparseSc, rowCount: rows.length, firstBin };
            """
        )
        self.assertEqual(v06["sparseSc"], 3)
        self.assertIn("Warming up — 3 samples collected", v06["sparseTxt"])
        self.assertEqual((v06["rowCount"], v06["firstBin"]), (10, "0.05"))
        driver.switch_to.default_content()

        driver.get(f"{root_url}/quiet-ui-showcase.html?world=04-civic-finance-and-stem-learning&view=v22-reading-and-mobility-brief&theme=white")
        time.sleep(0.35)
        driver.switch_to.frame("va-stage-portal")
        v22 = driver.execute_script(
            """
            const m = document.getElementById('v22-map'), sel = document.querySelector('[data-v22-scope-select]');
            const j0 = m.querySelector('[data-qe-json-code]').textContent, w0 = m.querySelector('[data-receipt-field="wired_inputs"]').textContent;
            sel.value = 'wy'; sel.dispatchEvent(new Event('change', { bubbles: true }));
            const j1 = m.querySelector('[data-qe-json-code]').textContent, w1 = m.querySelector('[data-receipt-field="wired_inputs"]').textContent;
            const trLen = m.querySelectorAll('.va-card-table-panel tbody tr').length;
            sel.value = 'us'; sel.dispatchEvent(new Event('change', { bubbles: true }));
            return { j0, j1, w0, w1, trLen };
            """
        )
        self.assertNotEqual(v22["j0"], v22["j1"])
        self.assertNotEqual(v22["w0"], v22["w1"])
        self.assertEqual(v22["trLen"], 51)
        driver.switch_to.default_content()

    def _probe_empty_search(self, driver: Any, scope_sel: str = "") -> None:
        sc = driver.execute_script(
            "const r=arguments[0]?document.querySelector(arguments[0]):document, q=r.querySelector('[data-v24-search]');"
            "q.value='__no_match_v990__';q.dispatchEvent(new Event('input',{bubbles:true}));"
            "const sc=JSON.parse(r.querySelector('[data-qe-json-code]').textContent).receipt.sample_count;"
            "r.querySelector('[data-v24-clear]').click();return sc;",
            scope_sel,
        )
        self.assertEqual(sc, 0)

    def _probe_slider_lockstep(self, driver: Any, scope_sel: str, slider_sel: str) -> None:
        res = driver.execute_script(
            "const r=arguments[0]?document.querySelector(arguments[0]):document, sl=r.querySelector(arguments[1]), orig=sl.value, j=r.querySelector('[data-qe-json-code]');"
            "const t0=r.querySelector('.va-card-table-panel tbody').textContent, j0=j.textContent;"
            "sl.value=(orig==='45'?'25':'45');sl.dispatchEvent(new Event('input',{bubbles:true}));sl.dispatchEvent(new Event('change',{bubbles:true}));"
            "const t1=r.querySelector('.va-card-table-panel tbody').textContent, j1=j.textContent;"
            "sl.value=orig;sl.dispatchEvent(new Event('input',{bubbles:true}));sl.dispatchEvent(new Event('change',{bubbles:true}));"
            "return {tMut:t0!==t1, jMut:j0!==j1};",
            scope_sel, slider_sel,
        )
        self.assertTrue(res["tMut"] and res["jMut"], res)

    def _check_v24_v25_v26_and_overflow_cdp(self, driver: Any, root_url: str, set_vp: Any) -> None:
        all_views = (
            ("04-civic-finance-and-stem-learning", "v11-treasury-stress-test-solver"),
            ("02-cloud-cyber-and-ai-ops", "v06-ai-drift-and-lineage-ide"),
            ("04-civic-finance-and-stem-learning", "v22-reading-and-mobility-brief"),
            ("02-cloud-cyber-and-ai-ops", "v24-telemetry-event-triage-desk"),
            ("03-industrial-grid-and-manufacturing", "v25-subsea-corridor-and-link-margin"),
            ("04-civic-finance-and-stem-learning", "v26-constrained-trade-space-calculator"),
        )
        for vw in (1440, 900, 390):
            set_vp(driver, vw, 844 if vw == 390 else 900, 1)
            targets = all_views[3:] if vw == 1440 else all_views
            for world, view in targets:
                driver.get(f"{root_url}/quiet-ui-showcase.html?world={world}&view={view}&theme=white")
                time.sleep(0.30)
                self._assert_no_doc_overflow(driver, f"{view}@{vw}", in_frame=True)
                if vw != 1440:
                    continue
                driver.switch_to.frame("va-stage-portal")
                self._assert_3stop_receipt_and_table_fit(driver)
                if view.startswith("v24"):
                    self._probe_empty_search(driver)
                elif view.startswith("v25"):
                    scs = driver.execute_script(
                        "document.querySelector('[data-v25-span=\"fault\"]').click();"
                        "const scs=[...document.querySelectorAll('[data-qe-json-code]')].map(e=>JSON.parse(e.textContent).receipt.sample_count);"
                        "document.querySelector('[data-v25-span=\"all\"]').click();return scs;"
                    )
                    self.assertIn(1, scs)
                else:
                    self._probe_slider_lockstep(driver, "", "#v26-growth")
                driver.switch_to.default_content()

    def _check_bench_s52_s53_cdp(self, driver: Any, root_url: str, set_vp: Any) -> None:
        for vw in (1440, 900, 390):
            set_vp(driver, vw, 844 if vw == 390 else 900, 1)
            driver.get(f"{root_url}/docs/bench/evidence-bench.html")
            time.sleep(0.32)
            self._assert_no_doc_overflow(driver, f"bench@{vw}")
            if vw != 1440:
                continue
            for sid in ("#ui-triage-log-inspector", "#ui-constrained-tradespace"):
                self._assert_3stop_receipt_and_table_fit(driver, sid)
            self._probe_empty_search(driver, "#ui-triage-log-inspector")
            self._probe_slider_lockstep(driver, "#ui-constrained-tradespace", "#s53-growth")

    def test_negative_cdp_facade_fixture(self) -> None:
        self._require_or_skip()
        from audit_wiring_cdp import run_wiring_cdp

        bad_html = """<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Negative CDP</title></head><body>
<figure class="va-figure-card" id="noop-card">
  <button type="button" data-wf11-perturb>Noop</button>
  <svg viewBox="0 0 120 60" role="img"><path d="M0 10 L100 20"/></svg>
  <div class="va-card-table-panel"><table><tbody><tr><td>1</td></tr></tbody></table></div>
  <div class="va-card-json-panel"><dl class="va-connection-receipt">
    <dd data-receipt-field="producer">P</dd><dd data-receipt-field="schema">S</dd>
    <dd data-receipt-field="wired_inputs">W</dd><dd data-receipt-field="freshness_count">1</dd>
  </dl><pre><code data-qe-json-code>{"receipt":{"sample_count":1}}</code></pre></div>
</figure>
<div class="va-workbench-panes" data-sheet-open="true">
  <div class="va-pane"><div class="va-table-wrap" style="width:180px;overflow-x:auto">
    <table style="width:520px"><tbody><tr><td>wide-cell</td></tr></tbody></table>
  </div></div>
  <dialog class="va-reflow-sheet" id="bad-sheet">Modal sheet</dialog>
</div>
<script>document.getElementById('bad-sheet').showModal();</script></body></html>"""
        with tempfile.TemporaryDirectory() as tmp:
            fp = Path(tmp) / "bad_cdp.html"
            fp.write_text(bad_html, encoding="utf-8")
            findings = "\n".join(run_wiring_cdp(str(fp), viewports=(1440,)))
        for code in ("[CAUSAL_PERTURBATION_NOOP]", "[DESKTOP_TABLE_HORIZONTAL_SCROLL]", "[MODAL_SCRIM_BLOCKING_WORKBENCH]"):
            self.assertIn(code, findings, f"Missing {code} in:\n{findings}")

    def test_showcase_and_bench_wiring_provenance_cdp(self) -> None:
        self._require_or_skip()
        tests_dir = str(REPO_ROOT / "tests")
        if tests_dir not in sys.path:
            sys.path.insert(0, tests_dir)
        from cdp_gates import create_headless_driver, set_viewport, start_http_server  # noqa: E402

        srv, port = start_http_server(REPO_ROOT)
        root_url = f"http://127.0.0.1:{port}"
        driver = create_headless_driver()
        try:
            self._check_v11_cdp(driver, root_url, set_viewport)
            self._check_v06_and_v22_cdp(driver, root_url)
            self._check_v24_v25_v26_and_overflow_cdp(driver, root_url, set_viewport)
            self._check_bench_s52_s53_cdp(driver, root_url, set_viewport)
        finally:
            driver.quit()
            srv.shutdown()
            srv.server_close()


if __name__ == "__main__":
    unittest.main()
