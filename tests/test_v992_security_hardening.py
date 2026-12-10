#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""v9.9.2 security hardening unit tests across Quiet UI audits, compilers, and JS runtime."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

REPO_ROOT = Path(__file__).resolve().parents[1]
UI_SCRIPTS = REPO_ROOT / "skills" / "quiet-ui" / "scripts"
EVIDENCE_SCRIPTS = REPO_ROOT / "skills" / "quiet-evidence" / "scripts"
for _p in (UI_SCRIPTS, EVIDENCE_SCRIPTS):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import audit_quiet_html  # noqa: E402
import audit_security_guards as guards  # noqa: E402
from compilers import math_eval  # noqa: E402
from compilers.bitfield_compiler import compile_bitfield  # noqa: E402

NODE_BIN = shutil.which("node")


class _MockTargetHandler(BaseHTTPRequestHandler):
    """Local loopback HTTP handler serving normal, oversized, and 302 redirect paths."""

    def do_GET(self) -> None:
        parsed = urlsplit(self.path)
        if parsed.path == "/ok":
            body = b"<html><body><main><h1>OK</h1></main></body></html>"
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if parsed.path == "/large":
            body = b"A" * 256
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if parsed.path == "/redirect":
            target = parse_qs(parsed.query).get("to", ["https://example.com/"])[0]
            self.send_response(302)
            self.send_header("Location", target)
            self.end_headers()
            return
        self.send_response(404)
        self.end_headers()

    def log_message(self, format: str, *args: object) -> None:
        return


class _FakeDriver:
    """Minimal WebDriver stub recording configured timeouts."""

    def __init__(self) -> None:
        self.page_load_timeout: int | None = None
        self.script_timeout: int | None = None

    def set_page_load_timeout(self, sec: int) -> None:
        self.page_load_timeout = sec

    def set_script_timeout(self, sec: int) -> None:
        self.script_timeout = sec


class TestUrlAndRedirectSecurity(unittest.TestCase):
    """Tests for URL target validation, SSRF redirect guards, and bounded fetches."""

    def test_validate_url_target_loopback_and_rejections(self) -> None:
        for url in (
            "http://localhost:8788/",
            "http://127.0.0.1:8788/",
            "http://[::1]:8788/",
        ):
            self.assertEqual(guards.validate_url_target(url), url)

        with self.assertRaisesRegex(ValueError, r"\[REMOTE_URL_BLOCKED\]"):
            guards.validate_url_target("https://example.com/")
        self.assertEqual(
            guards.validate_url_target("https://example.com/", allow_remote=True),
            "https://example.com/",
        )

        for bad_url in (
            "file:///etc/passwd",
            "http://localhost:8788/path with spaces",
            "http://localhost:8788/line\nbreak",
            "http://localhost:8788/\x00null",
            "http://user:pass@localhost:8788/",
        ):
            with self.subTest(bad_url=bad_url):
                with self.assertRaisesRegex(ValueError, r"\[INVALID_URL\]"):
                    guards.validate_url_target(bad_url)

    def test_fetch_url_bounded_local_server_and_redirect_guards(self) -> None:
        server = ThreadingHTTPServer(("127.0.0.1", 0), _MockTargetHandler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            base = f"http://127.0.0.1:{server.server_port}"
            body = guards.fetch_url_bounded(f"{base}/ok")
            self.assertIn("<h1>OK</h1>", body)

            with self.assertRaisesRegex(ValueError, r"\[REMOTE_URL_BLOCKED\]"):
                guards.fetch_url_bounded(
                    f"{base}/redirect?to=https://example.com/", allow_remote=False
                )

            for restricted in (
                "http://169.254.169.254/latest/meta-data",
                "http://10.0.0.1/",
                "http://[::1]/",
                "http://localhost:9000/",
            ):
                with self.subTest(restricted=restricted):
                    with self.assertRaisesRegex(ValueError, r"\[REDIRECT_BLOCKED\]"):
                        guards.fetch_url_bounded(
                            f"{base}/redirect?to={restricted}", allow_remote=True
                        )

            with self.assertRaisesRegex(ValueError, r"\[RESPONSE_TOO_LARGE\]"):
                guards.fetch_url_bounded(f"{base}/large", max_bytes=128)
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=2.0)

    def test_audit_static_target_blocks_remote_without_network(self) -> None:
        errs, html_files = audit_quiet_html.audit_static_target("https://example.com/")
        self.assertEqual(html_files, [])
        self.assertEqual(len(errs), 1)
        self.assertIn("[FETCH_ERROR]", errs[0])
        self.assertIn("[REMOTE_URL_BLOCKED]", errs[0])


class TestChromeSandboxAndSanitization(unittest.TestCase):
    """Tests for Chrome sandbox flags, timeouts, text sanitization, and static bounds."""

    def test_resolve_chrome_flags(self) -> None:
        default_flags = guards.resolve_chrome_flags(
            no_chrome_sandbox=False, environ={}, euid=1000
        )
        self.assertIn("--headless=new", default_flags)
        self.assertNotIn("--no-sandbox", default_flags)

        for kwargs in (
            {"no_chrome_sandbox": False, "environ": {}, "euid": 0},
            {"no_chrome_sandbox": False, "environ": {"QUIET_CHROME_NO_SANDBOX": "1"}, "euid": 1000},
            {"no_chrome_sandbox": True, "environ": {}, "euid": 1000},
        ):
            with self.subTest(kwargs=kwargs):
                flags = guards.resolve_chrome_flags(**kwargs)
                self.assertIn("--no-sandbox", flags)

    def test_configure_driver_timeouts(self) -> None:
        drv = _FakeDriver()
        guards.configure_driver_timeouts(drv)
        self.assertEqual(drv.page_load_timeout, 15)
        self.assertEqual(drv.script_timeout, 10)

    def test_sanitize_finding_text_and_bounds(self) -> None:
        dirty = "alpha\x00beta\ngamma\rdelta\x1b[31mred\x9fomega"
        cleaned = guards.sanitize_finding_text(dirty)
        for ch in ("\x00", "\n", "\r", "\x1b", "\x9f"):
            self.assertNotIn(ch, cleaned)
        self.assertLessEqual(len(cleaned), guards.MAX_SNIPPET_LEN)

        truncated = guards.sanitize_finding_text("abcdefghij" * 4, max_len=12)
        self.assertEqual(truncated, "abcdefghijab")

        self.assertEqual(guards.MAX_IFRAME_DEPTH, 2)
        self.assertEqual(guards.MAX_COLLISION_NODES, 1500)

    def test_no_w3_org_in_audit_wiring_static(self) -> None:
        wiring_src = (UI_SCRIPTS / "audit_wiring_static.py").read_text(encoding="utf-8")
        self.assertNotIn("w3.org", wiring_src)


class TestEvidenceCompilersSecurity(unittest.TestCase):
    """Tests for bitfield compiler bounds/redaction and safe AST math evaluator."""

    def _make_bitfield_spec(
        self, width: int = 32, *, current_value: str = "0xDEADBEEF", redact: bool = False
    ) -> dict[str, object]:
        return {
            "redact_values": redact,
            "metadata": {
                "title": "CTRL_REG",
                "mnemonic": "CTRL",
                "register_width_bits": width,
                "current_value": current_value,
                "reset_value": "0x0",
            },
            "fields": [
                {"name": "ENABLE", "bit_range": [0, 0], "access": "RW", "reset": 0, "description": "Enable"},
                {"name": "MODE", "bit_range": [7, 1], "access": "RO", "reset": 0, "description": "Mode"},
                {"name": "TAG", "bit_range": [width - 1, width - 4], "access": "RO", "reset": 0, "description": "Tag"},
            ],
        }

    def test_bitfield_valid_widths_and_redaction(self) -> None:
        for width in (32, 64, 128):
            html = compile_bitfield(self._make_bitfield_spec(width=width), rigor="L3")
            self.assertIn("<svg", html)
            self.assertIn("qe-bitfield-wrap", html)

        for rigor in ("L3", "L1"):
            redacted_html = compile_bitfield(
                self._make_bitfield_spec(width=32, current_value="0xDEADBEEF", redact=True),
                rigor=rigor,
            )
            self.assertNotIn("deadbeef", redacted_html.lower())
            self.assertIn("[REDACTED]", redacted_html)
            if rigor == "L3":
                self.assertIn("0xXXXXXXXX", redacted_html)

    def test_bitfield_rejects_invalid_bounds(self) -> None:
        for bad_width in (0, -1, 256, True):
            with self.subTest(bad_width=bad_width):
                with self.assertRaises(ValueError):
                    compile_bitfield(self._make_bitfield_spec(width=bad_width))

        bad_ranges = ([-1, 0], [32, 0], [16, 33])
        for br in bad_ranges:
            with self.subTest(bit_range=br):
                spec = self._make_bitfield_spec(width=32)
                spec["fields"] = [{"name": "BAD", "bit_range": br, "access": "RO"}]
                with self.assertRaises(ValueError):
                    compile_bitfield(spec)

        too_many_spec = self._make_bitfield_spec(width=128)
        too_many_spec["fields"] = [
            {"name": f"F{i}", "bit_range": [i % 128, i % 128], "access": "RO"}
            for i in range(129)
        ]
        with self.assertRaises(ValueError):
            compile_bitfield(too_many_spec)

    def test_math_eval_safe_ast_only(self) -> None:
        self.assertFalse(hasattr(math_eval, "eval_equation"))
        self.assertAlmostEqual(math_eval.compute_math_ast("2 * x^2 + sin(pi / 2)", x=3.0), 19.0)
        self.assertAlmostEqual(math_eval.compute_math_ast("sqrt(16) + log10(100)"), 6.0)

        for unsafe_expr in (
            "__import__('os').system('id')",
            "(lambda x: x)(1)",
            "[x for x in [1, 2]]",
            "open('/etc/passwd').read()",
            "().__class__.__mro__",
            "2 ** 10000",
        ):
            with self.subTest(unsafe_expr=unsafe_expr):
                with self.assertRaises(ValueError):
                    math_eval.compute_math_ast(unsafe_expr)


@unittest.skipIf(NODE_BIN is None, "node binary is not available")
class TestJsLifecycleAndSeriesBounds(unittest.TestCase):
    """Node vm integration tests for QuietEvidence lifecycle teardown and series bounds."""

    _NODE_PRELUDE = """
const assert = require('node:assert/strict'), vm = require('node:vm'), payload = JSON.parse(process.argv[1]), docListeners = [];

function mkEl(tag = 'div') {
  const attrs = new Map(), children = [], listeners = [];
  const el = {
    nodeType: 1, tagName: String(tag).toUpperCase(), className: '', dataset: {}, isConnected: true, style: { setProperty() {} },
    setAttribute(k, v) { attrs.set(String(k), String(v)); },
    getAttribute(k) { return attrs.has(String(k)) ? attrs.get(String(k)) : null; },
    removeAttribute(k) { attrs.delete(String(k)); }, hasAttribute(k) { return attrs.has(String(k)); },
    append(...nodes) { for (const n of nodes) if (n && typeof n === 'object') children.push(n); },
    appendChild(n) { el.append(n); return n; }, remove() {},
    addEventListener(t, fn, o) { listeners.push({ t, fn, signal: o && o.signal }); },
    dispatch(t, ev = {}) { listeners.forEach((l) => { if (l.t === t && (!l.signal || !l.signal.aborted)) l.fn(ev); }); },
    matches(s) { return s.startsWith('.') ? String(el.className || '').split(/\\s+/).includes(s.slice(1)) : false; },
    closest(s) { return el.matches(s) ? el : null; },
    querySelectorAll(s) { return children.flatMap((c) => [...(c.matches && c.matches(s) ? [c] : []), ...(c.querySelectorAll ? c.querySelectorAll(s) : [])]); },
    querySelector(s) { return el.querySelectorAll(s)[0] || null; }, _listeners: listeners,
  };
  return el;
}

function createSandbox(withDom = false) {
  const docEl = mkEl('html'), bodyEl = mkEl('body');
  const sb = {
    AbortController, URLSearchParams, console, setTimeout, clearTimeout,
    Array, Boolean, Error, JSON, Map, Math, Number, Object, Promise, RangeError, Set, String, Symbol, TypeError, WeakMap, WeakSet,
  };
  if (withDom) {
    sb.navigator = {}; sb.innerWidth = 1280; sb.innerHeight = 800; sb.addEventListener = () => {};
    sb.location = { protocol: 'http:', hostname: '127.0.0.1', origin: 'http://127.0.0.1:8080', search: '' };
    sb.document = {
      readyState: 'complete', documentElement: docEl, body: bodyEl,
      createElement: (t) => mkEl(t), createTextNode: (t) => ({ nodeType: 3, textContent: String(t) }),
      addEventListener: (t, fn, o) => { docListeners.push({ t, fn, signal: o && o.signal }); },
      querySelector: (s) => bodyEl.querySelector(s), querySelectorAll: (s) => bodyEl.querySelectorAll(s),
    };
  }
  sb.window = sb; sb.globalThis = sb;
  return vm.createContext(sb);
}
"""

    def _run_node(self, script: str, payload: dict[str, str]) -> None:
        proc = subprocess.run(
            [NODE_BIN, "-e", self._NODE_PRELUDE + script, json.dumps(payload)],
            capture_output=True,
            text=True,
            timeout=15,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, msg=f"Node vm check failed:\nSTDOUT:{proc.stdout}\nSTDERR:{proc.stderr}")

    def test_lifecycle_teardown_and_series_validation(self) -> None:
        lifecycle_js = (REPO_ROOT / "src" / "js" / "quiet-evidence-lifecycle.js").read_text(encoding="utf-8")
        wave2_js = (REPO_ROOT / "src" / "js" / "quiet-wave2-backing.js").read_text(encoding="utf-8")

        node_driver = """
// 1. Lifecycle teardown + per-attrName scoping + remount + QuietEvidence.validateSeries
const ctx = createSandbox();
vm.runInContext(payload.lifecycleJs, ctx);
vm.runInContext(payload.wave2Js, ctx);

const sigA = ctx.window.QuietEvidence.getSignal('plot');
const sigB = ctx.window.QuietEvidence.getSignal('table');
const extCtrl = new AbortController();
ctx.window.QuietEvidence.registerController(extCtrl);
assert.equal(sigA.aborted, false);
assert.equal(sigB.aborted, false);
assert.equal(extCtrl.signal.aborted, false);

let hookCalls = 0;
ctx.window.QuietEvidence.onDestroy(() => { hookCalls += 1; });

const el = mkEl();
assert.equal(ctx.window.QuietEvidence.markMounted(el, 'data-qe-bound'), true);
assert.equal(ctx.window.QuietEvidence.markMounted(el, 'data-qe-bound'), false);
assert.equal(ctx.window.QuietEvidence.isMounted(el), true);
assert.equal(el.getAttribute('data-mounted'), '1');
assert.equal(el.getAttribute('data-qe-bound'), '1');

const elMulti = mkEl();
assert.equal(ctx.window.QuietEvidence.markMounted(elMulti, 'data-mod-a'), true);
assert.equal(ctx.window.QuietEvidence.markMounted(elMulti, 'data-mod-b'), true);
assert.equal(ctx.window.QuietEvidence.markMounted(elMulti, 'data-mod-a'), false);
assert.equal(ctx.window.QuietEvidence.isMounted(elMulti, 'data-mod-a'), true);
assert.equal(ctx.window.QuietEvidence.isMounted(elMulti, 'data-mod-b'), true);

ctx.window.QuietEvidence.destroy();
assert.equal(sigA.aborted, true);
assert.equal(sigB.aborted, true);
assert.equal(extCtrl.signal.aborted, true);
assert.equal(hookCalls, 1);
assert.equal(ctx.window.QuietEvidence.isMounted(el), false);
assert.equal(el.getAttribute('data-mounted'), null);
assert.equal(el.getAttribute('data-qe-bound'), null);
for (const a of ['data-mod-a', 'data-mod-b']) {
  assert.equal(ctx.window.QuietEvidence.isMounted(elMulti, a), false);
  assert.equal(elMulti.getAttribute(a), null);
}
assert.equal(elMulti.getAttribute('data-mounted'), null);

// Clean remount after destroy() and alias window.destroyQuietEvidence()
const sigA2 = ctx.window.QuietEvidence.getSignal('plot');
assert.equal(sigA2.aborted, false);
assert.equal(ctx.window.QuietEvidence.markMounted(el, 'data-qe-bound'), true);
let hook2 = 0;
ctx.window.QuietEvidence.onDestroy(() => { hook2 += 1; });
ctx.window.destroyQuietEvidence();
assert.equal(sigA2.aborted, true);
assert.equal(hook2, 1);
assert.equal(el.getAttribute('data-mounted'), null);

// 2. Series validation via QuietEvidence.validateSeries & QuietWave2Backing.syncV26
assert.deepEqual(ctx.window.QuietEvidence.validateSeries([0, 1.5, -2.25, '3.5'], 'seriesA'), [0, 1.5, -2.25, 3.5]);

function checkValidationCases(validateFn) {
  assert.throws(() => validateFn('not-an-array', 'seriesA'), TypeError);
  assert.throws(() => validateFn(new ctx.Array(100001).fill(1), 'seriesA'), RangeError);
  for (const bad of [[NaN], [Infinity], [-Infinity], [1, null], [true], [false]]) {
    assert.throws(() => validateFn(bad, 'seriesA'), RangeError);
  }
}

checkValidationCases((arr, lbl) => ctx.window.QuietEvidence.validateSeries(arr, lbl));
checkValidationCases((arr) => ctx.window.QuietWave2Backing.syncV26(null, { seriesA: arr, seriesB: [0] }));
checkValidationCases((arr) => ctx.window.QuietWave2Backing.syncV26(null, { seriesA: [0], seriesB: arr }));

// 3. Fallback validator inside quiet-wave2-backing.js when QuietEvidence is absent
const standalone = createSandbox();
vm.runInContext(payload.wave2Js, standalone);
assert.equal(standalone.window.QuietWave2Backing.syncV26(null, { seriesA: [1, 2], seriesB: [3, 4] }), null);
checkValidationCases((arr) => standalone.window.QuietWave2Backing.syncV26(null, { seriesA: arr, seriesB: [0] }));
"""
        self._run_node(node_driver, {"lifecycleJs": lifecycle_js, "wave2Js": wave2_js})

    def test_quiet_inspect_post_destroy_reactivation(self) -> None:
        lifecycle_js = (REPO_ROOT / "src" / "js" / "quiet-evidence-lifecycle.js").read_text(encoding="utf-8")
        inspect_js = (REPO_ROOT / "src" / "js" / "quiet-inspect.js").read_text(encoding="utf-8")

        node_driver = """
const ctx = createSandbox(true);
vm.runInContext(payload.lifecycleJs, ctx);
vm.runInContext(payload.inspectJs, ctx);

const bootSig = docListeners.find((l) => l.t === 'keydown').signal;
assert.equal(bootSig.aborted, false);
ctx.window.QuietEvidence.destroy();
assert.equal(bootSig.aborted, true);
assert.equal(ctx.window.QuietInspect.isActive(), false);

assert.equal(ctx.window.QuietInspect.setActive(true), true);
assert.equal(ctx.window.QuietInspect.isActive(), true);
const pill = ctx.document.body.querySelector('.va-xray-pill');
assert.ok(pill, 'expected .va-xray-pill after reactivation');
const pillClick = pill._listeners.find((l) => l.t === 'click');
assert.ok(pillClick && pillClick.signal && !pillClick.signal.aborted);
pill.dispatch('click', {});
assert.equal(ctx.window.QuietInspect.isActive(), false);

assert.equal(ctx.window.QuietInspect.setActive(true), true);
const liveKey = docListeners.filter((l) => l.t === 'keydown' && (!l.signal || !l.signal.aborted));
assert.equal(liveKey.length, 1);
assert.notEqual(liveKey[0].signal, bootSig);
docListeners.forEach((l) => { if (l.t === 'keydown' && (!l.signal || !l.signal.aborted)) l.fn({ key: 'Escape', preventDefault() {} }); });
assert.equal(ctx.window.QuietInspect.isActive(), false);
"""
        self._run_node(node_driver, {"lifecycleJs": lifecycle_js, "inspectJs": inspect_js})


if __name__ == "__main__":
    unittest.main()
