"""Rewrite all site URL signals to SITE_ORIGIN.

Scopes: canonical, og:url, og:image, twitter:image, JSON-LD, sitemap loc,
robots.txt Sitemap. Internal relative links are untouched.
Byte-level writes preserve the repo's mixed CRLF/LF endings.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import SITE_ORIGIN, LEGACY_ORIGIN

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TARGETS = []
for name in os.listdir(ROOT):
    p = os.path.join(ROOT, name)
    if not os.path.isfile(p):
        continue
    if name.endswith(".html") or name in ("robots.txt", "sitemap.xml", "llms.txt", "llms-full.txt"):
        TARGETS.append(p)

changed = []
for p in TARGETS:
    b = open(p, "rb").read()
    n = b.count(LEGACY_ORIGIN.encode())
    if n:
        open(p, "wb").write(b.replace(LEGACY_ORIGIN.encode(), SITE_ORIGIN.encode()))
        changed.append((os.path.basename(p), n))

print("sync_urls: %d files, %d replacements" % (len(changed), sum(n for _, n in changed)))
for name, n in changed:
    print("  %s: %d" % (name, n))
