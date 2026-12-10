# SPDX-License-Identifier: Apache-2.0
"""Civic & public-data plot compilers: paired subgroup bars + dual count/% slopegraph."""

from __future__ import annotations

import math
from typing import Any

from .svg_labels import halo_text, svg_knockout_label
from .tokens_and_scales import (
    SERIES_STYLES,
    compute_linear_125_scale,
    esc,
    finite_float,
    format_tick_numeral,
    resolve_token,
)


DEFAULT_FONT_SIZE = 11.6
CJK_ORD_THRESHOLD = 0x2E80
CHAR_WIDTHS = {"cjk": 1.05, "wide": 0.88, "narrow": 0.34, "upper": 0.68, "lower": 0.56}
LABEL_WIDTH_PAD_PX = 4.0
DEFAULT_MIN_LABEL_GAP = 17.0

SHORT_HEX_LEN = 3
FULL_HEX_LEN = 6
HEX_CHANNEL_LEN = 2
HEX_RADIX = 16
RGB_CHANNEL_MAX = 255.0
RGB_CHANNEL_OFFSETS = (0, 2, 4)
SRGB_LINEAR_DIVISOR = 12.92
SRGB_LINEAR_THRESHOLD = 0.03928
SRGB_COMPAND_OFFSET = 0.055
SRGB_COMPAND_SCALE = 1.055
SRGB_GAMMA = 2.4
REL_LUM_WEIGHTS = (0.2126, 0.7152, 0.0722)
WCAG_WHITE_NUMERATOR = 1.05
WCAG_LUM_OFFSET = 0.05
WCAG_DARK_INK_DENOM = 0.0585

MIN_SCALE_SPAN = 1e-9
HALF_DIV = 2.0
MIN_BAR_WIDTH = 2.0
MIN_SUBGROUP_LABELS = 2
DEFAULT_TARGET_TICKS = 4
CROSSOVER_EPS = 1e-6

MOBILE_LAYOUT = (340, 10.0, 256.0, 264.0, 68.0)
MOBILE_TRACK_PAD = 46.0
MOBILE_ROW_Y0 = (54.0, 28.0)
MOBILE_MIN_PLOT_H = 90.0
MOBILE_BOTTOM_PAD = 28
MOBILE_COL_Y = 8
MOBILE_COL_HDR_Y = 21.0
MOBILE_HDR_FONT_SIZE = 11.0
MOBILE_DIVIDER_DX = 5
MOBILE_INIT_TICK_X = -99.0
MOBILE_TICK_MIN_GAP = 42.0
MOBILE_TICK_Y_OFF = 16.0
MOBILE_TICK_EDGE_SNAP = 6
MOBILE_TICK_FONT_SIZE = 10.8
MOBILE_ROW_LBL_Y_OFF = 13.0
MOBILE_GRID_X_GUARD = 2
MOBILE_GRID_OFFSETS = (17.5, 49.0)
MOBILE_BAR_OFFSETS = (18.0, 34.0)
MOBILE_BAR_FONT_SIZE = 10.8
MOBILE_BAR_INSIDE_PAD = 12.0
MOBILE_BAR_TEXT_PAD = 5.0
MOBILE_BAR_TEXT_Y_OFF = 10.6
MOBILE_OVERALL_Y_OFF = 33.0
MOBILE_OVERALL_FONT_SIZE = 11.4

BAR_SCALE_HEADROOM = 1.08
BENCH_VB_W = 880
COMPACT_VB_W = 640
BENCH_LAYOUT = (176.0, 712.0, 738.0, 128.0)
COMPACT_LAYOUT = (160.0, 496.0, 520.0, 108.0)
BAR_TRACK_PAD = 44.0
BAR_ROW_Y0 = (52.0, 44.0)
BAR_MIN_PLOT_H = 92.0
BAR_BOTTOM_PAD = 44
BAR_COL_Y = 14
BAR_COL_HDR_Y = 30.0
BAR_HDR_FONT_SIZE = 11.8
BAR_DIVIDER_DX = 10
BAR_GRID_TOP_EXT = 4
BAR_TICK_Y_OFF = 18.0
BAR_TICK_FONT_SIZE = 11.5
ROW_CENTER_OFFSET = 0.5
BAR_LBL_X_PAD = 10.0
BAR_LBL_Y_OFF = 4.0
BAR_LBL_FONT_SIZE = 11.8
BAR_SUB_DY = (-18.5, 1.5)
BAR_VAL_FONT_SIZE = 11.5
BAR_INSIDE_PAD = 16.0
BAR_VAL_X_PAD = 6.0
BAR_VAL_Y_OFF = 12.2
BAR_OVERALL_Y_OFF = 4.5
BAR_OVERALL_FONT_SIZE = 12.0

SLOPE_Y_RANGE = (68.0, 274.0)
SLOPE_PADS = (0.08, 0.06)
SLOPE_FONT_SIZE = 11.5
SLOPE_DEFAULT_GUTTER_TXT = 110.0
SLOPE_GUTTER_MAX = 280.0
SLOPE_GUTTER_MIN = 128.0
SLOPE_GUTTER_PAD = 14.0
SLOPE_XR2_MIN = 310.0
SLOPE_RIGHT_EDGE = 632.0
SLOPE_ELBOW_CLEARANCE = 26.0
SLOPE_XR1_MIN = 254.0
SLOPE_RIGHT_SPAN = 74.0
SLOPE_SEP_GAP = 48.0
SLOPE_XL1 = 68.0
SLOPE_DECOLLIDE_PADS = (4, 10)
SLOPE_MIN_GAPS = (16.5, 18.0)
SLOPE_TITLE_Y = 24.0
SLOPE_TITLE_FONT_SIZE = 12.2
SLOPE_AXIS_BOT_EXT = 22
SLOPE_AXIS_TOP_EXT = 8
SLOPE_AXIS_BOT_PAD = 4
SLOPE_TIME_LBL_Y_OFF = 22.0
SLOPE_VAL_X_PAD = 9.0
SLOPE_TEXT_Y_OFF = 4.0
SLOPE_LEADER_OFFSETS = (8.0, 5, 7, 12, 20.0)
SLOPE_CROSS_TOP_PAD = 14.0
SLOPE_CROSS_Y_OFF = 22.0
SLOPE_CROSS_LINE_PAD = 4
SLOPE_CROSS_X_PAD = 4.0
SLOPE_CROSS_FONT_SIZE = 11.4


def _approx_px(text: str, font_size: float = DEFAULT_FONT_SIZE) -> float:
    """Estimate proportional label width comfortably without external font dependencies."""
    units = 0.0
    for ch in str(text):
        if ord(ch) > CJK_ORD_THRESHOLD:
            units += CHAR_WIDTHS["cjk"]
        elif ch in "MW@#%&Q":
            units += CHAR_WIDTHS["wide"]
        elif ch in "ijlI1.,|:;' ":
            units += CHAR_WIDTHS["narrow"]
        elif ch.isupper():
            units += CHAR_WIDTHS["upper"]
        else:
            units += CHAR_WIDTHS["lower"]
    return units * font_size + LABEL_WIDTH_PAD_PX


def _decollide_ys(targets: list[tuple[int, float]], min_y: float, max_y: float, min_gap: float = DEFAULT_MIN_LABEL_GAP) -> dict[int, float]:
    """Separate vertical anchor targets greedily while staying cleanly inside [min_y, max_y]."""
    if not targets:
        return {}
    ordered = sorted(targets, key=lambda kv: (kv[1], kv[0]))
    ys = [max(min_y, min(max_y, y)) for _, y in ordered]
    for i in range(1, len(ys)):
        if ys[i] - ys[i - 1] < min_gap:
            ys[i] = ys[i - 1] + min_gap
    if ys[-1] > max_y:
        ys[-1] = max_y
        for i in range(len(ys) - 1, 0, -1):
            if ys[i] - ys[i - 1] < min_gap:
                ys[i - 1] = ys[i] - min_gap
    if ys[0] < min_y:
        shift = min_y - ys[0]
        ys = [min(max_y, y + shift) for y in ys]
    return {ordered[i][0]: ys[i] for i in range(len(ordered))}


def _bar_ink(fill: str) -> str:
    """Choose WCAG-safe dark/light ink for explicit hex fills, or --text-on-accent for tokens."""
    s = str(fill or "").strip()
    if not s.startswith("#"):
        return "var(--text-on-accent, #FFFFFF)"
    h = s.lstrip("#")
    if len(h) == SHORT_HEX_LEN:
        h = "".join(ch * HEX_CHANNEL_LEN for ch in h)
    if len(h) != FULL_HEX_LEN:
        return "var(--text-on-accent, #FFFFFF)"
    try:
        lin = [
            (
                (int(h[i : i + HEX_CHANNEL_LEN], HEX_RADIX) / RGB_CHANNEL_MAX) / SRGB_LINEAR_DIVISOR
                if int(h[i : i + HEX_CHANNEL_LEN], HEX_RADIX) / RGB_CHANNEL_MAX <= SRGB_LINEAR_THRESHOLD
                else ((int(h[i : i + HEX_CHANNEL_LEN], HEX_RADIX) / RGB_CHANNEL_MAX + SRGB_COMPAND_OFFSET) / SRGB_COMPAND_SCALE) ** SRGB_GAMMA
            )
            for i in RGB_CHANNEL_OFFSETS
        ]
    except ValueError:
        return "var(--text-on-accent, #FFFFFF)"
    lum = REL_LUM_WEIGHTS[0] * lin[0] + REL_LUM_WEIGHTS[1] * lin[1] + REL_LUM_WEIGHTS[2] * lin[2]
    return "#FFFFFF" if (WCAG_WHITE_NUMERATOR / (lum + WCAG_LUM_OFFSET)) > ((lum + WCAG_LUM_OFFSET) / WCAG_DARK_INK_DENOM) else "#0F172A"


def _num(d: dict[str, Any], *keys: str, default: float = 0.0) -> float:
    for k in keys:
        fv = finite_float(d.get(k))
        if fv is not None:
            return fv
    return default


def _paired_bars_mobile_svg(
    groups: list[dict[str, Any]],
    sc: dict[str, Any],
    overall_lbl: str,
    title: str,
    col_a: str,
    col_b: str,
    fmt: Any,
) -> str:
    vb_w, x0, x_bar_max, x_col, col_w = MOBILE_LAYOUT
    track_w = x_bar_max - x0 - MOBILE_TRACK_PAD
    row_h, y0 = MOBILE_ROW_Y0
    ph = max(MOBILE_MIN_PLOT_H, len(groups) * row_h)
    vh = int(y0 + ph + MOBILE_BOTTOM_PAD)
    span = max(sc["max"] - sc["min"], MIN_SCALE_SPAN)
    px = lambda v: x0 + max(0.0, min(1.0, (float(v) - sc["min"]) / span)) * track_w
    parts = [f'<svg class="qe-svg qe-svg-340" viewBox="0 0 {vb_w} {vh}" role="img" aria-label="{esc(title)}">']
    parts.append(f'<rect x="{x_col:.1f}" y="{MOBILE_COL_Y}" width="{col_w:.1f}" height="{y0 + ph - MOBILE_COL_Y:.1f}" rx="4" fill="var(--bg-elevated)" stroke="var(--border-strong)" stroke-width="1"/>')
    parts.append(halo_text(x_col + col_w / HALF_DIV, MOBILE_COL_HDR_Y, overall_lbl, anchor="middle", size=MOBILE_HDR_FONT_SIZE, weight="700", fill="var(--text-primary)", halo=False))
    parts.append(f'<line x1="{x_col - MOBILE_DIVIDER_DX:.1f}" y1="10" x2="{x_col - MOBILE_DIVIDER_DX:.1f}" y2="{y0 + ph:.1f}" stroke="var(--border-hairline)" stroke-width="0.9"/>')
    grid_xs = [px(xv) for xv in sc["majors"]]
    prev_tx = MOBILE_INIT_TICK_X
    for xv in sc["majors"]:
        xx = px(xv)
        if xx - prev_tx >= MOBILE_TICK_MIN_GAP:
            parts.append(halo_text(xx, y0 + ph + MOBILE_TICK_Y_OFF, format_tick_numeral(xv, step=sc["step"]), anchor="start" if xx <= x0 + MOBILE_TICK_EDGE_SNAP else "middle", size=MOBILE_TICK_FONT_SIZE, fill="var(--text-secondary)", halo=False))
            prev_tx = xx
    grid_top_off, grid_bot_off = MOBILE_GRID_OFFSETS
    bar_a_off, bar_b_off = MOBILE_BAR_OFFSETS
    for i, g in enumerate(groups):
        top_y = y0 + i * row_h
        lbl = str(g.get("label") or f"Group {i + 1}")
        parts.append(f'<line x1="8" y1="{y0 + (i + 1) * row_h:.1f}" x2="{x_col + col_w:.1f}" y2="{y0 + (i + 1) * row_h:.1f}" stroke="var(--border-hairline)" stroke-width="0.7"/>')
        parts.append(halo_text(x0, top_y + MOBILE_ROW_LBL_Y_OFF, lbl, anchor="start", size=MOBILE_HDR_FONT_SIZE, weight="600", font="var(--font-sans)", fill="var(--text-primary)", halo=False))
        for gxx in grid_xs:
            if gxx > x0 + MOBILE_GRID_X_GUARD:
                parts.append(f'<line x1="{gxx:.1f}" y1="{top_y + grid_top_off:.1f}" x2="{gxx:.1f}" y2="{top_y + grid_bot_off:.1f}" stroke="var(--border-hairline)" stroke-width="0.8"/>')
        parts.append(f'<line x1="{x0:.1f}" y1="{top_y + grid_top_off:.1f}" x2="{x0:.1f}" y2="{top_y + grid_bot_off:.1f}" stroke="var(--text-primary)" stroke-width="1"/>')
        for key, col, bar_off in (("a", col_a, bar_a_off), ("b", col_b, bar_b_off)):
            val = finite_float(g.get(key), 0.0) or 0.0
            bw = max(MIN_BAR_WIDTH, px(val) - x0)
            by = top_y + bar_off
            parts.append(f'<rect x="{x0:.1f}" y="{by:.1f}" width="{bw:.1f}" height="14.0" rx="2" fill="{esc(col)}"/>')
            v_txt = fmt(val)
            if bw >= _approx_px(v_txt, MOBILE_BAR_FONT_SIZE) + MOBILE_BAR_INSIDE_PAD:
                parts.append(halo_text(x0 + bw - MOBILE_BAR_TEXT_PAD, by + MOBILE_BAR_TEXT_Y_OFF, v_txt, anchor="end", size=MOBILE_BAR_FONT_SIZE, weight="700", fill=_bar_ink(col), halo=False))
            else:
                parts.append(halo_text(x0 + bw + MOBILE_BAR_TEXT_PAD, by + MOBILE_BAR_TEXT_Y_OFF, v_txt, anchor="start", size=MOBILE_BAR_FONT_SIZE, weight="600", fill="var(--text-primary)", halo=True))
        ov = finite_float(g.get("overall"))
        ov_txt = fmt(ov) if ov is not None else "—"
        parts.append(halo_text(x_col + col_w / HALF_DIV, top_y + MOBILE_OVERALL_Y_OFF, ov_txt, anchor="middle", size=MOBILE_OVERALL_FONT_SIZE, weight="700", fill="var(--text-primary)", halo=False))
    parts.append("</svg>")
    return "\n".join(parts)


def compile_paired_subgroup_bars(spec: dict[str, Any], rigor: str, medium: str, chrome: str = "bench") -> str:
    """Compile two-step subgroup comparison bars with shaded row-aligned Overall column."""
    groups = list(spec.get("groups") or spec.get("items") or [])
    sub_labels = list(spec.get("subgroups") or ["Group A", "Group B"])
    if len(sub_labels) < MIN_SUBGROUP_LABELS:
        sub_labels = [sub_labels[0] if sub_labels else "Group A", "Group B"]
    overall_lbl = str(spec.get("overall_label") or "Overall")
    unit = str(spec.get("unit") or "%").strip()
    dec_raw = spec.get("decimals")
    decimals = 1 if dec_raw is None else int(dec_raw)
    col_a = resolve_token(spec.get("color_a"), "var(--accent-focal)")
    col_b = resolve_token(spec.get("color_b"), "var(--status-ok)")

    vals: list[float] = [0.0]
    for g in groups:
        for k in ("a", "b", "overall"):
            fv = finite_float(g.get(k))
            if fv is not None:
                vals.append(fv)
    sc = compute_linear_125_scale(0.0, max(vals) * BAR_SCALE_HEADROOM, target_ticks=DEFAULT_TARGET_TICKS)
    wide_bench = chrome == "bench"
    vb_w = BENCH_VB_W if wide_bench else COMPACT_VB_W
    svg_cls = "qe-svg qe-svg-880" if wide_bench else "qe-svg qe-svg-640"
    x0, x_bar_max, x_col, col_w = BENCH_LAYOUT if wide_bench else COMPACT_LAYOUT
    track_w = x_bar_max - x0 - BAR_TRACK_PAD
    row_h, y0 = BAR_ROW_Y0
    ph = max(BAR_MIN_PLOT_H, len(groups) * row_h)
    vh = int(y0 + ph + BAR_BOTTOM_PAD)
    span = max(sc["max"] - sc["min"], MIN_SCALE_SPAN)
    px = lambda v: x0 + max(0.0, min(1.0, (float(v) - sc["min"]) / span)) * track_w
    fmt = lambda v: f"{v:.{decimals}f}{unit}" if unit == "%" else f"{v:.{decimals}f}"

    legend_html = (
        '<div class="qe-legend-series va-subgroup-legend">'
        f'<span><span class="va-hex-swatch" style="--swatch:{esc(col_a)}"></span> {esc(sub_labels[0])}</span>'
        f'<span><span class="va-hex-swatch" style="--swatch:{esc(col_b)}"></span> {esc(sub_labels[1])}</span>'
        f'<span><span class="va-hex-swatch is-overall" style="--swatch:var(--bg-elevated)"></span> {esc(overall_lbl)}</span>'
        "</div>"
    )
    title = str(spec.get("metadata", {}).get("title") or "Paired Subgroup Comparison")
    parts: list[str] = [f'<svg class="{svg_cls}" viewBox="0 0 {vb_w} {vh}" role="img" aria-label="{esc(title)}">']
    parts.append(f'<rect x="{x_col:.1f}" y="{BAR_COL_Y}" width="{col_w:.1f}" height="{y0 + ph - BAR_COL_Y:.1f}" rx="4" fill="var(--bg-elevated)" stroke="var(--border-strong)" stroke-width="1"/>')
    parts.append(halo_text(x_col + col_w / HALF_DIV, BAR_COL_HDR_Y, overall_lbl, anchor="middle", size=BAR_HDR_FONT_SIZE, weight="700", fill="var(--text-primary)", halo=False))
    parts.append(f'<line x1="{x_col - BAR_DIVIDER_DX:.1f}" y1="16" x2="{x_col - BAR_DIVIDER_DX:.1f}" y2="{y0 + ph:.1f}" stroke="var(--border-hairline)" stroke-width="1"/>')
    for xv in sc["majors"]:
        xx = px(xv)
        parts.append(f'<line x1="{xx:.1f}" y1="{y0 - BAR_GRID_TOP_EXT:.1f}" x2="{xx:.1f}" y2="{y0 + ph:.1f}" stroke="var(--border-hairline)" stroke-width="0.9"/>')
        parts.append(halo_text(xx, y0 + ph + BAR_TICK_Y_OFF, format_tick_numeral(xv, step=sc["step"]), anchor="middle", size=BAR_TICK_FONT_SIZE, fill="var(--text-secondary)", halo=False))
    parts.append(f'<line x1="{x0:.1f}" y1="{y0 - BAR_GRID_TOP_EXT:.1f}" x2="{x0:.1f}" y2="{y0 + ph:.1f}" stroke="var(--text-primary)" stroke-width="1.1"/>')

    bar_sub_a_dy, bar_sub_b_dy = BAR_SUB_DY
    for i, g in enumerate(groups):
        cy = y0 + (i + ROW_CENTER_OFFSET) * row_h
        lbl = str(g.get("label") or f"Group {i + 1}")
        parts.append(f'<line x1="12" y1="{y0 + (i + 1) * row_h:.1f}" x2="{x_col + col_w:.1f}" y2="{y0 + (i + 1) * row_h:.1f}" stroke="var(--border-hairline)" stroke-width="0.7"/>')
        parts.append(halo_text(x0 - BAR_LBL_X_PAD, cy + BAR_LBL_Y_OFF, lbl, anchor="end", size=BAR_LBL_FONT_SIZE, weight="600", font="var(--font-sans)", fill="var(--text-primary)", halo=False))
        for _idx_sub, (key, col, dy_off) in enumerate((("a", col_a, bar_sub_a_dy), ("b", col_b, bar_sub_b_dy))):
            val = finite_float(g.get(key), 0.0) or 0.0
            bw = max(MIN_BAR_WIDTH, px(val) - x0)
            by = cy + dy_off
            parts.append(f'<rect x="{x0:.1f}" y="{by:.1f}" width="{bw:.1f}" height="16.5" rx="2" fill="{esc(col)}"/>')
            v_txt = fmt(val)
            txt_w = _approx_px(v_txt, BAR_VAL_FONT_SIZE)
            if bw >= txt_w + BAR_INSIDE_PAD:
                parts.append(halo_text(x0 + bw - BAR_VAL_X_PAD, by + BAR_VAL_Y_OFF, v_txt, anchor="end", size=BAR_VAL_FONT_SIZE, weight="700", fill=_bar_ink(col), halo=False))
            else:
                parts.append(halo_text(x0 + bw + BAR_VAL_X_PAD, by + BAR_VAL_Y_OFF, v_txt, anchor="start", size=BAR_VAL_FONT_SIZE, weight="600", fill="var(--text-primary)", halo=True))
        ov = finite_float(g.get("overall"))
        ov_txt = fmt(ov) if ov is not None else "—"
        parts.append(halo_text(x_col + col_w / HALF_DIV, cy + BAR_OVERALL_Y_OFF, ov_txt, anchor="middle", size=BAR_OVERALL_FONT_SIZE, weight="700", fill="var(--text-primary)", halo=False))

    parts.append("</svg>")
    if wide_bench:
        parts.append(_paired_bars_mobile_svg(groups, sc, overall_lbl, title, col_a, col_b, fmt))
    body = "\n".join(parts)
    return f'{legend_html}<div class="va-figure-scroll">{body}</div>'


def _crossover_coords(pts_list: list[tuple[float, float, float, float]]) -> tuple[float, float] | None:
    """Find crossing point (px_frac, y_norm) between first crossing pair in list of (y1, y2, py1, py2)."""
    n = len(pts_list)
    for i in range(n):
        for j in range(i + 1, n):
            a1, a2, ya1, ya2 = pts_list[i]
            b1, b2, yb1, yb2 = pts_list[j]
            d1, d2 = a1 - b1, a2 - b2
            if d1 * d2 < 0 and abs(d1 - d2) > CROSSOVER_EPS:
                t = abs(d1) / abs(d1 - d2)
                return t, ya1 + t * (ya2 - ya1)
    return None


def compile_dual_slopegraph(spec: dict[str, Any], rigor: str, medium: str) -> str:
    """Compile side-by-side Count | % Share dual slopegraph with step-leader gutter & unit-once top row."""
    rows = list(spec.get("series") or spec.get("items") or [])
    left_title = str(spec.get("left_title") or "Total Count")
    right_title = str(spec.get("right_title") or "Share of Total")
    left_unit = str(spec.get("left_unit") or "B").strip()
    right_unit = str(spec.get("right_unit") or "%").strip()
    t0_lbl = str(spec.get("start_label") or "Baseline")
    t1_lbl = str(spec.get("end_label") or "Current")
    l_dec = 1 if spec.get("left_decimals") is None else int(spec["left_decimals"])
    r_dec = 1 if spec.get("right_decimals") is None else int(spec["right_decimals"])

    y_top, y_bot = SLOPE_Y_RANGE
    pad_low, pad_high = SLOPE_PADS
    l_vals = [_num(r, k) for r in rows for k in ("left_start", "left_end")] or [0.0, 1.0]
    r_vals = [_num(r, k, k.replace("right_", "pct_")) for r in rows for k in ("right_start", "right_end")] or [0.0, 1.0]
    l_lo, l_hi = min(l_vals), max(l_vals)
    r_lo, r_hi = min(r_vals), max(r_vals)
    l_pad_lo = max(0.0, l_lo - max(l_hi - l_lo, 1.0) * pad_low) if l_lo >= 0.0 else (l_lo - max(l_hi - l_lo, 1.0) * pad_low)
    r_pad_lo = max(0.0, r_lo - max(r_hi - r_lo, 1.0) * pad_low) if r_lo >= 0.0 else (r_lo - max(r_hi - r_lo, 1.0) * pad_low)
    l_sc = compute_linear_125_scale(l_pad_lo, l_hi + max(l_hi - l_lo, 1.0) * pad_high, target_ticks=DEFAULT_TARGET_TICKS)
    r_sc = compute_linear_125_scale(r_pad_lo, r_hi + max(r_hi - r_lo, 1.0) * pad_high, target_ticks=DEFAULT_TARGET_TICKS)
    l_span, r_span = max(l_sc["max"] - l_sc["min"], MIN_SCALE_SPAN), max(r_sc["max"] - r_sc["min"], MIN_SCALE_SPAN)
    py_l = lambda v: y_bot - ((float(v) - l_sc["min"]) / l_span) * (y_bot - y_top)
    py_r = lambda v: y_bot - ((float(v) - r_sc["min"]) / r_span) * (y_bot - y_top)

    top_l0 = min(range(len(rows)), key=lambda i: py_l(_num(rows[i], "left_start"))) if rows else -1
    top_l1 = min(range(len(rows)), key=lambda i: py_l(_num(rows[i], "left_end"))) if rows else -1
    top_r0 = min(range(len(rows)), key=lambda i: py_r(_num(rows[i], "right_start", "pct_start"))) if rows else -1
    top_r1 = min(range(len(rows)), key=lambda i: py_r(_num(rows[i], "right_end", "pct_end"))) if rows else -1

    max_gutter_txt = max(
        (_approx_px(f"{_num(r, 'right_end', 'pct_end'):.{r_dec}f}{right_unit if idx == top_r1 else ''} · {r.get('label') or f'Series {idx + 1}'}", SLOPE_FONT_SIZE) for idx, r in enumerate(rows)),
        default=SLOPE_DEFAULT_GUTTER_TXT,
    )
    gutter_w = min(SLOPE_GUTTER_MAX, max(SLOPE_GUTTER_MIN, max_gutter_txt + SLOPE_GUTTER_PAD))
    xr2 = max(SLOPE_XR2_MIN, SLOPE_RIGHT_EDGE - gutter_w - SLOPE_ELBOW_CLEARANCE)
    xr1 = max(SLOPE_XR1_MIN, xr2 - SLOPE_RIGHT_SPAN)
    x_sep = xr1 - SLOPE_SEP_GAP
    xl2 = x_sep - SLOPE_SEP_GAP
    xl1 = SLOPE_XL1

    palette = [resolve_token(r.get("color"), SERIES_STYLES[i % len(SERIES_STYLES)]["stroke"]) for i, r in enumerate(rows)]

    dec_top_pad, dec_bot_pad = SLOPE_DECOLLIDE_PADS
    left_gap, right_gap = SLOPE_MIN_GAPS
    yl0_map = _decollide_ys([(i, py_l(_num(r, "left_start"))) for i, r in enumerate(rows)], y_top - dec_top_pad, y_bot + dec_bot_pad, left_gap)
    yl1_map = _decollide_ys([(i, py_l(_num(r, "left_end"))) for i, r in enumerate(rows)], y_top - dec_top_pad, y_bot + dec_bot_pad, left_gap)
    yr0_map = _decollide_ys([(i, py_r(_num(r, "right_start", "pct_start"))) for i, r in enumerate(rows)], y_top - dec_top_pad, y_bot + dec_bot_pad, left_gap)
    yr1_map = _decollide_ys([(i, py_r(_num(r, "right_end", "pct_end"))) for i, r in enumerate(rows)], y_top - dec_top_pad, y_bot + dec_bot_pad, right_gap)

    title = str(spec.get("metadata", {}).get("title") or "Count and Share Dual Slopegraph")
    parts: list[str] = [f'<svg class="qe-svg qe-svg-640" viewBox="0 0 640 310" role="img" aria-label="{esc(title)}">']
    parts.append(halo_text((xl1 + xl2) / HALF_DIV, SLOPE_TITLE_Y, left_title, anchor="middle", size=SLOPE_TITLE_FONT_SIZE, weight="700", font="var(--font-sans)", fill="var(--text-primary)", halo=False))
    parts.append(halo_text((xr1 + xr2) / HALF_DIV, SLOPE_TITLE_Y, right_title, anchor="middle", size=SLOPE_TITLE_FONT_SIZE, weight="700", font="var(--font-sans)", fill="var(--text-primary)", halo=False))
    parts.append(f'<line x1="{x_sep:.1f}" y1="16" x2="{x_sep:.1f}" y2="{y_bot + SLOPE_AXIS_BOT_EXT:.1f}" stroke="var(--border-strong)" stroke-width="1"/>')
    for xx, txt in ((xl1, t0_lbl), (xl2, t1_lbl), (xr1, t0_lbl), (xr2, t1_lbl)):
        parts.append(f'<line x1="{xx:.1f}" y1="{y_top - SLOPE_AXIS_TOP_EXT:.1f}" x2="{xx:.1f}" y2="{y_bot + SLOPE_AXIS_BOT_PAD:.1f}" stroke="var(--border-hairline)" stroke-width="1"/>')
        parts.append(halo_text(xx, y_bot + SLOPE_TIME_LBL_Y_OFF, txt, anchor="middle", size=SLOPE_FONT_SIZE, weight="600", fill="var(--text-secondary)", halo=False))

    right_coords: list[tuple[float, float, float, float]] = []
    elbow_dx, ldr_start_dx, ldr_diag_dx, ldr_end_dx, ldr_text_dx = SLOPE_LEADER_OFFSETS
    for i, r in enumerate(rows):
        col = palette[i]
        ls, le = _num(r, "left_start"), _num(r, "left_end")
        rs, re_v = _num(r, "right_start", "pct_start"), _num(r, "right_end", "pct_end")
        yls, yle, yrs, yre = py_l(ls), py_l(le), py_r(rs), py_r(re_v)
        right_coords.append((rs, re_v, yrs, yre))

        parts.append(f'<line x1="{xl1:.1f}" y1="{yls:.1f}" x2="{xl2:.1f}" y2="{yle:.1f}" stroke="{esc(col)}" stroke-width="2.2"/>')
        parts.append(f'<circle cx="{xl1:.1f}" cy="{yls:.1f}" r="4.0" fill="var(--bg-canvas)" stroke="{esc(col)}" stroke-width="2.1"/>')
        parts.append(f'<circle cx="{xl2:.1f}" cy="{yle:.1f}" r="4.0" fill="var(--bg-canvas)" stroke="{esc(col)}" stroke-width="2.1"/>')
        ls_txt = f"{ls:.{l_dec}f}{left_unit if i == top_l0 else ''}"
        le_txt = f"{le:.{l_dec}f}{left_unit if i == top_l1 else ''}"
        parts.append(halo_text(xl1 - SLOPE_VAL_X_PAD, yl0_map[i] + SLOPE_TEXT_Y_OFF, ls_txt, anchor="end", size=SLOPE_FONT_SIZE, weight="600", fill=col, halo=True))
        parts.append(halo_text(xl2 + SLOPE_VAL_X_PAD, yl1_map[i] + SLOPE_TEXT_Y_OFF, le_txt, anchor="start", size=SLOPE_FONT_SIZE, weight="600", fill=col, halo=True))

        parts.append(f'<line x1="{xr1:.1f}" y1="{yrs:.1f}" x2="{xr2:.1f}" y2="{yre:.1f}" stroke="{esc(col)}" stroke-width="2.2"/>')
        parts.append(f'<circle cx="{xr1:.1f}" cy="{yrs:.1f}" r="4.0" fill="var(--bg-canvas)" stroke="{esc(col)}" stroke-width="2.1"/>')
        parts.append(f'<circle cx="{xr2:.1f}" cy="{yre:.1f}" r="4.0" fill="var(--bg-canvas)" stroke="{esc(col)}" stroke-width="2.1"/>')
        rs_txt = f"{rs:.{r_dec}f}{right_unit if i == top_r0 else ''}"
        re_txt = f"{re_v:.{r_dec}f}{right_unit if i == top_r1 else ''} · {r.get('label') or f'Series {i+1}'}"
        parts.append(halo_text(xr1 - SLOPE_VAL_X_PAD, yr0_map[i] + SLOPE_TEXT_Y_OFF, rs_txt, anchor="end", size=SLOPE_FONT_SIZE, weight="600", fill=col, halo=True))
        ty_r, elbow_x = yr1_map[i], xr2 + elbow_dx
        parts.append(f'<polyline fill="none" stroke="{esc(col)}" stroke-width="1.1" opacity="0.7" points="{xr2 + ldr_start_dx:.1f},{yre:.1f} {elbow_x:.1f},{yre:.1f} {elbow_x + ldr_diag_dx:.1f},{ty_r:.1f} {elbow_x + ldr_end_dx:.1f},{ty_r:.1f}"/>')
        parts.append(halo_text(elbow_x + ldr_text_dx, ty_r + SLOPE_TEXT_Y_OFF, re_txt, anchor="start", size=SLOPE_FONT_SIZE, weight="700", font="var(--font-sans)", fill=col, halo=False))

    cross_cfg = spec.get("crossover") or {}
    cross = _crossover_coords(right_coords)
    if cross and cross_cfg.get("label"):
        t_c, cy_c = cross
        cx_c = xr1 + t_c * (xr2 - xr1)
        cy_lbl = max(y_top + SLOPE_CROSS_TOP_PAD, cy_c - SLOPE_CROSS_Y_OFF)
        parts.append(f'<circle cx="{cx_c:.1f}" cy="{cy_c:.1f}" r="3.6" fill="var(--bg-canvas)" stroke="var(--text-primary)" stroke-width="1.6"/>')
        parts.append(f'<line x1="{cx_c:.1f}" y1="{cy_c - SLOPE_CROSS_LINE_PAD:.1f}" x2="{cx_c:.1f}" y2="{cy_lbl + SLOPE_CROSS_LINE_PAD:.1f}" stroke="var(--text-secondary)" stroke-width="1.0" stroke-dasharray="2,2"/>')
        parts.append(svg_knockout_label(cx_c, cy_lbl, str(cross_cfg["label"]), anchor="middle", size=SLOPE_CROSS_FONT_SIZE, weight="600", fill="var(--text-primary)", surface_fill="var(--bg-canvas)", x_bounds=(xr1 + SLOPE_CROSS_X_PAD, xr2 - SLOPE_CROSS_X_PAD)))

    parts.append("</svg>")
    body = "\n".join(parts)
    return f'<div class="va-figure-scroll">{body}</div>'
