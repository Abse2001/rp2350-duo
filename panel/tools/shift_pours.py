#!/usr/bin/env python3
"""Translate a copied board's copper-pour outlines by the board's offset inside the panel.

tscircuit core (as pinned here) moves traces, vias, pads and silkscreen with a <board> placed in a <panel>,
but places <copperpour outline=...> at the given coordinates without the board offset. The outlines are
translated by exactly the board's panel offset (pure translation: no shape change), so the pours land where
the board is. Usage: shift_pours.py <board-data dir> <dx> [dy]
"""
import glob, json, re, sys
d, dx = sys.argv[1], float(sys.argv[2])
dy = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
n = 0
for f in sorted(glob.glob(f"{d}/pours-*.ts")):
    s = open(f).read()
    data = json.loads(json.loads(re.search(r'JSON\.parse\((".*")\)', s, re.S).group(1)))
    for p in data:
        for q in p["outline"]:
            q["x"] = round(q["x"] + dx, 6); q["y"] = round(q["y"] + dy, 6)
        n += 1
    open(f, "w").write("export default JSON.parse(" + json.dumps(json.dumps(data)) + ")\n")
print(f"{d}: {n} pours shifted by ({dx}, {dy})")
