#!/usr/bin/env python3
"""Drill-to-copper check: distance from every via's drilled hole edge to copper of other nets.

JLCPCB's multilayer rule is 0.20 mm hole-to-copper on inner layers (outer layers are reported too).
Reads board-data/ (traces, vias, pours) and, for pads, dist/index/circuit.json.

  python3 tools/via_hole_clear.py [--min 0.2] [--list]
"""
import json, re, sys, os, glob, collections
from shapely.geometry import Point, LineString, Polygon
from shapely.strtree import STRtree

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MIN = float(sys.argv[sys.argv.index("--min") + 1]) if "--min" in sys.argv else 0.2


def load(prefix):
    out = []
    for f in sorted(glob.glob(os.path.join(ROOT, "board-data", prefix + "-*.ts")), key=lambda p: int(re.findall(r"-(\d+)\.ts$", p)[0])):
        s = open(f).read()
        m = re.search(r'JSON\.parse\((".*")\)', s, re.S)
        out += json.loads(json.loads(m.group(1)))
    return out


traces, vias, pours = load("traces"), load("vias"), load("pours")
LAYERS = ["top", "inner1", "inner2", "bottom"]
geo = {L: [] for L in LAYERS}          # (geometry, net, kind)
for t in traces:
    pts = t["route"]
    for a, b in zip(pts, pts[1:]):
        if a.get("route_type") != "wire" or b.get("route_type") != "wire" or a["layer"] != b["layer"]:
            continue
        w = max(a.get("width", 0.1), b.get("width", 0.1))
        g = LineString([(a["x"], a["y"]), (b["x"], b["y"])]) if (a["x"], a["y"]) != (b["x"], b["y"]) else Point(a["x"], a["y"])
        geo[a["layer"]].append((g.buffer(w / 2, quad_segs=8), t["net"], "trace"))
for p in pours:
    poly = Polygon([(q["x"], q["y"]) for q in p["outline"]])
    geo[p["layer"]].append((poly.buffer(0), p["net"], "pour"))
for v in vias:
    for L in LAYERS:
        geo[L].append((Point(v["x"], v["y"]).buffer(v["d"] / 2, quad_segs=8), v["net"], "via"))
cj = os.path.join(ROOT, "dist/index/circuit.json")
if os.path.exists(cj):
    d = json.load(open(cj))
    # pad nets: use the via/trace nets is not possible here, so pads only count against a via when the
    # pad overlaps no trace of the via's own net (conservative enough for a report)
    for e in d:
        if e["type"] == "pcb_smtpad" and e["shape"] in ("rect", "rotated_rect"):
            from shapely.geometry import box
            g = box(e["x"] - e["width"] / 2, e["y"] - e["height"] / 2, e["x"] + e["width"] / 2, e["y"] + e["height"] / 2)
            geo[e["layer"]].append((g, None, "pad"))

trees = {L: STRtree([g for g, _, _ in geo[L]]) for L in LAYERS}
viol = collections.Counter()
worst = collections.defaultdict(lambda: 9.0)
rows = []
for i, v in enumerate(vias):
    c = Point(v["x"], v["y"])
    hole_r = v["hole"] / 2
    for L in LAYERS:
        for j in trees[L].query(c.buffer(hole_r + MIN + 0.01)):
            g, net, kind = geo[L][j]
            if net == v["net"]:
                continue
            if kind == "via" and g.centroid.distance(c) < 1e-6:
                continue
            if kind == "pad":
                # skip pads that this via's own net touches (its own fanout pad)
                own = [gg for gg, n, k in geo[L] if n == v["net"] and k == "trace" and gg.intersects(g)]
                if own or g.distance(c) < 1e-6:
                    continue
            dist = g.distance(c) - hole_r
            if dist < MIN - 1e-4:
                viol[(L, kind)] += 1
                worst[L] = min(worst[L], dist)
                rows.append((round(dist, 3), L, kind, v["net"], net, v["x"], v["y"]))
sites = len({(r[5], r[6]) for r in rows})
inner_sites = len({(r[5], r[6]) for r in rows if r[1].startswith("inner")})
print(f"vias {len(vias)}; hole-to-copper < {MIN} mm: {sites} via sites ({inner_sites} on inner layers)")
for (L, k), n in sorted(viol.items()):
    print(f"  {L:7s} {k:6s} {n}")
for L in LAYERS:
    if worst[L] < 9:
        print(f"  worst {L}: {worst[L]:.3f} mm")
if "--list" in sys.argv:
    for r in sorted(rows):
        print(r)
