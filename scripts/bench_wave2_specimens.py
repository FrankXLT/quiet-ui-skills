"""Quiet UI v9.7.0 Wave 2 — Bench Specimens 51-53 (Diff Gate, Triage Inspector, Trade-Space)."""
from __future__ import annotations

import html
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE_SCRIPTS = ROOT / "skills" / "quiet-evidence" / "scripts"
for _p in (str(ROOT), str(EVIDENCE_SCRIPTS)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from compilers.civic_matrix_and_export import wrap_takeaway_card  # noqa: E402
from scripts.bench_data_contracts import contract_for_ui_specimen  # noqa: E402
from src.views.world_wave2_infra_calc import _disp_lbl, _fmt_sav, _v26_chart_svg, compute_v26_model  # noqa: E402
from src.views.world_wave2_ops import build_v23_table_rows, build_v24_histogram_svg, generate_v24_events  # noqa: E402


def _wrap_specimen(
    spec_id: str,
    schema_mod: str,
    kicker: str,
    title: str,
    badge: str,
    rigor: str,
    desc: str,
    body: str,
    backing_kind: str = "dto",
    producer: str = "",
    schema: str = "",
) -> str:
    contract = contract_for_ui_specimen(schema_mod)
    eff_producer = producer or f"/api/v9/ui/{spec_id}"
    eff_schema = schema or f"urn:quiet-ui:schema:v9:{schema_mod}"
    return (
        f'<article class="qe-specimen qe-specimen-wide" data-modality="UI" '
        f'data-schema-modality="{schema_mod}" data-rigor="{rigor}">'
        f'<div class="va-card qe-bench-card" id="{spec_id}" '
        f'data-backing-ui="tabs" data-backing-kind="{html.escape(backing_kind, quote=True)}" '
        f'data-producer="{html.escape(eff_producer, quote=True)}" data-schema="{html.escape(eff_schema, quote=True)}">'
        '<div class="qe-fig-hdr"><div>'
        f'<div class="qe-fig-kicker">{kicker}</div>'
        f'<h2 class="qe-fig-title">{title}</h2></div>'
        f'<div class="qe-fig-badges"><span class="va-pill" data-variant="tag">{badge}</span></div></div>'
        f'<p class="qe-fig-desc">{desc}</p>'
        f'<div class="qe-bench-body">{body}</div>'
        f'{contract}</div></article>'
    )


def _wrap_3stop_figure(
    fig_id: str,
    spec: dict[str, object],
    svg_html: str,
    legend_lbl: str,
    legend: tuple[tuple[str, str], ...],
    backing_kind: str = "dto",
) -> str:
    leg_html = "".join(f'<span class="w2-legend-item"><span class="w2-legend-swatch" data-tone="{t}"></span>{lbl}</span>' for t, lbl in legend)
    inner = f'<div class="w2-svg-box">{svg_html}</div><div class="w2-legend-row" aria-label="{legend_lbl}">{leg_html}</div>'
    card = wrap_takeaway_card(spec, inner, "plot", fig_id, editorial=False, backing_ui="tabs")  # type: ignore[arg-type]
    prov = spec.get("provenance") if isinstance(spec.get("provenance"), dict) else {}
    producer = str(prov.get("producer") or f"bench_wave2:{fig_id}")
    schema = str(spec.get("$schema") or "urn:quiet-ui:schema:v9:plot")
    return (
        f'<figure class="va-figure-card qe-figure w2-card" id="{fig_id}" data-qe-card="{fig_id}" '
        f'data-backing-ui="tabs" data-backing-kind="{html.escape(backing_kind, quote=True)}" '
        f'data-producer="{html.escape(producer, quote=True)}" data-schema="{html.escape(schema, quote=True)}">{card}</figure>'
    )


def _specimen_51_diff_gate() -> str:
    body = (
        '<div class="w2-stack" data-v23-scope="bench" data-v23-phase="baseline">'
        '<div class="w2-toolbar" role="region" aria-label="Specimen 51 diff filters"><div class="w2-btn-group">'
        '<button type="button" class="w2-filter-btn" data-v23-filter="all" aria-pressed="true">All Changes (6)</button>'
        '<button type="button" class="w2-filter-btn" data-v23-filter="security" aria-pressed="false">Security (3)</button>'
        '<button type="button" class="w2-filter-btn" data-v23-filter="capacity" aria-pressed="false">Capacity (3)</button></div>'
        '<label class="w2-check-lbl" for="s51-ctx-toggle"><input type="checkbox" id="s51-ctx-toggle" data-v23-context/>'
        '<span>Show unchanged context (6)</span></label>'
        '<span class="va-pill" data-variant="status" data-state="nominal" data-v23-pill>BASELINE r41</span></div>'
        '<div class="va-table-wrap w2-table-wrap"><table class="w2-table" aria-label="Specimen 51 parameter diff table">'
        '<thead><tr><th>Parameter Key</th><th>Baseline r41</th><th>Candidate r42</th>'
        '<th>Policy Impact</th><th>Clusters</th><th>Risk</th></tr></thead>'
        f'<tbody data-v23-tbody>{build_v23_table_rows()}</tbody></table></div>'
        '<div class="w2-promote-bar"><div class="w2-gate-meta">'
        '<span class="w2-gate-status-line" data-v23-gate-status>Baseline r41 active — 1-click r41 revert pre-armed</span>'
        '<span class="w2-kpi-sub"><strong data-v23-kpi="blast">2 of 14 clusters</strong> · <span data-v23-kpi="blast_sub">14.3% traffic · ewr-edge-01, fra-edge-02</span></span></div>'
        '<div class="w2-btn-group w2-gate-actions">'
        '<button type="button" class="w2-action-btn" data-tone="primary" data-v23-stage>1. Stage r42 Canary</button>'
        '<button type="button" class="w2-action-btn" data-v23-confirm disabled>2. Confirm Promotion</button>'
        '<button type="button" class="w2-action-btn" data-v23-revert disabled>Revert to r41</button></div></div>'
        '<div class="va-undo-toast" data-v23-toast hidden role="status" aria-live="polite">'
        '<span>Promoted r42 across 14 clusters.</span>'
        '<button type="button" class="w2-action-btn" data-v23-toast-revert>Undo to r41</button></div></div>'
    )
    return _wrap_specimen(
        "ui-semantic-diff-gate", "ui-semantic-diff-gate",
        "PILLAR 1 · WAVE 2 · SEMANTIC PARAMETER DIFF", "Semantic Parameter Diff &amp; Two-Step Rollout Gate",
        "UI · Reversible Gate", "L2",
        "Structured before/after config diff highlighting breaking pinning risks, optional unchanged context rows, and a two-step reversible rollout bar.",
        body,
        backing_kind="table",
        producer="/api/v9/ops/config-diff",
        schema="urn:quiet-ui:schema:v9:semantic-diff-gate",
    )


def _pick_s52_events() -> list[dict[str, str]]:
    all_ev = generate_v24_events()
    quotas = {"critical": 3, "warning": 4, "auth_tls": 2, "nominal": 3}
    counts = {k: 0 for k in quotas}
    picked: list[dict[str, str]] = []
    for ev in all_ev:
        cat = ev["cat"]
        if counts[cat] < quotas[cat]:
            picked.append(ev)
            counts[cat] += 1
    return picked


def _s52_histogram_card(rows: list[dict[str, str]]) -> str:
    spec: dict[str, object] = {
        "$schema": "urn:quiet-ui:schema:v9:plot", "id": "s52-triage-histogram", "takeaway": True,
        "metadata": {
            "title": "Telemetry Event Volume & Severity Timeline (14:00Z–15:00Z)",
            "subtitle": "24-bucket burst timeline synchronized with 12 sampled triage stream events",
            "note": "Click any 2.5-minute bar to isolate burst events in the stream below.",
            "source": "Edge Telemetry Stream · 14:00Z–15:00Z",
        },
        "provenance": {"producer": "/api/v9/ops/triage-events", "wired_inputs": ["filter=all", "search=none"], "freshness": "15:00Z live window", "sample_count": len(rows)},
        "columns": [{"key": k, "label": lbl} for k, lbl in (("ts", "UTC"), ("svc", "Service"), ("span", "Span"), ("dur", "Dur."), ("sev", "Level"), ("msg", "Summary"))],
        "rows": [{"ts": ev["ts"], "svc": ev["svc"], "span": ev["span"], "dur": ev["dur"], "sev": ev["sev"], "msg": ev["msg"]} for ev in rows],
    }
    leg = (("danger", "Critical"), ("warn", "Warnings"), ("focal", "Auth &amp; TLS"), ("muted", "Nominal"))
    return _wrap_3stop_figure("s52-triage-histogram", spec, build_v24_histogram_svg(), "Specimen 52 severity legend", leg)


def _specimen_52_triage() -> str:
    rows = _pick_s52_events()
    first = rows[0]
    trs = []
    for i, ev in enumerate(rows):
        st = "fault" if ev["sev"] == "CRITICAL" else ("warn" if ev["sev"] == "WARN" else "nominal")
        trs.append(
            f'<tr class="v24-row" tabindex="0" aria-selected="{"true" if i == 0 else "false"}" '
            f'data-v24-cat="{ev["cat"]}" data-v24-bucket="{ev["bucket"]}" '
            f'data-v24-search="{html.escape((ev["svc"] + " " + ev["span"] + " " + ev["trace"] + " " + ev["msg"]).lower())}" '
            f'data-ev-ts="{ev["ts"]}" data-ev-svc="{ev["svc"]}" data-ev-span="{ev["span"]}" '
            f'data-ev-trace="{ev["trace"]}" data-ev-dur="{ev["dur"]}" data-ev-sev="{ev["sev"]}" '
            f'data-ev-caller="{ev["caller"]}" data-ev-code="{ev["code"]}" data-ev-msg="{html.escape(ev["msg"])}">'
            f'<td data-label="UTC" class="w2-num">{ev["ts"]}</td><td data-label="Service"><code class="w2-code">{ev["svc"]}</code></td>'
            f'<td data-label="Span" class="w2-num">{ev["span"]}</td><td data-label="Dur." class="w2-num">{ev["dur"]}</td>'
            f'<td data-label="Level"><span class="va-pill" data-variant="tag" data-state="{st}">{ev["sev"]}</span></td>'
            f'<td data-label="Summary">{html.escape(ev["msg"])}</td></tr>'
        )
    insp_fields = (
        ("Timestamp", "w2-num", "ts", "event.ts", "data-insp-ts", first["ts"]),
        ("Service", "w2-code", "svc", "event.svc", "data-insp-svc", first["svc"]),
        ("Span ID", "w2-num", "span", "event.span", "data-insp-span", first["span"]),
        ("Trace ID", "w2-num", "trace", "event.trace", "data-insp-trace", first["trace"]),
        ("Upstream", "w2-code", "caller", "event.caller", "data-insp-caller", first["caller"]),
        ("Status / Dur.", "w2-num", "status_dur", "event.status_dur", "data-insp-code", f'{first["code"]} · {first["dur"]}'),
        ("Detail", "", "msg", "event.msg", "data-insp-msg", html.escape(first["msg"])),
    )
    dl_html = "".join(f'<dt>{lbl}</dt><dd class="{cls}"><output name="{nm}" data-field-path="{fp}" {attr}>{val}</output></dd>' for lbl, cls, nm, fp, attr, val in insp_fields)
    body = (
        '<div class="w2-stack" data-v24-scope="bench">'
        f'{_s52_histogram_card(rows)}'
        '<div class="w2-toolbar" role="region" aria-label="Specimen 52 log filters"><div class="w2-btn-group">'
        '<button type="button" class="w2-filter-btn" data-v24-filter="all" aria-pressed="true">All (12)</button>'
        '<button type="button" class="w2-filter-btn" data-v24-filter="critical" aria-pressed="false">Critical (3)</button>'
        '<button type="button" class="w2-filter-btn" data-v24-filter="warning" aria-pressed="false">Warnings (4)</button>'
        '<button type="button" class="w2-filter-btn" data-v24-filter="auth_tls" aria-pressed="false">Auth &amp; TLS (2)</button>'
        '<button type="button" class="w2-filter-btn" data-v24-filter="nominal" aria-pressed="false">Nominal (3)</button></div>'
        '<div class="w2-search-wrap"><label class="w2-search-lbl" for="s52-search-input">Search stream</label>'
        '<input type="search" id="s52-search-input" class="w2-search-input" placeholder="Service, span, trace..." data-v24-search/>'
        '</div><span class="w2-num" data-v24-visible-count>Showing 12 / 12 events</span></div>'
        '<div class="v24-split"><div class="va-table-wrap w2-table-wrap v24-table-scroll">'
        '<table class="w2-table" data-v24-table aria-label="Specimen 52 log stream">'
        '<thead><tr><th>UTC</th><th>Service</th><th>Span</th><th>Dur.</th><th>Level</th><th>Summary</th></tr></thead>'
        f'<tbody data-v24-tbody>{"".join(trs)}</tbody></table>'
        '<div class="va-empty-state" data-kind="filtered" data-v24-empty hidden>'
        '<p><strong>No matching events</strong> found for the current query.</p>'
        '<button type="button" class="w2-action-btn" data-tone="primary" data-v24-clear>Clear filters</button></div></div>'
        '<aside class="w2-inspector" aria-label="Specimen 52 row inspector" data-v24-inspector>'
        '<div class="w2-card-hdr"><h4 class="w2-card-title w2-inspector-title">Row Inspector</h4>'
        f'<span class="va-pill" data-variant="tag" data-state="{"fault" if first["sev"] == "CRITICAL" else ("warn" if first["sev"] == "WARN" else "nominal")}" data-insp-sev>{first["sev"]}</span></div>'
        '<div class="w2-insp-empty" data-v24-insp-empty hidden><p class="w2-kpi-val">No matching event selected</p>'
        '<p class="w2-kpi-sub">Clear filters or adjust query, then select a log row to inspect trace attributes.</p></div>'
        '<div data-v24-insp-body>'
        f'<form class="va-schema-form" data-schema="urn:quiet-ui:schema:v9:telemetry-event" data-producer="/api/v9/ops/triage-events"><dl class="w2-dl">{dl_html}</dl></form>'
        '<div class="w2-btn-group"><button type="button" class="w2-action-btn" data-v24-copy>Copy Trace Summary</button>'
        '<span class="w2-kpi-sub" role="status" aria-live="polite" data-v24-copy-status></span></div></div></aside></div></div>'
    )
    return _wrap_specimen(
        "ui-triage-log-inspector", "ui-triage-log-inspector",
        "PILLAR 1 · WAVE 2 · HIGH-ROW TRIAGE DESK", "Dense Log Stream, Filter Bar &amp; Row Inspector",
        "UI · Triage Inspector", "L2",
        "Dense tabular event stream paired with category chips, instant text filtering, a synchronized attribute inspector, and empty-state recovery.",
        body,
        backing_kind="table",
        producer="/api/v9/ops/triage-events",
        schema="urn:quiet-ui:schema:v9:telemetry-event",
    )


def _s53_tradespace_card(mod: dict[str, object]) -> str:
    cb = f"Month {mod['crossover']}" if mod["crossover"] is not None else "No crossover"
    cc = f"Month {mod['crossover_c']}" if mod["crossover_c"] is not None else "No crossover"
    ta, tb, tc = float(mod["total_a"]), float(mod["total_b"]), float(mod["total_c"])  # type: ignore[arg-type]
    rows = [
        {"criterion": "Upfront Cash Outlay", "a": "$0.00M", "b": f"${mod['up_b']:.2f}M", "c": "$2.10M"},
        {"criterion": "36-Month Total Spend", "a": f"${ta:.2f}M", "b": f"${tb:.2f}M", "c": f"${tc:.2f}M"},
        {"criterion": "Net Savings vs PayGo", "a": "$0.00M (Base)", "b": _fmt_sav(float(mod["savings"])), "c": _fmt_sav(float(mod["savings_c"]))},  # type: ignore[arg-type]
        {"criterion": "Break-Even Crossover", "a": "Baseline", "b": cb, "c": cc},
        {"criterion": "Cash Runway Headroom", "a": f"{mod['runway_a']} mo", "b": f"{mod['runway_b']} mo", "c": f"{mod['runway_c']} mo"},
        {"criterion": "Budget Ceiling Fit ($5.20M)", "a": "Within Cap" if ta <= 5.2 else "Over Ceiling", "b": "Within Cap" if tb <= 5.2 else "Over Ceiling", "c": "Within Cap" if tc <= 5.2 else "Over Ceiling"},
        {"criterion": "Peak Burst Elasticity", "a": "Unbounded", "b": "Auto Cloud Burst", "c": "Hardware Lead-Time (10 wk)"},
        {"criterion": "Committed Unit Discount", "a": "0% list pricing", "b": "44% reserved base", "c": "Lowest marginal rack power"},
        {"criterion": "Vendor Lock-In / Exit Cost", "a": "Zero exit penalty", "b": "3-yr commit balance", "c": "Sunk CapEx + 24 mo colocation lease"},
        {"criterion": "Governance Disposition", "a": _disp_lbl("Option A PayGo", bool(mod["feas_a"]), ta, mod["winner"]), "b": _disp_lbl("Option B Hybrid", bool(mod["feas_b"]), tb, mod["winner"]), "c": _disp_lbl("Option C Colo", bool(mod["feas_c"]), tc, mod["winner"])},
    ]
    spec: dict[str, object] = {
        "$schema": "urn:quiet-ui:schema:v9:plot", "id": "s53-trade-space", "takeaway": True,
        "metadata": {
            "title": "36-Month Infrastructure Trade-Space & Crossover Trajectory",
            "subtitle": "Cumulative spend curves for PayGo, Hybrid Commit, and Colocation against $5.20M ceiling",
            "note": "Adjust growth, commit coverage, and runway floor sliders to update curves and disposition.",
            "source": "Infrastructure Capital Model · 36-Month Horizon",
        },
        "provenance": {"producer": "/api/v9/infra/tradespace-crossover", "wired_inputs": ["growth=25%", "commit=60%", "runway=24 mo"], "freshness": "Model snapshot", "sample_count": len(rows)},
        "columns": [{"key": k, "label": lbl} for k, lbl in (("criterion", "Evaluation Criterion"), ("a", "Option A · PayGo"), ("b", "Option B · Hybrid"), ("c", "Option C · Colo"))],
        "rows": rows,
    }
    leg = (("focal", "Option B: Hybrid Commit"), ("muted", "Option A: Elastic PayGo"), ("warn", "Option C: Colocation CapEx"), ("danger", "Budget Ceiling ($5.20M)"))
    return _wrap_3stop_figure("s53-trade-space", spec, _v26_chart_svg(mod), "Specimen 53 curve legend", leg)


def _specimen_53_tradespace() -> str:
    mod = compute_v26_model(25, 60, 24)
    cb_txt = f"Month {mod['crossover']}" if mod["crossover"] is not None else "No crossover"
    sliders = "".join(
        f'<div class="w2-slider-field"><label class="w2-slider-hdr" for="s53-{key}"><span>{lbl}</span>'
        f'<span class="w2-slider-val" data-v26-out="{key}">{out_txt}</span></label>'
        f'<input type="range" id="s53-{key}" class="w2-slider" data-v26-input="{key}" min="{mn}" max="{mx}" step="{st}" value="{val}"/></div>'
        for key, lbl, out_txt, mn, mx, st, val in (
            ("growth", "Annual Growth", "25%", 10, 50, 5, 25),
            ("commit", "Commit Coverage", "60%", 20, 80, 5, 60),
            ("runway", "Runway Floor", "24 mo", 18, 36, 3, 24),
        )
    )
    body = (
        '<div class="w2-stack" data-v26-root data-v26-scope="bench">'
        '<form class="va-schema-form" data-schema="urn:quiet-ui:schema:v9:tradespace-solver" data-producer="/api/v9/infra/tradespace-crossover">'
        '<div class="w2-kpi-grid">'
        f'<div class="w2-kpi-tile" data-state="{mod["rec_state"]}" data-v26-kpi-tile="winner">'
        '<label for="s53-out-winner" class="w2-kpi-lbl">Recommended Trajectory</label>'
        f'<output id="s53-out-winner" name="winner" data-field-path="summary.winner" class="w2-kpi-val" data-v26-kpi="winner">{mod["winner"]}</output>'
        f'<output name="savings" data-field-path="summary.savings" class="w2-kpi-sub" data-v26-kpi="savings">Saves ${mod["savings"]:.2f}M vs PayGo</output></div>'
        '<div class="w2-kpi-tile" data-state="nominal"><label for="s53-out-cross" class="w2-kpi-lbl">Break-Even Crossover</label>'
        f'<output id="s53-out-cross" name="crossover" data-field-path="summary.crossover" class="w2-kpi-val" data-v26-kpi="crossover">{cb_txt}</output>'
        '<span class="w2-kpi-sub" data-v26-kpi="cross_sub">Option B crosses below Option A</span></div>'
        '<div class="w2-kpi-tile" data-state="nominal" data-v26-kpi-tile="total"><label for="s53-out-total" class="w2-kpi-lbl">36-Month Total Spend</label>'
        f'<output id="s53-out-total" name="total_b" data-field-path="summary.total_b" class="w2-kpi-val" data-v26-kpi="total_b">${mod["total_b"]:.2f}M</output>'
        '<span class="w2-kpi-sub" data-v26-kpi="total_sub">vs $5.20M budget ceiling</span></div>'
        '<div class="w2-kpi-tile" data-state="warn" data-v26-kpi-tile="runway"><label for="s53-out-runway" class="w2-kpi-lbl">Cash Runway Gate</label>'
        f'<output id="s53-out-runway" name="runway_b" data-field-path="summary.runway_b" class="w2-kpi-val" data-v26-kpi="runway_b">{mod["runway_b"]} mo</output>'
        f'<span class="w2-kpi-sub" data-v26-kpi="runway_note">Option C {mod["runway_c"]} mo vs 24 mo floor</span></div></div></form>'
        '<div class="w2-card-hdr"><span class="w2-kpi-sub">Constrained 36-Month Sensitivity Parameters</span>'
        f'<span class="va-pill" data-variant="status" data-state="{mod["rec_state"]}" data-v26-rec-badge>RECOMMENDED: {str(mod["winner"]).upper()}</span></div>'
        f'<div class="w2-sliders-grid" role="region" aria-label="Specimen 53 trade-space sliders">{sliders}</div>'
        f'{_s53_tradespace_card(mod)}</div>'
    )
    return _wrap_specimen(
        "ui-constrained-tradespace", "ui-constrained-tradespace",
        "PILLAR 1 · WAVE 2 · CONSTRAINED TRADE-SPACE", "Constrained Trade-Space Slider &amp; Crossover Calculator",
        "UI · Sensitivity Solver", "L2",
        "Three coupled range sliders dynamically updating 36-month cumulative capital trajectories, the break-even crossover marker, and feasibility disposition.",
        body,
        backing_kind="solver",
        producer="/api/v9/infra/tradespace-crossover",
        schema="urn:quiet-ui:schema:v9:tradespace-solver",
    )


def compile_wave2_specimens() -> str:
    """Compile Component Library Specimens 51, 52, and 53."""
    return _specimen_51_diff_gate() + _specimen_52_triage() + _specimen_53_tradespace()
