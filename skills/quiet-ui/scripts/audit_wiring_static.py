# SPDX-License-Identifier: Apache-2.0
"""WF-11 Pass 1 (Static Handlers & Stubs) and Pass 2 (Schema & Receipt Contract) Validator."""

from __future__ import annotations

import json, re, sys
from html.parser import HTMLParser
from pathlib import Path
from typing import Any

_SCRIPT_DIR = str(Path(__file__).resolve().parent)
if _SCRIPT_DIR not in sys.path:
    sys.path.insert(0, _SCRIPT_DIR)

from audit_security_guards import sanitize_finding_text  # noqa: E402
from audit_static_rules import SKIP_DIRS, find_closing_delim, resolve_asset_detail  # noqa: E402

_VOID = frozenset("area base br col embed hr img input link meta param source track wbr".split())
_EVS, _JS_T = ("onclick", "onchange", "oninput", "onsubmit"), frozenset({"", "text/javascript", "application/javascript", "module"})
_BARS, _ST_TAGS = frozenset({"va-toolbar-joined", "va-card-actions", "va-action-bar"}), frozenset({"figure", "section", "article", "form"})
_ST_CLS = frozenset({"va-pane", "va-card", "w2-card", "qe-figure", "va-figure-card", "va-qe-card", "qe-bench-card"})
_TOP_CLS = frozenset({"va-shell-topbar", "va-topbar", "v9-topbar", "qe-topbar", "oaw-topbar", "va-studio-bar"})
_SH_TOP = frozenset({"va-studio-bar", "qe-topbar", "oaw-topbar", "va-demo-site-strip"})
_PICK_AT = frozenset("data-sheet-theme data-theme data-medium data-format-preset data-density data-density-stop data-density-mode".split())
_VIS_DA = frozenset({"data-variant", "data-state", "data-active", "data-pressed", "data-open", "data-testid"})
_REC_FIELDS = ("producer", "schema", "wired_inputs", "freshness_count")
_XRAY_CLS = frozenset({"va-xray-pill", "va-xray-close", "va-xray-copy", "va-xray-root", "va-xray-popover"})
_SHAPES = {"path": ("d",), "polyline": ("points",), "polygon": ("points",), "circle": ("cx", "cy"), "ellipse": ("cx", "cy"), "rect": ("x", "y", "width", "height"), "line": ("x1", "x2", "y1", "y2")}
_STUB_RE = re.compile(r"\b(?:TODO|TBD|Coming\s+soon|Pending\s+implementation|Lorem\s+ipsum)\b", re.I)
_UNIT_RE = re.compile(r"(?:\([^)]*[A-Za-z%°µμΩ$0-9][^)]*\)|\[[^\]]*[A-Za-z%°µμΩ$0-9][^\]]*\]|/\s*[A-Za-z%°µμΩ$]+)")
_AX_RE = re.compile(r"^(?:(?:x|y|y1|y2|z)\s*[:\-]?\s*)?(?:value|score|metric|measurement|reading)s?$", re.I)
_FLT_AT_RE, _FLT_PH_RE, _PICK_HINT_RE = re.compile(r"^data-(?:[a-z0-9_-]+-)?filter$"), re.compile(r"\bfilter\b", re.I), re.compile(r"\b(?:theme|medium|format|density|locale)\b", re.I)
_STR_CMT_RE = re.compile(r"'(?:\\.|[^'\\])*'|\"(?:\\.|[^\"\\])*\"|`(?:\\.|[^`\\])*`|//[^\n]*|/\*[\s\S]*?\*/")
_BUILTINS = frozenset("if for while switch catch function return typeof void delete new throw await alert confirm prompt Number String Boolean Array Object Math Date JSON RegExp parseInt parseFloat isNaN isFinite encodeURIComponent decodeURIComponent setTimeout clearTimeout setInterval clearInterval requestAnimationFrame cancelAnimationFrame fetch URL FormData CustomEvent Event console eval Function".split())
_RT_RE = re.compile(r"\b(?:QuietCardExport\s*\.|QuietWave2Backing\b|QuietWave2Runtime\b|QuietWave2Svg\b|QuietV11Solver\b|QuietSvgLayout\b)")
_MUT_RE = re.compile(r"(?:createElementNS\s*\(\s*['\"][^'\"]{0,80}/2000/svg['\"]|(?:\.setAttribute|setAttrs)\s*\([^;{}]*(?:['\"](?:d|points|cx|cy|r|x|y|x1|y1|x2|y2|width|height|transform|viewBox)['\"]|\{\s*(?:d|points|cx|cy|x1|y1)\s*:)|(?:querySelector(?:All)?|getElementById)\s*\([^)]*(?:path|polyline|circle|rect|line|polygon|svg)[^)]*\)[\s\S]{0,120}(?:setAttribute|innerHTML|replaceChildren|appendChild|removeChild))")


def _mask_js(js: str) -> tuple[str, str]:
    """Return (no_comments, masked_strings_and_comments) keeping exact offsets."""
    nc = _STR_CMT_RE.sub(lambda m: ("".join("\n" if c == "\n" else " " for c in m.group(0)) if m.group(0).startswith(("//", "/*")) else m.group(0)), js)
    mk = _STR_CMT_RE.sub(lambda m: ("".join("\n" if c == "\n" else " " for c in m.group(0)) if m.group(0).startswith(("//", "/*")) else (f"{m.group(0)[0]}{''.join(chr(10) if c == chr(10) else ' ' for c in m.group(0)[1:-1])}{m.group(0)[-1]}" if len(m.group(0)) >= 2 else m.group(0))), js)
    return nc, mk


def _is_noop_js(no_cmt: str) -> bool:
    """Return True when JS body is empty or only return/void/console.*."""
    if not (body := re.sub(r"^\s*\{|\}\s*$", "", no_cmt.strip()).strip()): return True
    s = re.sub(r"\bconsole\.(?:log|debug|info|warn|error)\s*\([^;{}]*\)|\bvoid\s*\([^;{}]*\)|\bvoid\s+0\b|\b(?:return|debugger|false|true|null|undefined|0)\b", "", body)
    return not re.sub(r"[;\s(){},]+", "", s)


def _extract_cb(nc: str, mk: str) -> str | None:
    """Extract callback function or arrow body from exact JS argument slice."""
    m = re.match(r"\s*(?:async\s+)?(?:function\b[^(]*\(|(\()|([A-Za-z_$][\w$]*)\s*=>)", mk)
    if not m: return None
    is_fn, i = "function" in m.group(0), m.end() - (1 if m.group(1) or "function" in m.group(0) else 0)
    if is_fn or m.group(1):
        if (pe := find_closing_delim(mk, i, "(", ")")) <= 0: return None
        arr = pe if is_fn else (pe + ma.end() if (ma := re.match(r"\s*=>", mk[pe:])) else -1)
    else: arr = i
    if arr < 0: return None
    while arr < len(mk) and mk[arr].isspace(): arr += 1
    if arr < len(mk) and mk[arr] == "{":
        be = find_closing_delim(mk, arr, "{", "}")
        return nc[arr:be] if be > arr else None
    return None if is_fn else nc[arr:].strip()


def _audit_js_wiring(js: str, source: str, errs: list[str], base_line: int = 1) -> set[str]:
    """Collect defined JS function symbols and flag empty addEventListener/on* callbacks."""
    nc, mk = _mask_js(js)
    defined = {g for pat in (r"(?:^|[^\w$.])(?:async\s+)?function\s*\*?\s*([A-Za-z_$][\w$]*)\s*\(|\b(?:const|let|var)\s+([A-Za-z_$][\w$]*)\s*=", r"\b(?:window|globalThis|self)\s*\.\s*([A-Za-z_$][\w$]*)\s*=|(?:^|[;\n{])\s*([A-Za-z_$][\w$]*)\s*=\s*(?:async\s+)?(?:function\b|\([^)]*\)\s*=>|[A-Za-z_$][\w$]*\s*=>)") for m in re.finditer(pat, mk) for g in m.groups() if g}
    for m in re.finditer(r"\.\s*addEventListener\s*\(", mk):
        if (pe := find_closing_delim(mk, m.end() - 1, "(", ")")) <= m.end(): continue
        sub_mk, sub_nc, depth, commas = mk[m.end() : pe - 1], nc[m.end() : pe - 1], 0, []
        for idx, ch in enumerate(sub_mk):
            if ch in "([{": depth += 1
            elif ch in ")]}" and depth > 0: depth -= 1
            elif ch == "," and depth == 0: commas.append(idx)
        if commas:
            end_cb = commas[1] if len(commas) > 1 else len(sub_mk)
            if (cb := _extract_cb(sub_nc[commas[0] + 1 : end_cb], sub_mk[commas[0] + 1 : end_cb])) is not None and _is_noop_js(cb):
                errs.append(f"[DEAD_CONTROL_HANDLER] {source}:{base_line + js[:m.start()].count(chr(10))}: empty/no-op addEventListener callback")
    for m in re.finditer(r"\.\s*(on(?:click|change|input|submit))\s*=", mk, re.I):
        seg = end_s if (end_s := mk.find(";", m.end())) > m.end() else min(len(mk), m.end() + 200)
        if (cb := _extract_cb(nc[m.end() : seg], mk[m.end() : seg])) is not None and _is_noop_js(cb):
            errs.append(f"[DEAD_CONTROL_HANDLER] {source}:{base_line + js[:m.start()].count(chr(10))}: empty/no-op {m.group(1)} handler")
    return defined


class _WiringDOMParser(HTMLParser):
    """Single-pass HTML parser collecting WF-11 Pass 1 and Pass 2 contract facts."""

    def __init__(self, source: str, allow_showcase_chrome: bool = False) -> None:
        super().__init__(convert_charrefs=True)
        self.source, self.allow_showcase_chrome = source, allow_showcase_chrome
        self.errs, self.stack = [], []
        self._uid, self._sc_mode, self._sc_line, self._sc_schema, self._sc_buf = 0, None, 0, "", []
        self.linked_js, self.inline_js, self.inline_schemas, self.inline_handlers = [], [], [], []
        self.action_bars, self.stateful, self.forms, self.field_paths = {}, {}, [], []
        self.output_names, self.payload_keys, self.receipt_globals, self.form_attrs = set(), set(), set(), set()

    def _in_code(self) -> bool: return any(n["tag"] in {"pre", "code", "script", "style", "template"} for n in self.stack)
    def _in_xray(self, cls: set[str]) -> bool: return bool(cls & _XRAY_CLS) or any(bool(n["cls"] & {"va-xray-root", "va-xray-popover"}) for n in self.stack)
    def _is_hidden(self, ad: dict[str, str]) -> bool: return "hidden" in ad and ad["hidden"].lower() != "until-found"
    def _any_hidden(self) -> bool: return any(self._is_hidden(n["attrs"]) or n["tag"] == "template" for n in self.stack)
    def _top(self, key: str) -> Any: return next((n[key] for n in reversed(self.stack) if key in n), None)

    def _action_sig(self, ad: dict[str, str]) -> tuple[tuple[str, str], ...]:
        pairs = [(k, " ".join(ad[k].split())) for k in ("onclick", "formaction", "aria-controls", "name", "value") if ad.get(k)]
        if ad.get("type") and ad["type"].lower() != "button": pairs.append(("type", ad["type"].lower()))
        return tuple(pairs + [(k, " ".join(v.split())) for k, v in sorted(ad.items()) if k.startswith("data-") and k not in _VIS_DA])

    def _in_global_topbar(self) -> bool:
        in_bar = False
        for n in self.stack:
            cls = n["cls"]
            if cls & _TOP_CLS: in_bar = not (self.allow_showcase_chrome and bool(cls & _SH_TOP))
            elif (cls & {"va-workbench-panes", "va-pane", "va-card", "qe-figure", "va-figure-card", "va-qe-card"}) or n["tag"] in {"main", "dialog"}: in_bar = False
            elif n["tag"] == "header": in_bar = True
        return in_bar

    def _allowed_shell_ctrl(self, ad: dict[str, str], cls: set[str]) -> bool:
        eid = ad.get("id", "")
        if eid == "va-view-select" or eid.startswith(("bench-", "oaw-")) or any(k in ad for k in _PICK_AT): return True
        return bool(_PICK_HINT_RE.search(f"{eid} {ad.get('name', '')} {ad.get('aria-label', '')} {' '.join(sorted(cls))}")) and not any(_FLT_AT_RE.match(k) for k in ad)

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.handle_starttag(tag, attrs)
        if tag.lower() not in _VOID: self.handle_endtag(tag)

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        t, line = tag.lower(), self.getpos()[0]
        ad = {k.lower(): (v or "") for k, v in attrs}; cls = set(ad.get("class", "").lower().split())
        if t == "script":
            st = ad.get("type", "").strip().lower(); self._sc_line, self._sc_buf = line, []
            if st == "application/schema+json": self._sc_mode, self._sc_schema = "schema", ad.get("data-schema", "").strip()
            elif st == "application/json" and "qe-export-payload" in cls: self._sc_mode = "export"
            elif st in _JS_T:
                if ad.get("src"): self.linked_js.append(ad["src"])
                self._sc_mode = "js" if not ad.get("src") else "skip"
            else: self._sc_mode = "skip"
            return
        if self._sc_mode is not None: return
        self._uid += 1; in_code = self._in_code() or t in {"pre", "code", "style", "template"}
        node: dict[str, Any] = {"uid": self._uid, "tag": t, "line": line, "attrs": ad, "cls": cls, "cap": None, "is_pane": "va-pane" in cls and not in_code, "primary_btns": 0, "in_svg_text": False, "svg_active": False, "svg_shape": False}
        if not in_code: self._start_el(t, line, ad, cls, node)
        if t not in _VOID: self.stack.append(node)

    def _start_el(self, t: str, line: int, ad: dict[str, str], cls: set[str], node: dict[str, Any]) -> None:
        uid, in_xray = node["uid"], self._in_xray(cls)
        if t in {"button", "select", "input", "form"} and not in_xray: self.inline_handlers.extend((line, t, ev, ad[ev]) for ev in _EVS if ev in ad)
        if not in_xray and ((cls & _BARS) or ad.get("role", "").lower() == "toolbar"): self.action_bars[uid] = []
        if not in_xray and ("data-wf11-interactive" in ad or t in _ST_TAGS or (cls & _ST_CLS)):
            self.stateful[uid] = {"line": line, "tag": t, "explicit": "data-wf11-interactive" in ad, "controls": 0, "svgs": []}
        if t == "form" and not in_xray:
            sch, prod = ad.get("data-schema", "").strip(), ad.get("data-producer", "").strip()
            node["form"] = {"line": line, "schema_form": "va-schema-form" in cls, "schema": sch, "producer": prod}
            if sch: self.form_attrs.add("schema")
            if prod: self.form_attrs.add("producer")
        in_top = self._in_global_topbar()
        if not in_xray and (t in {"input", "select", "button"} or ad.get("role", "").lower() in {"searchbox", "combobox"}) and in_top and not self._allowed_shell_ctrl(ad, cls):
            if any(_FLT_AT_RE.match(k) for k in ad) or _FLT_PH_RE.search(ad.get("placeholder", "")):
                self.errs.append(f"[UNSCOPED_CONTROL_FILTER] {self.source}:{line}: global topbar holds unscoped filter <{t}>")
        if not in_xray and (t == "select" or (t == "input" and ad.get("type", "").lower() == "range")) and not in_top and not self._allowed_shell_ctrl(ad, cls):
            for n in self.stack:
                if n["uid"] in self.stateful: self.stateful[n["uid"]]["controls"] += 1
        if not in_xray and not self._any_hidden() and not self._is_hidden(ad) and (t in {"button", "a", "input"} or ad.get("role", "").lower() == "button") and ("va-btn-primary" in cls or ad.get("data-variant", "").lower() == "primary"):
            if (pn := next((n for n in reversed(self.stack) if n.get("is_pane")), None)) is not None: pn["primary_btns"] += 1
        if not in_xray and (t in {"option", "button"} or "va-pill" in cls or ad.get("role", "").lower() == "button" or "data-receipt-field" in ad): node["cap"] = []
        if not in_xray and (fp := ad.get("data-field-path", "").strip()):
            fm = self._top("form"); self.field_paths.append((line, fp, fm["schema"] if fm else None, t))
        if not in_xray and t == "output" and ad.get("name", "").strip(): self.output_names.add(ad["name"].strip())
        if not in_xray and (cls & {"qe-figure", "va-figure-card", "va-qe-card"}):
            node["fig"] = {"line": line, "id": ad.get("id") or ad.get("data-qe-card") or "figure", "backing_ui": (ad.get("data-backing-ui") or "").strip().lower(), "backing_kind": (ad.get("data-backing-kind") or "").strip().lower(), "has_view": False, "has_actions": False, "has_json_tab": False, "has_tbl": False, "has_json": False, "has_receipt": False, "receipt": {}, "tbl_panel_rows": 0, "fallback_rows": 0, "tbody_tr": 0, "payload": None, "truncated": ad.get("data-qe-truncated") if "data-qe-truncated" in ad else None}
        if (fig := self._top("fig")) is not None:
            if "data-qe-view" in ad:
                fig["has_view"] = True
                if (ad.get("data-qe-view") or "").strip().lower() == "json": fig["has_json_tab"] = True
            if "data-qe-truncated" in ad and fig["truncated"] is None: fig["truncated"] = ad["data-qe-truncated"]
            for ck, fk in (("va-card-actions", "has_actions"), ("va-card-table-panel", "has_tbl"), ("va-card-json-panel", "has_json"), ("va-connection-receipt", "has_receipt")):
                if ck in cls: fig[fk] = True
            if t == "tr":
                sec, in_tbl = None, False
                for n in reversed(self.stack):
                    if "fig" in n: break
                    if sec is None and n["tag"] in {"tbody", "thead", "tfoot", "table"}: sec = n["tag"]
                    if "va-card-table-panel" in n["cls"]: in_tbl = True
                if sec == "tbody": fig["tbl_panel_rows" if in_tbl else "fallback_rows"] += 1
        if t == "svg":
            vb = [float(x) for x in re.findall(r"[-0-9.]+", ad.get("viewbox", ""))]
            small = len(vb) == 4 and vb[2] <= 28 and vb[3] <= 28
            node["svg_active"] = ad.get("aria-hidden", "").lower() != "true" and not small and (fig is not None or any(n["tag"] == "figure" for n in self.stack) or ad.get("role", "").lower() == "img")
        elif (svg_n := next((n for n in reversed(self.stack) if n["tag"] == "svg"), None)) is not None:
            if t == "defs": svg_n["in_defs"] = True
            elif svg_n.get("svg_active") and not svg_n.get("in_defs"):
                if t in _SHAPES and any(ad.get(a, "").strip() for a in _SHAPES[t]): svg_n["svg_shape"] = True
                elif t == "text": node["cap"], node["in_svg_text"] = [], True

    def handle_endtag(self, tag: str) -> None:
        t = tag.lower()
        if t == "script" and self._sc_mode is not None:
            raw = "".join(self._sc_buf)
            if self._sc_mode == "js" and raw.strip(): self.inline_js.append((self._sc_line, raw))
            elif self._sc_mode == "schema" and raw.strip(): self.inline_schemas.append((self._sc_line, self._sc_schema, raw))
            elif self._sc_mode == "export" and (fig := self._top("fig")) is not None: fig["payload"] = raw
            self._sc_mode, self._sc_buf = None, []; return
        if self._sc_mode is not None: return
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i]["tag"] == t:
                closing = self.stack[i:]; del self.stack[i:]
                for node in reversed(closing): self._close_node(node)
                break

    def _close_node(self, node: dict[str, Any]) -> None:
        t, ad, line = node["tag"], node["attrs"], node["line"]
        txt = " ".join("".join(node["cap"] or ()).split()).strip() if node["cap"] is not None else ""
        if node["cap"] is not None:
            if (t in {"option", "button"} or "va-pill" in node["cls"]) and not self._in_code() and (m := _STUB_RE.search(txt)):
                self.errs.append(f"[STUB_PLACEHOLDER_OPTION] {self.source}:{line}: <{t}> contains placeholder '{sanitize_finding_text(m.group(0))}'")
            if (t == "button" or ad.get("role", "").lower() == "button") and not self._any_hidden() and not self._is_hidden(ad):
                lbl = (txt or ad.get("aria-label", "") or ad.get("title", "")).strip().lower()
                if lbl and (bar_uid := next((n["uid"] for n in reversed(self.stack) if n["uid"] in self.action_bars), None)) is not None:
                    self.action_bars[bar_uid].append((line, lbl, self._action_sig(ad)))
            if (rf := ad.get("data-receipt-field", "").strip()):
                self.receipt_globals.add(rf)
                if (fig := self._top("fig")) is not None: fig["receipt"][rf] = txt
            if node["in_svg_text"] and txt and not _UNIT_RE.search(txt) and _AX_RE.match(re.sub(r"[→↑↓←:]+$", "", txt).strip()):
                self.errs.append(f"[UNITLESS_GENERIC_AXIS] {self.source}:{line}: SVG axis label '{sanitize_finding_text(txt)}' lacks physical units")
        if node["uid"] in self.action_bars:
            seen_b: set[tuple[str, tuple[tuple[str, str], ...]]] = set()
            for bl, lbl, sig in self.action_bars[node["uid"]]:
                if (lbl, sig) in seen_b: self.errs.append(f"[PLACEBO_DUPLICATE_CONTROL] {self.source}:{bl}: duplicate button '{sanitize_finding_text(lbl)}' in action bar")
                seen_b.add((lbl, sig))
        if node["is_pane"] and node["primary_btns"] > 1:
            self.errs.append(f"[MULTI_PRIMARY_BUTTON_PANE] {self.source}:{line}: .va-pane has {node['primary_btns']} (>1) primary buttons")
        if t == "svg" and node.get("svg_active") and node.get("svg_shape") and not any("qe-figure" in n["cls"] and "data-wf11-interactive" not in n["attrs"] for n in self.stack):
            for n in reversed(self.stack):
                if n["uid"] in self.stateful: self.stateful[n["uid"]]["svgs"].append((line, ad.get("id", "")))
        if "fig" in node:
            fig = node["fig"]
            fig["tbody_tr"] = fig["tbl_panel_rows"] if fig["has_tbl"] else fig["fallback_rows"]
            if fig["backing_ui"] in {"none", "table", "tabs", "export"} or fig["has_view"] or fig["has_receipt"] or fig["has_tbl"] or fig["has_json"] or fig["payload"] is not None:
                self._validate_figure(fig)
        if "form" in node: self.forms.append(node["form"])

    def _parse_fig_payload(self, fig: dict[str, Any], *, require_rows: bool) -> dict[str, Any] | None:
        try: payload = json.loads(fig["payload"] or "")
        except ValueError: payload = None
        if not isinstance(payload, dict) or (require_rows and not isinstance(payload.get("rows"), list)):
            msg = "missing/invalid .qe-export-payload rows" if require_rows else "invalid .qe-export-payload JSON"
            self.errs.append(f"[PLOT_TABLE_JSON_MISMATCH] {self.source}:{fig['line']}: card '{sanitize_finding_text(fig['id'])}' {msg}"); return None
        self._collect_payload_keys(payload)
        return payload

    def _validate_figure(self, fig: dict[str, Any]) -> None:
        fid, ln, bui = sanitize_finding_text(fig["id"]), fig["line"], fig["backing_ui"]
        raw_t = str(fig["truncated"]).strip() if fig["truncated"] is not None else None
        cap = int(raw_t) if (raw_t and raw_t.isdigit()) else None
        if bui in {"none", "export"} or (bui == "" and not any((fig["has_view"], fig["has_actions"], fig["has_receipt"], fig["has_tbl"], fig["has_json"]))):
            if (bui == "none" and any((fig["has_view"], fig["has_actions"], fig["has_tbl"], fig["has_json"], fig["has_receipt"]))) or (bui == "export" and any((fig["has_view"], fig["has_tbl"], fig["has_json"], fig["has_receipt"]))):
                self.errs.append(f"[ANTI_RETROFIT_CHROME_LEAK] {self.source}:{ln}: card '{fid}' has backing-ui='{sanitize_finding_text(bui)}' with unexpected tab/action/table/json/receipt chrome")
            if fig["payload"] is None or (payload := self._parse_fig_payload(fig, require_rows=False)) is None: return
            sc = (payload.get("receipt") or {}).get("sample_count") if isinstance(payload.get("receipt"), dict) else None
            if isinstance(payload.get("rows"), list) and not isinstance(sc, bool) and isinstance(sc, (int, float)) and sc >= 0 and raw_t is None and int(sc) != len(payload["rows"]):
                self.errs.append(f"[PLOT_TABLE_JSON_MISMATCH] {self.source}:{ln}: card '{fid}' rows={len(payload['rows'])}, sample_count={int(sc)}")
            return
        if bui == "table":
            if fig["has_json"] or fig["has_json_tab"] or fig["has_receipt"]:
                self.errs.append(f"[ANTI_RETROFIT_CHROME_LEAK] {self.source}:{ln}: card '{fid}' has backing-ui='table' with json/receipt chrome")
            if fig["payload"] is None or (payload := self._parse_fig_payload(fig, require_rows=True)) is None: return
            rows_n = len(payload["rows"])
            sc = (payload.get("receipt") or {}).get("sample_count") if isinstance(payload.get("receipt"), dict) else None
            sc_has = not isinstance(sc, bool) and isinstance(sc, (int, float)) and sc >= 0
            if rows_n > 0 and not fig["has_tbl"]:
                self.errs.append(f"[PLOT_TABLE_JSON_MISMATCH] {self.source}:{ln}: card '{fid}' backing-ui='table' missing .va-card-table-panel for {rows_n} rows")
            tbl_ok = (not fig["has_tbl"]) or (fig["tbody_tr"] == rows_n if raw_t is None else (fig["tbody_tr"] == min(rows_n, cap) if cap is not None else 0 <= fig["tbody_tr"] <= rows_n))
            sc_ok = (not sc_has) or int(sc) == rows_n or (raw_t is not None and (rows_n == min(int(sc), cap) if cap is not None else 0 < rows_n <= int(sc)))
            if not (tbl_ok and sc_ok):
                self.errs.append(f"[PLOT_TABLE_JSON_MISMATCH] {self.source}:{ln}: card '{fid}' rows={rows_n}, sample_count={int(sc) if sc_has else 'none'}, tbody_tr={fig['tbody_tr']}")
            return
        missing_r = [f for f in _REC_FIELDS if not fig["receipt"].get(f)]
        if not (fig["has_tbl"] and fig["has_json"] and fig["has_receipt"]) or missing_r:
            self.errs.append(f"[INCOMPLETE_CONNECTION_RECEIPT] {self.source}:{ln}: card '{fid}' missing 3-stop table/json/receipt or fields ({', '.join(missing_r) or 'panel'})")
        if (payload := self._parse_fig_payload(fig, require_rows=True)) is None: return
        rows_n = len(payload["rows"])
        sc = (payload.get("receipt") or {}).get("sample_count") if isinstance(payload.get("receipt"), dict) else None
        if isinstance(sc, bool) or not isinstance(sc, (int, float)) or sc < 0:
            self.errs.append(f"[PLOT_TABLE_JSON_MISMATCH] {self.source}:{ln}: card '{fid}' receipt.sample_count missing"); return
        sci, tbl_ok = int(sc), not (fig["has_tbl"] or fig["tbody_tr"] > 0) or fig["tbody_tr"] == rows_n
        sc_ok = sci == rows_n or (raw_t is not None and (rows_n == min(sci, cap) if cap is not None else 0 < rows_n <= sci))
        if not (sc_ok and tbl_ok):
            self.errs.append(f"[PLOT_TABLE_JSON_MISMATCH] {self.source}:{ln}: card '{fid}' rows={rows_n}, sample_count={sci}, tbody_tr={fig['tbody_tr']}")

    def _collect_payload_keys(self, obj: dict[str, Any], prefix: str = "") -> None:
        for k, v in obj.items():
            path = f"{prefix}.{k}" if prefix else str(k); self.payload_keys.update((path, str(k)))
            if isinstance(v, dict): self._collect_payload_keys(v, path)
        for h in obj.get("headers") or ():
            if isinstance(h, str) and h.strip(): self.payload_keys.add(h.strip())

    def handle_data(self, data: str) -> None:
        if self._sc_mode is not None: self._sc_buf.append(data)
        elif not self._in_code():
            for n in reversed(self.stack):
                if n["cap"] is not None:
                    n["cap"].append(data)
                    if not n["in_svg_text"]: break


def _resolve_node(node: Any, defs: dict[str, Any], seen: set[str] | None = None) -> dict[str, Any]:
    """Resolve JSON Schema $ref pointers safely with cycle protection."""
    if not isinstance(node, dict): return {}
    ref = node.get("$ref")
    if isinstance(ref, str) and ref.startswith("#/") and ref not in (seen or set()):
        cur: Any = defs
        for part in ref[2:].split("/"): cur = cur.get(part) if isinstance(cur, dict) else None
        if isinstance(cur, dict): return _resolve_node(cur, defs, (seen or set()) | {ref})
    return node


def _schema_has_path(schema: dict[str, Any], path: str, defs: dict[str, Any]) -> bool:
    """Return True if dotted path resolves inside schema properties."""
    nodes = [schema]
    for part in (p for p in path.split(".") if p):
        nxt: list[dict[str, Any]] = []
        for nd in nodes:
            res = _resolve_node(nd, defs)
            for br in (b for b in [res] + [_resolve_node(x, defs) for c in ("allOf", "anyOf", "oneOf") for x in (res.get(c) or ())] if b and b.get("type") != "null"):
                if br.get("type") == "array" and isinstance(br.get("items"), dict):
                    it = _resolve_node(br["items"], defs)
                    if part.isdigit() or part == "[]": nxt.append(it); continue
                    if isinstance(it.get("properties"), dict) and part in it["properties"]: nxt.append(it["properties"][part])
                if isinstance(br.get("properties"), dict) and part in br["properties"]: nxt.append(br["properties"][part])
                elif isinstance(br.get("additionalProperties"), dict): nxt.append(br["additionalProperties"])
        if not nxt: return False
        nodes = nxt
    return True


def _collect_required(schema: dict[str, Any], defs: dict[str, Any], prefix: str = "", seen: set[int] | None = None) -> list[str]:
    """Extract required UI surface keys from x-quiet-surface-fields or schema required lists."""
    res = _resolve_node(schema, defs)
    if isinstance(res.get("x-quiet-surface-fields"), list) and not prefix:
        return [str(x).strip() for x in res["x-quiet-surface-fields"] if str(x).strip()]
    if id(res) in (seen or set()): return []
    seen_ids, props, out = (seen or set()) | {id(res)}, (res.get("properties") if isinstance(res.get("properties"), dict) else {}), []
    for req in res.get("required") or ():
        if not (key := str(req).strip()): continue
        full = f"{prefix}.{key}" if prefix else key
        sub = _resolve_node(props.get(key), defs) if key in props else {}
        out.extend((_collect_required(sub, defs, full, seen_ids) if sub else []) or [full])
    return out


def _index_schemas(doc: dict[str, Any], hint: str | None) -> tuple[dict[str, dict[str, Any]], dict[str, Any]]:
    """Index schemas from JSON Schema, OpenAPI components.schemas, or schema maps."""
    by_id: dict[str, dict[str, Any]] = {}
    def _reg(key: str | None, sch: dict[str, Any]) -> None:
        for cand in (key, sch.get("$id"), sch.get("id"), sch.get("title"), sch.get("x-schema-id")):
            if isinstance(cand, str) and cand.strip(): by_id[cand.strip()] = sch
        sp = (sch.get("properties") or {}).get("schema") if isinstance(sch.get("properties"), dict) else None
        if isinstance(sp, dict) and isinstance(val := sp.get("const") or sp.get("default") or (sp.get("enum") or [None])[0], str) and val.strip(): by_id[val.strip()] = sch
    comps = (doc.get("components") or {}).get("schemas") if isinstance(doc.get("components"), dict) else None
    items = comps.items() if isinstance(comps, dict) else ([(hint or "__default__", doc)] if any(k in doc for k in ("properties", "$defs", "definitions", "required", "x-quiet-surface-fields")) else doc.items())
    for k, v in items:
        if isinstance(v, dict) and (isinstance(comps, dict) or any(sk in v for sk in ("properties", "required", "x-quiet-surface-fields", "$defs", "definitions"))): _reg(str(k), v)
    return by_id or {"__default__": doc}, dict(doc)


def _check_schema_contracts(parser: _WiringDOMParser, schema_path: Path | None, source: str, errs: list[str]) -> None:
    """Validate Pass 2 .va-schema-form metadata, field path drift, and required surface fields."""
    for fm in parser.forms:
        if fm["schema_form"] and (not fm["schema"] or not fm["producer"]):
            errs.append(f"[SCHEMA_FIELD_DRIFT] {source}:{fm['line']}: form.va-schema-form omits data-schema or data-producer")
    reg, defs, inline_entries = {}, {}, []
    if schema_path is not None and not schema_path.is_file():
        errs.append(f"[SCHEMA_FIELD_DRIFT] {source}: schema file not found '{schema_path}'"); return
    srcs = ([("", schema_path.stem, schema_path.read_text(encoding="utf-8"))] if schema_path else []) + [(f":{ln}", s_attr or f"inline@{ln}", raw) for ln, s_attr, raw in parser.inline_schemas]
    for tag, hint, raw in srcs:
        try: doc = json.loads(raw)
        except ValueError as exc: errs.append(f"[SCHEMA_FIELD_DRIFT] {source}{tag}: invalid schema JSON ({exc})"); continue
        if isinstance(doc, dict):
            r, d = _index_schemas(doc, hint); reg.update(r); defs.update(d)
            if tag: inline_entries.extend(r.items())
    if not reg: return
    uniq = {id(v): v for v in reg.values()}
    default_sch = next(iter(uniq.values())) if len(uniq) == 1 else None
    for ln, fp, f_sch, tag in parser.field_paths:
        if f_sch is None and tag != "output": continue
        if (sch := reg.get(f_sch or "") or default_sch) is not None and not _schema_has_path(sch, fp, defs):
            errs.append(f"[SCHEMA_FIELD_DRIFT] {source}:{ln}: data-field-path '{sanitize_finding_text(fp)}' absent from schema '{sanitize_finding_text(f_sch or 'default')}'")
    surfaced = {fp for _, fp, _, _ in parser.field_paths} | parser.output_names | parser.payload_keys | parser.form_attrs | parser.receipt_globals
    for fp in list(surfaced): surfaced.update(".".join(fp.split(".")[:i]) for i in range(1, len(fp.split("."))))
    checks = {id(v): (k, v) for k, v in inline_entries}
    for fm in parser.forms:
        if (sch := reg.get(fm["schema"]) or default_sch) is not None: checks[id(sch)] = (fm["schema"] or "default", sch)
    if not checks and default_sch is not None and (parser.field_paths or parser.payload_keys): checks[id(default_sch)] = ("default", default_sch)
    for sname, sch in checks.values():
        for req in _collect_required(sch, defs):
            if req not in surfaced and not any(s.startswith(req + ".") for s in surfaced):
                errs.append(f"[SCHEMA_REQUIRED_FIELD_DROPPED] {source}: required schema surface field '{sanitize_finding_text(req)}' ({sanitize_finding_text(sname)}) absent in DOM/payload")


def audit_wiring_html(html_text: str, source: str, *, base_dir: Path | None = None, web_root: Path | None = None, mount_prefixes: dict[str, Path] | None = None, schema_path: Path | None = None, allow_showcase_chrome: bool = False) -> list[str]:
    """Run WF-11 Pass 1 and Pass 2 wiring checks on a single HTML document and its local JS."""
    parser = _WiringDOMParser(source, allow_showcase_chrome=allow_showcase_chrome); parser.feed(html_text); parser.close()
    defined_fns, app_js, seen_js = set(), [], set()
    for ln, body in parser.inline_js:
        defined_fns.update(_audit_js_wiring(body, f"{source}:{ln} <script>", parser.errs, base_line=ln))
        if not any(m in body for m in ("/* Quiet Evidence Bundle", "window.QuietCardExport =", "Developer Backing Inspector (X-Ray)")): app_js.append(body)
    for src in parser.linked_js:
        js_p, _pfx, missing = resolve_asset_detail(src, base_dir=base_dir, web_root=web_root, mount_prefixes=mount_prefixes)
        if missing or js_p is None or js_p in seen_js: continue
        seen_js.add(js_p); jtxt = js_p.read_text(encoding="utf-8", errors="ignore"); defined_fns.update(_audit_js_wiring(jtxt, str(js_p), parser.errs))
        if not (js_p.name.endswith(".min.js") or js_p.name.startswith("quiet-evidence-bundle")): app_js.append(jtxt)
    for ln, _tag, ev, raw in parser.inline_handlers:
        no_cmt, masked = _mask_js(raw)
        if _is_noop_js(no_cmt): parser.errs.append(f"[DEAD_CONTROL_HANDLER] {source}:{ln}: no-op inline {ev} handler"); continue
        for fn in re.findall(r"(?<![.\w$])([A-Za-z_$][\w$]*)\s*\(", masked) + re.findall(r"\b(?:window|globalThis|self)\s*\.\s*([A-Za-z_$][\w$]*)\s*\(", masked):
            if fn not in _BUILTINS and fn not in defined_fns: parser.errs.append(f"[DEAD_CONTROL_HANDLER] {source}:{ln}: {ev} calls undefined JS function '{fn}()'")
    app_no_cmt, _ = _mask_js("\n".join(app_js))
    if not (_RT_RE.search(app_no_cmt) or _MUT_RE.search(app_no_cmt)):
        for sc in parser.stateful.values():
            if sc["svgs"] and (sc["explicit"] or sc["controls"] > 0):
                parser.errs.append(f"[HARDCODED_INTERACTIVE_SVG] {source}:{sc['svgs'][0][0]}: stateful <{sc['tag']}> has static SVG without Quiet runtime or DOM mutation")
    _check_schema_contracts(parser, schema_path, source, parser.errs)
    return list(dict.fromkeys(parser.errs))


def audit_wiring_static(targets: list[Path], schema_path: Path | None = None, allow_showcase_chrome: bool = False, *, mount_prefixes: dict[str, Path] | None = None) -> list[str]:
    """Run WF-11 Pass 1 and Pass 2 static checks over HTML/JS file or directory targets."""
    raw_t = [Path(targets)] if isinstance(targets, (str, Path)) else [Path(t) for t in targets]
    sch_p, errs = (Path(schema_path).expanduser().resolve() if schema_path is not None else None), []
    for t in raw_t:
        p = t.expanduser().resolve()
        if not p.exists(): errs.append(f"[MISSING_TARGET] {t}: target not found"); continue
        files = [p] if p.is_file() else sorted(f for f in p.rglob("*") if f.is_file() and f.resolve().is_relative_to(p) and not (set(f.parts) & SKIP_DIRS) and f.suffix.lower() in {".html", ".htm"})
        for f in files:
            if f.suffix.lower() in {".html", ".htm"}:
                errs.extend(audit_wiring_html(f.read_text(encoding="utf-8", errors="ignore"), str(f), base_dir=f.parent, web_root=(None if p.is_file() else p), mount_prefixes=mount_prefixes, schema_path=sch_p, allow_showcase_chrome=allow_showcase_chrome))
            elif p.is_file() and f.suffix.lower() == ".js" and not f.name.endswith(".min.js"):
                _audit_js_wiring(f.read_text(encoding="utf-8", errors="ignore"), str(f), errs)
    return list(dict.fromkeys(errs))
