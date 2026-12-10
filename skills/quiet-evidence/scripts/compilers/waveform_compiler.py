# SPDX-License-Identifier: Apache-2.0
"""Quiet UI Pillar 2 — Modality 5 (Waveforms, Day-Arcs, Sequence & HIL Scopes)."""

from __future__ import annotations

import json
import math
from typing import Any

from .sankey_and_strip import compile_strip_chart_block
from .svg_labels import avoid_label_overlaps, halo_text, svg_knockout_label
from .tokens_and_scales import (
    SERIES_STYLES,
    compute_linear_125_scale,
    esc,
    format_math_html,
    format_math_svg,
    format_tick_numeral,
    render_test_condition_strip,
    resolve_token,
)

_TIME_UNIT_SECONDS = {"fs": 1e-15, "ps": 1e-12, "ns": 1e-9, "µs": 1e-6, "us": 1e-6, "ms": 1e-3, "s": 1.0, "min": 60.0, "h": 3600.0}
FREQ_SCALE_THRESHOLDS = ((1e9, "GHz"), (1e6, "MHz"), (1e3, "kHz"), (1.0, "Hz"))
SVG_VIEWBOX_W, SVG_X_MIN, SVG_X_MAX, CARD_RX, MIN_SPAN_PX, MATH_GLYPH_W = 720, 8.0, 712.0, 4, 4.0, 8.8
DAY_ARC_VB_H, DAY_ARC_X0, DAY_ARC_Y0, DAY_ARC_W, DAY_ARC_H, DAY_ARC_HR_STEP, HOURS_PER_DAY = 132, 54.0, 48.0, 612.0, 28.0, 4, 24.0
SEQ_STEP_H, SEQ_HDR_Y, SEQ_HDR_H, SEQ_START_GAP, SEQ_BOT_PAD, SEQ_SIDE_PAD, SEQ_MAX_BOX_W, SEQ_BOX_GAP = 48.0, 16.0, 28.0, 30.0, 22.0, 80.0, 136.0, 14.0
SCOPE_X0, SCOPE_PLOT_W, SCOPE_LANE_H, SCOPE_HDR_H, SCOPE_LANE_GAP, SCOPE_TIME_TICKS = 84.0, 524.0, 94.0, 22.0, 14.0, 6
SCOPE_Y0_BOTH, SCOPE_Y0_ONE, SCOPE_Y0_BASE, SCOPE_BOT_PAD, SCOPE_XTICK_OFF, SCOPE_XTITLE_OFF = 46.0, 34.0, 24.0, 44.0, 18.0, 36.0
PLOT_PAD_Y, DIGITAL_PAD_Y, DIGITAL_LOGIC_THRESH, ANALOG_ZERO_SNAP_RATIO, ANALOG_Y_TICKS, V_DIV_HALF_MULT = 4.0, 10.0, 0.2, 0.7, 4, 2.0
AXIS_TICK_LEN, AXIS_LBL_PAD, Y_LBL_MIN_SEP, THRES_OVERHANG_X, THRES_LBL_PAD_X, THRES_LBL_W, THRES_STEP_Y = 4, 10.0, 13.0, 5, 15.0, 80.0, 14.0
STROKE_AXIS, STROKE_HAIRLINE, STROKE_MINOR_GRID, STROKE_PHASE, STROKE_NODE, STROKE_CURSOR, STROKE_TRACE = 1, 0.8, 0.5, 1.2, 1.3, 1.4, 1.6
DASH_EVENT, DASH_LIFELINE, DASH_DASHED, DASH_MIDLINE, DASH_THRES, DASH_MINOR_GRID = "3,2", "3,3", "5,3", "2,3", "4,3", "1,3"
FONT_SIZE_LABEL, FONT_SIZE_AXIS_TITLE, CHAR_ADV_HALF, CHAR_ADV_FULL, DROPOUT_OPACITY, HDR_INSET = 11.5, 12.0, 3.6, 7.2, 0.55, 0.5
DEFAULT_TIME_SPAN, DEFAULT_DT_DIV, DEFAULT_GAP_MULT, MIN_GAP_DT, GAP_TOL_FRAC, GAP_TOL_PX, GAP_ROUND_EPS, TIME_CMP_EPS = 20.0, 40.0, 1.5, 1e-12, 1e-3, 5.0, 0.02, 1e-9


def _safe_float(val: Any) -> float | None:
    """Return finite float or None for null, bool, non-numeric, or NaN/Inf values."""
    if val is None or isinstance(val, bool):
        return None
    try:
        out = float(val)
        return out if math.isfinite(out) else None
    except (TypeError, ValueError):
        return None


def _format_freq_reciprocal(dt: float, t_unit: str) -> str:
    scale_s = _TIME_UNIT_SECONDS.get(t_unit.strip())
    if not scale_s or dt <= 0.0:
        return ""
    freq = 1.0 / (dt * scale_s)
    for thresh, suffix in FREQ_SCALE_THRESHOLDS:
        if freq >= thresh:
            return f" (1/Δt = {freq / thresh:.2f}\u00a0{suffix})"
    return f" (1/Δt = {freq:.3g}\u00a0Hz)"


def _format_gap_dur(dur: float) -> str:
    return f"{dur:.1f}" if abs(dur - round(dur, 1)) < GAP_ROUND_EPS else f"{dur:.2f}".rstrip("0").rstrip(".")


def _compile_day_arc(spec: dict[str, Any]) -> str:
    """Compile L1 24-hour operational phase-arc timeline."""
    phases = spec.get("phases", [])
    parts: list[str] = [
        f'<svg class="qe-svg qe-svg-720" viewBox="0 0 {SVG_VIEWBOX_W} {DAY_ARC_VB_H}" role="img" aria-label="{esc(spec.get("metadata", {}).get("title", "24h Phase Timeline"))}">',
        f'<rect data-role="track" x="{DAY_ARC_X0}" y="{DAY_ARC_Y0}" width="{DAY_ARC_W}" height="{DAY_ARC_H}" rx="{CARD_RX}" fill="var(--bg-elevated)" stroke="var(--border-strong)" stroke-width="{STROKE_AXIS}"/>',
    ]
    for ph in phases:
        s_h, e_h = float(ph["start_h"]), float(ph["end_h"])
        px0, px1 = DAY_ARC_X0 + (s_h / HOURS_PER_DAY) * DAY_ARC_W, DAY_ARC_X0 + (e_h / HOURS_PER_DAY) * DAY_ARC_W
        col, bg = resolve_token(ph.get("color"), "var(--accent-focal)"), resolve_token(ph.get("bg"), "var(--tint-indigo-bg)")
        parts.append(f'<rect data-role="phase" x="{px0:.1f}" y="{DAY_ARC_Y0 + 1:.1f}" width="{max(MIN_SPAN_PX, px1 - px0):.1f}" height="{DAY_ARC_H - 2:.1f}" fill="{bg}" stroke="{col}" stroke-width="{STROKE_PHASE}"/>')
        lbl_txt = str(ph["label"])
        if px1 - px0 >= len(lbl_txt) * 8.0 + 12.0:
            parts.append(halo_text((px0 + px1) / 2.0, DAY_ARC_Y0 + 18.0, lbl_txt, anchor="middle", size=FONT_SIZE_LABEL, weight="700", fill=col, halo=False))
    for h in range(0, int(HOURS_PER_DAY) + 1, DAY_ARC_HR_STEP):
        tx = DAY_ARC_X0 + (h / HOURS_PER_DAY) * DAY_ARC_W
        parts.append(f'<line x1="{tx:.1f}" y1="{DAY_ARC_Y0 + DAY_ARC_H}" x2="{tx:.1f}" y2="{DAY_ARC_Y0 + DAY_ARC_H + 5}" stroke="var(--border-strong)" stroke-width="{STROKE_AXIS}"/>')
        parts.append(halo_text(tx, DAY_ARC_Y0 + DAY_ARC_H + 21.0, f"{h:02d}:00", anchor="middle", size=FONT_SIZE_LABEL, fill="var(--text-secondary)", halo=False, attrs='data-axis="x"'))
    for ev in spec.get("events", []):
        ex = DAY_ARC_X0 + (float(ev["hour"]) / HOURS_PER_DAY) * DAY_ARC_W
        ecol = resolve_token(ev.get("color"), "var(--status-warn)")
        parts.append(f'<line x1="{ex:.1f}" y1="{DAY_ARC_Y0 - 8}" x2="{ex:.1f}" y2="{DAY_ARC_Y0 + DAY_ARC_H}" stroke="{ecol}" stroke-width="{STROKE_TRACE}" stroke-dasharray="{DASH_EVENT}"/>')
        parts.append(svg_knockout_label(ex, DAY_ARC_Y0 - 15.0, str(ev["label"]), anchor="middle", size=FONT_SIZE_LABEL, weight="700", fill=ecol, surface_fill="var(--bg-surface)", x_bounds=(SVG_X_MIN, SVG_X_MAX), math=False))
    parts.append("</svg>")
    return "\n".join(parts)


def _compile_sequence(spec: dict[str, Any]) -> str:
    """Compile L2 4-lifeline protocol/runbook sequence diagram with interlocks."""
    actors = spec.get("actors", [])
    steps = spec.get("steps", [])
    y_start = SEQ_HDR_Y + SEQ_HDR_H + SEQ_START_GAP
    vb_h = int(y_start + len(steps) * SEQ_STEP_H + SEQ_BOT_PAD)
    col_w = (SVG_VIEWBOX_W - SEQ_SIDE_PAD) / max(len(actors), 1)
    cx_map: dict[str, float] = {}

    parts: list[str] = [
        f'<svg class="qe-svg qe-svg-720" viewBox="0 0 {SVG_VIEWBOX_W} {vb_h}" role="img" aria-label="{esc(spec.get("metadata", {}).get("title", "Sequence Interlock"))}">',
        "<defs>"
        '<marker id="qe-seq-arr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1 L 10 5 L 0 9 z" fill="var(--text-primary)"/></marker>'
        '<marker id="qe-seq-focal" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1 L 10 5 L 0 9 z" fill="var(--accent-focal)"/></marker>'
        '<marker id="qe-seq-ok" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1 L 10 5 L 0 9 z" fill="var(--status-ok)"/></marker>'
        "</defs>",
    ]
    for i, act in enumerate(actors):
        cx = (SEQ_SIDE_PAD / 2.0) + (i + 0.5) * col_w
        cx_map[act["id"]] = cx
        bw = min(SEQ_MAX_BOX_W, col_w - SEQ_BOX_GAP)
        parts.append(f'<rect data-role="node" x="{cx - bw / 2:.1f}" y="{SEQ_HDR_Y}" width="{bw:.1f}" height="{SEQ_HDR_H}" rx="{CARD_RX}" fill="var(--bg-card)" stroke="var(--border-strong)" stroke-width="{STROKE_NODE}"/>')
        parts.append(halo_text(cx, SEQ_HDR_Y + 18.0, str(act["label"]), anchor="middle", size=FONT_SIZE_LABEL, weight="700", fill="var(--text-primary)", halo=False))
        parts.append(f'<line x1="{cx:.1f}" y1="{SEQ_HDR_Y + SEQ_HDR_H}" x2="{cx:.1f}" y2="{vb_h - 14}" stroke="var(--border-strong)" stroke-width="{STROKE_PHASE}" stroke-dasharray="{DASH_LIFELINE}"/>')

    for idx, st in enumerate(steps):
        sy = y_start + idx * SEQ_STEP_H
        x1, x2 = cx_map.get(st["from"], SEQ_SIDE_PAD), cx_map.get(st["to"], 240.0)
        status = str(st.get("status", "neutral")).lower()
        stroke, mk = ("var(--accent-focal)", "qe-seq-focal") if status == "focal" else (("var(--status-ok)", "qe-seq-ok") if status == "ok" else ("var(--text-primary)", "qe-seq-arr"))
        dash = f' stroke-dasharray="{DASH_DASHED}"' if st.get("style") == "dashed" else ""
        parts.append(f'<line x1="{x1:.1f}" y1="{sy:.1f}" x2="{x2:.1f}" y2="{sy:.1f}" stroke="{stroke}" stroke-width="{STROKE_TRACE}"{dash} marker-end="url(#{mk})"/>')
        parts.append(svg_knockout_label((x1 + x2) / 2.0, sy - 10.0, str(st["label"]), anchor="middle", size=FONT_SIZE_LABEL, weight="600", fill=stroke, surface_fill="var(--bg-surface)", x_bounds=(SVG_X_MIN, SVG_X_MAX), math=False))
    parts.append("</svg>")
    return "\n".join(parts)


def _resolve_analog_domain(ch: dict[str, Any]) -> tuple[float, float]:
    """Resolve [y_min, y_max] from explicit domain, V/div scale, or 1-2-5 snapped data."""
    dom = ch.get("domain")
    if isinstance(dom, (list, tuple)) and len(dom) >= 2:
        lo, hi = _safe_float(dom[0]), _safe_float(dom[1])
        if lo is not None and hi is not None and hi > lo:
            return lo, hi
    if (sd := _safe_float(ch.get("vertical_scale_per_div"))) is not None:
        sd = abs(sd) or 1.0
        return -V_DIV_HALF_MULT * sd, V_DIV_HALF_MULT * sd
    vals = [fv for s in ch.get("samples", []) if isinstance(s, (list, tuple)) and len(s) >= 2 and (fv := _safe_float(s[1])) is not None]
    for env in ch.get("threshold_envelopes", []):
        if (ev := _safe_float(env.get("value"))) is not None:
            vals.append(ev)
    if not vals:
        return -1.0, 1.0
    lo_raw, hi_raw = min(vals), max(vals)
    lo_raw = 0.0 if (lo_raw >= 0.0 and lo_raw < ANALOG_ZERO_SNAP_RATIO * hi_raw) else lo_raw
    sc = compute_linear_125_scale(lo_raw, hi_raw, target_ticks=ANALOG_Y_TICKS)
    return float(sc["min"]), float(sc["max"])


def _project_analog_y(val: float, y_min: float, y_max: float, y_hi_px: float, y_lo_px: float) -> float:
    span = y_max - y_min if y_max > y_min else 1.0
    return max(y_hi_px, min(y_lo_px, y_lo_px - ((val - y_min) / span) * (y_lo_px - y_hi_px)))


def _analog_segments(
    samples: list[Any], t_min: float, t_span: float, x0: float, pw: float,
    y_hi_px: float, y_lo_px: float, y_min: float, y_max: float, max_gap: float,
) -> tuple[list[str], list[tuple[float, float]]]:
    """Build piecewise linear path strings breaking cleanly across null/timeout dropouts."""
    t_span = t_span if (math.isfinite(t_span) and t_span > 0.0) else 1.0
    segs, gaps, cur, prev_t, drop_start = [], [], [], None, None
    for s in samples:
        if not isinstance(s, (list, tuple)) or len(s) < 2:
            continue
        t, v = _safe_float(s[0]), _safe_float(s[1])
        if t is None or v is None:
            if cur:
                segs.append(" ".join(cur)); cur = []
            if drop_start is None and t is not None:
                drop_start = prev_t if prev_t is not None else t
            prev_t = t if t is not None else prev_t
            continue
        if drop_start is not None:
            gaps.append((drop_start, t)); drop_start = None
        elif prev_t is not None and (t - prev_t) > max_gap and cur:
            segs.append(" ".join(cur)); cur = []; gaps.append((prev_t, t))
        px = x0 + ((t - t_min) / t_span) * pw
        py = _project_analog_y(v, y_min, y_max, y_hi_px, y_lo_px)
        cur.append(f'{"M" if not cur else "L"} {px:.1f} {py:.1f}')
        prev_t = t
    if cur:
        segs.append(" ".join(cur))
    return segs, gaps


def _digital_segments(
    samples: list[Any], t_min: float, t_span: float, x0: float, pw: float, y_top: float, lane_h: float,
) -> tuple[list[str], list[tuple[float, float]]]:
    """Build step-after orthogonal digital / Manchester II path segments breaking at None."""
    t_span = t_span if (math.isfinite(t_span) and t_span > 0.0) else 1.0
    segs, gaps, cur, prev_py, prev_t, drop_start = [], [], [], None, None, None
    y_lo, y_mid, y_hi = y_top + lane_h - DIGITAL_PAD_Y, y_top + lane_h / 2.0, y_top + DIGITAL_PAD_Y
    for s in samples:
        if not isinstance(s, (list, tuple)) or len(s) < 2:
            continue
        t, v = _safe_float(s[0]), _safe_float(s[1])
        if t is None or v is None:
            if cur:
                segs.append(" ".join(cur)); cur = []
            if drop_start is None and t is not None:
                drop_start = prev_t if prev_t is not None else t
            prev_py = None
            prev_t = t if t is not None else prev_t
            continue
        if drop_start is not None:
            gaps.append((drop_start, t)); drop_start = None
        px = x0 + ((t - t_min) / t_span) * pw
        py = y_hi if v > DIGITAL_LOGIC_THRESH else (y_lo if v < -DIGITAL_LOGIC_THRESH or v == 0 else y_mid)
        cur.append(f"M {px:.1f} {py:.1f}" if not cur else (f"H {px:.1f} V {py:.1f}" if (prev_py is not None and py != prev_py) else f"H {px:.1f}"))
        prev_py, prev_t = py, t
    if cur:
        segs.append(" ".join(cur))
    return segs, gaps


def _collect_scope_gaps(
    vis_ch: list[dict[str, Any]], t_min: float, t_span: float, x0: float, pw: float, wave_h: float, max_gap: float,
) -> list[tuple[float, float]]:
    raw_gaps: list[tuple[float, float]] = []
    for ch in vis_ch:
        samples = ch.get("samples", [])
        if ch.get("type") == "digital":
            _, g_list = _digital_segments(samples, t_min, t_span, x0, pw, 0.0, wave_h)
        else:
            y_min, y_max = _resolve_analog_domain(ch)
            _, g_list = _analog_segments(samples, t_min, t_span, x0, pw, PLOT_PAD_Y, wave_h - PLOT_PAD_Y, y_min, y_max, max_gap)
        raw_gaps.extend(g_list)
    tol = max(t_span * GAP_TOL_FRAC, t_span * (GAP_TOL_PX / pw))
    unique_gaps: list[tuple[float, float]] = []
    for gt0, gt1 in sorted(raw_gaps):
        if not unique_gaps or gt0 > unique_gaps[-1][1] + tol:
            unique_gaps.append((gt0, gt1))
        else:
            unique_gaps[-1] = (unique_gaps[-1][0], max(unique_gaps[-1][1], gt1))
    return unique_gaps


def _render_analog_channel(
    parts: list[str], ch: dict[str, Any], t_min: float, t_span: float,
    x0: float, pw: float, wave_top: float, wave_h: float, ly: float, lane_h: float, max_gap: float, rigor: str,
) -> tuple[list[str], list[tuple[float, float]]]:
    y_min, y_max = _resolve_analog_domain(ch)
    y_hi_px, y_lo_px = wave_top + PLOT_PAD_Y, ly + lane_h - PLOT_PAD_Y
    ym = wave_top + wave_h / 2.0
    is_bipolar = y_min < 0.0 < y_max
    y_mid_px = _project_analog_y(0.0, y_min, y_max, y_hi_px, y_lo_px) if is_bipolar else ym
    step = (y_max - y_min) / 2.0
    top_lbl = f"+{format_tick_numeral(y_max, step=step)}" if (is_bipolar and y_max > 0) else format_tick_numeral(y_max, step=step)
    bot_lbl = format_tick_numeral(y_min, step=step)
    mid_lbl = "0 ▶" if is_bipolar else format_tick_numeral(0.5 * (y_min + y_max), step=step)

    parts.append(f'<line x1="{x0}" y1="{y_mid_px:.1f}" x2="{x0 + pw}" y2="{y_mid_px:.1f}" stroke="var(--border-hairline)" stroke-width="{STROKE_HAIRLINE}" stroke-dasharray="{DASH_MIDLINE}"/>')
    for ty in (y_hi_px, y_mid_px, y_lo_px):
        parts.append(f'<line x1="{x0 - AXIS_TICK_LEN}" y1="{ty:.1f}" x2="{x0}" y2="{ty:.1f}" stroke="var(--border-strong)" stroke-width="{STROKE_AXIS}"/>')
    parts.append(halo_text(x0 - AXIS_LBL_PAD, wave_top + Y_LBL_MIN_SEP, top_lbl, anchor="end", size=FONT_SIZE_LABEL, fill="var(--text-secondary)", halo=False, attrs='data-axis="y"'))
    if (y_mid_px - y_hi_px >= Y_LBL_MIN_SEP and y_lo_px - y_mid_px >= Y_LBL_MIN_SEP) or not is_bipolar:
        parts.append(halo_text(x0 - AXIS_LBL_PAD, y_mid_px + PLOT_PAD_Y, mid_lbl, anchor="end", size=FONT_SIZE_LABEL, weight="700" if is_bipolar else "500", fill="var(--text-muted)" if is_bipolar else "var(--text-secondary)", halo=False, attrs='data-axis="y"'))
    parts.append(halo_text(x0 - AXIS_LBL_PAD, ly + lane_h - 3.0, bot_lbl, anchor="end", size=FONT_SIZE_LABEL, fill="var(--text-secondary)", halo=False, attrs='data-axis="y"'))

    if rigor in {"L2", "L3"}:
        thr_cands: list[dict[str, Any]] = []
        unit = str(ch.get("unit", "")).strip()
        for env in ch.get("threshold_envelopes", []):
            ev_val = _safe_float(env.get("value"))
            if ev_val is None:
                continue
            ev_y = _project_analog_y(ev_val, y_min, y_max, y_hi_px, y_lo_px)
            ecol = resolve_token(env.get("color"), "var(--status-danger)")
            parts.append(f'<line x1="{x0}" y1="{ev_y:.1f}" x2="{x0 + pw + THRES_OVERHANG_X:.1f}" y2="{ev_y:.1f}" stroke="{ecol}" stroke-width="{STROKE_PHASE}" stroke-dasharray="{DASH_THRES}"/>')
            txt = f"{f'{ev_val:+g}' if is_bipolar else f'{ev_val:g}'}\u00a0{unit}" if unit else (f"{ev_val:+g}" if is_bipolar else f"{ev_val:g}")
            thr_cands.append({"x": x0 + pw + THRES_LBL_PAD_X, "y": ev_y + PLOT_PAD_Y, "text": txt, "anchor": "start", "fill": ecol, "w": THRES_LBL_W})
        for th in avoid_label_overlaps(thr_cands, min_y=wave_top + 11.0, max_y=ly + lane_h - 3.0, step_y=THRES_STEP_Y):
            parts.append(halo_text(th["x"], th["y"], th["text"], anchor="start", size=FONT_SIZE_LABEL, weight="700", fill=th["fill"], halo=False))

    return _analog_segments(ch.get("samples", []), t_min, t_span, x0, pw, y_hi_px, y_lo_px, y_min, y_max, max_gap)


def _render_cursor_overlays(
    parts: list[str], cursor_xs: list[tuple[float, str, str]],
    unique_gaps: list[tuple[float, float]], has_dropouts: bool,
    t_min: float, t_span: float, t_unit: str, x0: float, pw: float, y0: float,
) -> None:
    cy_lbl = 14.0 if has_dropouts else (y0 - 8.0)
    if len(cursor_xs) == 1:
        cx, ccol, clbl = cursor_xs[0]
        half_w = len(clbl) * CHAR_ADV_HALF + 6.0
        parts.append(halo_text(max(x0 + half_w, min(SVG_X_MAX - half_w, cx)), cy_lbl, clbl, anchor="middle", size=FONT_SIZE_LABEL, weight="700", fill=ccol, math=True))
    elif len(cursor_xs) >= 2:
        (ax, acol, albl), (bx, bcol, blbl) = sorted(cursor_xs, key=lambda c: c[0])[:2]
        wa, wb = len(albl) * CHAR_ADV_FULL + 8.0, len(blbl) * CHAR_ADV_FULL + 8.0
        if (bx - wb / 2.0) - (ax + wa / 2.0) < 10.0 or bx + wb / 2.0 > SVG_X_MAX or ax - wa / 2.0 < x0:
            tax = max(x0 + wa, min(710.0 - wb - 12.0, ax - PLOT_PAD_Y))
            tbx = max(tax + 10.0, min(SVG_X_MAX - wb, bx + PLOT_PAD_Y))
            parts.append(halo_text(tax, cy_lbl, albl, anchor="end", size=FONT_SIZE_LABEL, weight="700", fill=acol, math=True))
            parts.append(halo_text(tbx, cy_lbl, blbl, anchor="start", size=FONT_SIZE_LABEL, weight="700", fill=bcol, math=True))
        else:
            parts.append(halo_text(ax, cy_lbl, albl, anchor="middle", size=FONT_SIZE_LABEL, weight="700", fill=acol, math=True))
            parts.append(halo_text(bx, cy_lbl, blbl, anchor="middle", size=FONT_SIZE_LABEL, weight="700", fill=bcol, math=True))
    if has_dropouts:
        span_y = y0 - GAP_TOL_PX
        for gt0, gt1 in unique_gaps:
            gx0, gx1 = x0 + ((gt0 - t_min) / t_span) * pw, x0 + ((gt1 - t_min) / t_span) * pw
            parts.append(f'<line x1="{gx0:.1f}" y1="{span_y - 4:.1f}" x2="{gx0:.1f}" y2="{span_y + 3:.1f}" stroke="var(--status-danger)" stroke-width="{STROKE_NODE}"/>')
            parts.append(f'<line x1="{gx1:.1f}" y1="{span_y - 4:.1f}" x2="{gx1:.1f}" y2="{span_y + 3:.1f}" stroke="var(--status-danger)" stroke-width="{STROKE_NODE}"/>')
            parts.append(f'<line x1="{gx0:.1f}" y1="{span_y:.1f}" x2="{gx1:.1f}" y2="{span_y:.1f}" stroke="var(--status-danger)" stroke-width="{STROKE_PHASE}"/>')
            parts.append(svg_knockout_label((gx0 + gx1) / 2.0, span_y - GAP_TOL_PX, f"DROPOUT {_format_gap_dur(gt1 - gt0)}\u00a0{t_unit}", anchor="middle", size=FONT_SIZE_LABEL, weight="700", fill="var(--status-danger)", surface_fill="var(--bg-surface)", x_bounds=(x0 + PLOT_PAD_Y, x0 + pw - PLOT_PAD_Y), math=False))


def _resolve_timebase(tb: dict[str, Any], vis_ch: list[dict[str, Any]]) -> tuple[float, float]:
    dom = tb.get("domain")
    if isinstance(dom, (list, tuple)) and len(dom) >= 2:
        lo, hi = _safe_float(dom[0]), _safe_float(dom[1])
        if lo is not None and hi is not None and hi > lo:
            return lo, hi - lo
    t_min = _safe_float(tb.get("start_time")) or 0.0
    t_span = _safe_float(tb.get("total_span_us", tb.get("total_span", DEFAULT_TIME_SPAN)))
    if t_span is not None and t_span > 0.0:
        return t_min, t_span
    ts = [ft for ch in vis_ch for s in ch.get("samples", []) if isinstance(s, (list, tuple)) and s and (ft := _safe_float(s[0])) is not None]
    return (min(ts), max(ts) - min(ts)) if len(ts) >= 2 and max(ts) > min(ts) else (t_min, 1.0)


def _render_scope_lane(
    parts: list[str], idx: int, ch: dict[str, Any], ly: float, lane_h: float, hdr_h: float,
    x0: float, pw: float, t_min: float, t_span: float, t_sc: dict[str, Any],
    minor_cls: str, max_gap: float, rigor: str, cursor_xs: list[tuple[float, str, str]],
) -> dict[str, Any]:
    wave_top, wave_h = ly + hdr_h, lane_h - hdr_h
    t_max = t_min + t_span
    col = resolve_token(ch.get("trace_color"), SERIES_STYLES[idx % len(SERIES_STYLES)]["stroke"])
    parts.append(f'<rect data-role="channel" x="{x0}" y="{ly:.1f}" width="{pw}" height="{lane_h:.1f}" fill="var(--bg-surface)" stroke="var(--border-strong)" stroke-width="{STROKE_AXIS}"/>')
    parts.append(f'<rect data-role="channel-hdr" x="{x0 + HDR_INSET:.1f}" y="{ly + HDR_INSET:.1f}" width="{pw - 1:.1f}" height="{hdr_h - HDR_INSET:.1f}" fill="var(--bg-elevated)"/>')
    parts.append(f'<line x1="{x0}" y1="{wave_top:.1f}" x2="{x0 + pw}" y2="{wave_top:.1f}" stroke="var(--border-hairline)" stroke-width="{STROKE_HAIRLINE}"/>')
    for xm in t_sc["minors"]:
        if t_min <= xm <= t_max:
            px = x0 + ((xm - t_min) / t_span) * pw
            parts.append(f'<line class="{minor_cls}" x1="{px:.1f}" y1="{wave_top:.1f}" x2="{px:.1f}" y2="{ly + lane_h:.1f}" stroke="var(--border-hairline)" stroke-width="{STROKE_MINOR_GRID}" stroke-dasharray="{DASH_MINOR_GRID}"/>')
    for xmaj in t_sc["majors"]:
        if t_min - TIME_CMP_EPS <= xmaj <= t_max + TIME_CMP_EPS:
            px = x0 + ((xmaj - t_min) / t_span) * pw
            parts.append(f'<line x1="{px:.1f}" y1="{wave_top:.1f}" x2="{px:.1f}" y2="{ly + lane_h:.1f}" stroke="var(--border-hairline)" stroke-width="{STROKE_HAIRLINE}"/>')
    parts.append(halo_text(x0 - 8.0, ly + 15.0, str(ch.get("id", f"CH{idx + 1}")).upper(), anchor="end", size=FONT_SIZE_LABEL, weight="700", fill=col, halo=False))
    ch_hdr = f'{ch.get("name", "")} ({ch.get("quantity_calculus", ch.get("unit", ""))})'
    parts.append(f'<text x="{x0 + 8.0:.1f}" y="{ly + 15.0:.1f}" text-anchor="start" font-family="var(--font-mono)" font-size="{FONT_SIZE_LABEL}" font-weight="600" fill="var(--text-primary)">{format_math_svg(ch_hdr, MATH_GLYPH_W)}</text>')

    samples = ch.get("samples", [])
    if ch.get("type") == "digital":
        has_neg = any(isinstance(s, (list, tuple)) and len(s) >= 2 and (fv := _safe_float(s[1])) is not None and fv < 0 for s in samples)
        parts.append(f'<line x1="{x0 - AXIS_TICK_LEN}" y1="{wave_top + DIGITAL_PAD_Y:.1f}" x2="{x0}" y2="{wave_top + DIGITAL_PAD_Y:.1f}" stroke="var(--border-strong)" stroke-width="{STROKE_AXIS}"/>')
        parts.append(f'<line x1="{x0 - AXIS_TICK_LEN}" y1="{ly + lane_h - DIGITAL_PAD_Y:.1f}" x2="{x0}" y2="{ly + lane_h - DIGITAL_PAD_Y:.1f}" stroke="var(--border-strong)" stroke-width="{STROKE_AXIS}"/>')
        parts.append(halo_text(x0 - AXIS_LBL_PAD, wave_top + 14.0, "+1" if has_neg else "1", anchor="end", size=FONT_SIZE_LABEL, fill="var(--text-secondary)", halo=False, attrs='data-axis="y"'))
        if has_neg:
            parts.append(halo_text(x0 - AXIS_LBL_PAD, wave_top + wave_h / 2.0 + PLOT_PAD_Y, "0 ▶", anchor="end", size=FONT_SIZE_LABEL, weight="700", fill="var(--text-muted)", halo=False, attrs='data-axis="y"'))
        parts.append(halo_text(x0 - AXIS_LBL_PAD, ly + lane_h - 6.0, "-1" if has_neg else "0", anchor="end", size=FONT_SIZE_LABEL, fill="var(--text-secondary)", halo=False, attrs='data-axis="y"'))
        segs, gaps = _digital_segments(samples, t_min, t_span, x0, pw, wave_top, wave_h)
    else:
        segs, gaps = _render_analog_channel(parts, ch, t_min, t_span, x0, pw, wave_top, wave_h, ly, lane_h, max_gap, rigor)

    for gt0, gt1 in (gaps if rigor in {"L2", "L3"} else []):
        gx0, gx1 = x0 + ((gt0 - t_min) / t_span) * pw, x0 + ((gt1 - t_min) / t_span) * pw
        parts.append(f'<rect data-role="dropout-zone" x="{gx0:.1f}" y="{wave_top + 1:.1f}" width="{max(MIN_SPAN_PX, gx1 - gx0):.1f}" height="{wave_h - 2:.1f}" fill="var(--status-err-bg)" opacity="{DROPOUT_OPACITY}"/>')
    for cx, ccol, _ in cursor_xs:
        parts.append(f'<line x1="{cx:.1f}" y1="{wave_top:.1f}" x2="{cx:.1f}" y2="{ly + lane_h:.1f}" stroke="{ccol}" stroke-width="{STROKE_CURSOR}" stroke-dasharray="{DASH_DASHED}"/>')
    if segs:
        parts.append(f'<path d="{" ".join(segs)}" fill="none" stroke="{col}" stroke-width="{STROKE_TRACE}" stroke-linejoin="round"/>')
    return {"id": ch.get("id", f"ch{idx + 1}"), "name": ch.get("name", ""), "unit": ch.get("unit", ""), "samples": samples}


def _compile_scope(spec: dict[str, Any], rigor: str, medium: str) -> str:
    """Compile multi-channel time-synced HIL oscilloscope & Manchester II traces."""
    tb = spec.get("timebase", {})
    t_unit = str(tb.get("unit", "µs"))
    channels = spec.get("channels", [])
    vis_ch = channels[:1] if rigor == "L1" else channels
    t_min, t_span = _resolve_timebase(tb, vis_ch)
    t_max = t_min + t_span

    x0, pw, lane_h, hdr_h, lane_gap = SCOPE_X0, SCOPE_PLOT_W, SCOPE_LANE_H, SCOPE_HDR_H, SCOPE_LANE_GAP
    wave_h = lane_h - hdr_h
    t_sc = compute_linear_125_scale(t_min, t_max, target_ticks=SCOPE_TIME_TICKS)
    nom_dt = _safe_float(tb.get("nominal_dt"))
    mult = _safe_float(spec.get("dropout_handling", {}).get("detection_multiplier"))
    max_gap = max(MIN_GAP_DT, (nom_dt if (nom_dt and nom_dt > 0) else t_span / DEFAULT_DT_DIV) * (mult if (mult and mult > 0) else DEFAULT_GAP_MULT))

    cursors = spec.get("cursors", {}) if rigor == "L3" else {}
    cursor_xs: list[tuple[float, str, str]] = []
    for ck in ("cursor_a", "cursor_b"):
        if (cur := cursors.get(ck)) and (ct := _safe_float(cur.get("time_us", cur.get("time", 0.0)))) is not None:
            cursor_xs.append((x0 + ((ct - t_min) / t_span) * pw, resolve_token(cur.get("stroke_color"), "var(--accent-primary)"), f'{cur.get("label", ck)}: {ct:.2f}\u00a0{t_unit}'))

    unique_gaps = _collect_scope_gaps(vis_ch, t_min, t_span, x0, pw, wave_h, max_gap)
    has_dropouts = bool(unique_gaps) and rigor in {"L2", "L3"}
    y0 = SCOPE_Y0_BOTH if (has_dropouts and cursor_xs) else (SCOPE_Y0_ONE if (has_dropouts or cursor_xs) else SCOPE_Y0_BASE)
    tot_h = len(vis_ch) * lane_h + max(0, len(vis_ch) - 1) * lane_gap
    vb_h = int(y0 + tot_h + SCOPE_BOT_PAD)

    parts = [f'<svg class="qe-svg qe-svg-720 qe-waveform-svg" data-qe-scope="true" tabindex="0" viewBox="0 0 {SVG_VIEWBOX_W} {vb_h}" role="img" aria-label="{esc(spec.get("metadata", {}).get("title", "Multi-Channel Scope"))}">']
    for xm in t_sc["minors"]:
        if t_min <= xm <= t_max:
            px = x0 + ((xm - t_min) / t_span) * pw
            parts.append(f'<line x1="{px:.1f}" y1="{y0 + tot_h}" x2="{px:.1f}" y2="{y0 + tot_h + AXIS_TICK_LEN}" stroke="var(--border-strong)" stroke-width="{STROKE_HAIRLINE}"/>')
    for xmaj in t_sc["majors"]:
        if t_min - TIME_CMP_EPS <= xmaj <= t_max + TIME_CMP_EPS:
            px = x0 + ((xmaj - t_min) / t_span) * pw
            parts.append(halo_text(px, y0 + tot_h + SCOPE_XTICK_OFF, format_tick_numeral(xmaj, step=t_sc["step"]), anchor="middle", size=FONT_SIZE_LABEL, fill="var(--text-secondary)", halo=False, attrs='data-axis="x"'))
    parts.append(halo_text(max(140.0, min(580.0, x0 + pw / 2.0)), y0 + tot_h + SCOPE_XTITLE_OFF, tb.get("quantity_calculus", f"t / {t_unit}"), anchor="middle", size=FONT_SIZE_AXIS_TITLE, weight="700", fill="var(--text-primary)", halo=False, math=True))

    minor_cls = "qe-grid-minor" if medium == "m1" else "qe-grid-minor qe-m1-only"
    scope_meta_channels = [_render_scope_lane(parts, idx, ch, y0 + idx * (lane_h + lane_gap), lane_h, hdr_h, x0, pw, t_min, t_span, t_sc, minor_cls, max_gap, rigor, cursor_xs) for idx, ch in enumerate(vis_ch)]
    _render_cursor_overlays(parts, cursor_xs, unique_gaps, has_dropouts, t_min, t_span, t_unit, x0, pw, y0)
    parts.append(f'<line class="qe-live-cursor" x1="{x0}" y1="{y0}" x2="{x0}" y2="{y0 + tot_h}" stroke="var(--accent-focal)" stroke-width="{STROKE_NODE}" visibility="hidden"/>')
    parts.append("</svg>")

    delta_banner = ""
    if rigor == "L3" and (ca := cursors.get("cursor_a")) and (cb := cursors.get("cursor_b")):
        ta, tb_v = _safe_float(ca.get("time_us", ca.get("time", 0.0))), _safe_float(cb.get("time_us", cb.get("time", 0.0)))
        if ta is not None and tb_v is not None:
            dt = abs(tb_v - ta)
            delta_banner = f'T_A = {ta:.2f}\u00a0{t_unit}  |  T_B = {tb_v:.2f}\u00a0{t_unit}  |  Δt = {dt:.2f}\u00a0{t_unit}{_format_freq_reciprocal(dt, t_unit)}'

    meta_json = json.dumps({"t_min": t_min, "t_span": t_span, "t_unit": t_unit, "max_gap": max_gap, "x0": x0, "pw": pw, "channels": scope_meta_channels}, separators=(",", ":"), allow_nan=False).replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    def_msg = esc(delta_banner.replace("T_A", "TA").replace("T_B", "TB")) if delta_banner else "Hover, drag, or use Left/Right keys across channels to inspect timebase samples"
    def_html = format_math_html(delta_banner) if delta_banner else def_msg
    readout = f'<div class="qe-scope-readout va-nums" data-default="{def_msg}" aria-live="polite">{def_html}</div>'
    return f'<div class="va-figure-scroll qe-scope-scroll" tabindex="0" role="region" aria-label="{esc(spec.get("metadata", {}).get("title", "Scope"))}">{"".join(parts)}</div>{readout}<script type="application/json" class="qe-scope-data">{meta_json}</script>'


def compile_waveform(spec: dict[str, Any], rigor: str | None = None, medium: str = "m2", theme: str = "white", chrome: str = "bench") -> str:
    """Compile Modality 5 (urn:quiet-ui:schema:v9:waveform) into HTML/SVG."""
    meta = spec.get("metadata", {})
    eff_rigor = (rigor or meta.get("rigor_level", "L3")).upper()
    kind = spec.get("waveform_kind", "scope")
    parts: list[str] = [f'<div class="qe-waveform-wrap" data-rigor="{esc(eff_rigor)}" data-medium="{esc(medium)}">']
    cond = render_test_condition_strip(spec.get("test_environment"), eff_rigor)
    if cond:
        parts.append(cond)
    if kind == "day_arc":
        parts.append(f'<div class="va-figure-scroll" tabindex="0" role="region" aria-label="{esc(meta.get("title", "Day Arc"))}">{_compile_day_arc(spec)}</div>')
    elif kind == "sequence":
        parts.append(f'<div class="va-figure-scroll" tabindex="0" role="region" aria-label="{esc(meta.get("title", "Sequence Diagram"))}">{_compile_sequence(spec)}</div>')
    elif kind == "strip_chart":
        parts.append(compile_strip_chart_block(spec, eff_rigor, medium, chrome=chrome))
    else:
        parts.append(_compile_scope(spec, eff_rigor, medium))
    parts.append("</div>")
    return "\n".join(parts)
