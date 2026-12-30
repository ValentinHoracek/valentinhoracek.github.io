#!/usr/bin/env python3
"""
Smoke test of the live site https://valentinhoracek.com.

Checks what visitors get, end to end (GitHub Pages + Cloudflare):
  1. Pages and files answer 200.
  2. http:// and www. redirect to https://valentinhoracek.com/.
  3. Security headers from the Cloudflare rule are present with the right values,
     and the GitHub header Access-Control-Allow-Origin is removed.
  4. The TLS certificate visitors see is valid long enough.
  5. With --dist DIR: the live pages are the ones just built (deploy + cache purge
     worked). Retries for a while, because CDNs need a moment.

Usage:
  python3 scripts/smoke-test.py                 # live checks only
  python3 scripts/smoke-test.py --dist dist     # also compare with the build
"""

import argparse
import http.client
import re
import socket
import ssl
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

HOST = "valentinhoracek.com"

PATHS = [
    "/",
    "/about",
    "/about.html",
    "/blog/",
    "/contact",
    "/contact.html",  # opened from the NFC business card
    "/contact.vcf",
    "/robots.txt",
    "/sitemap.xml",
    "/blog/index.xml",
    "/blog/sitemap.xml",
    "/assets/img/og-image.png",
    "/.well-known/security.txt",
    "/favicon.ico",
    "/css/Main.min.css",
    "/assets/fonts/ibm-plex-mono/ibm-plex-mono-latin-400-normal.woff2",
]

# Files compared with the build (--dist). CSS is included so a stale Cloudflare
# cache is caught too. Line endings are ignored, so a Windows checkout compares too.
#   "equal":    live file must be the built file
#   "contains": live file must contain the built file (Cloudflare can add its own
#               managed block to robots.txt for some clients)
COMPARE = {
    "/": ("index.html", "equal"),
    "/about": ("about.html", "equal"),
    "/about.html": ("about.html", "equal"),
    "/robots.txt": ("robots.txt", "contains"),
    "/.well-known/security.txt": (".well-known/security.txt", "equal"),
    "/css/Main.min.css": ("css/Main.min.css", "equal"),
}

# header -> text the value must contain (lower case)
REQUIRED_HEADERS = {
    "strict-transport-security": "max-age=31536000",
    "content-security-policy": "default-src 'none'",
    "x-frame-options": "deny",
    "x-content-type-options": "nosniff",
    "referrer-policy": "strict-origin-when-cross-origin",
    "permissions-policy": "camera=()",
    "cross-origin-opener-policy": "same-origin",
}
FORBIDDEN_HEADERS = ["access-control-allow-origin"]

CERT_ERROR_DAYS = 7
CERT_WARNING_DAYS = 21

USER_AGENT = "valentinhoracek-smoke-test"


class Result:
    def __init__(self):
        self.errors = []
        self.warnings = []
        self.passed = 0

    def ok(self, message):
        self.passed += 1
        print(f"  ok    {message}")

    def error(self, message):
        self.errors.append(message)
        print(f"::error::{message}")

    def warning(self, message):
        self.warnings.append(message)
        print(f"::warning::{message}")


def tls_context():
    """Verified TLS, at least 1.2 (the same minimum as set in Cloudflare)."""
    context = ssl.create_default_context()
    context.minimum_version = ssl.TLSVersion.TLSv1_2
    return context


def request(path, host=HOST, scheme="https"):
    """One request without following redirects. Returns (status, headers, body)."""
    if scheme == "https":
        connection = http.client.HTTPSConnection(host, timeout=20, context=tls_context())
    else:
        connection = http.client.HTTPConnection(host, timeout=20)
    try:
        connection.request("GET", path, headers={"User-Agent": USER_AGENT, "Cache-Control": "no-cache"})
        response = connection.getresponse()
        body = response.read()
        headers = {key.lower(): value for key, value in response.getheaders()}
        return response.status, headers, body
    finally:
        connection.close()


def check_pages(result):
    print("Pages:")
    for path in PATHS:
        try:
            status, _, _ = request(path)
        except OSError as error:
            result.error(f"{path}: request failed ({error})")
            continue
        if status == 200:
            result.ok(f"{path} -> 200")
        else:
            result.error(f"{path}: expected 200, got {status}")


def check_no_scripts(result):
    """The site has no JavaScript (CSP blocks it). Catch scripts added on the way,
    e.g. by Cloudflare features such as Email Address Obfuscation or Rocket Loader."""
    print("No scripts on live pages:")
    for path in ("/", "/about", "/contact", "/blog/"):
        try:
            status, _, body = request(f"{path}?smoke={int(time.time())}")
        except OSError as error:
            result.error(f"{path}: request failed ({error})")
            continue
        found = re.findall(rb"<script[^>]*>", body, re.IGNORECASE)
        if b"/cdn-cgi/l/email-protection" in body:
            found.append(b"Cloudflare email-protection link")
        if status == 200 and not found:
            result.ok(f"{path}: no scripts")
        else:
            shown = ", ".join(item.decode(errors="replace")[:80] for item in found[:3])
            result.error(f"{path}: script injected into the live page ({shown}) - check Cloudflare features")


def check_not_found(result):
    print("404 page:")
    try:
        status, _, body = request("/this-page-does-not-exist")
    except OSError as error:
        result.error(f"404 check: request failed ({error})")
        return
    if status == 404 and b"Page not found" in body:
        result.ok("missing page -> 404 with the site's own 404 page")
    else:
        result.error(f"missing page: expected 404 with the site's 404 page, got {status}")


def check_redirects(result, max_hops=3):
    """Follow each redirect chain; every hop must be permanent and the end must be the https apex."""
    print("Redirects:")
    target = f"https://{HOST}/"
    for start in (f"http://{HOST}/", f"https://www.{HOST}/", f"http://www.{HOST}/"):
        url, chain = start, []
        try:
            for _ in range(max_hops):
                scheme, rest = url.split("://", 1)
                host, _, path = rest.partition("/")
                status, headers, _ = request("/" + path, host=host, scheme=scheme)
                if status not in (301, 308):
                    break
                url = headers.get("location", "")
                chain.append(f"{status} {url}")
                if url == target:
                    break
        except OSError as error:
            result.error(f"{start}: request failed ({error})")
            continue
        if chain and url == target:
            result.ok(f"{start} -> " + " -> ".join(chain))
        else:
            result.error(f"{start}: expected permanent redirect(s) to {target}, got {' -> '.join(chain) or status}")


def check_headers(result):
    print("Security headers:")
    for path in ("/", "/about", "/contact", "/blog/"):
        try:
            _, headers, _ = request(path)
        except OSError as error:
            result.error(f"{path}: request failed ({error})")
            continue
        errors_before = len(result.errors)
        for name, expected in REQUIRED_HEADERS.items():
            value = headers.get(name)
            if value is None:
                result.error(f"{path}: header {name} is missing")
            elif expected not in value.lower():
                result.error(f"{path}: header {name} is '{value}', expected it to contain '{expected}'")
        for name in FORBIDDEN_HEADERS:
            if name in headers:
                result.error(f"{path}: header {name} should be removed, got '{headers[name]}'")
        if len(result.errors) == errors_before:
            result.ok(f"{path}: all {len(REQUIRED_HEADERS)} security headers present")


def check_certificate(result):
    print("TLS certificate:")
    try:
        context = tls_context()
        with socket.create_connection((HOST, 443), timeout=20) as raw:
            with context.wrap_socket(raw, server_hostname=HOST) as tls:
                cert = tls.getpeercert()
    except (OSError, ssl.SSLError) as error:
        result.error(f"TLS handshake failed: {error}")
        return
    expires = datetime.fromtimestamp(ssl.cert_time_to_seconds(cert["notAfter"]), timezone.utc)
    days = (expires - datetime.now(timezone.utc)).days
    issuer = dict(item[0] for item in cert["issuer"]).get("organizationName", "?")
    if days < CERT_ERROR_DAYS:
        result.error(f"certificate expires in {days} days ({expires:%Y-%m-%d}, {issuer})")
    elif days < CERT_WARNING_DAYS:
        result.warning(f"certificate expires in {days} days ({expires:%Y-%m-%d}, {issuer})")
    else:
        result.ok(f"valid for {days} more days ({expires:%Y-%m-%d}, {issuer})")


def normalise(data):
    return data.replace(b"\r\n", b"\n").strip()


def check_deployed_version(result, dist, attempts, delay):
    print(f"Deployed version (compared with {dist}):")
    pending = dict(COMPARE)
    for attempt in range(1, attempts + 1):
        for path, (file, mode) in list(pending.items()):
            expected = normalise((dist / file).read_bytes())
            try:
                # A unique query string bypasses any cache in front of Cloudflare's edge.
                status, _, body = request(f"{path}?smoke={int(time.time())}")
            except OSError:
                continue
            body = normalise(body)
            matches = body == expected if mode == "equal" else expected in body
            if status == 200 and matches:
                result.ok(f"{path} matches the build")
                del pending[path]
        if not pending:
            return
        if attempt < attempts:
            print(f"  ..    {len(pending)} not updated yet, retry {attempt}/{attempts - 1} in {delay}s")
            time.sleep(delay)
    for path in pending:
        result.error(f"{path}: live content differs from the build (deploy or cache purge did not take effect)")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--dist", type=Path, help="built site to compare the live pages with")
    parser.add_argument("--attempts", type=int, default=7, help="tries for the version check (default 7)")
    parser.add_argument("--delay", type=int, default=15, help="seconds between tries (default 15)")
    args = parser.parse_args()

    result = Result()
    check_pages(result)
    check_not_found(result)
    check_no_scripts(result)
    check_redirects(result)
    check_headers(result)
    check_certificate(result)
    if args.dist:
        check_deployed_version(result, args.dist, args.attempts, args.delay)

    print(f"\nSmoke test: {result.passed} passed, {len(result.errors)} errors, {len(result.warnings)} warnings.")
    return 1 if result.errors else 0


if __name__ == "__main__":
    sys.exit(main())
