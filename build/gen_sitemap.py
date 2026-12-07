"""Generate sitemap.xml from the live HTML file set + real git commit dates.

- loc: SITE_ORIGIN + /<filename>  (never hardcoded)
- lastmod: date of the latest commit touching that file (git log), never invented
- excludes: .v_index.html (hidden preview), 404.html, .nojekyll
- priority/changefreq: kept from the existing sitemap where available
"""
import os
import re
import subprocess
import sys
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import SITE_ORIGIN

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXCLUDE = {".v_index.html", "404.html"}

# Preserve existing priority/changefreq by filename.
old = {}
p_old = os.path.join(ROOT, "sitemap.xml")
if os.path.isfile(p_old):
    for m in re.finditer(
        r"<loc>[^<]*/([^/<]+)</loc>\s*<lastmod>[^<]*</lastmod>\s*"
        r"<changefreq>([^<]+)</changefreq>\s*<priority>([^<]+)</priority>",
        open(p_old, encoding="utf-8").read(),
    ):
        old[m.group(1)] = (m.group(2), m.group(3))

def lastmod(name):
    r = subprocess.run(
        ["git", "log", "-1", "--format=%cI", "--", name],
        cwd=ROOT, capture_output=True, text=True
    )
    if r.returncode == 0 and r.stdout.strip():
        return r.stdout.strip()[:10]
    # Untracked/new file: use the file's own mtime, not an invented date.
    return datetime.fromtimestamp(os.path.getmtime(os.path.join(ROOT, name))).strftime("%Y-%m-%d")

files = sorted(
    n for n in os.listdir(ROOT)
    if n.endswith(".html") and n not in EXCLUDE and os.path.isfile(os.path.join(ROOT, n))
)

lines = ['<?xml version="1.0" encoding="UTF-8"?>',
         '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for name in files:
    freq, prio = old.get(name, ("weekly", "0.8"))
    lines.append(
        "  <url><loc>%s/%s</loc><lastmod>%s</lastmod>"
        "<changefreq>%s</changefreq><priority>%s</priority></url>"
        % (SITE_ORIGIN, name, lastmod(name), freq, prio)
    )
lines.append("</urlset>")
open(p_old, "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")
print("gen_sitemap: %d entries -> %s" % (len(files), SITE_ORIGIN))
