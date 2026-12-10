# SPDX-License-Identifier: Apache-2.0
"""Quiet UI Pillar 2 — Modality 3 (Hardware Bitfields & Protocol Registers) Compiler."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

from .svg_labels import halo_text, render_pill_html
from .tokens_and_scales import esc

MAX_REGISTER_WIDTH_BITS = 128
MAX_BITFIELD_FIELDS = 128
BITS_PER_ROW = 16
CELL_X0 = 40.0
CELL_W = 40.0
ROW_PITCH = 98.0
BOX_TOP = 22.0
BOX_H = 48.0
SVG_PAD_TOP = 18
SVG_PAD_BOT = 16
CHAR_WIDTH_PX = 7.2
LABEL_PAD_PX = 10
MIN_LABEL_CHARS = 2
MIN_BIT_FONT_SIZE = 11.5
COMPACT_BIN_WIDTH = 6
_HEX_DIGITS = frozenset("0123456789abcdefABCDEF")

ACCESS_STYLE: dict[str, dict[str, str]] = {
    "RO": {"fill": "var(--bg-elevated)", "stroke": "var(--border-strong)", "dash": "none", "fg": "var(--text-primary)"},
    "RW": {"fill": "var(--tint-indigo-bg)", "stroke": "var(--accent-primary)", "dash": "none", "fg": "var(--tint-indigo-fg)"},
    "W1C": {"fill": "var(--tint-amber-bg)", "stroke": "var(--status-warn)", "dash": "4,3", "fg": "var(--tint-amber-fg)"},
    "RC": {"fill": "var(--tint-violet-bg)", "stroke": "var(--tint-violet-fg)", "dash": "2,2", "fg": "var(--tint-violet-fg)"},
    "WO": {"fill": "var(--tint-rose-bg)", "stroke": "var(--status-danger)", "dash": "none", "fg": "var(--tint-rose-fg)"},
}


def _validate_bitfield_spec(meta: dict[str, Any], fields: Any) -> int:
    """Validate register width and field bit ranges; return register width in bits."""
    width_bits = meta.get("register_width_bits", 32)
    if isinstance(width_bits, bool) or not isinstance(width_bits, int) or not (1 <= width_bits <= MAX_REGISTER_WIDTH_BITS):
        raise ValueError(f"register_width_bits must be an int in [1, {MAX_REGISTER_WIDTH_BITS}]")
    if not isinstance(fields, Sequence) or isinstance(fields, (str, bytes, bytearray)) or len(fields) > MAX_BITFIELD_FIELDS:
        raise ValueError(f"fields must be a sequence with at most {MAX_BITFIELD_FIELDS} entries")
    for f in fields:
        br = f.get("bit_range") if isinstance(f, dict) else None
        if not isinstance(br, Sequence) or isinstance(br, (str, bytes, bytearray)) or len(br) != 2:
            raise ValueError("Each bitfield must be a mapping with a 2-element bit_range")
        a, b = br[0], br[1]
        if isinstance(a, bool) or not isinstance(a, int) or isinstance(b, bool) or not isinstance(b, int):
            raise ValueError("bit_range bounds must be non-bool integers")
        msb, lsb = max(a, b), min(a, b)
        if not (0 <= lsb <= msb < width_bits):
            raise ValueError(f"bit_range [{msb}:{lsb}] out of bounds for {width_bits}-bit register")
    return width_bits


def _mask_hex_nibbles(raw: Any) -> str:
    """Mask hex literals as 0xXXX... or return [REDACTED] for non-hex values."""
    s = str(raw).strip()
    if s.lower().startswith("0x"):
        digits = s[2:]
        if digits and all(ch in _HEX_DIGITS for ch in digits):
            return "0x" + ("X" * len(digits))
    return "[REDACTED]"


def _parse_int(val: Any, default: int = 0) -> int:
    if isinstance(val, int):
        return val
    if isinstance(val, str):
        s = val.strip()
        try:
            return int(s, 16) if s.lower().startswith("0x") else int(s)
        except ValueError:
            return default
    return default


def _fit_field_label(name: str, short_name: str | None, width_px: float) -> str:
    """Select label that fits comfortably inside bit-span rectangle without overflowing."""
    if short_name and len(name) * CHAR_WIDTH_PX > width_px - LABEL_PAD_PX:
        return short_name
    max_chars = max(MIN_LABEL_CHARS, int((width_px - LABEL_PAD_PX) / CHAR_WIDTH_PX))
    return name if len(name) <= max_chars else name[:max_chars]


def _extract_field_val(meta: dict[str, Any], f: dict[str, Any], cur_reg: int) -> tuple[int, int, int, int]:
    a, b = int(f["bit_range"][0]), int(f["bit_range"][1])
    msb, lsb = max(a, b), min(a, b)
    width = msb - lsb + 1
    mask = (1 << width) - 1
    val = (cur_reg >> lsb) & mask if meta.get("current_value") is not None else _parse_int(f.get("current_value", 0))
    return msb, lsb, width, val


def _render_l1_overview(meta: dict[str, Any], fields: list[dict[str, Any]], redact_values: bool = False) -> str:
    """Render L1 Orientation readiness pills decoded cleanly without register syntax."""
    _validate_bitfield_spec(meta, fields)
    redact = bool(redact_values or meta.get("redact_values"))
    cur_reg = _parse_int(meta.get("current_value", 0))
    pills: list[str] = []
    for f in fields:
        name = str(f.get("name", "FIELD"))
        if name.upper() == "RESERVED":
            continue
        label = " ".join(w if w in {"PLL", "TX", "RX", "FEC", "CRC", "LOS", "FIFO", "DMA", "OCXO", "PTP", "PPS"} else w.title() for w in name.replace("_", " ").split())
        if redact:
            pills.append(render_pill_html(f"{label}: [REDACTED]", variant="tag"))
            continue
        _, _, _, cur = _extract_field_val(meta, f, cur_reg)
        is_fault = "FAULT" in name.upper() or "LOS" in name.upper() or "ERR" in name.upper()
        if is_fault:
            state = "fault" if cur > 0 else "nominal"
            pills.append(render_pill_html(f"{label}: {'FAULT' if cur > 0 else 'CLEAR'}", variant="status", state=state))
        elif cur > 0:
            pills.append(render_pill_html(f"{label}: ACTIVE ({cur})", variant="status", state="nominal"))
        else:
            pills.append(render_pill_html(f"{label}: INACTIVE", variant="tag"))
    title = meta.get("title", "Subsystem Readiness")
    return (
        f'<div class="qe-bitfield-l1"><div class="qe-bf-hdr qe-bit-meta"><span class="va-kicker">SUBSYSTEM STATUS</span>'
        f'<span class="qe-bf-meta">{esc(title)}</span></div>'
        f'<div class="qe-bf-pill-row">{"".join(pills)}</div></div>'
    )


def _render_bit_strip_svg(meta: dict[str, Any], fields: list[dict[str, Any]], rigor: str, redact_values: bool = False) -> str:
    """Render 16-bit-per-row hardware bitfield SVG with exact bit index rulers."""
    width_bits = int(meta.get("register_width_bits", 32))
    redact = bool(redact_values or meta.get("redact_values"))
    bits_per_row = BITS_PER_ROW if width_bits >= BITS_PER_ROW else width_bits
    num_rows = max(1, (width_bits + bits_per_row - 1) // bits_per_row)
    cur_reg = _parse_int(meta.get("current_value", 0))

    vb_w = int(CELL_X0 * 2 + bits_per_row * CELL_W)
    vb_h = int(SVG_PAD_TOP + num_rows * ROW_PITCH + SVG_PAD_BOT)

    parts: list[str] = [
        f'<svg class="qe-svg qe-svg-720" viewBox="0 0 {vb_w} {vb_h}" role="img" '
        f'aria-label="{esc(meta.get("title", "Hardware Register Map"))}">'
    ]

    for r_idx in range(num_rows):
        msb_row = width_bits - 1 - r_idx * bits_per_row
        lsb_row = max(0, msb_row - bits_per_row + 1)
        ry = 14.0 + r_idx * ROW_PITCH

        for col in range(bits_per_row):
            bit_idx = msb_row - col
            if bit_idx < lsb_row:
                break
            cx = CELL_X0 + col * CELL_W
            parts.append(f'<rect data-role="bitheader" x="{cx:.1f}" y="{ry:.1f}" width="{CELL_W:.1f}" height="{BOX_TOP:.1f}" fill="var(--bg-header)" stroke="var(--border-hairline)" stroke-width="0.8"/>')
            parts.append(halo_text(cx + CELL_W / 2.0, ry + 15.0, str(bit_idx), anchor="middle", size=MIN_BIT_FONT_SIZE, weight="600", fill="var(--text-muted)", halo=False))

        for f in fields:
            f_msb, f_lsb, _, _ = _extract_field_val(meta, f, cur_reg)
            seg_msb, seg_lsb = min(f_msb, msb_row), max(f_lsb, lsb_row)
            if seg_msb < seg_lsb:
                continue
            col_start = msb_row - seg_msb
            span_bits = seg_msb - seg_lsb + 1
            fx, fw = CELL_X0 + col_start * CELL_W, span_bits * CELL_W
            acc = str(f.get("access", "RO")).upper()
            st = ACCESS_STYLE.get(acc, ACCESS_STYLE["RO"])
            dash = f' stroke-dasharray="{st["dash"]}"' if st["dash"] != "none" else ""
            parts.append(f'<rect data-role="bitcell" x="{fx:.1f}" y="{ry + BOX_TOP:.1f}" width="{fw:.1f}" height="{BOX_H:.1f}" fill="{st["fill"]}" stroke="{st["stroke"]}" stroke-width="1.4"{dash}/>')

            lbl = _fit_field_label(str(f.get("name", "")), f.get("short_name"), fw)
            parts.append(halo_text(fx + fw / 2.0, ry + BOX_TOP + 20.0, lbl, anchor="middle", size=MIN_BIT_FONT_SIZE, weight="700", fill=st["fg"], halo=False))
            parts.append(halo_text(fx + fw / 2.0, ry + BOX_TOP + 37.0, acc, anchor="middle", size=MIN_BIT_FONT_SIZE, weight="500", fill="var(--text-secondary)", halo=False))

            if rigor == "L3":
                for b in range(seg_msb, seg_lsb - 1, -1):
                    bx = CELL_X0 + (msb_row - b) * CELL_W + CELL_W / 2.0
                    bit_val = 0 if redact else (cur_reg >> b) & 1
                    bit_txt = "X" if redact else str(bit_val)
                    bit_col = "var(--accent-focal)" if (bit_val and not redact) else "var(--text-muted)"
                    bit_w = "700" if (bit_val and not redact) else "400"
                    parts.append(halo_text(bx, ry + BOX_TOP + BOX_H + 15.0, bit_txt, anchor="middle", size=MIN_BIT_FONT_SIZE, weight=bit_w, fill=bit_col, halo=False))

    parts.append("</svg>")
    return "\n".join(parts)


def _render_decode_table(meta: dict[str, Any], fields: list[dict[str, Any]], rigor: str, redact_values: bool = False) -> str:
    """Render synchronized bit-decode table below hardware strip."""
    redact = bool(redact_values or meta.get("redact_values"))
    cur_reg = _parse_int(meta.get("current_value", 0))
    title = f'{meta.get("mnemonic", "Register")} Bit Decode Ledger'
    out: list[str] = [
        f'<div class="va-bleed-wide va-table-wrap" tabindex="0" role="region" aria-label="{esc(title)}">',
        '<table class="booktabs qe-table">',
        f'<caption class="qe-table-caption">{esc(title)}</caption>',
        '<thead><tr><th scope="col">Bits</th><th scope="col">Field</th><th scope="col">Access</th>'
        '<th scope="col" class="num">Reset</th><th scope="col" class="num">Value</th><th scope="col">Operational Decode</th></tr></thead><tbody>',
    ]
    for f in fields:
        msb, lsb, width, val = _extract_field_val(meta, f, cur_reg)
        span_str = f"[{msb}]" if msb == lsb else f"[{msb}:{lsb}]"
        if redact:
            val_fmt = f"0b{'X' * width} ([REDACTED])" if width <= COMPACT_BIN_WIDTH else f"0x{'X' * max(1, (width + 3) // 4)} ([REDACTED])"
        else:
            val_fmt = f"0b{val:0{width}b} ({val})" if width <= COMPACT_BIN_WIDTH else f"0x{val:X} ({val})"
        rst = _parse_int(f.get("reset", 0))
        acc = str(f.get("access", "RO")).upper()
        note = str(f.get("description", "")) if rigor == "L3" else str(f.get("description", "")).split(".")[0]
        safety = render_pill_html("INTERLOCK", variant="tag") if f.get("safety_critical") else ""
        acc_html = '<span class="qe-bf-access-ro">RO</span>' if acc == "RO" else render_pill_html(acc, variant="tag")
        out.append(
            f'<tr><th scope="row" class="va-nums" data-label="Bits">{esc(span_str)}</th>'
            f'<td data-label="Field"><span class="qe-bf-field"><code>{esc(f.get("name", ""))}</code>{safety}</span></td>'
            f'<td data-label="Access">{acc_html}</td>'
            f'<td class="num" data-label="Reset">0x{rst:X}</td>'
            f'<td class="num" data-label="Value">{esc(val_fmt)}</td>'
            f'<td data-label="Decode">{esc(note)}</td></tr>'
        )
    out.append("</tbody></table></div>")
    return "\n".join(out)


def _compile_single_register(meta: dict[str, Any], fields: list[dict[str, Any]], eff_rigor: str, medium: str, redact_values: bool = False) -> str:
    _validate_bitfield_spec(meta, fields)
    redact = bool(redact_values or meta.get("redact_values"))
    if eff_rigor == "L1":
        return _render_l1_overview(meta, fields, redact_values=redact)
    hdr_bits = [
        f'<span class="va-kicker">{esc(meta.get("mnemonic", "MMIO_REG"))}</span>',
        f'<span class="qe-bf-addr va-nums">Offset: {esc(meta.get("address_offset", "0x0000"))}</span>',
        f'<span class="qe-bf-addr va-nums">Reset: {esc(meta.get("reset_value", "0x0"))}</span>',
    ]
    if meta.get("current_value") is not None:
        live_val = _mask_hex_nibbles(meta["current_value"]) if redact else meta["current_value"]
        hdr_bits.append(render_pill_html(f"Live: {live_val}", variant="tag", extra_cls="va-nums"))
    header = f'<div class="qe-bf-hdr qe-bit-meta">{"".join(hdr_bits)}</div>'
    svg = f'<div class="va-figure-scroll" tabindex="0" role="region" aria-label="{esc(meta.get("title", "Register Strip"))}">{_render_bit_strip_svg(meta, fields, eff_rigor, redact_values=redact)}</div>'
    table = _render_decode_table(meta, fields, eff_rigor, redact_values=redact)
    return f'<div class="qe-bitfield-wrap" data-rigor="{esc(eff_rigor)}" data-medium="{esc(medium)}">{header}{svg}{table}</div>'


def compile_bitfield(spec: dict[str, Any], rigor: str | None = None, medium: str = "m2", theme: str = "white", chrome: str = "bench") -> str:
    """Compile Modality 3 (urn:quiet-ui:schema:v9:bitfield) into semantic HTML/SVG."""
    meta = spec.get("metadata", {})
    eff_rigor = (rigor or meta.get("rigor_level", "L3")).upper()
    top_redact = bool(spec.get("redact_values") or meta.get("redact_values"))
    if spec.get("registers"):
        return "\n".join(
            _compile_single_register(r.get("metadata", meta), r.get("fields", []), eff_rigor, medium, redact_values=bool(top_redact or r.get("redact_values") or (r.get("metadata") or {}).get("redact_values")))
            for r in spec["registers"]
        )
    return _compile_single_register(meta, spec.get("fields", []), eff_rigor, medium, redact_values=top_redact)
