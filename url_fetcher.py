"""SSRF-safe, robots.txt-compliant public job page fetcher."""

from __future__ import annotations

import ipaddress
import re
import socket
import urllib.error
import urllib.request
import urllib.robotparser
from dataclasses import dataclass
from typing import Optional
from urllib.parse import urljoin, urlparse

try:
    from job_copilot.guard import GuardResult, sanitize_posting
except ImportError:
    from guard import GuardResult, sanitize_posting

USER_AGENT = "Mozilla/5.0 (compatible; AnkitJobCopilot/1.0)"
MAX_BYTES = 4 * 1024 * 1024
TIMEOUT_SEC = 20


@dataclass
class FetchedPage:
    ok: bool
    url: str
    title: str
    guard: GuardResult
    error: Optional[str] = None


def _is_public_host(hostname: str) -> bool:
    if not hostname or hostname.lower() in ("localhost", "localhost.localdomain"):
        return False
    try:
        infos = socket.getaddrinfo(hostname, None)
    except socket.gaierror:
        return False
    for _, _, _, _, sockaddr in infos:
        ip_str = sockaddr[0]
        try:
            ip = ipaddress.ip_address(ip_str)
        except ValueError:
            return False
        if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_multicast or ip.is_reserved or ip.is_unspecified:
            return False
    return True


def _robots_allows(url: str) -> bool:
    parsed = urlparse(url)
    robots_url = f"{parsed.scheme}://{parsed.netloc}/robots.txt"
    rp = urllib.robotparser.RobotFileParser()
    try:
        req = urllib.request.Request(robots_url, headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(req, timeout=6) as resp:
            raw = resp.read(256 * 1024).decode("utf-8", errors="replace")
        rp.parse(raw.splitlines())
        return rp.can_fetch("*", url)
    except urllib.error.HTTPError as exc:
        # Standard robots.txt convention: 404/410 means no restrictions; 401/403/5xx treat cautiously
        return exc.code in (404, 410)
    except Exception:
        return True


def fetch_public_job_page(url: str) -> FetchedPage:
    parsed = urlparse(url.strip())
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        return FetchedPage(ok=False, url=url, title="", guard=GuardResult(""), error="Invalid http(s) URL")

    if not parsed.hostname or not _is_public_host(parsed.hostname):
        return FetchedPage(ok=False, url=url, title="", guard=GuardResult(""), error="Blocked non-public or unresolvable host")

    if not _robots_allows(url):
        return FetchedPage(ok=False, url=url, title="", guard=GuardResult(""), error="Blocked by site robots.txt policy (paste JD manually)")

    class _SafeRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, req, fp, code, msg, headers, newurl):
            target = urljoin(req.full_url, newurl)
            tp = urlparse(target)
            if tp.scheme not in ("http", "https") or not tp.hostname or not _is_public_host(tp.hostname):
                raise urllib.error.URLError("Unsafe redirect target blocked")
            if not _robots_allows(target):
                raise urllib.error.URLError("Redirect target disallowed by robots.txt")
            return super().redirect_request(req, fp, code, msg, headers, target)

    opener = urllib.request.build_opener(_SafeRedirect)
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "text/html,application/xhtml+xml,*/*;q=0.8"})
    try:
        with opener.open(req, timeout=TIMEOUT_SEC) as resp:
            raw_bytes = resp.read(MAX_BYTES)
            charset = resp.headers.get_content_charset() or "utf-8"
            raw_html = raw_bytes.decode(charset, errors="replace")
            final_url = resp.geturl()
    except Exception as exc:
        return FetchedPage(ok=False, url=url, title="", guard=GuardResult(""), error=f"Fetch failed: {exc}")

    title_m = re.search(r"<title[^>]*>(.*?)</title>", raw_html, re.I | re.S)
    page_title = re.sub(r"\s+", " ", title_m.group(1)).strip() if title_m else ""
    guard_res = sanitize_posting(raw_html, is_html=True)
    if not guard_res.cleaned_text:
        return FetchedPage(ok=False, url=final_url, title=page_title, guard=guard_res, error="No readable text extracted (likely JS-rendered; paste JD text)")

    return FetchedPage(ok=True, url=final_url, title=page_title, guard=guard_res)
