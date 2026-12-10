# SPDX-License-Identifier: Apache-2.0
"""Quiet UI Pillar 2 — Waterfall & Dumbbell Comparison Sub-Compilers."""

from __future__ import annotations

import math
from typing import Any

from .svg_labels import halo_text, svg_knockout_label
from .tokens_and_scales import (
    SERIES_STYLES,
    compute_linear_125_scale,
    esc,
    finite_float,
    format_math_svg,
    format_tick_numeral,
    resolve_token,
)


TARGET_TICKS = 5
AXIS_SW = 1.1
GRID_SW = 0.9
TICK_LABEL_OFFSET_X = 8
Y_TICK_LABEL_OFFSET_Y = 4
TICK_FONT_SIZE = 11.5
AXIS_TITLE_FONT_SIZE = 12.0
MATH_SVG_FONT_SIZE = 9.2
MIDPOINT_DIVISOR = 2.0
DOMAIN_PAIR_LEN = 2

WATERFALL_CONSERVATION_TOL = 1e-4
WATERFALL_DOMAIN_PAD_SCALE = 1.12
WATERFALL_BOX = (78.0, 26.0, 536.0, 206.0)
WATERFALL_VIEWBOX = (640, 304)
WATERFALL_MAX_BAR_W = 68.0
WATERFALL_BAR_SLOT_RATIO = 0.62
WATERFALL_MIN_BAR_H = 4.0
WATERFALL_BAR_RX = 3
WATERFALL_BAR_SW = 1.6
WATERFALL_VAL_TOP_PAD = 12.0
WATERFALL_VAL_BOT_PAD = 8.0
WATERFALL_VAL_BELOW_DY = 14.0
WATERFALL_VAL_BELOW_CLEAR = 22.0
WATERFALL_VAL_ABOVE_DY = 7.0
WATERFALL_WRAP_MIN_WORDS = 2
WATERFALL_WRAP_MIN_CHARS = 9
WATERFALL_X_LABEL_WRAP_Y = 18.0
WATERFALL_X_LABEL_WRAP_DY = 17
WATERFALL_X_LABEL_Y = 19.0
WATERFALL_CONNECTOR_SW = 1
WATERFALL_CONNECTOR_DASH = "3,3"
WATERFALL_ENV_PAD_Y = 12.0
WATERFALL_ENV_SW = 1.6
WATERFALL_ENV_DASH = "6,3"
WATERFALL_ENV_LABEL_X_FRAC = 0.48
WATERFALL_ENV_LABEL_DY = 4.0
WATERFALL_ENV_LABEL_X_PAD = 8.0
WATERFALL_Y_TITLE_X = 20

DUMBBELL_ZERO_SNAP_FRAC = 0.25
DUMBBELL_PAD_FRAC = 0.15
DUMBBELL_BOX = (84.0, 44.0, 600.0, 178.0)
DUMBBELL_VIEWBOX = (720, 278)
DUMBBELL_DENSE_THRESHOLD = 8
DUMBBELL_SLOT_CENTER = 0.5
DUMBBELL_STEM_SW = 2.0
DUMBBELL_BEFORE_R = 4.5
DUMBBELL_BEFORE_SW = 1.6
DUMBBELL_AFTER_R = 4.8
DUMBBELL_AFTER_SW = 1.2
DUMBBELL_VAL_OFFSET_Y = 18.0
DUMBBELL_VAL_MIN_Y = 14.0
DUMBBELL_STAGGER_MOD = 2
DUMBBELL_X_LABEL_DY = 18.0
DUMBBELL_X_LABEL_STAGGER_DY = 34.0
DUMBBELL_POLY_MIN_PTS = 2
DUMBBELL_BEFORE_POLY_SW = 1.3
DUMBBELL_BEFORE_POLY_DASH = "4,3"
DUMBBELL_AFTER_POLY_SW = 1.8
DUMBBELL_Y_TITLE_X = 20

FOREST_LAYOUT = (180.0, 22.0, 240.0, 28.0)
FOREST_MIN_PH = 72.0
FOREST_BOTTOM_PAD = 48.0
FOREST_VIEWBOX_W = 560
FOREST_X_TICK_DY = 18.0
FOREST_NULL_SW = 1.4
FOREST_NULL_DASH = "5,3"
FOREST_FRAME_SW = 1
FOREST_X_TITLE_DY = 38.0
FOREST_ROW_CENTER = 0.5
FOREST_LABEL_FONT_SIZE = 12.8
FOREST_ROW_TEXT_DY = 4.0
FOREST_CI_SW = 1.8
FOREST_CI_CAP_HALF = 4
FOREST_CI_CAP_SW = 1.4
FOREST_POOLED_HALF_W = 7
FOREST_POOLED_HALF_H = 6
FOREST_MARKER_SW = 1
FOREST_SQUARE_HALF = 4
FOREST_SQUARE_SIZE = 8
FOREST_ROW_LABEL_PAD = 8.0

STACKED_BOX = (66.0, 22.0, 550.0, 212.0)
STACKED_VIEWBOX = (640, 296)
STACKED_MIN_BAR_W = 4.0
STACKED_BAR_SLOT_RATIO = 0.68
STACKED_EPSILON = 1e-9
STACKED_MIN_BAR_H = 1.5
STACKED_BAR_RX = 1.5
STACKED_BAR_OPACITY = 0.92
STACKED_DENSE_CAT_THRESHOLD = 8
STACKED_DENSE_TICK_STEP = 4
STACKED_SLOT_CENTER = 0.5
STACKED_X_TICK_DY = 18.0
STACKED_LINE_SW = 2.1
STACKED_ENV_PAD_Y = 10.0
STACKED_ENV_SW = 1.2
STACKED_ENV_DASH = "5,3"
STACKED_ENV_LABEL_X_FRAC = 0.72
STACKED_ENV_LABEL_DY = 5.0
STACKED_ENV_LABEL_X_PAD = 8.0
STACKED_X_TITLE_DY = 38.0
STACKED_Y_TITLE_X = 18
STACKED_MATH_SVG_FONT_SIZE = 9.0


def _proj_lin_y(val: float, sc: dict[str, Any], y0: float, ph: float) -> float:
    span = sc["max"] - sc["min"]
    return y0 + ph - ((val - sc["min"]) / (span if span else 1.0)) * ph


def compile_waterfall(spec: dict[str, Any], rigor: str, medium: str) -> str:
    """Compile SLA waterfall budget with 1-2-5 ticks, signed spans, and step connectors."""
    steps = spec.get("steps", [])
    unit = str(spec.get("axes", {}).get("y_axis", {}).get("unit", "ps"))
    y_lbl = spec.get("axes", {}).get("y_axis", {}).get("quantity_calculus", f"Budget / {unit}")
    running, spans, bounds = 0.0, [], [0.0]
    for s in steps:
        raw_v = s.get("delta") if "delta" in s else s.get("value")
        v = finite_float(raw_v, 0.0)
        assert v is not None
        lbl = str(s.get("label") or "")
        kind = s.get("kind", "delta")
        if kind in {"start", "total"}:
            if kind == "total" and ("value" in s or "delta" in s) and abs(v - running) > WATERFALL_CONSERVATION_TOL:
                raise ValueError(f"Waterfall conservation violated at '{lbl}': expected {running:.4f}, got {v:.4f}")
            lo, hi = min(0.0, v), max(0.0, v)
            spans.append((lo, hi, v, kind, lbl))
            running = v
        else:
            nxt = running + v
            lo, hi = min(running, nxt), max(running, nxt)
            spans.append((lo, hi, v, kind, lbl))
            running = nxt
        bounds.extend((lo, hi))

    envs = spec.get("envelopes") or [] if rigor in {"L2", "L3"} else []
    for env in envs:
        tv = finite_float(env.get("threshold_value"))
        if tv is not None:
            bounds.append(tv)
    lo_b, hi_b = min(bounds), max(bounds)
    if lo_b == hi_b:
        hi_b = lo_b + 1.0
    sc = compute_linear_125_scale(
        lo_b * (WATERFALL_DOMAIN_PAD_SCALE if lo_b < 0 else 1.0),
        hi_b * (WATERFALL_DOMAIN_PAD_SCALE if hi_b > 0 else 1.0),
        target_ticks=TARGET_TICKS,
    )

    x0, y0, pw, ph = WATERFALL_BOX
    parts: list[str] = [f'<svg class="qe-svg qe-svg-640" viewBox="0 0 {WATERFALL_VIEWBOX[0]} {WATERFALL_VIEWBOX[1]}" role="img" aria-label="{esc(spec.get("metadata", {}).get("title", "Waterfall Plot"))}">']
    for yv in sc["majors"]:
        py = _proj_lin_y(yv, sc, y0, ph)
        parts.append(f'<line x1="{x0}" y1="{py:.1f}" x2="{x0 + pw}" y2="{py:.1f}" stroke="var(--border-hairline)" stroke-width="{GRID_SW}"/>')
        parts.append(halo_text(x0 - TICK_LABEL_OFFSET_X, py + Y_TICK_LABEL_OFFSET_Y, format_tick_numeral(yv, step=sc["step"]), anchor="end", size=TICK_FONT_SIZE, fill="var(--text-secondary)", halo=False))
    y_axis_base = _proj_lin_y(0.0, sc, y0, ph) if sc["min"] <= 0.0 <= sc["max"] else (y0 + ph)
    parts.append(f'<line x1="{x0}" y1="{y0}" x2="{x0}" y2="{y0 + ph}" stroke="var(--text-primary)" stroke-width="{AXIS_SW}"/>')
    parts.append(f'<line x1="{x0}" y1="{y_axis_base:.1f}" x2="{x0 + pw}" y2="{y_axis_base:.1f}" stroke="var(--text-primary)" stroke-width="{AXIS_SW}"/>')

    slot = pw / max(len(spans), 1)
    bw = min(WATERFALL_MAX_BAR_W, slot * WATERFALL_BAR_SLOT_RATIO)
    sep = "" if unit in {"%", "°"} else "\u00a0"
    for i, (lo, hi, val, kind, lbl) in enumerate(spans):
        bx = x0 + i * slot + (slot - bw) / MIDPOINT_DIVISOR
        cx = bx + bw / MIDPOINT_DIVISOR
        yt = _proj_lin_y(hi, sc, y0, ph)
        yb = _proj_lin_y(lo, sc, y0, ph)
        bh = max(WATERFALL_MIN_BAR_H, yb - yt)
        fill = "var(--status-ok-bg)" if kind == "total" else ("var(--tint-indigo-bg)" if val < 0 else "var(--bg-card)")
        stroke = "var(--status-ok)" if kind == "total" else ("var(--accent-focal)" if val < 0 else "var(--border-strong)")
        lbl_col = "var(--status-ok)" if kind == "total" else ("var(--accent-focal)" if val < 0 else "var(--text-primary)")
        parts.append(f'<rect data-role="bar" x="{bx:.1f}" y="{yt:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="{WATERFALL_BAR_RX}" fill="{fill}" stroke="{stroke}" stroke-width="{WATERFALL_BAR_SW}"/>')
        val_txt = f"{val:+.1f}{sep}{unit}" if kind == "delta" else f"{val:.1f}{sep}{unit}"
        ly = max(y0 + WATERFALL_VAL_TOP_PAD, min(y0 + ph - WATERFALL_VAL_BOT_PAD, (yb + WATERFALL_VAL_BELOW_DY if (val < 0 and yb + WATERFALL_VAL_BELOW_CLEAR < y0 + ph) else yt - WATERFALL_VAL_ABOVE_DY)))
        parts.append(halo_text(cx, ly, val_txt, anchor="middle", size=TICK_FONT_SIZE, weight="700", fill=lbl_col))
        words = lbl.split()
        if len(words) >= WATERFALL_WRAP_MIN_WORDS and len(lbl) > WATERFALL_WRAP_MIN_CHARS:
            mid = len(words) // WATERFALL_WRAP_MIN_WORDS
            l1, l2 = " ".join(words[:mid]), " ".join(words[mid:])
            parts.append(
                f'<text x="{cx:.1f}" y="{y0 + ph + WATERFALL_X_LABEL_WRAP_Y:.1f}" text-anchor="middle" font-family="var(--font-mono)" '
                f'font-size="{TICK_FONT_SIZE}" font-weight="500" fill="var(--text-secondary)">'
                f'<tspan x="{cx:.1f}">{esc(l1)}</tspan><tspan x="{cx:.1f}" dy="{WATERFALL_X_LABEL_WRAP_DY}">{esc(l2)}</tspan></text>'
            )
        else:
            parts.append(halo_text(cx, y0 + ph + WATERFALL_X_LABEL_Y, lbl, anchor="middle", size=TICK_FONT_SIZE, fill="var(--text-secondary)", halo=False))
        if i < len(spans) - 1:
            run_end = lo if val < 0 else hi
            end_y = _proj_lin_y(run_end, sc, y0, ph)
            nx = x0 + (i + 1) * slot + (slot - bw) / MIDPOINT_DIVISOR
            parts.append(f'<line x1="{bx + bw:.1f}" y1="{end_y:.1f}" x2="{nx:.1f}" y2="{end_y:.1f}" stroke="var(--border-strong)" stroke-width="{WATERFALL_CONNECTOR_SW}" stroke-dasharray="{WATERFALL_CONNECTOR_DASH}"/>')

    for env in envs:
        raw_thr = env.get("threshold_value")
        if raw_thr is None or not math.isfinite(float(raw_thr)):
            continue
        thr = float(raw_thr)
        ey = max(y0 + WATERFALL_ENV_PAD_Y, min(y0 + ph - WATERFALL_ENV_PAD_Y, _proj_lin_y(thr, sc, y0, ph)))
        parts.append(f'<line x1="{x0}" y1="{ey:.1f}" x2="{x0 + pw}" y2="{ey:.1f}" stroke="var(--status-danger)" stroke-width="{WATERFALL_ENV_SW}" stroke-dasharray="{WATERFALL_ENV_DASH}"/>')
        parts.append(svg_knockout_label(x0 + pw * WATERFALL_ENV_LABEL_X_FRAC, ey + WATERFALL_ENV_LABEL_DY, f'{env.get("label", "Ceiling")} ({thr:g}{sep}{unit})', anchor="middle", size=TICK_FONT_SIZE, weight="700", fill="var(--status-danger)", surface_fill="var(--bg-surface)", x_bounds=(x0 + WATERFALL_ENV_LABEL_X_PAD, x0 + pw - WATERFALL_ENV_LABEL_X_PAD), math=False))
    parts.append(f'<text x="{WATERFALL_Y_TITLE_X}" y="{y0 + ph / MIDPOINT_DIVISOR:.1f}" transform="rotate(-90 {WATERFALL_Y_TITLE_X} {y0 + ph / MIDPOINT_DIVISOR:.1f})" text-anchor="middle" font-family="var(--font-mono)" font-size="{AXIS_TITLE_FONT_SIZE}" font-weight="700" fill="var(--text-primary)">{format_math_svg(y_lbl, MATH_SVG_FONT_SIZE)}</text>')
    parts.append("</svg>")
    return "\n".join(parts)


def compile_dumbbell(spec: dict[str, Any]) -> str:
    """Compile sector comparison dumbbell chart supporting signed negative/positive ranges."""
    items = spec.get("dumbbells", [])
    unit = str(spec.get("axes", {}).get("y_axis", {}).get("unit", "Gbps"))
    y_lbl = spec.get("axes", {}).get("y_axis", {}).get("quantity_calculus", f"Throughput / {unit}")
    vals = [float(it["before"]) for it in items] + [float(it["after"]) for it in items]
    lo_raw, hi_raw = (min(vals), max(vals)) if vals else (0.0, 1.0)
    span_raw = (hi_raw - lo_raw) or abs(hi_raw) or 1.0
    ax_map = spec.get("axes", {})
    dom = ax_map.get("y_axis", {}).get("domain") or ax_map.get("x_axis", {}).get("domain")
    if isinstance(dom, (list, tuple)) and len(dom) == DOMAIN_PAIR_LEN:
        lo_d, hi_d = float(dom[0]), float(dom[1])
    else:
        lo_d = 0.0 if (0.0 < lo_raw <= hi_raw * DUMBBELL_ZERO_SNAP_FRAC) else (lo_raw - span_raw * DUMBBELL_PAD_FRAC)
        hi_d = hi_raw + span_raw * DUMBBELL_PAD_FRAC
    sc = compute_linear_125_scale(lo_d, hi_d, target_ticks=TARGET_TICKS)
    x0, y0, pw, ph = DUMBBELL_BOX
    parts: list[str] = [f'<svg class="qe-svg qe-svg-720" viewBox="0 0 {DUMBBELL_VIEWBOX[0]} {DUMBBELL_VIEWBOX[1]}" role="img" aria-label="{esc(spec.get("metadata", {}).get("title", "Dumbbell Plot"))}">']
    for yv in sc["majors"]:
        py = _proj_lin_y(yv, sc, y0, ph)
        parts.append(f'<line x1="{x0}" y1="{py:.1f}" x2="{x0 + pw}" y2="{py:.1f}" stroke="var(--border-hairline)" stroke-width="{GRID_SW}"/>')
        parts.append(halo_text(x0 - TICK_LABEL_OFFSET_X, py + Y_TICK_LABEL_OFFSET_Y, format_tick_numeral(yv, step=sc["step"]), anchor="end", size=TICK_FONT_SIZE, fill="var(--text-secondary)", halo=False))
    parts.append(f'<line x1="{x0}" y1="{y0}" x2="{x0}" y2="{y0 + ph}" stroke="var(--text-primary)" stroke-width="{AXIS_SW}"/>')
    parts.append(f'<line x1="{x0}" y1="{y0 + ph}" x2="{x0 + pw}" y2="{y0 + ph}" stroke="var(--text-primary)" stroke-width="{AXIS_SW}"/>')

    slot = pw / max(len(items), 1)
    dense = len(items) > DUMBBELL_DENSE_THRESHOLD
    b_pts, a_pts, markers, labels = [], [], [], []
    sep = "" if unit in {"%", "°"} else "\u00a0"
    for i, it in enumerate(items):
        cx = x0 + (i + DUMBBELL_SLOT_CENTER) * slot
        yb = _proj_lin_y(float(it["before"]), sc, y0, ph)
        ya = _proj_lin_y(float(it["after"]), sc, y0, ph)
        b_pts.append(f"{cx:.1f},{yb:.1f}")
        a_pts.append(f"{cx:.1f},{ya:.1f}")
        markers.append(f'<line x1="{cx:.1f}" y1="{yb:.1f}" x2="{cx:.1f}" y2="{ya:.1f}" stroke="var(--border-strong)" stroke-width="{DUMBBELL_STEM_SW}"/>')
        markers.append(f'<circle cx="{cx:.1f}" cy="{yb:.1f}" r="{DUMBBELL_BEFORE_R}" fill="var(--bg-canvas)" stroke="var(--text-muted)" stroke-width="{DUMBBELL_BEFORE_SW}"/>')
        markers.append(f'<circle cx="{cx:.1f}" cy="{ya:.1f}" r="{DUMBBELL_AFTER_R}" fill="var(--accent-focal)" stroke="var(--bg-canvas)" stroke-width="{DUMBBELL_AFTER_SW}"/>')
        val_txt = f'{float(it["after"]):.1f}' if dense else f'{float(it["after"]):.1f}{sep}{unit}'
        val_y = min(ya, yb) - DUMBBELL_VAL_OFFSET_Y if min(ya, yb) - DUMBBELL_VAL_OFFSET_Y >= DUMBBELL_VAL_MIN_Y else max(ya, yb) + DUMBBELL_VAL_OFFSET_Y
        if not dense or i % DUMBBELL_STAGGER_MOD == 0 or abs(ya - yb) >= DUMBBELL_VAL_OFFSET_Y:
            labels.append(halo_text(cx, val_y, val_txt, anchor="middle", size=TICK_FONT_SIZE, weight="700", fill="var(--accent-focal)"))
        x_row_y = y0 + ph + (DUMBBELL_X_LABEL_STAGGER_DY if (dense and i % DUMBBELL_STAGGER_MOD == 1) else DUMBBELL_X_LABEL_DY)
        labels.append(halo_text(cx, x_row_y, str(it["label"]), anchor="middle", size=TICK_FONT_SIZE, fill="var(--text-secondary)", halo=False))

    if len(b_pts) >= DUMBBELL_POLY_MIN_PTS:
        parts.append(f'<polyline fill="none" stroke="var(--text-muted)" stroke-width="{DUMBBELL_BEFORE_POLY_SW}" stroke-dasharray="{DUMBBELL_BEFORE_POLY_DASH}" points="{" ".join(b_pts)}"/>')
        parts.append(f'<polyline fill="none" stroke="var(--accent-focal)" stroke-width="{DUMBBELL_AFTER_POLY_SW}" points="{" ".join(a_pts)}"/>')
    parts.extend(markers)
    parts.extend(labels)
    parts.append(f'<text x="{DUMBBELL_Y_TITLE_X}" y="{y0 + ph / MIDPOINT_DIVISOR:.1f}" transform="rotate(-90 {DUMBBELL_Y_TITLE_X} {y0 + ph / MIDPOINT_DIVISOR:.1f})" text-anchor="middle" font-family="var(--font-mono)" font-size="{AXIS_TITLE_FONT_SIZE}" font-weight="700" fill="var(--text-primary)">{format_math_svg(y_lbl, MATH_SVG_FONT_SIZE)}</text>')
    parts.append("</svg>")
    return "\n".join(parts)


def compile_forest(spec: dict[str, Any]) -> str:
    """Compile subgroup confidence-interval forest plot in compact 560px viewBox for foldable readability."""
    items = spec.get("items", spec.get("subgroups", []))
    x_ax = spec.get("axes", {}).get("x_axis", {})
    null_v = float(spec.get("null_value", 1.0))
    vals = [null_v] + [float(v) for it in items for v in (it["ci_low"], it["estimate"], it["ci_high"])]
    dom = x_ax.get("domain")
    sc = compute_linear_125_scale(float(dom[0]) if dom else min(vals), float(dom[1]) if dom else max(vals), target_ticks=TARGET_TICKS)
    x0, y0, pw, row_h = FOREST_LAYOUT
    ph = max(FOREST_MIN_PH, len(items) * row_h)
    vb_h = int(y0 + ph + FOREST_BOTTOM_PAD)
    span = sc["max"] - sc["min"] or 1.0
    px_map = lambda v: x0 + ((v - sc["min"]) / span) * pw
    px_clamp = lambda v: max(x0, min(x0 + pw, px_map(v)))

    parts: list[str] = [f'<svg class="qe-svg qe-svg-560" viewBox="0 0 {FOREST_VIEWBOX_W} {vb_h}" role="img" aria-label="{esc(spec.get("metadata", {}).get("title", "Forest CI Plot"))}">']
    for xv in sc["majors"]:
        px = px_map(xv)
        parts.append(f'<line x1="{px:.1f}" y1="{y0}" x2="{px:.1f}" y2="{y0 + ph}" stroke="var(--border-hairline)" stroke-width="{GRID_SW}"/>')
        parts.append(halo_text(px, y0 + ph + FOREST_X_TICK_DY, format_tick_numeral(xv, step=sc["step"]), anchor="middle", size=AXIS_TITLE_FONT_SIZE, fill="var(--text-secondary)", halo=False))
    nx = px_clamp(null_v)
    parts.append(f'<line x1="{nx:.1f}" y1="{y0}" x2="{nx:.1f}" y2="{y0 + ph}" stroke="var(--text-primary)" stroke-width="{FOREST_NULL_SW}" stroke-dasharray="{FOREST_NULL_DASH}"/>')
    parts.append(f'<rect data-role="frame" x="{x0}" y="{y0}" width="{pw}" height="{ph}" fill="none" stroke="var(--border-strong)" stroke-width="{FOREST_FRAME_SW}"/>')
    parts.append(halo_text(x0 + pw / MIDPOINT_DIVISOR, y0 + ph + FOREST_X_TITLE_DY, x_ax.get("quantity_calculus", "Treatment Effect (95% CI)"), anchor="middle", size=AXIS_TITLE_FONT_SIZE, weight="700", fill="var(--text-primary)", halo=False, math=True))

    for idx, it in enumerate(items):
        cy = y0 + (idx + FOREST_ROW_CENTER) * row_h
        est, lo, hi = float(it["estimate"]), float(it["ci_low"]), float(it["ci_high"])
        sig = (hi < null_v) or (lo > null_v)
        col = "var(--accent-focal)" if sig else "var(--text-secondary)"
        px_lo, px_m, px_hi = px_clamp(lo), px_clamp(est), px_clamp(hi)
        parts.append(halo_text(x0 - FOREST_ROW_LABEL_PAD, cy + FOREST_ROW_TEXT_DY, str(it["label"]), anchor="end", size=FOREST_LABEL_FONT_SIZE, weight="600", font="var(--font-sans)", fill="var(--text-primary)", halo=False))
        parts.append(f'<line x1="{px_lo:.1f}" y1="{cy:.1f}" x2="{px_hi:.1f}" y2="{cy:.1f}" stroke="{col}" stroke-width="{FOREST_CI_SW}"/>')
        parts.append(f'<line x1="{px_lo:.1f}" y1="{cy - FOREST_CI_CAP_HALF:.1f}" x2="{px_lo:.1f}" y2="{cy + FOREST_CI_CAP_HALF:.1f}" stroke="{col}" stroke-width="{FOREST_CI_CAP_SW}"/>')
        parts.append(f'<line x1="{px_hi:.1f}" y1="{cy - FOREST_CI_CAP_HALF:.1f}" x2="{px_hi:.1f}" y2="{cy + FOREST_CI_CAP_HALF:.1f}" stroke="{col}" stroke-width="{FOREST_CI_CAP_SW}"/>')
        if it.get("pooled") or it.get("kind") == "pooled":
            d_pts = f"{px_m:.1f},{cy - FOREST_POOLED_HALF_H:.1f} {px_m + FOREST_POOLED_HALF_W:.1f},{cy:.1f} {px_m:.1f},{cy + FOREST_POOLED_HALF_H:.1f} {px_m - FOREST_POOLED_HALF_W:.1f},{cy:.1f}"
            parts.append(f'<polygon data-role="marker" points="{d_pts}" fill="{col}" stroke="var(--bg-canvas)" stroke-width="{FOREST_MARKER_SW}"/>')
        else:
            parts.append(f'<rect data-role="marker" x="{px_m - FOREST_SQUARE_HALF:.1f}" y="{cy - FOREST_SQUARE_HALF:.1f}" width="{FOREST_SQUARE_SIZE}" height="{FOREST_SQUARE_SIZE}" fill="{col}" stroke="var(--bg-canvas)" stroke-width="{FOREST_MARKER_SW}"/>')
        parts.append(halo_text(x0 + pw + FOREST_ROW_LABEL_PAD, cy + FOREST_ROW_TEXT_DY, f"{est:.2f} ({lo:.2f}–{hi:.2f})", anchor="start", size=AXIS_TITLE_FONT_SIZE, weight="600", fill=col, halo=False))
    parts.append("</svg>")
    return "\n".join(parts)


def compile_stacked_bar(spec: dict[str, Any], rigor: str, medium: str) -> str:
    """Compile 24h positive/negative stacked bars + line overlay with NAVAIR 1-2-5 ticks."""
    series_list = spec.get("series") or []
    axes = spec.get("axes") or {}
    xa, ya = axes.get("x_axis") or {}, axes.get("y_axis") or {}
    n_pts = max((len(s.get("data_points") or []) for s in series_list), default=1)
    cats = list(xa.get("categories") or [f"{i:02d}:00" for i in range(max(n_pts, 1))])
    n_cats = max(len(cats), 1)
    bar_series = [s for s in series_list if str(s.get("series_type") or "bar").lower() != "line"]
    line_series = [s for s in series_list if str(s.get("series_type") or "bar").lower() == "line"]
    pos_tot, neg_tot, all_y = [0.0] * n_cats, [0.0] * n_cats, [0.0]
    for s in bar_series:
        for i, pt in enumerate((s.get("data_points") or [])[:n_cats]):
            v = float(pt.get("y") or 0.0)
            if math.isfinite(v):
                pos_tot[i] += max(0.0, v)
                neg_tot[i] += min(0.0, v)
    for s in line_series:
        for pt in (s.get("data_points") or [])[:n_cats]:
            yv = float(pt.get("y") or 0.0)
            if math.isfinite(yv):
                all_y.append(yv)
    dom = ya.get("domain")
    lo_b = float(dom[0]) if dom else min(min(neg_tot), min(all_y))
    hi_b = float(dom[1]) if dom else max(max(pos_tot), max(all_y))
    sc = compute_linear_125_scale(lo_b, hi_b, target_ticks=TARGET_TICKS)
    x0, y0, pw, ph = STACKED_BOX
    parts: list[str] = [f'<svg class="qe-svg qe-svg-640" viewBox="0 0 {STACKED_VIEWBOX[0]} {STACKED_VIEWBOX[1]}" role="img" aria-label="{esc(spec.get("metadata", {}).get("title", "Stacked Energy Bar Chart"))}">']
    for yv in sc["majors"]:
        py = _proj_lin_y(yv, sc, y0, ph)
        parts.append(f'<line x1="{x0}" y1="{py:.1f}" x2="{x0 + pw}" y2="{py:.1f}" stroke="var(--border-hairline)" stroke-width="{GRID_SW}"/>')
        parts.append(halo_text(x0 - TICK_LABEL_OFFSET_X, py + Y_TICK_LABEL_OFFSET_Y, format_tick_numeral(yv, step=sc["step"]), anchor="end", size=TICK_FONT_SIZE, fill="var(--text-secondary)", halo=False))
    y_zero = _proj_lin_y(0.0, sc, y0, ph) if sc["min"] <= 0.0 <= sc["max"] else (y0 + ph)
    slot = pw / n_cats
    bw = max(STACKED_MIN_BAR_W, slot * STACKED_BAR_SLOT_RATIO)
    for idx in range(n_cats):
        bx = x0 + idx * slot + (slot - bw) / MIDPOINT_DIVISOR
        pos_acc, neg_acc = 0.0, 0.0
        for s_idx, sr in enumerate(bar_series):
            pts = sr.get("data_points") or []
            v = float(pts[idx].get("y") or 0.0) if idx < len(pts) else 0.0
            if not math.isfinite(v) or abs(v) < STACKED_EPSILON:
                continue
            col = resolve_token(sr.get("marker_color") or sr.get("stroke_color"), SERIES_STYLES[s_idx % len(SERIES_STYLES)]["stroke"])
            if v > 0:
                yt, yb = _proj_lin_y(pos_acc + v, sc, y0, ph), _proj_lin_y(pos_acc, sc, y0, ph)
                pos_acc += v
            else:
                yt, yb = _proj_lin_y(neg_acc, sc, y0, ph), _proj_lin_y(neg_acc + v, sc, y0, ph)
                neg_acc += v
            parts.append(f'<rect data-role="bar" x="{bx:.1f}" y="{yt:.1f}" width="{bw:.1f}" height="{max(STACKED_MIN_BAR_H, yb - yt):.1f}" rx="{STACKED_BAR_RX}" fill="{col}" opacity="{STACKED_BAR_OPACITY}"/>')
        if idx % (1 if n_cats <= STACKED_DENSE_CAT_THRESHOLD else STACKED_DENSE_TICK_STEP) == 0:
            cx = x0 + (idx + STACKED_SLOT_CENTER) * slot
            parts.append(halo_text(cx, y0 + ph + STACKED_X_TICK_DY, str(cats[idx]), anchor="middle", size=TICK_FONT_SIZE, fill="var(--text-secondary)", halo=False))
    parts.append(f'<line x1="{x0}" y1="{y_zero:.1f}" x2="{x0 + pw}" y2="{y_zero:.1f}" stroke="var(--text-primary)" stroke-width="{AXIS_SW}"/>')
    parts.append(f'<line x1="{x0}" y1="{y0}" x2="{x0}" y2="{y0 + ph}" stroke="var(--text-primary)" stroke-width="{AXIS_SW}"/>')
    for sr in line_series:
        pts = sr.get("data_points") or []
        col = resolve_token(sr.get("stroke_color") or sr.get("marker_color"), "var(--text-primary)")
        coords = " ".join(
            f"{x0 + (i + STACKED_SLOT_CENTER) * slot:.1f},{_proj_lin_y(float(pts[i].get('y') or 0.0), sc, y0, ph):.1f}"
            for i in range(min(n_cats, len(pts)))
            if math.isfinite(float(pts[i].get("y") or 0.0))
        )
        if coords:
            parts.append(f'<polyline fill="none" stroke="{col}" stroke-width="{STACKED_LINE_SW}" points="{coords}"/>')
    for env in (spec.get("envelopes") or [] if rigor in {"L2", "L3"} else []):
        raw_thr = env.get("threshold_value")
        if raw_thr is not None and math.isfinite(float(raw_thr)):
            ey = max(y0 + STACKED_ENV_PAD_Y, min(y0 + ph - STACKED_ENV_PAD_Y, _proj_lin_y(float(raw_thr), sc, y0, ph)))
            parts.append(f'<line x1="{x0}" y1="{ey:.1f}" x2="{x0 + pw}" y2="{ey:.1f}" stroke="var(--text-secondary)" stroke-width="{STACKED_ENV_SW}" stroke-dasharray="{STACKED_ENV_DASH}"/>')
            parts.append(svg_knockout_label(x0 + pw * STACKED_ENV_LABEL_X_FRAC, ey - STACKED_ENV_LABEL_DY, str(env.get("label") or ""), anchor="middle", size=TICK_FONT_SIZE, weight="600", fill="var(--text-secondary)", surface_fill="var(--bg-surface)", x_bounds=(x0 + STACKED_ENV_LABEL_X_PAD, x0 + pw - STACKED_ENV_LABEL_X_PAD), math=False))
    y_lbl = str(ya.get("quantity_calculus") or "Power (kW)")
    x_lbl = str(xa.get("quantity_calculus") or "Hour of Day")
    parts.append(halo_text(x0 + pw / MIDPOINT_DIVISOR, y0 + ph + STACKED_X_TITLE_DY, x_lbl, anchor="middle", size=TICK_FONT_SIZE, weight="700", fill="var(--text-primary)", halo=False, math=False))
    parts.append(f'<text x="{STACKED_Y_TITLE_X}" y="{y0 + ph / MIDPOINT_DIVISOR:.1f}" transform="rotate(-90 {STACKED_Y_TITLE_X} {y0 + ph / MIDPOINT_DIVISOR:.1f})" text-anchor="middle" font-family="var(--font-mono)" font-size="{TICK_FONT_SIZE}" font-weight="700" fill="var(--text-primary)">{format_math_svg(y_lbl, STACKED_MATH_SVG_FONT_SIZE)}</text>')
    parts.append("</svg>")
    return "\n".join(parts)
