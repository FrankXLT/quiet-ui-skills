#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""WF-11 Standalone Three-Pass Wiring & Schema Contract Validator CLI and API (Python >=3.10 stdlib; optional selenium/Chrome for Pass 3 --cdp)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Iterable

_SCRIPT_DIR = str(Path(__file__).resolve().parent)
if _SCRIPT_DIR not in sys.path:
    sys.path.insert(0, _SCRIPT_DIR)

from audit_security_guards import fetch_url_bounded, sanitize_finding_text  # noqa: E402
from audit_static_rules import SKIP_DIRS, parse_mount_prefixes  # noqa: E402
from audit_wiring_static import audit_wiring_html, audit_wiring_static  # noqa: E402


def _parse_viewports(raw: str | Iterable[int] | None) -> tuple[int, ...]:
    """Normalize comma-separated viewport widths or int sequence into sorted unique tuple."""
    if raw is None:
        return (390, 900, 1440)
    if isinstance(raw, str):
        vals = [int(part.strip()) for part in raw.split(",") if part.strip()]
    else:
        vals = [int(v) for v in raw]
    cleaned = tuple(v for v in vals if v > 0)
    return cleaned or (390, 900, 1440)


def _normalize_mounts(mount_prefixes: dict[str, Path] | list[str] | None) -> dict[str, Path]:
    if not mount_prefixes:
        return {}
    if isinstance(mount_prefixes, dict):
        return {str(k): Path(v).expanduser().resolve() for k, v in mount_prefixes.items()}
    return parse_mount_prefixes(list(mount_prefixes))


def _discover_html(path: Path) -> list[Path]:
    if path.is_file():
        return [path] if path.suffix.lower() in {".html", ".htm"} else []
    if not path.is_dir():
        return []
    return sorted(
        f for f in path.rglob("*")
        if f.is_file() and f.resolve().is_relative_to(path) and not (set(f.parts) & SKIP_DIRS) and f.suffix.lower() in {".html", ".htm"}
    )


def _run_cdp_safe(
    target_str: str,
    html_files: list[Path] | None,
    viewports: tuple[int, ...],
    allow_showcase_chrome: bool,
    allow_remote_url: bool = False,
    no_chrome_sandbox: bool = False,
) -> list[str]:
    """Run optional Pass 3 CDP checks; emit graceful warning if selenium/Chrome is unavailable."""
    try:
        import selenium  # noqa: F401
        from selenium.common.exceptions import WebDriverException
        from audit_wiring_cdp import run_wiring_cdp
    except ImportError as exc:
        print(f"[WARN] Pass 3 CDP skipped (selenium/audit_wiring_cdp unavailable): {exc}", file=sys.stderr)
        return []
    try:
        return run_wiring_cdp(
            target_str,
            html_files,
            viewports=viewports,
            allow_showcase_chrome=allow_showcase_chrome,
            allow_remote_url=allow_remote_url,
            no_chrome_sandbox=no_chrome_sandbox,
        )
    except (WebDriverException, OSError, RuntimeError) as exc:
        print(f"[WARN] Pass 3 CDP skipped (Chrome/WebDriver unavailable): {exc}", file=sys.stderr)
        return []


def audit_wiring(
    target: str | Path | list[str | Path],
    *,
    schema: str | Path | None = None,
    cdp: bool = False,
    viewports: tuple[int, ...] | list[int] | str = (390, 900, 1440),
    mount_prefixes: dict[str, Path] | list[str] | None = None,
    allow_showcase_chrome: bool = False,
    allow_remote_url: bool = False,
    no_chrome_sandbox: bool = False,
) -> dict[str, Any]:
    """Run WF-11 Pass 1-3 wiring validation over file, directory, or URL target(s)."""
    items = list(target) if isinstance(target, (list, tuple)) else [target]
    mounts = _normalize_mounts(mount_prefixes)
    vps = _parse_viewports(viewports)
    schema_p = Path(schema).expanduser().resolve() if schema else None
    static_findings: list[str] = []
    cdp_findings: list[str] = []

    if schema_p is not None and not schema_p.is_file():
        static_findings.append(f"[MISSING_SCHEMA] Schema file not found: {schema}")
        schema_p = None

    for item in items:
        t_str = str(item)
        if t_str.startswith(("http://", "https://")):
            try:
                html = fetch_url_bounded(t_str, allow_remote=allow_remote_url)
                static_findings.extend(audit_wiring_html(
                    html, t_str, mount_prefixes=mounts, schema_path=schema_p, allow_showcase_chrome=allow_showcase_chrome,
                ))
                if cdp:
                    cdp_findings.extend(_run_cdp_safe(
                        t_str, None, vps, allow_showcase_chrome,
                        allow_remote_url=allow_remote_url, no_chrome_sandbox=no_chrome_sandbox,
                    ))
            except (OSError, ValueError) as exc:
                static_findings.append(
                    f"[FETCH_ERROR] {sanitize_finding_text(t_str, 96)}: {sanitize_finding_text(exc, 120)}"
                )
            continue

        p = Path(t_str).expanduser().resolve()
        static_findings.extend(audit_wiring_static(
            [p], schema_path=schema_p, allow_showcase_chrome=allow_showcase_chrome, mount_prefixes=mounts,
        ))
        if cdp and p.exists():
            html_files = _discover_html(p)
            if html_files:
                cdp_findings.extend(_run_cdp_safe(
                    str(p), html_files, vps, allow_showcase_chrome,
                    allow_remote_url=allow_remote_url, no_chrome_sandbox=no_chrome_sandbox,
                ))

    static_dedup = list(dict.fromkeys(static_findings))
    cdp_dedup = list(dict.fromkeys(cdp_findings))
    findings = list(dict.fromkeys([*static_dedup, *cdp_dedup]))
    target_out = str(items[0]) if len(items) == 1 else [str(x) for x in items]
    return {
        "ok": not findings,
        "target": target_out,
        "static_findings": static_dedup,
        "cdp_findings": cdp_dedup,
        "findings": findings,
    }


def main(argv: list[str] | None = None) -> int:
    """CLI entry point for standalone WF-11 wiring and schema contract validation."""
    parser = argparse.ArgumentParser(description="Quiet UI WF-11 Three-Pass Wiring & Schema Contract Validator.")
    parser.add_argument("target", nargs="+", help="HTML/JS file, directory, or http(s):// URL")
    parser.add_argument("--schema", help="JSON Schema or OpenAPI spec path for Pass 2 binding checks")
    parser.add_argument("--cdp", action="store_true", help="Run optional Pass 3 Headless Chrome causal perturbation audit")
    parser.add_argument("--viewports", default="390,900,1440", help="Comma-separated Pass 3 viewport widths (default: 390,900,1440)")
    parser.add_argument("--mount-prefix", action="append", default=[], help="Mount mapping PREFIX=DIR for rooted assets (repeatable)")
    parser.add_argument("--allow-showcase-chrome", action="store_true", help="Allow Quiet UI showcase/bench shell controls in topbar")
    parser.add_argument("--allow-remote-url", action="store_true", help="Allow non-loopback http(s):// targets (private/link-local redirects blocked)")
    parser.add_argument("--no-chrome-sandbox", action="store_true", help="Opt-in --no-sandbox Chrome flag for restricted container environments")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    args = parser.parse_args(argv)

    tgt: str | list[str] = args.target[0] if len(args.target) == 1 else list(args.target)
    result = audit_wiring(
        tgt,
        schema=args.schema,
        cdp=args.cdp,
        viewports=_parse_viewports(args.viewports),
        mount_prefixes=parse_mount_prefixes(args.mount_prefix),
        allow_showcase_chrome=args.allow_showcase_chrome,
        allow_remote_url=args.allow_remote_url,
        no_chrome_sandbox=args.no_chrome_sandbox,
    )
    if args.json:
        print(json.dumps(result, indent=2))
    elif result["findings"]:
        for msg in result["findings"]:
            print(f"[FAIL] {msg}")
        print(f"[ERROR] {len(result['findings'])} wiring contract violation(s) found.")
    else:
        print(f"[PASS] Quiet UI wiring audit clean -> {result['target']}")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
