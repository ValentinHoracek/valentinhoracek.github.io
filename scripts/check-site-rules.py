#!/usr/bin/env python3
"""
Site rules check for the built site (dist/).

The live site sends a strict Content-Security-Policy (Cloudflare rule
"Security headers"): only own styles, fonts and images, no scripts.
This check fails the build when a page would break that policy, so the
problem is found in the pipeline and not by visitors.

Usage: python3 scripts/check-site-rules.py dist
"""

import re
import sys
from datetime import datetime, timedelta, timezone
from html.parser import HTMLParser
from pathlib import Path

REQUIRED_FILES = [
    "index.html",
    "about.html",
    "contact.html",
    "contact.vcf",
    "404.html",
    "sitemap.xml",
    "assets/img/og-image.png",
    "assets/img/headshot.jpg",
    "blog/index.html",
    "blog/index.xml",
    "blog/sitemap.xml",
    "css/Main.min.css",
    "favicon.ico",
    "robots.txt",
    ".well-known/security.txt",
    "CNAME",
]

# Tag/attribute pairs that make the browser load a resource.
RESOURCE_ATTRS = {
    "img": ("src", "srcset"),
    "source": ("src", "srcset"),
    "video": ("src", "poster"),
    "audio": ("src",),
    "track": ("src",),
    "iframe": ("src",),
    "embed": ("src",),
    "object": ("data",),
    "script": ("src",),
}
# <link rel=...> values that load something (or open a connection).
LOADING_LINK_RELS = {"stylesheet", "preload", "modulepreload", "prefetch",
                     "preconnect", "dns-prefetch", "icon", "manifest"}

EXTERNAL = re.compile(r"^\s*(https?:)?//", re.IGNORECASE)
CSS_URL = re.compile(r"url\(\s*['\"]?([^'\")]+)")


class PageChecker(HTMLParser):
    def __init__(self, path, errors):
        super().__init__(convert_charrefs=True)
        self.path = path
        self.errors = errors

    def error_at(self, message):
        line, _ = self.getpos()
        self.errors.append(f"{self.path}:{line}: {message}")

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)

        if tag == "script":
            self.error_at("<script> is not allowed (CSP: no JavaScript)")
        if tag == "style":
            self.error_at("<style> block is not allowed (CSP: style-src 'self')")

        for name, value in attrs:
            if name.startswith("on"):
                self.error_at(f"event handler attribute '{name}' is not allowed")
            if name == "style":
                self.error_at("inline style attribute is not allowed (CSP: style-src 'self')")
            if value and value.strip().lower().startswith("javascript:"):
                self.error_at(f"javascript: URL in '{name}' is not allowed")

        for name in RESOURCE_ATTRS.get(tag, ()):
            value = attributes.get(name)
            if value and EXTERNAL.match(value):
                self.error_at(f"external resource <{tag} {name}=\"{value}\"> (CSP: own files only)")

        if tag == "link":
            rels = set((attributes.get("rel") or "").lower().split())
            href = attributes.get("href") or ""
            if rels & LOADING_LINK_RELS and EXTERNAL.match(href):
                self.error_at(f"external <link rel=\"{' '.join(sorted(rels))}\" href=\"{href}\"> (CSP: own files only)")


def check_pages(root, errors):
    pages = sorted(root.rglob("*.html"))
    for page in pages:
        checker = PageChecker(page.relative_to(root), errors)
        checker.feed(page.read_text(encoding="utf-8-sig"))
        checker.close()
    return len(pages)


def check_css(root, errors):
    for css in sorted(root.rglob("*.css")):
        for number, line in enumerate(css.read_text(encoding="utf-8-sig").splitlines(), 1):
            for url in CSS_URL.findall(line):
                if EXTERNAL.match(url):
                    errors.append(f"{css.relative_to(root)}:{number}: external url({url}) (CSP: own files only)")


def check_required(root, errors):
    for name in REQUIRED_FILES:
        if not (root / name).is_file():
            errors.append(f"missing file: {name}")


BLOG_HEAD_TAGS = ('rel="canonical"', 'property="og:title"', 'property="og:image"', 'application/rss+xml')


def check_blog_head(root, errors):
    """Every blog page needs a canonical link, a preview card (Open Graph) and the feed link."""
    for page in sorted((root / "blog").rglob("*.html")):
        text = page.read_text(encoding="utf-8")
        for tag in BLOG_HEAD_TAGS:
            if tag not in text:
                errors.append(f"{page.relative_to(root)}: missing {tag} in <head> (preview card / feed)")


def check_security_txt(root, errors, warnings):
    path = root / ".well-known/security.txt"
    if not path.is_file():
        return
    match = re.search(r"^Expires:\s*(\S+)", path.read_text(encoding="utf-8"), re.MULTILINE)
    if not match:
        errors.append("security.txt: no Expires field (required by RFC 9116)")
        return
    expires = datetime.fromisoformat(match.group(1).replace("Z", "+00:00"))
    now = datetime.now(timezone.utc)
    if expires <= now:
        errors.append(f"security.txt: Expires {match.group(1)} is in the past - update it")
    elif expires - now < timedelta(days=30):
        warnings.append(f"security.txt: Expires {match.group(1)} is less than 30 days away - update it soon")


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    root = Path(sys.argv[1])
    errors, warnings = [], []

    check_required(root, errors)
    check_blog_head(root, errors)
    pages = check_pages(root, errors)
    check_css(root, errors)
    check_security_txt(root, errors, warnings)

    for warning in warnings:
        print(f"::warning::{warning}")
    for error in errors:
        print(f"::error::{error}")

    print(f"Checked {pages} pages: {len(errors)} errors, {len(warnings)} warnings.")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
