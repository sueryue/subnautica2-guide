"""Render hero stats from data.js array lengths at build time.

Replaces hardcoded numbers in `.stat .num` blocks with values read from
window.S2DATA. The stat block markup and visible labels are untouched.
Mapping:
  Biomes mapped    -> biomes.length
  Creatures cataloged -> creatures.length
  Recipes & gear   -> crafting.length
  Players in co-op -> literal 4 (game fact, not a data.js array)
"""
import os
import re
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROBE = r"""
const fs=require('fs'),vm=require('vm');
const c={window:{}};vm.createContext(c);
vm.runInContext(fs.readFileSync(process.argv[1],'utf8'),c);
const d=c.window.S2DATA;
process.stdout.write(JSON.stringify({biomes:d.biomes.length,creatures:d.creatures.length,crafting:d.crafting.length}));
"""
out = subprocess.run(
    ["node", "-e", PROBE, os.path.join(ROOT, "assets/js/data.js")],
    capture_output=True, text=True, cwd=ROOT
)
if out.returncode != 0:
    raise SystemExit("sync_stats: node probe failed\n" + out.stderr.strip())
import json
counts = json.loads(out.stdout)

# Patterns keyed by the label text (HTML entity &amp; preserved).
RULES = [
    (r'(<div class="stat"><div class="num">)\d+(</div><div class="lbl">Biomes mapped</div>)', counts["biomes"]),
    (r'(<div class="stat"><div class="num">)\d+(</div><div class="lbl">Creatures cataloged</div>)', counts["creatures"]),
    (r'(<div class="stat"><div class="num">)\d+(</div><div class="lbl">Recipes &amp; gear</div>)', counts["crafting"]),
]

total = 0
for name in ("index.html", ".v_index.html"):
    p = os.path.join(ROOT, name)
    if not os.path.isfile(p):
        continue
    b = open(p, "rb").read()
    s = b.decode("utf-8")
    hits = 0
    for pattern, value in RULES:
        s, n = re.subn(pattern, lambda m, v=value: m.group(1) + str(v) + m.group(2), s)
        hits += n
    open(p, "wb").write(s.encode("utf-8"))
    total += hits
    print("sync_stats: %s %d numbers -> %s" % (name, hits, counts))
print("sync_stats: %d replacements total" % total)
