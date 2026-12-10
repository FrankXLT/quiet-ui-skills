#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Shared security guards, bounded HTTP fetching, and browser flags for Quiet UI audits."""

from __future__ import annotations

import ipaddress
import os
import re
import socket
import urllib.parse
import urllib.request
from typing import Any, Mapping

PAGE_LOAD_TIMEOUT_SEC = 15
SCRIPT_TIMEOUT_SEC = 10
DEFAULT_HTTP_TIMEOUT_SEC = 10
MAX_HTTP_RESPONSE_BYTES = 8 * 1024 * 1024
MAX_IFRAME_DEPTH = 2
MAX_COLLISION_NODES = 1500
MAX_SNIPPET_LEN = 48

_CONTROL_CHAR_RE = re.compile(r"[\x00-\x1f\x7f-\x9f]+")
_WHITESPACE_RE = re.compile(r"\s+")
_UNSAFE_URL_RE = re.compile(r"[\s\x00-\x1f\x7f-\x9f]")
_METADATA_HOSTS = frozenset({"169.254.169.254", "metadata.google.internal", "metadata.goog"})

_BASE_CHROME_FLAGS: tuple[str, ...] = (
    "--headless=new",
    "--ozone-platform=headless",
    "--disable-gpu",
    "--disable-vulkan",
    "--use-gl=angle",
    "--use-angle=swiftshader-webgl",
    "--disable-dev-shm-usage",
)

JS_SECURITY_HELPERS = f"""
const MAX_IFRAME_DEPTH = {MAX_IFRAME_DEPTH};
const MAX_COLLISION_NODES = {MAX_COLLISION_NODES};
function _qeSanitize(raw, maxLen = {MAX_SNIPPET_LEN}) {{
  return String(raw == null ? '' : raw)
    .replace(/[\\u0000-\\u001f\\u007f-\\u009f]+/g, ' ')
    .replace(/\\s+/g, ' ')
    .trim()
    .slice(0, maxLen);
}}
""".strip()


def sanitize_finding_text(raw: Any, max_len: int = MAX_SNIPPET_LEN) -> str:
    """Strip control characters, collapse whitespace, and truncate audit text."""
    text = "" if raw is None else str(raw)
    cleaned = _CONTROL_CHAR_RE.sub(" ", text)
    return _WHITESPACE_RE.sub(" ", cleaned).strip()[: max(0, max_len)]


def _normalize_host(host: str | None) -> str:
    return host.strip().strip("[]").rstrip(".").lower() if host else ""


def _parse_ip(host: str) -> ipaddress.IPv4Address | ipaddress.IPv6Address | None:
    try:
        return ipaddress.ip_address(host.split("%", 1)[0])
    except ValueError:
        return None


def _is_loopback_ip(ip_obj: ipaddress.IPv4Address | ipaddress.IPv6Address) -> bool:
    if ip_obj.is_loopback:
        return True
    return isinstance(ip_obj, ipaddress.IPv6Address) and ip_obj.ipv4_mapped is not None and ip_obj.ipv4_mapped.is_loopback


def _is_blocked_remote_ip(ip_obj: ipaddress.IPv4Address | ipaddress.IPv6Address) -> bool:
    if any((
        ip_obj.is_private,
        ip_obj.is_loopback,
        ip_obj.is_link_local,
        ip_obj.is_multicast,
        ip_obj.is_reserved,
        ip_obj.is_unspecified,
    )):
        return True
    if isinstance(ip_obj, ipaddress.IPv6Address) and ip_obj.ipv4_mapped is not None:
        return _is_blocked_remote_ip(ip_obj.ipv4_mapped)
    return False


def is_loopback_host(host: str | None) -> bool:
    """Return True when host is localhost or a loopback IP (127.0.0.0/8, ::1)."""
    normalized = _normalize_host(host)
    if not normalized:
        return False
    if normalized == "localhost":
        return True
    ip_obj = _parse_ip(normalized)
    return _is_loopback_ip(ip_obj) if ip_obj is not None else False


def _parse_safe_http_url(url: str) -> urllib.parse.SplitResult:
    if not isinstance(url, str) or not url or _UNSAFE_URL_RE.search(url):
        raise ValueError("[INVALID_URL] URL must be a non-empty string without whitespace or control characters.")
    parsed = urllib.parse.urlsplit(url)
    if parsed.scheme.lower() not in ("http", "https"):
        raise ValueError(f"[INVALID_URL] Unsupported URL scheme: {sanitize_finding_text(parsed.scheme)}")
    if parsed.username is not None or parsed.password is not None:
        raise ValueError("[INVALID_URL] URLs containing embedded credentials are not allowed.")
    if not parsed.hostname:
        raise ValueError("[INVALID_URL] URL is missing a hostname.")
    return parsed


def validate_url_target(url: str, *, allow_remote: bool = False) -> str:
    """Validate an HTTP(S) target URL, blocking non-loopback hosts by default."""
    parsed = _parse_safe_http_url(url)
    if not allow_remote and not is_loopback_host(parsed.hostname):
        host = sanitize_finding_text(parsed.hostname)
        raise ValueError(
            f"[REMOTE_URL_BLOCKED] Non-loopback URL target '{host}' blocked; pass allow_remote=True to allow."
        )
    return url


def _validate_remote_redirect_host(hostname: str, port: int | None) -> None:
    normalized = _normalize_host(hostname)
    if not normalized or normalized == "localhost" or normalized.endswith(".localhost") or normalized in _METADATA_HOSTS:
        raise ValueError(f"[REDIRECT_BLOCKED] Redirect to restricted host '{sanitize_finding_text(hostname)}' blocked.")

    literal_ip = _parse_ip(normalized)
    if literal_ip is not None:
        if _is_blocked_remote_ip(literal_ip):
            raise ValueError(
                f"[REDIRECT_BLOCKED] Redirect to private/link-local IP '{sanitize_finding_text(hostname)}' blocked."
            )
        return

    try:
        infos = socket.getaddrinfo(normalized, port, type=socket.SOCK_STREAM)
    except OSError:
        return

    for info in infos:
        sockaddr = info[4]
        if not sockaddr:
            continue
        resolved_ip = _parse_ip(str(sockaddr[0]))
        if resolved_ip is not None and _is_blocked_remote_ip(resolved_ip):
            raise ValueError(
                f"[REDIRECT_BLOCKED] Redirect host '{sanitize_finding_text(hostname)}' resolves to restricted IP."
            )


class _SafeRedirectHandler(urllib.request.HTTPRedirectHandler):
    """Redirect handler enforcing scheme, credential, and SSRF target policies."""

    def __init__(self, *, allow_remote: bool = False) -> None:
        super().__init__()
        self.allow_remote = allow_remote

    def redirect_request(
        self, req: urllib.request.Request, fp: Any, code: int, msg: str, headers: Any, newurl: str
    ) -> urllib.request.Request | None:
        target = urllib.parse.urljoin(req.full_url, newurl)
        parsed = _parse_safe_http_url(target)
        if not self.allow_remote:
            if not is_loopback_host(parsed.hostname):
                raise ValueError(
                    f"[REMOTE_URL_BLOCKED] Redirect to non-loopback host '{sanitize_finding_text(parsed.hostname)}' blocked."
                )
        else:
            _validate_remote_redirect_host(parsed.hostname or "", parsed.port)
        return super().redirect_request(req, fp, code, msg, headers, target)


def fetch_url_bounded(
    url: str,
    *,
    allow_remote: bool = False,
    timeout: float = DEFAULT_HTTP_TIMEOUT_SEC,
    max_bytes: int = MAX_HTTP_RESPONSE_BYTES,
) -> str:
    """Fetch an HTTP(S) resource with SSRF redirect guards and a strict byte limit."""
    safe_url = validate_url_target(url, allow_remote=allow_remote)
    opener = urllib.request.build_opener(_SafeRedirectHandler(allow_remote=allow_remote))
    with opener.open(urllib.request.Request(safe_url), timeout=timeout) as resp:
        payload = resp.read(max_bytes + 1)
        if len(payload) > max_bytes:
            raise ValueError(f"[RESPONSE_TOO_LARGE] Response exceeded max_bytes limit ({max_bytes}).")
        headers = getattr(resp, "headers", None)
        charset = headers.get_content_charset("utf-8") if hasattr(headers, "get_content_charset") else "utf-8"
        return payload.decode(charset or "utf-8", errors="replace")


def resolve_chrome_flags(
    *, no_chrome_sandbox: bool = False, environ: Mapping[str, str] | None = None, euid: int | None = None
) -> tuple[str, ...]:
    """Return headless Chrome flags, keeping the OS sandbox enabled unless opted out or root."""
    env = os.environ if environ is None else environ
    uid = os.geteuid() if (euid is None and hasattr(os, "geteuid")) else euid
    if no_chrome_sandbox or env.get("QUIET_CHROME_NO_SANDBOX") == "1" or uid == 0:
        return (*_BASE_CHROME_FLAGS, "--no-sandbox")
    return _BASE_CHROME_FLAGS


def configure_driver_timeouts(
    driver: Any, *, page_load_sec: int = PAGE_LOAD_TIMEOUT_SEC, script_sec: int = SCRIPT_TIMEOUT_SEC
) -> None:
    """Configure page-load and script execution timeouts on a Selenium WebDriver."""
    driver.set_page_load_timeout(page_load_sec)
    driver.set_script_timeout(script_sec)
