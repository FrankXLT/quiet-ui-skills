# SPDX-License-Identifier: Apache-2.0
"""Diverging % change + $ level matrix compiler and Takeaway Card export/table builder."""

from __future__ import annotations

import html
import json
import math
import re
from typing import Any

from .math_eval import compute_math_ast
from .plot_helpers import build_eq_env
from .tokens_and_scales import esc, finite_float, format_math_unicode

_NUM_CELL_RE = re.compile(r"^[+\-\u2212±$]?\s*\d[\d,]*(?:\.\d+)?(?:\s*(?:%|pp|B|M|k|bps|V|s|ms|kW))?$")


def _diverge_band(val: float | None, hi_thr: float = 5.0) -> str:
    """Map % change value into subtle WCAG-safe diverging band without flagging noise."""
    if val is None:
        return "flat"
    if val >= hi_thr:
        return "pos-hi"
    if val > 0.25:
        return "pos-lo"
    if val <= -hi_thr:
        return "neg-hi"
    if val < -0.25:
        return "neg-lo"
    return "flat"


def _cell_str(val: Any) -> str:
    return "—" if val is None or val == "" else str(val)


def _is_numeric_col(rows: list[list[str]], col_idx: int) -> bool:
    seen = False
    for r in rows:
        if col_idx >= len(r):
            continue
        txt = str(r[col_idx]).strip()
        if not txt or txt == "—":
            continue
        if not _NUM_CELL_RE.match(txt):
            return False
        seen = True
    return seen


def _fmt_matrix_cell(raw: Any, col: dict[str, Any]) -> str:
    role = str(col.get("role") or col.get("data_type") or "").lower()
    if raw is None or raw == "":
        return "—"
    fv = finite_float(raw)
    if fv is None:
        return str(raw)
    dec_raw = col.get("decimals")
    decimals = (1 if role == "rate_pct" else 0) if dec_raw is None else int(dec_raw)
    prefix = str(col.get("prefix") or ("$" if "usd" in role else ""))
    suffix = str(col.get("suffix") or ("%" if role == "rate_pct" else ""))
    if role == "rate_pct" and fv > 0:
        return f"+{fv:,.{decimals}f}{suffix}"
    return f"{prefix}{fv:,.{decimals}f}{suffix}"


def compile_diverging_matrix(spec: dict[str, Any], rigor: str | None = None, medium: str = "m2", theme: str = "white", chrome: str = "bench") -> str:
    """Compile paired diverging % change + unshaded $ level comparison table with scroll cues."""
    meta = spec.get("metadata") or {}
    title = str(meta.get("title") or "Mobility & Distribution Matrix")
    cols = list(spec.get("columns") or [])
    rows = list(spec.get("rows") or [])
    hi_thr = finite_float(spec.get("diverging_threshold"), 5.0) or 5.0
    cohorts = list(spec.get("cohort_definitions") or [])

    parts: list[str] = []
    if cohorts:
        chips = "".join(
            f'<span class="va-cohort-item"><strong>{esc(c.get("label", ""))}</strong> {esc(c.get("range", ""))}</span>'
            for c in cohorts
        )
        parts.append(f'<div class="va-cohort-defs" role="note" aria-label="Cohort range definitions">{chips}</div>')

    hdr_id = esc(f"tbl-{meta.get('id', 'matrix')}")
    parts.append(f'<div class="va-table-region va-table-wrap qe-table-wrap va-diverging-scroll" tabindex="0" role="region" aria-label="{esc(title)}">')
    parts.append('<table class="booktabs qe-table va-diverging-matrix">')
    parts.append(f'<caption id="{hdr_id}" class="qe-table-caption qe-caption-sr">{esc(title)}</caption>')
    parts.append("<thead><tr>")
    for c in cols:
        role = str(c.get("role") or c.get("data_type") or "").lower()
        is_num = role in {"rate_pct", "level_usd", "numeric"} or c.get("alignment") == "right"
        parts.append(f'<th scope="col" class="{"num" if is_num else ""}" data-col-role="{esc(role)}">{esc(c.get("label") or c.get("key") or "")}</th>')
    parts.append("</tr></thead><tbody>")

    for row in rows:
        parts.append("<tr>")
        for idx, c in enumerate(cols):
            key = str(c.get("key") or "")
            role = str(c.get("role") or c.get("data_type") or "").lower()
            raw = row.get(key)
            cell_html = esc(_fmt_matrix_cell(raw, c))
            is_num = role in {"rate_pct", "level_usd", "numeric"} or c.get("alignment") == "right"
            cls_list: list[str] = ["num"] if is_num else []
            div_attr = ""
            if role == "rate_pct":
                cls_list.append("va-cell-diverge")
                div_attr = f' data-diverge="{_diverge_band(finite_float(raw), hi_thr)}"'
            elif role in {"level_usd", "level"}:
                cls_list.append("va-cell-level")
            nowrap = ' data-nowrap="true"' if is_num else ""
            cls_attr = f' class="{" ".join(cls_list)}"' if cls_list else ""
            tag = "th" if idx == 0 else "td"
            scope = ' scope="row"' if idx == 0 else ""
            parts.append(f'<{tag}{scope}{cls_attr}{div_attr}{nowrap} data-label="{esc(c.get("label") or key)}">{cell_html}</{tag}>')
        parts.append("</tr>")
    parts.append("</tbody></table></div>")
    parts.append('<p class="va-scroll-cue" aria-hidden="true">Scroll table horizontally on compact screens — rate columns tinted, dollar levels unshaded.</p>')
    return "\n".join(parts)


def _eval_model_y(model_sr: dict[str, Any], xv: float, legend: list[dict[str, Any]] | None) -> float | None:
    eq = str(model_sr.get("equation") or "").strip()
    if not eq:
        return None
    env = build_eq_env(legend, model_sr)
    for alias in ("x", "tau", "f", "t", "IMEP", "L", "N"):
        env.setdefault(alias, xv)
    env["x"] = xv
    try:
        yv = compute_math_ast(eq.split("=")[-1].strip(), **env)
        return yv if math.isfinite(yv) else None
    except Exception:
        return None


def _fmt_axis_row_id(pt: dict[str, Any], whole_ints: bool) -> str:
    if pt.get("x_label") is not None:
        return _cell_str(pt.get("x_label"))
    xv = finite_float(pt.get("x"))
    if whole_ints and xv is not None:
        return str(int(round(xv)))
    return _cell_str(pt.get("x"))


def _extract_cartesian_table(spec: dict[str, Any], series_list: list[dict[str, Any]]) -> tuple[list[str], list[list[str]]]:
    axes = spec.get("axes") or {}
    x_ax, y_ax = axes.get("x_axis") or {}, axes.get("y_axis") or {}
    x_hdr = format_math_unicode(x_ax.get("quantity_calculus") or x_ax.get("quantity") or "X")
    y_hdr = format_math_unicode(y_ax.get("quantity_calculus") or y_ax.get("quantity") or "Y")
    pts_series = [sr for sr in series_list if (sr.get("data_points") or sr.get("points"))]
    models = [sr for sr in series_list if sr.get("epistemic_type") == "analytical_model" and sr.get("equation")]
    if len(pts_series) == 1:
        sr = pts_series[0]
        pts = list((sr.get("data_points") or sr.get("points") or [])[:200])
        x_vals = [finite_float(p.get("x")) for p in pts]
        whole_ints = bool(x_vals) and all(v is not None and abs(v - round(v)) <= 1e-9 for v in x_vals)
        has_uy = any(pt.get("u_y") is not None for pt in pts)
        model_sr = models[0] if len(models) == 1 else None
        headers = [x_hdr, y_hdr] + (["± u_y"] if has_uy else []) + (["Model"] if model_sr else [])
        rows: list[list[str]] = []
        for pt in pts:
            xv, yv = finite_float(pt.get("x")), finite_float(pt.get("y"))
            row = [_fmt_axis_row_id(pt, whole_ints), _cell_str(pt.get("y"))]
            if has_uy:
                uy = finite_float(pt.get("u_y"))
                row.append(f"±{pt['u_y']}" if uy is not None else "—")
            if model_sr:
                mv = _eval_model_y(model_sr, xv, spec.get("parametric_legend")) if xv is not None else None
                dec = len(str(pt.get("y")).split(".")[1]) if (yv is not None and "." in str(pt.get("y"))) else 2
                row.append(f"{mv:.{dec}f}" if mv is not None else "—")
            rows.append(row)
        return headers, rows

    all_pts = [pt for sr in pts_series for pt in (sr.get("data_points") or sr.get("points") or [])[:200]]
    x_vals = [finite_float(p.get("x")) for p in all_pts]
    whole_ints = bool(x_vals) and all(v is not None and abs(v - round(v)) <= 1e-9 for v in x_vals)
    has_uy = any(pt.get("u_y") is not None for pt in all_pts)
    headers = ["Series", x_hdr, y_hdr] + (["± u_y"] if has_uy else [])
    rows = []
    for sr in pts_series:
        sname = _cell_str(sr.get("label") or sr.get("name") or sr.get("id") or "Series")
        for pt in (sr.get("data_points") or sr.get("points") or [])[:200]:
            row = [sname, _fmt_axis_row_id(pt, whole_ints), _cell_str(pt.get("y"))]
            if has_uy:
                row.append(f"±{pt['u_y']}" if finite_float(pt.get("u_y")) is not None else "—")
            rows.append(row)
    return headers, rows


def extract_table_model(spec: dict[str, Any]) -> tuple[list[str], list[list[str]]]:
    """Extract uniform (headers, rows) strings from any supported plot or table schema."""
    mod_cols = spec.get("columns")
    if isinstance(mod_cols, list) and isinstance(spec.get("rows"), list):
        headers = [str(c.get("label") or c.get("key") or "") for c in mod_cols]
        has_fmt = spec.get("table_kind") == "diverging_matrix" or any(c.get("role") for c in mod_cols)
        rows = [
            [(_fmt_matrix_cell(r.get(str(c.get("key") or "")), c) if has_fmt else _cell_str(r.get(str(c.get("key") or "")))) for c in mod_cols]
            for r in spec["rows"]
        ]
        return headers, rows

    kind = str(spec.get("plot_kind") or "").lower()
    if kind == "us_hex_tile_map":
        raw_st = spec.get("states") or spec.get("items") or []
        unit = str(spec.get("unit") or "%").strip()
        items = [{"abbr": k, **(v if isinstance(v, dict) else {"value": v})} for k, v in raw_st.items()] if isinstance(raw_st, dict) else list(raw_st)
        headers = ["State", "Name", f"Value ({unit})"]
        rows = [[_cell_str(it.get("abbr")), _cell_str(it.get("name") or it.get("abbr")), _cell_str(it.get("value"))] for it in items]
        return headers, rows

    if kind in {"arrow_dumbbell", "dumbbell"}:
        s_lbl, e_lbl = str(spec.get("start_label") or "Start"), str(spec.get("end_label") or "Current")
        items = list(spec.get("items") or spec.get("series_items") or [])
        headers = ["Cohort / State", s_lbl, e_lbl, "Change", "Vintage Note"]
        rows = []
        for it in items:
            sv, ev = finite_float(it.get("start", it.get("min"))), finite_float(it.get("end", it.get("max")))
            delta = f"{ev - sv:+.1f}" if sv is not None and ev is not None else "—"
            rows.append([_cell_str(it.get("label")), _cell_str(sv), _cell_str(ev), delta, _cell_str(it.get("fallback_vintage") or "Current")])
        return headers, rows

    if kind == "paired_subgroup_bars":
        subs = list(spec.get("subgroups") or ["Group A", "Group B"])
        ov = str(spec.get("overall_label") or "Overall")
        headers = ["Category", str(subs[0]), str(subs[1] if len(subs) > 1 else "Group B"), ov]
        rows = [[_cell_str(g.get("label")), _cell_str(g.get("a")), _cell_str(g.get("b")), _cell_str(g.get("overall"))] for g in (spec.get("groups") or spec.get("items") or [])]
        return headers, rows

    if kind == "dual_slopegraph":
        t0, t1 = str(spec.get("start_label") or "Start"), str(spec.get("end_label") or "End")
        lu, ru = str(spec.get("left_unit") or "Count"), str(spec.get("right_unit") or "%")
        headers = ["Group", f"Count ({t0}, {lu})", f"Count ({t1}, {lu})", f"Share ({t0}, {ru})", f"Share ({t1}, {ru})"]
        rows = [[_cell_str(s.get("label")), _cell_str(s.get("left_start")), _cell_str(s.get("left_end")), _cell_str(s.get("right_start")), _cell_str(s.get("right_end"))] for s in (spec.get("series") or spec.get("items") or [])]
        return headers, rows

    series_list = list(spec.get("series") or [])
    if series_list:
        return _extract_cartesian_table(spec, series_list)

    steps = list(spec.get("steps") or spec.get("items") or [])
    if steps:
        headers = ["Label", "Value"]
        rows = [[_cell_str(s.get("label")), _cell_str(s.get("value") if s.get("value") is not None else s.get("estimate"))] for s in steps]
        return headers, rows
    return [], []


def _tsv_cell(v: Any) -> str:
    return str(v).replace("\t", " ").replace("\r", " ").replace("\n", " ")


def _md_cell(v: Any) -> str:
    return str(v).replace("|", "/").replace("\r", " ").replace("\n", " ")


def _extract_compact_series(spec: dict[str, Any], headers: list[str], rows: list[list[str]]) -> list[Any]:
    """Extract a compact, scannable series/data summary from spec or aligned row dicts."""
    raw_series = spec.get("series")
    if isinstance(raw_series, list) and raw_series:
        out: list[Any] = []
        for sr in raw_series[:8]:
            if not isinstance(sr, dict):
                out.append(sr)
            elif isinstance(sr.get("data_points") or sr.get("points"), list) and (sr.get("data_points") or sr.get("points")):
                pts = sr.get("data_points") or sr.get("points") or []
                item: dict[str, Any] = {"label": sr.get("label") or sr.get("name") or sr.get("id") or "Series", "count": len(pts), "points": pts[:6]}
                if sr.get("epistemic_type"):
                    item["epistemic_type"] = sr["epistemic_type"]
                out.append(item)
            elif sr.get("equation"):
                out.append({"label": sr.get("label") or sr.get("id") or "Model", "epistemic_type": sr.get("epistemic_type") or "analytical_model", "equation": sr["equation"]})
            else:
                out.append({k: v for k, v in sr.items() if k in {"label", "name", "id", "left_start", "left_end", "right_start", "right_end", "value"}})
        return out
    raw_data = spec.get("data") if spec.get("data") is not None else spec.get("bins")
    if isinstance(raw_data, list) and raw_data:
        return list(raw_data[:12])
    return [dict(zip(headers, r)) for r in rows[:12]] if (headers and rows) else []


def _receipt_state_info(sample_count: int, warmup_min: int = 10) -> tuple[str, str]:
    """Return (message, hidden_attr) for empty or warmup connection receipt states."""
    if sample_count == 0:
        return "No matching records (N = 0)", ""
    return (f"Warming up — {sample_count} samples collected", "") if 0 < sample_count < warmup_min else ("", " hidden")


def build_export_payload(spec: dict[str, Any], headers: list[str], rows: list[list[str]]) -> dict[str, Any]:
    """Build TSV, Markdown brief, tabular data, compact series summary, and Connection Receipt."""
    meta = spec.get("metadata") or {}
    prov = spec.get("provenance") if isinstance(spec.get("provenance"), dict) else {}
    title, subtitle = str(meta.get("title") or "Quiet Evidence Figure"), str(meta.get("subtitle") or "")
    note, source = str(meta.get("note") or spec.get("baseline_note") or ""), str(meta.get("source") or meta.get("provenance") or "")

    tsv_lines = ["\t".join(_tsv_cell(h) for h in headers)] + ["\t".join(_tsv_cell(c) for c in r) for r in rows]
    md_parts = [f"### {title}"] + ([f"_{subtitle}_"] if subtitle else [])
    if headers and rows:
        md_parts.extend(["", "| " + " | ".join(_md_cell(h) for h in headers) + " |", "| " + " | ".join("---" for _ in headers) + " |"])
        md_parts.extend("| " + " | ".join(_md_cell(c) for c in r) + " |" for r in rows)
    if note:
        md_parts.append(f"\n**Note:** {note}")
    if source:
        md_parts.append(f"**Source:** {source}")

    raw_wired = prov.get("wired_inputs") or meta.get("wired_inputs") or prov.get("inputs") or meta.get("inputs")
    wired_inputs = [str(x) for x in raw_wired] if isinstance(raw_wired, list) else ([str(raw_wired)] if raw_wired else ["static spec"])
    raw_count = prov.get("sample_count") if prov.get("sample_count") is not None else meta.get("sample_count")
    kind = str(spec.get("plot_kind") or "").lower()
    is_cart = isinstance(spec.get("series"), list) and kind not in {"us_hex_tile_map", "arrow_dumbbell", "dumbbell", "paired_subgroup_bars", "dual_slopegraph"} and not (isinstance(spec.get("columns"), list) and isinstance(spec.get("rows"), list))
    cart_pts = sum(len(sr.get("data_points") or sr.get("points") or []) for sr in (spec.get("series") or []) if isinstance(sr, dict)) if is_cart else 0
    sample_count = int(raw_count) if raw_count is not None else max(len(rows), cart_pts)
    backing_kind = str(prov.get("backing_kind") or spec.get("backing_kind") or ("table" if "table" in str(spec.get("$schema") or spec.get("modality") or "").lower() else "dto")).strip().lower()
    receipt = {
        "producer": str(prov.get("producer") or meta.get("producer") or "compile_evidence.py"),
        "schema": str(spec.get("$schema") or prov.get("schema") or meta.get("schema") or "$schema"),
        "backing_kind": backing_kind,
        "wired_inputs": wired_inputs,
        "freshness": str(prov.get("freshness") or meta.get("freshness") or prov.get("epoch") or meta.get("epoch") or prov.get("vintage") or meta.get("vintage") or "Build snapshot"),
        "sample_count": sample_count,
    }
    clean_headers, clean_rows = [str(h) for h in headers], [[str(c) for c in r] for r in rows]
    payload: dict[str, Any] = {
        "title": title, "subtitle": subtitle, "note": note, "source": source,
        "tsv": "\n".join(tsv_lines), "markdown": "\n".join(md_parts),
        "headers": clean_headers, "rows": clean_rows,
        "series": _extract_compact_series(spec, clean_headers, clean_rows), "receipt": receipt,
    }
    if isinstance(spec.get("solver"), dict):
        payload["solver"] = spec["solver"]
    if isinstance(spec.get("markdown_doc"), str):
        payload["markdown_doc"] = spec["markdown_doc"]
    return payload


def _build_takeaway_table_panel(safe_id: str, title: str, headers: list[str], rows: list[list[str]], editorial: bool, sample_count: int | None = None) -> str:
    """Render hidden-until-found table panel with .va-panel-body wrapper, state, and row count."""
    eff_n = len(rows) if sample_count is None else int(sample_count)
    state_msg, state_hidden = _receipt_state_info(eff_n)
    trunc_attr = f' data-qe-truncated="{len(rows)}"' if (eff_n != len(rows) and len(rows) > 0) else ""
    num_cols = [False if ci == 0 else _is_numeric_col(rows, ci) for ci in range(len(headers))]
    ths = "".join(f'<th scope="col" class="num">{esc(h)}</th>' if num_cols[ci] else f'<th scope="col">{esc(h)}</th>' for ci, h in enumerate(headers))
    trs = "".join(
        "<tr>" + "".join(
            f'<th scope="row">{esc(c)}</th>' if ci == 0 else (
                f'<td class="num" data-label="{esc(headers[ci])}">{esc(c)}</td>' if num_cols[ci] else f'<td data-label="{esc(headers[ci])}">{esc(c)}</td>'
            )
            for ci, c in enumerate(r)
        ) + "</tr>"
        for r in rows
    )
    table_html = f'<table class="booktabs qe-table"><caption class="qe-table-caption qe-caption-sr">{esc(title)}</caption><thead><tr>{ths}</tr></thead><tbody>{trs}</tbody></table>'
    ret_btn = f'<button type="button" class="va-footer-link va-table-return-link" data-qe-editorial-return aria-controls="{safe_id}-chart">Show plot</button>' if editorial else ""
    return (
        f'<div class="va-card-table-panel" id="{safe_id}-table"{trunc_attr} hidden="until-found"><div class="va-panel-body">'
        f'<div class="va-table-top-bar"><span class="va-table-row-count" data-qe-row-count>N = {len(rows)} rows</span>{ret_btn}</div>'
        f'<p class="va-receipt-state" data-qe-state-msg{state_hidden}>{esc(state_msg)}</p>'
        f'<div class="va-table-wrap qe-table-wrap" tabindex="0" role="region" aria-label="{esc(title)} data table">{table_html}</div>'
        "</div></div>"
    )


def _build_takeaway_json_panel(safe_id: str, payload: dict[str, Any], editorial: bool) -> str:
    """Render hidden-until-found JSON & Connection Receipt inspection panel."""
    rec = payload.get("receipt") or {}
    sample_count = int(rec.get("sample_count") if rec.get("sample_count") is not None else len(payload.get("rows") or []))
    wired_raw = rec.get("wired_inputs") or ["static spec"]
    wired_str = ", ".join(str(x) for x in wired_raw) if isinstance(wired_raw, list) else str(wired_raw)
    freshness_count = f'{rec.get("freshness", "Build snapshot")} · N = {sample_count}'
    state_msg, state_hidden = _receipt_state_info(sample_count)
    json_slice = {"title": payload.get("title", ""), "receipt": rec, "headers": payload.get("headers", []), "rows": (payload.get("rows") or [])[:20], "series": payload.get("series", [])}
    pretty_json = json.dumps(json_slice, indent=2, ensure_ascii=False)
    bar_left = f'<button type="button" class="va-footer-link va-table-return-link" data-qe-editorial-return aria-controls="{safe_id}-chart">Show plot</button>' if editorial else f'<span class="va-table-row-count" data-qe-row-count>N = {sample_count} rows</span>'
    return (
        f'<div class="va-card-json-panel" id="{safe_id}-json" hidden="until-found"><div class="va-panel-body">'
        f'<div class="va-table-top-bar">{bar_left}<button type="button" class="va-footer-link" data-qe-copy="json">Copy JSON</button></div>'
        '<dl class="va-connection-receipt" data-qe-receipt aria-label="Connection Receipt">'
        f'<div class="va-receipt-item"><dt>Backend Producer</dt><dd data-receipt-field="producer">{esc(str(rec.get("producer", "compile_evidence.py")))}</dd></div>'
        f'<div class="va-receipt-item"><dt>Schema</dt><dd data-receipt-field="schema">{esc(str(rec.get("schema", "$schema")))}</dd></div>'
        f'<div class="va-receipt-item"><dt>Wired Inputs</dt><dd data-receipt-field="wired_inputs">{esc(wired_str)}</dd></div>'
        f'<div class="va-receipt-item"><dt>Freshness &amp; Sample Count</dt><dd data-receipt-field="freshness_count">{esc(freshness_count)}</dd></div>'
        "</dl>"
        f'<p class="va-receipt-state" data-qe-state-msg{state_hidden}>{esc(state_msg)}</p>'
        f'<div class="va-json-pre qe-json-pre"><code class="va-json-code" data-qe-json-code>{esc(pretty_json)}</code></div>'
        "</div></div>"
    )


def wrap_takeaway_card(spec: dict[str, Any], inner_html: str, modality: str, fig_id: str, editorial: bool = False, backing_ui: str | None = None) -> str:
    """Wrap figure content with subtitle, backing-UI controls (none|table|tabs), export payload, & Note/Source."""
    raw_ui = backing_ui if (backing_ui is not None and str(backing_ui).strip() != "") else spec.get("backing_ui")
    ui_mode = str(raw_ui).strip().lower() if (raw_ui is not None and str(raw_ui).strip() != "") else "none"
    if ui_mode not in {"none", "table", "tabs"}:
        raise ValueError(f"Unsupported backing_ui: {ui_mode!r}")
    meta = spec.get("metadata") or {}
    subtitle, note = str(meta.get("subtitle") or ""), str(meta.get("note") or spec.get("baseline_note") or "")
    source = str(meta.get("source") or meta.get("provenance") or "")
    if not (spec.get("takeaway") or spec.get("takeaway_actions") or subtitle or note or source):
        return inner_html
    safe_id = esc(html.unescape(str(fig_id)))
    headers, rows = extract_table_model(spec)
    kind = str(spec.get("plot_kind") or "").lower()
    compact_bars = kind == "paired_subgroup_bars" and len(spec.get("groups") or spec.get("items") or []) <= 6 and spec.get("table_toggle") is not True
    has_table_toggle = modality not in ("table", "scalar") and not compact_bars and spec.get("table_toggle") is not False and (bool(headers) or bool(spec.get("takeaway")))
    payload = build_export_payload(spec, headers, rows)
    safe_json = json.dumps(payload, ensure_ascii=False).replace("<", "\\u003c").replace(">", "\\u003e")
    sub_html = f'<p class="qe-takeaway-subtitle">{esc(subtitle)}</p>' if subtitle else ""
    payload_script = f'<script type="application/json" class="qe-export-payload">{safe_json}</script>'
    footer_bits = [f'<p class="qe-takeaway-note"><strong>Note:</strong> {esc(note)}</p>'] if note else []
    if ui_mode == "none" or modality == "scalar" or (ui_mode == "table" and not has_table_toggle):
        if source:
            footer_bits.append(f'<p class="qe-takeaway-source"><strong>Source:</strong> {esc(source)}</p>')
        footer_html = f'<footer class="qe-takeaway-footer">{"".join(footer_bits)}</footer>' if footer_bits else ""
        return f'{sub_html}<div class="va-card-visual" data-qe-visual>{inner_html}</div>{footer_html}{payload_script}'

    include_json = ui_mode == "tabs"
    actions_html = ""
    if not editorial and (has_table_toggle or include_json):
        json_btn = f'<button type="button" class="va-seg-btn" data-qe-view="json" aria-pressed="false" aria-controls="{safe_id}-json">JSON</button>' if include_json else ""
        toggle_btns = (
            '<div class="va-toolbar-joined va-chart-table-switch" role="group" aria-label="View format" data-qe-mode="plot">'
            f'<button type="button" class="va-seg-btn is-active" data-qe-view="plot" aria-pressed="true" aria-controls="{safe_id}-chart">Plot</button>'
            f'<button type="button" class="va-seg-btn" data-qe-view="table" aria-pressed="false" aria-controls="{safe_id}-table">Table</button>{json_btn}</div>'
        ) if has_table_toggle else ""
        ai_btn = '<button type="button" class="va-action-btn" data-qe-copy="ai">Copy for AI</button>' if include_json else ""
        actions_html = (
            f'<div class="va-card-actions" data-qe-card="{safe_id}">{toggle_btns}<div class="va-copy-group">'
            f'<button type="button" class="va-action-btn" data-qe-copy="tsv">Copy data</button>{ai_btn}'
            '<span class="va-copy-status qe-copy-status" role="status" aria-live="polite"></span></div></div>'
        )
    table_panel = _build_takeaway_table_panel(safe_id, str(payload["title"]), headers, rows, editorial, sample_count=int(payload["receipt"]["sample_count"])) if has_table_toggle else ""
    json_panel = _build_takeaway_json_panel(safe_id, payload, editorial) if (has_table_toggle and include_json) else ""
    if editorial:
        src_parts = [f"<span><strong>Source:</strong> {esc(source)}</span>" if source else "<span><strong>Source:</strong> Public Dataset</span>"]
        if has_table_toggle:
            src_parts.append(f'<span class="va-footer-sep" aria-hidden="true">·</span><button type="button" class="va-footer-link" data-qe-editorial-toggle aria-controls="{safe_id}-table">Show data table</button>')
            if include_json:
                src_parts.append(f'<span class="va-footer-sep" aria-hidden="true">·</span><button type="button" class="va-footer-link" data-qe-editorial-json aria-controls="{safe_id}-json">Inspect JSON</button>')
        if include_json:
            src_parts.append('<span class="va-footer-sep" aria-hidden="true">·</span><button type="button" class="va-footer-link va-footer-copy-link" data-qe-copy="ai"><span class="va-copy-link-label">Copy for AI</span></button><span class="va-copy-status qe-copy-status qe-caption-sr" role="status" aria-live="polite"></span>')
        footer_bits.append(f'<p class="qe-takeaway-source va-editorial-footer-line" data-qe-card="{safe_id}">{"".join(src_parts)}</p>')
    elif source:
        footer_bits.append(f'<p class="qe-takeaway-source"><strong>Source:</strong> {esc(source)}</p>')
    footer_html = f'<footer class="qe-takeaway-footer">{"".join(footer_bits)}</footer>' if footer_bits else ""
    return f'{sub_html}{actions_html}<div class="va-card-chart-panel" id="{safe_id}-chart">{inner_html}</div>{table_panel}{json_panel}{footer_html}{payload_script}'
