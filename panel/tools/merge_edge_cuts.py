#!/usr/bin/env python3
"""Write the panel's routed channels to Edge_Cuts as merged, non-overlapping outlines.

The panel's routing slots are pcb_cutout rounded rectangles that overlap at every board corner and in the
gap between the two boards. circuit-json-to-gerber (0.0.123, still at 0.0.128) writes each cutout as its own
closed contour, so the Edge_Cuts profile contains intersecting loops; viewers and CAM that fill the profile
even-odd (JLCPCB's viewer does) show the overlaps, i.e. the board corners, as not cut.

This rebuilds every cutout from the circuit.json, takes their union and replaces the cutout contours in
Edge_Cuts.gbr with one closed contour per routed channel (arcs as 0.05 mm-chord line segments). The panel
outline (the first contour) is kept as exported.

  python3 tools/merge_edge_cuts.py dist/index/circuit.json fab/gerbers.zip
"""
import io, json, math, re, sys, zipfile
from shapely.geometry import box, Polygon
from shapely.ops import unary_union
from shapely import affinity

cj, zpath = sys.argv[1], sys.argv[2]
d = json.load(open(cj))
shapes = []
for e in d:
    if e["type"] != "pcb_cutout":
        continue
    if e.get("shape") == "rect":
        w, h, r = e["width"], e["height"], e.get("corner_radius") or 0
        cx, cy = e["center"]["x"], e["center"]["y"]
        g = box(cx - w / 2 + r, cy - h / 2 + r, cx + w / 2 - r, cy + h / 2 - r)
        g = g.buffer(r, quad_segs=32) if r > 0 else box(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
        if e.get("rotation"):
            g = affinity.rotate(g, e["rotation"], origin=(cx, cy))
        shapes.append(g)
    elif e.get("shape") == "polygon":
        shapes.append(Polygon([(p["x"], p["y"]) for p in e["points"]]))
    elif e.get("shape") == "circle":
        shapes.append(Polygon(box(0, 0, 0, 0)) if not e.get("radius") else
                      __import__("shapely.geometry", fromlist=["Point"]).Point(e["center"]["x"], e["center"]["y"]).buffer(e["radius"], quad_segs=32))
U = unary_union(shapes).simplify(0.002)
polys = list(getattr(U, "geoms", [U]))

with zipfile.ZipFile(zpath) as zf:
    items = [(i, zf.read(i.filename)) for i in zf.infolist()]
name = next(i.filename for i, _ in items if i.filename.endswith("Edge_Cuts.gbr"))
s = dict((i.filename, data) for i, data in items)[name].decode()
dec = int(re.search(r"%FSLAX\d(\d)Y", s).group(1))
head, body = s.split("D10*", 1)
# keep the first contour (panel outline): from the first D10* to the second D10*
first, rest = body.split("D10*", 1) if "D10*" in body else (body, "")
fmt = lambda v: f"{round(v * 10**dec)}"
out = [head, "D10*", first.rstrip("\n")]
n = 0
for p in polys:
    for ring in [p.exterior] + list(p.interiors):
        pts = list(ring.coords)
        out.append("G04 merged routed channel (tools/merge_edge_cuts.py)*")
        out.append("G01*")
        out.append(f"X{fmt(pts[0][0])}Y{fmt(pts[0][1])}D02*")
        out += [f"X{fmt(x)}Y{fmt(y)}D01*" for x, y in pts[1:]]
        n += 1
out.append("M02*")
new = "\n".join(out) + "\n"
buf = io.BytesIO()
with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zo:
    for info, data in items:
        zo.writestr(info, new.encode() if info.filename == name else data)
open(zpath, "wb").write(buf.getvalue())
print(f"Edge_Cuts: {len(shapes)} cutouts merged into {n} closed contours ({len(polys)} channels)")
