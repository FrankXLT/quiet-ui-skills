# SPDX-License-Identifier: Apache-2.0
"""Quiet UI v9.9.1 tests: Zero-Chrome backing_ui modes, Anti-Retrofit Rule, and Dev X-Ray CDP."""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
EVIDENCE_SCRIPTS = REPO_ROOT / "skills" / "quiet-evidence" / "scripts"
AUDITOR_SCRIPTS = REPO_ROOT / "skills" / "quiet-ui" / "scripts"
TESTS_DIR = REPO_ROOT / "tests"
for _p in (str(EVIDENCE_SCRIPTS), str(AUDITOR_SCRIPTS), str(TESTS_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from audit_wiring_contract import audit_wiring  # noqa: E402
from compile_evidence import compile_spec  # noqa: E402

_V11_SPEC = REPO_ROOT / "content/corpora/04-civic-finance-and-stem-learning/evidence/v11_treasury_drawdown_plot.json"


def _has_chrome() -> bool:
    return bool(shutil.which("chromium") or shutil.which("google-chrome") or os.environ.get("CHROME_BIN"))


def _build_standalone_zero_chrome_interactive_html() -> str:
    return """<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Zero Chrome Interactive</title></head><body>
<main><form class="va-schema-form" data-backing-kind="form" data-schema="urn:quiet-ui:schema:v9:v11" data-producer="ZeroChromeSolver">
  <label for="shock-in">Shock (bps)</label>
  <input id="shock-in" type="range" min="0" max="400" value="250" oninput="applyShock(this.value)">
  <output name="peak_bps" data-field-path="summary.peak_bps">-240</output>
  <figure class="va-figure-card" id="zc-fig" data-backing-ui="none" data-backing-kind="solver" data-producer="ZeroChromeSolver" data-schema="urn:quiet-ui:schema:v9:v11">
    <svg viewBox="0 0 320 140" role="img"><path id="zc-path" d="M16 30 L160 72 L304 115"/><text x="16" y="18">Drawdown (bps)</text></svg>
    <script type="application/json" class="qe-export-payload">{"title":"Zero Chrome","headers":["Q","Drawdown (bps)"],"rows":[["Q1",-120],["Q2",-240]],"receipt":{"producer":"ZeroChromeSolver","schema":"urn:quiet-ui:schema:v9:v11","backing_kind":"solver","wired_inputs":["shock=250"],"freshness":"live","sample_count":2}}</script>
  </figure>
</form></main>
<script>
function applyShock(v){var p=document.getElementById('zc-path');if(p)p.setAttribute('d','M16 30 L160 '+(40+Number(v)/8)+' L304 115');}
</script></body></html>"""


class TestV991ZeroChromeCompilerAndAudit(unittest.TestCase):
    """Verify CLI/API backing_ui modes, zero-chrome WF-11 audits, asset budgets, and v9.9.1 docs."""

    def test_cli_and_api_backing_ui_modes(self) -> None:
        cli = EVIDENCE_SCRIPTS / "compile_evidence.py"
        cli_default = subprocess.check_output([sys.executable, "-B", str(cli), str(_V11_SPEC), "--fragment"], text=True)
        cli_none = subprocess.check_output([sys.executable, "-B", str(cli), str(_V11_SPEC), "--backing-ui", "none", "--fragment"], text=True)
        for html_out in (cli_default, cli_none, compile_spec(_V11_SPEC)):
            self.assertIn('data-backing-ui="none"', html_out)
            for attr in ("data-producer=", "data-schema=", "data-backing-kind=", "qe-export-payload"):
                self.assertIn(attr, html_out)
            for forbidden in ("data-qe-view=", "va-card-actions", "va-connection-receipt"):
                self.assertNotIn(forbidden, html_out)

        cli_table = subprocess.check_output([sys.executable, "-B", str(cli), str(_V11_SPEC), "--backing-ui", "table", "--fragment"], text=True)
        for html_out in (cli_table, compile_spec(_V11_SPEC, backing_ui="table")):
            self.assertIn('data-backing-ui="table"', html_out)
            for needle in ('data-qe-view="plot"', 'data-qe-view="table"', "va-card-table-panel", 'data-qe-copy="tsv"'):
                self.assertIn(needle, html_out)
            for forbidden in ('data-qe-view="json"', "va-card-json-panel", "va-connection-receipt"):
                self.assertNotIn(forbidden, html_out)

        cli_tabs = subprocess.check_output([sys.executable, "-B", str(cli), str(_V11_SPEC), "--backing-ui", "tabs", "--fragment"], text=True)
        for html_out in (cli_tabs, compile_spec(_V11_SPEC, backing_ui="tabs")):
            self.assertIn('data-backing-ui="tabs"', html_out)
            for needle in (
                'data-qe-view="plot"', 'data-qe-view="table"', 'data-qe-view="json"',
                "va-connection-receipt", 'data-receipt-field="producer"', 'data-receipt-field="schema"',
                'data-receipt-field="wired_inputs"', 'data-receipt-field="freshness_count"',
            ):
                self.assertIn(needle, html_out)

    def test_zero_chrome_wf11_pass_and_dead_handler_fail(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            td = Path(tmp)
            good_fp = td / "good_zero_chrome.html"
            good_fp.write_text(_build_standalone_zero_chrome_interactive_html(), encoding="utf-8")
            good_res = audit_wiring(good_fp, cdp=False)
            self.assertTrue(good_res["ok"], good_res["findings"])
            self.assertEqual(good_res["findings"], [])

            compiled_fp = td / "compiled_zero_chrome.html"
            compiled_fp.write_text(compile_spec(_V11_SPEC, rigor="L3", medium="m3", backing_ui="none", standalone=True), encoding="utf-8")
            compiled_res = audit_wiring(compiled_fp, cdp=False)
            self.assertTrue(compiled_res["ok"], compiled_res["findings"])
            self.assertEqual(compiled_res["findings"], [])

            bad_fp = td / "bad_dead_handler.html"
            bad_fp.write_text(
                "<!doctype html><html lang='en'><head><meta charset='utf-8'><title>Dead</title></head><body>"
                "<figure class='va-figure-card' data-backing-ui='none'>"
                "<button type='button' onclick='missingAction()'>Trigger</button>"
                "<button type='button' id='noop-btn'>Noop</button>"
                "</figure><script>document.getElementById('noop-btn').addEventListener('click', () => {});</script></body></html>",
                encoding="utf-8",
            )
            bad_res = audit_wiring(bad_fp, cdp=False)
            self.assertFalse(bad_res["ok"])
            self.assertIn("[DEAD_CONTROL_HANDLER]", "\n".join(bad_res["findings"]))

    def test_anti_retrofit_scalar_and_svg_masking_audit(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            td = Path(tmp)
            leak_fp = td / "leak_none_tabs.html"
            leak_fp.write_text(
                "<!doctype html><html lang='en'><head><meta charset='utf-8'><title>Leak</title></head><body>"
                "<figure class='va-figure-card' data-backing-ui='none'><div class='va-card-actions'>"
                "<button type='button' data-qe-view='plot'>Plot</button><button type='button' data-qe-view='table'>Table</button>"
                "</div></figure></body></html>",
                encoding="utf-8",
            )
            leak_res = audit_wiring(leak_fp, cdp=False)
            self.assertFalse(leak_res["ok"])
            self.assertIn("[ANTI_RETROFIT_CHROME_LEAK]", "\n".join(leak_res["findings"]))

            scalar_spec = REPO_ROOT / "content/corpora/01-clinical-icu-and-trials/evidence/v01_icu_ventilator_scalars.json"
            scalar_html = compile_spec(scalar_spec, backing_ui="tabs")
            self.assertIn('data-backing-ui="none"', scalar_html)
            self.assertNotIn('data-backing-ui="tabs"', scalar_html)
            sc2 = compile_spec({"$schema": "urn:quiet-ui:schema:v9:scalar", "id": "s-meta", "takeaway": True, "metadata": {"title": "KPI", "subtitle": "Sub", "note": "Note"}, "items": [{"label": "A", "value": "10", "unit": "%"}]}, backing_ui="tabs")
            self.assertTrue('data-backing-ui="none"' in sc2 and "va-card-actions" not in sc2 and "data-qe-view" not in sc2)
            act_leak = td / "leak_none_actions.html"
            act_leak.write_text("<!doctype html><html lang='en'><head><meta charset='utf-8'><title>Act</title></head><body><figure class='va-figure-card' data-backing-ui='none'><div class='va-card-actions'><button type='button' data-qe-copy='ai'>Copy for AI</button></div></figure></body></html>", encoding="utf-8")
            self.assertIn("[ANTI_RETROFIT_CHROME_LEAK]", "\n".join(audit_wiring(act_leak, cdp=False)["findings"]))

            shutil.copyfile(REPO_ROOT / "skills/quiet-evidence/assets/quiet-evidence-bundle.js", td / "quiet-evidence-bundle.js")
            svg_fp = td / "svg_with_bundle.html"
            svg_fp.write_text(
                "<!doctype html><html lang='en'><head><meta charset='utf-8'><title>SVG Mask</title></head><body>"
                "<main><section class='va-pane'><input type='range' min='0' max='100' value='40' oninput='noopSvg(this.value)'>"
                "<svg viewBox='0 0 240 120' role='img'><path d='M10 90 L220 20'/><text x='12' y='18'>Load (MW)</text></svg>"
                "</section></main><script src='./quiet-evidence-bundle.js'></script>"
                "<script>function noopSvg(v){window.__lastV=v;}</script></body></html>",
                encoding="utf-8",
            )
            svg_res = audit_wiring(svg_fp, cdp=False)
            self.assertFalse(svg_res["ok"])
            self.assertIn("[HARDCODED_INTERACTIVE_SVG]", "\n".join(svg_res["findings"]))

    def test_xray_security_remote_frame_and_postmessage(self) -> None:
        node = shutil.which("node")
        if not node:
            self.skipTest("node not installed")
        js_probe = r"""
const fs = require('fs'), vm = require('vm');
function runFramed(host, proto, parentObj) {
  const listeners = {}, noop = () => {};
  const mkEl = () => ({ style: { setProperty: noop }, dataset: {}, classList: { toggle: noop, add: noop, remove: noop },
    setAttribute: noop, removeAttribute: noop, hasAttribute: () => false, append: noop, appendChild: noop, remove: noop,
    addEventListener: noop, querySelector: () => null, querySelectorAll: () => [], matches: () => false, getAttribute: () => null });
  const ctx = { console, URLSearchParams, Set, WeakMap, Number, Boolean, String, Array, Object, Math, JSON, Promise,
    setTimeout, clearTimeout, navigator: {}, document: { readyState: 'complete', documentElement: mkEl(), body: mkEl(),
      createElement: mkEl, createTextNode: () => ({}), addEventListener: (t, f) => { (listeners[t] ||= []).push(f); },
      getElementById: () => null, querySelector: () => null, querySelectorAll: () => [] } };
  const win = Object.assign(ctx, { location: { protocol: proto, hostname: host, origin: proto + '//' + host, search: '' },
    parent: parentObj, innerWidth: 1280, innerHeight: 800, addEventListener: (t, f) => { (listeners['w_' + t] ||= []).push(f); } });
  win.window = win;
  vm.runInNewContext(fs.readFileSync('src/js/quiet-inspect.js', 'utf8'), ctx);
  vm.runInNewContext(fs.readFileSync('src/js/studio-sheet.js', 'utf8'), ctx);
  return { win, listeners };
}
const pSame = { location: { protocol: 'https:', hostname: 'example.com', origin: 'https://example.com' }, document: { documentElement: { hasAttribute: () => false } } };
const a = runFramed('example.com', 'https:', pSame);
if (a.win.QuietInspect.canUseHotkey() !== false || a.win.QuietStudioSheetV9.isLocalPreview() !== false) throw new Error('remote same-origin allowed');
(a.listeners.keydown || []).forEach(fn => fn({ altKey: true, shiftKey: true, code: 'KeyI', key: 'i', preventDefault: () => {} }));
if (a.win.QuietInspect.isActive() !== false) throw new Error('remote hotkey activated');
(a.listeners.w_message || []).forEach(fn => fn({ data: { type: 'quiet:xray', active: true }, source: {}, origin: 'https://evil.test' }));
if (a.win.QuietInspect.isActive() !== false) throw new Error('untrusted postMessage activated');
const xParent = { get document() { throw new Error('SecurityError'); }, get location() { throw new Error('SecurityError'); } };
const b = runFramed('example.com', 'https:', xParent);
if (b.win.QuietInspect.canUseHotkey() !== false || b.win.QuietStudioSheetV9.isLocalPreview() !== false) throw new Error('cross-origin catch returned true');
const pLocal = { location: { protocol: 'http:', hostname: '127.0.0.1', origin: 'http://127.0.0.1:8080' }, document: { documentElement: { hasAttribute: () => false } } };
const c = runFramed('127.0.0.1', 'http:', pLocal);
(c.listeners.w_message || []).forEach(fn => fn({ data: { type: 'quiet:xray', active: true }, source: c.win, origin: 'http://127.0.0.1:8080' }));
if (c.win.QuietInspect.isActive() !== false) throw new Error('wrong source accepted');
(c.listeners.w_message || []).forEach(fn => fn({ data: { type: 'quiet:xray', active: true }, source: pLocal, origin: 'http://127.0.0.1:8080' }));
if (c.win.QuietInspect.isActive() !== true) throw new Error('authenticated parent postMessage rejected');
"""
        out = subprocess.run([node, "-e", js_probe], cwd=str(REPO_ROOT), capture_output=True, text=True)
        self.assertEqual(out.returncode, 0, out.stderr or out.stdout)

    def test_budgets_bundle_counts_and_v991_docs(self) -> None:
        js_lines = (REPO_ROOT / "src/js/quiet-inspect.js").read_text(encoding="utf-8").splitlines()
        css_text = (REPO_ROOT / "src/css/22-quiet-inspect.css").read_text(encoding="utf-8")
        self.assertLess(len(js_lines), 300, f"quiet-inspect.js={len(js_lines)} lines")
        self.assertLessEqual(len(css_text.splitlines()), 120, f"22-quiet-inspect.css={len(css_text.splitlines())} lines")
        self.assertNotIn("!important", css_text)
        for tok in ("--shadow-float", "--radius-md", "--accent-soft"):
            self.assertNotIn(tok, css_text)

        for rel, needle in (
            ("skills/quiet-evidence/assets/quiet-evidence-bundle.css", ".va-xray-popover"),
            ("skills/quiet-evidence/assets/quiet-evidence-bundle.js", "window.QuietInspect"),
            ("quiet-ui-showcase.html", "window.QuietInspect"),
            ("docs/bench/evidence-bench.html", "window.QuietInspect"),
        ):
            self.assertIn(needle, (REPO_ROOT / rel).read_text(encoding="utf-8"), f"{rel} missing {needle}")

        showcase = (REPO_ROOT / "quiet-ui-showcase.html").read_text(encoding="utf-8")
        m_man = re.search(r'<script[^>]+id="va-v9-manifest"[^>]*>(.*?)</script>', showcase, flags=re.S)
        self.assertIsNotNone(m_man, "quiet-ui-showcase.html missing #va-v9-manifest")
        view_total = sum(len(w.get("views") or []) for w in json.loads(m_man.group(1)).get("worlds") or [])
        self.assertEqual(view_total, 26, f"Expected 26 Studio views, found {view_total}")
        spec_cnt = len(re.findall(r'<article\b[^>]*class="[^"]*\bqe-specimen\b', (REPO_ROOT / "docs/bench/evidence-bench.html").read_text(encoding="utf-8")))
        self.assertEqual(spec_cnt, 53, f"Expected 53 bench specimens, found {spec_cnt}")
        self.assertEqual(json.loads((REPO_ROOT / "plugin.json").read_text(encoding="utf-8")).get("version"), "9.9.1")
        for doc_rel in ("README.md", "docs/WORKFLOWS.md", "skills/quiet-ui/SKILL.md", "skills/quiet-evidence/SKILL.md", "skills/quiet-bridge/SKILL.md", "skills/quiet-ui/llms.txt"):
            txt = (REPO_ROOT / doc_rel).read_text(encoding="utf-8")
            self.assertIn("9.9.1", txt, f"{doc_rel} missing 9.9.1")
            self.assertIn("Anti-Retrofit", txt, f"{doc_rel} missing Anti-Retrofit guardrail")


class TestV991ZeroChromeAndDevXRayCDP(unittest.TestCase):
    """Live Chrome CDP gates for standalone zero-chrome Dev X-Ray, a11y, security, and 5 Studio formats."""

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

    def _inspect_popover_metrics(self, driver: Any) -> dict[str, Any]:
        return driver.execute_script(
            """
            const pop = document.querySelector('.va-xray-popover');
            if (!pop) return { err: 'missing .va-xray-popover' };
            const cs = getComputedStyle(pop), r = pop.getBoundingClientRect();
            const open = pop.getAttribute('data-open') === 'true' || (pop.matches && pop.matches(':popover-open'));
            const m = (cs.backgroundColor || '').match(/rgba?\\(\\s*\\d+\\s*,\\s*\\d+\\s*,\\s*\\d+(?:\\s*,\\s*([0-9.]+))?\\s*\\)/i);
            const alpha = m ? (m[1] === undefined ? 1.0 : parseFloat(m[1])) : 0.0;
            const fonts = [pop, ...pop.querySelectorAll('.va-xray-badge,.va-xray-kicker,.va-xray-title,dt,dd,code,button,.va-xray-status')]
              .map(el => parseFloat(getComputedStyle(el).fontSize || '0'));
            const codePre = pop.querySelector('.va-xray-code'), receipt = {};
            pop.querySelectorAll('.va-xray-receipt dd').forEach((dd, i) => { receipt[i] = (dd.textContent || '').trim(); });
            return { open, alpha, minFont: Math.min(...fonts), docOv: document.documentElement.scrollWidth > window.innerWidth + 1,
              vw: window.innerWidth, vh: window.innerHeight, codeWrap: codePre ? getComputedStyle(codePre).whiteSpace : '',
              rect: { left: r.left, top: r.top, right: r.right, bottom: r.bottom },
              badge: (pop.querySelector('.va-xray-badge')?.textContent || '').trim(),
              code: (pop.querySelector('.va-xray-code code')?.textContent || '').trim(), receipt };
            """
        )

    def _assert_popover_visual_ok(self, m: dict[str, Any], label: str) -> None:
        self.assertTrue(m and m.get("open"), f"{label} popover not open: {m}")
        self.assertGreaterEqual(m["alpha"], 0.92, f"{label} popover background too transparent: {m}")
        self.assertGreaterEqual(m["minFont"], 11.0, f"{label} popover font < 11px: {m}")
        self.assertFalse(m["docOv"], f"{label} horizontal overflow: {m}")
        self.assertEqual(m.get("codeWrap"), "pre-wrap", f"{label} .va-xray-code must wrap cleanly: {m}")
        r = m["rect"]
        self.assertGreaterEqual(r["left"], -1.0, f"{label} clipped left: {m}")
        self.assertGreaterEqual(r["top"], -1.0, f"{label} clipped top: {m}")
        self.assertLessEqual(r["right"], m["vw"] + 1.0, f"{label} clipped right: {m}")
        self.assertLessEqual(r["bottom"], m["vh"] + 1.0, f"{label} clipped bottom: {m}")
        for idx in range(4):
            val = m["receipt"].get(str(idx)) or m["receipt"].get(idx)
            self.assertTrue(val and val != "—", f"{label} empty receipt[{idx}]: {m}")

    def _assert_kind_and_visual(self, driver: Any, selector: str, expected_kind: str, label: str) -> dict[str, Any]:
        rep = driver.execute_script("const el=document.querySelector(arguments[0]);return el?window.QuietInspect.inspect(el):null;", selector)
        self.assertIsNotNone(rep, f"{label} missing selector {selector}")
        self.assertEqual(rep["kind"], expected_kind, f"{label} kind mismatch: {rep}")
        metrics = self._inspect_popover_metrics(driver)
        self._assert_popover_visual_ok(metrics, label)
        return metrics

    def test_standalone_zero_chrome_and_hotkey_xray_cdp(self) -> None:
        self._require_or_skip()
        from cdp_gates import create_headless_driver, set_viewport, start_http_server  # noqa: E402
        from selenium.webdriver.common.action_chains import ActionChains  # noqa: E402
        from selenium.webdriver.common.by import By  # noqa: E402
        from selenium.webdriver.common.keys import Keys  # noqa: E402

        with tempfile.TemporaryDirectory() as tmp:
            fp = Path(tmp) / "v11_zero_chrome.html"
            fp.write_text(compile_spec(_V11_SPEC, rigor="L3", medium="m3", backing_ui="none", standalone=True), encoding="utf-8")
            audit_res = audit_wiring(fp, cdp=True)
            self.assertTrue(audit_res["ok"], audit_res["findings"])
            srv, port = start_http_server(fp.parent)
            driver = create_headless_driver()
            try:
                driver.get(f"http://127.0.0.1:{port}/{fp.name}")
                time.sleep(0.2)
                self.assertEqual(driver.execute_script("return {roots:document.querySelectorAll('.va-xray-root').length,active:!!window.QuietInspect?.isActive(),tabs:document.querySelectorAll('[data-qe-view],.va-connection-receipt').length};"), {"roots": 0, "active": False, "tabs": 0})
                driver.execute_script("window.postMessage({type:'quiet:xray',active:true},'*');")
                time.sleep(0.06)
                self.assertFalse(driver.execute_script("return window.QuietInspect.isActive();"), "Untrusted standalone postMessage must be rejected")

                for vw, vh in ((390, 844), (900, 1024), (1440, 900)):
                    set_viewport(driver, vw, vh, 1)
                    time.sleep(0.08)
                    rect0 = driver.execute_script("const r=document.querySelector('.va-figure-card').getBoundingClientRect();return {x:r.x,y:r.y,w:r.width,h:r.height};")
                    ActionChains(driver).move_to_element(driver.find_element(By.TAG_NAME, "body")).key_down(Keys.ALT).key_down(Keys.SHIFT).send_keys("i").key_up(Keys.SHIFT).key_up(Keys.ALT).perform()
                    time.sleep(0.08)
                    self.assertTrue(driver.execute_script("return Boolean(window.QuietInspect.isActive() && document.querySelectorAll('.va-xray-root').length===1 && document.querySelector('.va-figure-card').getAttribute('tabindex')==='0');"))
                    rect1 = driver.execute_script("const r=document.querySelector('.va-figure-card').getBoundingClientRect();return {x:r.x,y:r.y,w:r.width,h:r.height};")
                    for k in ("x", "y", "w", "h"):
                        self.assertLessEqual(abs(rect1[k] - rect0[k]), 0.5)
                    if vw == 900:
                        driver.execute_script("document.querySelector('.va-figure-card').focus();")
                        ActionChains(driver).send_keys(Keys.ENTER).perform()
                    else:
                        driver.execute_script("document.querySelector('.va-figure-card').click();")
                    time.sleep(0.08)
                    self.assertEqual(driver.execute_script("return document.activeElement?.className || '';"), "va-xray-close")
                    self._assert_popover_visual_ok(self._inspect_popover_metrics(driver), f"standalone@{vw}x{vh}")
                    if vw == 1440:
                        driver.find_element(By.CSS_SELECTOR, ".va-xray-copy").click()
                        time.sleep(0.1)
                        self.assertEqual(driver.execute_script("return (document.querySelector('.va-xray-status')?.textContent||'').trim();"), "Copied!")
                    ActionChains(driver).send_keys(Keys.ESCAPE).perform()
                    time.sleep(0.06)
                    self.assertEqual(driver.execute_script("const p=document.querySelector('.va-xray-popover');return {open:Boolean(p&&(p.getAttribute('data-open')==='true'||p.matches(':popover-open'))),active:window.QuietInspect.isActive()};"), {"open": False, "active": True})
                    if vw == 900:
                        self.assertTrue(driver.execute_script("return document.activeElement === document.querySelector('.va-figure-card');"), "Escape did not restore focus")
                    ActionChains(driver).send_keys(Keys.ESCAPE).perform()
                    time.sleep(0.06)
                    self.assertEqual(driver.execute_script("return {roots:document.querySelectorAll('.va-xray-root').length,active:window.QuietInspect.isActive(),tab:document.querySelector('.va-figure-card').hasAttribute('tabindex')};"), {"roots": 0, "active": False, "tab": False})
            finally:
                driver.quit()
                srv.shutdown()
                srv.server_close()

    def test_negative_placebo_txtmut_triggers_causal_noop_cdp(self) -> None:
        self._require_or_skip()
        from audit_wiring_cdp import run_wiring_cdp  # noqa: E402

        placebo_html = """<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Placebo txtMut</title></head><body>
<figure class="va-figure-card" id="placebo-card" data-backing-ui="none" data-backing-kind="dto" data-producer="Test" data-schema="urn:quiet-ui:schema:v9:test">
  <button type="button" data-wf11-perturb onclick="this.textContent='Updated';document.getElementById('pl-note').textContent='Updated'">Apply</button>
  <span id="pl-note">Idle</span>
  <svg viewBox="0 0 120 60" role="img"><path d="M0 10 L100 20"/></svg>
  <script type="application/json" class="qe-export-payload">{"receipt":{"producer":"Test","schema":"urn:quiet-ui:schema:v9:test","backing_kind":"dto","sample_count":1}}</script>
</figure></body></html>"""
        with tempfile.TemporaryDirectory() as tmp:
            fp = Path(tmp) / "placebo_txtmut.html"
            fp.write_text(placebo_html, encoding="utf-8")
            findings = "\n".join(run_wiring_cdp(str(fp), viewports=(1440,)))
        self.assertIn("[CAUSAL_PERTURBATION_NOOP]", findings, f"Missing [CAUSAL_PERTURBATION_NOOP] in:\n{findings}")

    def test_studio_xray_five_formats_perturbation_and_dark_theme_cdp(self) -> None:
        self._require_or_skip()
        from cdp_gates import create_headless_driver, select_view, set_viewport, start_http_server  # noqa: E402
        from selenium.webdriver.common.by import By  # noqa: E402

        srv, port = start_http_server(REPO_ROOT)
        root_url = f"http://127.0.0.1:{port}"
        driver = create_headless_driver()
        try:
            set_viewport(driver, 1440, 900, 1)
            driver.get(f"{root_url}/quiet-ui-showcase.html?quiet_inspect=1&domain=04-civic-finance-and-stem-learning&view=v11-treasury-stress-test-solver&theme=white")
            time.sleep(0.45)
            self.assertEqual(driver.execute_script("return document.getElementById('va-xray-btn')?.getAttribute('aria-pressed');"), "true")
            driver.switch_to.frame("va-stage-portal")
            self.assertTrue(driver.execute_script("return Boolean(window.QuietInspect && window.QuietInspect.isActive() && document.querySelectorAll('.va-xray-root').length === 1);"))

            code_before = self._assert_kind_and_visual(driver, "#v11-plot .va-figure-card", "solver", "v11-solver")["code"]
            driver.execute_script("document.querySelector('#v11-shock-chips button:last-child').click();")
            time.sleep(0.1)
            self.assertNotEqual(code_before, self._inspect_popover_metrics(driver)["code"], "v11 X-Ray preview did not update after shock perturbation")
            self._assert_kind_and_visual(driver, "#v11-solver-form", "form", "v11-form")
            driver.switch_to.default_content()

            select_view(driver, "v22-reading-and-mobility-brief")
            driver.switch_to.frame("va-stage-portal")
            self.assertFalse(driver.execute_script("const p=document.querySelector('.va-xray-popover');return Boolean(p&&(p.getAttribute('data-open')==='true'||p.matches(':popover-open')));"), "Stale X-Ray popover stayed open after view change")
            self._assert_kind_and_visual(driver, "#v22-reading-essay", "markdown", "v22-markdown")
            self._assert_kind_and_visual(driver, "#v22-brief-form", "form", "v22-form")
            driver.switch_to.default_content()

            select_view(driver, "v24-telemetry-event-triage-desk")
            driver.switch_to.frame("va-stage-portal")
            self._assert_kind_and_visual(driver, "#v24-hist-card", "dto", "v24-dto")
            self._assert_kind_and_visual(driver, '[data-backing-kind="table"]', "table", "v24-table")
            driver.switch_to.default_content()

            select_view(driver, "v06-ai-drift-and-lineage-ide")
            driver.switch_to.frame("va-stage-portal")
            self._assert_kind_and_visual(driver, "#w02-v06-ai-calibration-plot", "dto", "v06-dto")
            driver.switch_to.default_content()

            select_view(driver, "v26-constrained-trade-space-calculator")
            driver.switch_to.frame("va-stage-portal")
            v26_before = self._assert_kind_and_visual(driver, "#v26-trade-space-fig", "solver", "v26-solver")["code"]
            driver.execute_script("const s=document.getElementById('v26-growth');s.value='45';s.dispatchEvent(new Event('input',{bubbles:true}));s.dispatchEvent(new Event('change',{bubbles:true}));")
            time.sleep(0.1)
            self.assertNotEqual(v26_before, self._inspect_popover_metrics(driver)["code"], "v26 X-Ray preview did not update after slider perturbation")
            driver.switch_to.default_content()

            driver.execute_script("window.QuietStudioPortalV9.state.theme='dark';window.QuietStudioPortalV9.applyState(false);")
            time.sleep(0.25)
            self.assertFalse(driver.execute_script("return document.documentElement.scrollWidth > window.innerWidth + 1;"), "Outer Studio overflow in dark theme")
            driver.switch_to.frame("va-stage-portal")
            self._assert_kind_and_visual(driver, "#v26-trade-space-fig", "solver", "v26-dark-theme")
            driver.switch_to.default_content()

            xray_btn = driver.find_element(By.ID, "va-xray-btn")
            xray_btn.click()
            time.sleep(0.1)
            self.assertEqual(xray_btn.get_attribute("aria-pressed"), "false")
            driver.switch_to.frame("va-stage-portal")
            self.assertFalse(driver.execute_script("return window.QuietInspect.isActive() || document.querySelectorAll('.va-xray-root').length > 0;"))
            driver.switch_to.default_content()

            xray_btn.click()
            time.sleep(0.1)
            self.assertEqual(xray_btn.get_attribute("aria-pressed"), "true")
            driver.switch_to.frame("va-stage-portal")
            self.assertTrue(driver.execute_script("return window.QuietInspect.isActive() && document.querySelectorAll('.va-xray-root').length === 1;"))
            driver.switch_to.default_content()
        finally:
            driver.quit()
            srv.shutdown()
            srv.server_close()


if __name__ == "__main__":
    unittest.main()
