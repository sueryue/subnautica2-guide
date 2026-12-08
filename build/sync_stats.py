"""Render every count claim in the site from data.js array lengths at build time.

Replaces hardcoded numbers in:
  - index.html / .v_index.html hero stat blocks
  - llms.txt board descriptions
  - FAQPage JSON-LD count answers in board pages

All values come from window.S2DATA. Run via deploy.py (or directly).
"""
import os
import re
import subprocess
import json

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROBE = r"""
const fs=require('fs'),vm=require('vm');
const c={window:{}};vm.createContext(c);
vm.runInContext(fs.readFileSync(process.argv[1],'utf8'),c);
const d=c.window.S2DATA;
process.stdout.write(JSON.stringify({
  biomes:d.biomes.length, creatures:d.creatures.length, crafting:d.crafting.length,
  resources:d.resources.length, adaptations:d.adaptations.length,
  tips:d.tips.length, vehicles:d.vehicles.length, walkthrough:d.walkthrough.length
}));
"""
out = subprocess.run(
    ["node", "-e", PROBE, os.path.join(ROOT, "assets/js/data.js")],
    capture_output=True, text=True, cwd=ROOT
)
if out.returncode != 0:
    raise SystemExit("sync_stats: node probe failed\n" + out.stderr.strip())
counts = json.loads(out.stdout)

STAT_RULES = [
    (r'(<div class="stat"><div class="num">)\d+(</div><div class="lbl">Biomes mapped</div>)', "biomes"),
    (r'(<div class="stat"><div class="num">)\d+(</div><div class="lbl">Creatures cataloged</div>)', "creatures"),
    (r'(<div class="stat"><div class="num">)\d+(</div><div class="lbl">Recipes &amp; gear</div>)', "crafting"),
]
# Players in co-op = 4 is a game fact, not a data.js array; intentionally not synced.

RULES = []
for page in ("index.html", ".v_index.html"):
    for pattern, key in STAT_RULES:
        RULES.append((page, pattern, key))

# llms.txt board list
RULES += [
    ("llms.txt", r'(\[Biomes\]\([^)]*\): )\d+( biomes mapped)', "biomes"),
    ("llms.txt", r'(\[Creatures\]\([^)]*\): )\d+( cataloged creatures)', "creatures"),
    ("llms.txt", r'(\[Crafting\]\([^)]*\): )\d+( craftable recipes)', "crafting"),
    ("llms.txt", r'(\[Vehicles\]\([^)]*\): )\d+( vehicles with progression)', "vehicles"),
    ("llms.txt", r'(\[Resources\]\([^)]*\): )\d+( resource types)', "resources"),
    ("llms.txt", r'(\[Adaptations\]\([^)]*\): )\d+( adaptation entries)', "adaptations"),
    ("llms.txt", r'(\[Tips\]\([^)]*\): )\d+( beginner tips)', "tips"),
    ("llms.txt", r'(\[Walkthrough\]\([^)]*\): )\d+(-stage early route)', "walkthrough"),
    # FAQPage JSON-LD count answers
    ("biomes.html",    r'(<script type="application/ld\+json">.*?"text":")\d+( biomes are mapped by depth)', "biomes"),
    ("creatures.html", r'(<script type="application/ld\+json">.*?"text":"The guide catalogs )\d+( creatures\.)', "creatures"),
    ("crafting.html",  r'(<script type="application/ld\+json">.*?"text":"There are )\d+( crafting recipes documented\.)', "crafting"),
    ("resources.html", r'(<script type="application/ld\+json">.*?"text":"The resources board lists )\d+( resource types used)', "resources"),
    ("tips.html",      r'(<script type="application/ld\+json">.*?"text":"The beginner guide contains )\d+( tips compiled)', "tips"),
    ("vehicles.html",  r'(<script type="application/ld\+json">.*?"text":"The guide covers )\d+( vehicles with progression)', "vehicles"),
]

results = {}
for path, pattern, key in RULES:
    fp = os.path.join(ROOT, path)
    if not os.path.isfile(fp):
        continue
    b = open(fp, "rb").read()
    s = b.decode("utf-8")
    s2, n = re.subn(pattern, lambda m, v=counts[key]: m.group(1) + str(v) + m.group(2), s)
    if n:
        open(fp, "wb").write(s2.encode("utf-8"))
        results[path] = results.get(path, 0) + n

print("sync_stats: counts -> %s" % json.dumps(counts, sort_keys=True))
for path, n in sorted(results.items()):
    print("sync_stats: %s %d numbers" % (path, n))
print("sync_stats: %d replacements total" % sum(results.values()))
