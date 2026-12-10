#!/usr/bin/env python3
"""Generate board-level silkscreen: pin-1 / polarity marks, the tscircuit logo and a board info block.

Reads the built circuit (dist/index/circuit.json) and tools/silk_config.json, writes
board-data/silkscreen.json, which index.tsx draws as <silkscreenpath>/<silkscreentext>/<silkscreencircle>.

  python3 tools/silk_gen.py            # write board-data/silkscreen.json
  python3 tools/silk_gen.py --report   # also print every mark and why it was (not) added

Marks:
  * ICs, modules, crystals, transistors and connectors (refdes U*, Y*, X*, Q*, J*) get a filled pin-1 dot
    next to pin 1, outside the part body and clear of all copper, unless the footprint already carries
    a dot that sits closest to pin 1.
  * LEDs and diodes (D*) get a cathode bar outside the body on the cathode side.
  * Connectors whose schematic pin 1 differs from footprint pin 1 (CM4 DF40: CM4 pin 1 = port "P1")
    are marked at the named port (`pin1_port` in the config).
Logo: the tscircuit logo (rounded square with "ts" and the dot knocked out), built from vector
outlines (tools/tscircuit_logo.json): the ink area is shrunk by half the stroke width, filled with
overlapping scanlines and traced around its boundary, so the printed edge follows the true outline.
"""
import json, math, sys, os
from shapely.geometry import Polygon, Point, box, LineString, MultiPolygon
from shapely.ops import unary_union
from shapely.strtree import STRtree
from shapely import affinity

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
REPORT = "--report" in sys.argv

cfg = json.load(open(os.path.join(HERE, "silk_config.json")))
logo_unit = json.load(open(os.path.join(HERE, "tscircuit_logo.json")))
d = json.load(open(os.path.join(ROOT, "dist/index/circuit.json")))

by = {}
for e in d:
    by.setdefault(e["type"], []).append(e)
src = {e["source_component_id"]: e for e in by["source_component"]}
pcomp = {e["pcb_component_id"]: e for e in by["pcb_component"] if e.get("source_component_id") in src}
sport = {e["source_port_id"]: e for e in by["source_port"]}
pport = {e["pcb_port_id"]: e for e in by["pcb_port"]}
board = by["pcb_board"][0]
BW, BH = board["width"], board["height"]
cx0, cy0 = board["center"]["x"], board["center"]["y"]
BOARD = box(cx0 - BW / 2, cy0 - BH / 2, cx0 + BW / 2, cy0 + BH / 2)

SILK_W = 0.15            # JLC minimum silkscreen line width is 0.153 mm; 0.15 is their documented floor
DOT_R = 0.1              # dot = circle r 0.1 drawn with 0.2 stroke -> 0.4 mm filled disc
DOT_W = 0.2
PAD_CLR = 0.15           # silkscreen to exposed copper
EDGE_CLR = 0.4


def pad_shape(p):
    s = p["shape"]
    if s in ("rect", "rotated_rect", "pill", "rotated_pill"):
        g = box(p["x"] - p["width"] / 2, p["y"] - p["height"] / 2, p["x"] + p["width"] / 2, p["y"] + p["height"] / 2)
        ang = p.get("ccw_rotation") or 0
        return affinity.rotate(g, ang, origin=(p["x"], p["y"])) if ang else g
    if s == "circle":
        return Point(p["x"], p["y"]).buffer(p["radius"])
    if s == "polygon":
        return Polygon([(q["x"], q["y"]) for q in p["points"]])
    return Point(p["x"], p["y"]).buffer(0.3)


# exposed copper per side (smt pads on their layer, plated holes on both, NPTH holes on both)
copper = {"top": [], "bottom": []}
pads_by_comp = {}
for p in by.get("pcb_smtpad", []):
    g = pad_shape(p)
    copper[p["layer"]].append(g)
    pads_by_comp.setdefault(p.get("pcb_component_id"), []).append((p, g))
for h in by.get("pcb_plated_hole", []):
    r = (h.get("outer_diameter") or max(h.get("outer_width", 0), h.get("outer_height", 0)) or 1) / 2
    g = Point(h["x"], h["y"]).buffer(r)
    copper["top"].append(g); copper["bottom"].append(g)
    pads_by_comp.setdefault(h.get("pcb_component_id"), []).append((h, g))
for h in by.get("pcb_hole", []):
    g = Point(h["x"], h["y"]).buffer(h.get("hole_diameter", 1) / 2 + 0.2)
    copper["top"].append(g); copper["bottom"].append(g)
COPPER_T = {k: (STRtree(v), v) for k, v in copper.items()}
VIA_G = [Point(v["x"], v["y"]).buffer(v["outer_diameter"] / 2) for v in by.get("pcb_via", [])]
VIA_T = STRtree(VIA_G)


def near(tree, geom, clr):
    t, items = tree
    return [items[i] for i in t.query(geom.buffer(clr))]


def copper_dist(geom, layer, clr):
    """True when geom is at least clr from all exposed copper on layer."""
    return all(geom.distance(g) >= clr for g in near(COPPER_T[layer], geom, clr))


def via_area(geom):
    return sum(geom.intersection(VIA_G[i]).area for i in VIA_T.query(geom))

# footprint silkscreen per side (to stay off it) and per component (existing pin-1 dots)
fp_silk = {"top": [], "bottom": []}
fp_dots = {}
for e in d:
    t = e["type"]
    if not t.startswith("pcb_silkscreen") or e.get("pcb_component_id") not in pcomp:
        continue
    L = e.get("layer", "top")
    if t == "pcb_silkscreen_path":
        pts = [(q["x"], q["y"]) for q in e["route"]]
        if len(pts) >= 2:
            fp_silk[L].append(LineString(pts).buffer(e.get("stroke_width", 0.1) / 2 + 0.05))
    elif t == "pcb_silkscreen_circle":
        c = (e["center"]["x"], e["center"]["y"])
        fp_silk[L].append(Point(c).buffer(e["radius"] + 0.1))
        if e["radius"] <= 0.4:
            fp_dots.setdefault(e["pcb_component_id"], []).append(c)
    elif t == "pcb_silkscreen_text":
        fs = e.get("font_size", 1) or 1
        c = e["anchor_position"]
        w = len(e.get("text", "")) * fs * 0.66
        g = box(c["x"] - w / 2, c["y"] - fs * 0.35, c["x"] + w / 2, c["y"] + fs * 0.35)
        ang = e.get("ccw_rotation") or 0
        fp_silk[L].append((affinity.rotate(g, ang, origin=(c["x"], c["y"])) if ang else g).buffer(0.1))
    elif t == "pcb_silkscreen_rect":
        c = e["center"]
        fp_silk[L].append(box(c["x"] - e["width"] / 2, c["y"] - e["height"] / 2, c["x"] + e["width"] / 2, c["y"] + e["height"] / 2).buffer(0.05))
FP_SILK = {k: unary_union(v) if v else Polygon() for k, v in fp_silk.items()}

out = {"paths": [], "texts": [], "circles": []}
added = {"top": [], "bottom": []}   # our own silk, so marks do not collide with each other
report = []


def port_of(p):
    pp = pport.get(p.get("pcb_port_id"))
    return sport.get(pp["source_port_id"]) if pp else None


def body_of(cid):
    """Part body footprint: pads bbox united with the component's own width/height box."""
    c = pcomp[cid]
    geoms = [g for _, g in pads_by_comp.get(cid, [])]
    u = unary_union(geoms)
    bx = box(*u.bounds)
    w, h = c.get("width") or 0, c.get("height") or 0
    if w and h:
        bx = bx.union(box(c["center"]["x"] - w / 2, c["center"]["y"] - h / 2, c["center"]["x"] + w / 2, c["center"]["y"] + h / 2))
    return box(*bx.bounds)


def free(geom, layer, soft=True):
    """Hard checks: on the board with edge clearance, off exposed copper, off footprint silk and our marks."""
    if not BOARD.buffer(-EDGE_CLR).contains(geom):
        return False
    if not copper_dist(geom, layer, PAD_CLR):
        return False
    if geom.intersects(FP_SILK[layer]):
        return False
    for g in added[layer]:
        if geom.distance(g) < 0.12:
            return False
    return True


def name_of(cid):
    return src[pcomp[cid]["source_component_id"]]["name"]


def needs_pin1(name):
    if name.startswith("TP") or name.startswith("MH"):
        return False
    return name[:1] in ("U", "Y", "X", "Q", "J") or name.startswith("IC")


for cid, comp in sorted(pcomp.items(), key=lambda kv: name_of(kv[0])):
    name = name_of(cid)
    layer = comp["layer"]
    pads = pads_by_comp.get(cid, [])
    if not pads:
        continue
    body = body_of(cid)
    is_diode = name.startswith("D") and len(pads) == 2

    if is_diode:
        cath = [(p, g) for p, g in pads if port_of(p) and any(h in ("cathode", "neg", "K") for h in (port_of(p).get("port_hints") or []))]
        anod = [(p, g) for p, g in pads if (p, g) not in cath]
        if len(cath) != 1 or len(anod) != 1:
            report.append(f"{name}: cannot tell cathode, skipped")
            continue
        (cp, cg), (ap, ag) = cath[0], anod[0]
        ax_, ay_ = cg.centroid.x - ag.centroid.x, cg.centroid.y - ag.centroid.y
        n = math.hypot(ax_, ay_); ux, uy = ax_ / n, ay_ / n          # anode -> cathode
        vx, vy = -uy, ux                                              # across the part
        minx, miny, maxx, maxy = body.bounds
        half_across = abs(vx) * (maxx - minx) / 2 + abs(vy) * (maxy - miny) / 2
        half_along = abs(ux) * (maxx - minx) / 2 + abs(uy) * (maxy - miny) / 2
        bc = body.centroid
        placed = None
        for off in (0.3, 0.38, 0.46, 0.55, 0.65):
            for shrink in (1.0, 0.8, 0.6):
                L = (half_across + 0.15) * shrink
                mx, my = bc.x + ux * (half_along + off), bc.y + uy * (half_along + off)
                seg = [(mx - vx * L, my - vy * L), (mx + vx * L, my + vy * L)]
                g = LineString(seg).buffer(SILK_W / 2 + 0.05 / 2)
                if free(g, layer):
                    placed = seg
                    break
            if placed:
                break
        if placed:
            out["paths"].append({"layer": layer, "w": 0.2, "route": [list(map(lambda v: round(v, 4), p)) for p in placed]})
            added[layer].append(LineString(placed).buffer(0.1))
            report.append(f"{name}: cathode bar on {layer} at {tuple(round(v, 2) for v in placed[0])}..{tuple(round(v, 2) for v in placed[1])}")
        else:
            report.append(f"{name}: NO ROOM for cathode bar")
        continue

    if not needs_pin1(name):
        continue
    want = cfg.get("pin1_port", {}).get(name)
    p1 = None
    for p, g in pads:
        sp_ = port_of(p)
        if not sp_:
            continue
        if want and sp_.get("name") == want:
            p1 = (p, g)
        elif not want and sp_.get("pin_number") == 1:
            p1 = (p, g)
    if not p1:
        report.append(f"{name}: no pin 1 pad found, skipped")
        continue
    pg = p1[1]

    def is_signal(p):
        sp_ = port_of(p)
        if not sp_ or sp_.get("pin_number") is None:
            return False
        nm = (sp_.get("name") or "").upper()
        return "INTERNAL" not in nm and not nm.startswith(("HOLD", "MP", "SHIELD"))
    # pins a reader could confuse with pin 1 (mechanical hold-downs and pads under the body do not count)
    others = [g for p, g in pads if g is not pg and is_signal(p)]

    # existing footprint dot that is nearest to pin 1?
    ok_existing = None
    for c in fp_dots.get(cid, []):
        pt = Point(c)
        d1 = pt.distance(pg)
        dn = min([pt.distance(g) for g in others] or [9])
        if d1 < 1.2 and d1 <= dn + 0.05:      # nearest (or tied with a corner pad) to pin 1
            ok_existing = c
    if ok_existing:
        # footprint marks are thin hollow rings; print a filled dot on top of it so it reads clearly
        x, y = ok_existing
        dot = Point(x, y).buffer(DOT_R + DOT_W / 2)
        if copper_dist(dot, layer, PAD_CLR) and not dot.intersects(body.buffer(-0.05)):
            out["circles"].append({"layer": layer, "x": round(x, 4), "y": round(y, 4), "r": DOT_R, "w": DOT_W})
            added[layer].append(dot)
            report.append(f"{name}: footprint ring at pin 1 {tuple(round(v, 2) for v in ok_existing)} filled in")
        else:
            report.append(f"{name}: footprint already marks pin 1 at {tuple(round(v, 2) for v in ok_existing)}")
        continue
    for c in fp_dots.get(cid, []):
        report.append(f"{name}: footprint dot at {tuple(round(v, 2) for v in c)} is NOT next to pin 1; adding our own")

    best = None
    pc_ = pg.centroid
    for k in range(32):
        a = 2 * math.pi * k / 32
        dx, dy = math.cos(a), math.sin(a)
        for dist in [0.3 + 0.05 * i for i in range(22)]:
            # walk from the pad edge outwards
            ray = LineString([(pc_.x, pc_.y), (pc_.x + dx * 10, pc_.y + dy * 10)])
            edge = ray.intersection(pg.boundary)
            if edge.is_empty:
                continue
            ex, ey = (edge.x, edge.y) if edge.geom_type == "Point" else (edge.geoms[0].x, edge.geoms[0].y)
            x, y = ex + dx * dist, ey + dy * dist
            dot = Point(x, y).buffer(DOT_R + DOT_W / 2)
            if dot.intersects(body.buffer(0.05)):
                continue
            if not free(dot, layer):
                continue
            d1 = dot.distance(pg)
            dn = min([dot.distance(g) for g in others] or [9])
            if d1 + 0.35 > dn:          # must be clearly nearest to pin 1
                continue
            score = d1 + (0.4 if via_area(dot) > 0 else 0)
            if best is None or score < best[0]:
                best = (score, x, y)
            break
    if best:
        _, x, y = best
        out["circles"].append({"layer": layer, "x": round(x, 4), "y": round(y, 4), "r": DOT_R, "w": DOT_W})
        added[layer].append(Point(x, y).buffer(DOT_R + DOT_W / 2))
        report.append(f"{name}: pin-1 dot on {layer} at ({x:.2f}, {y:.2f})" + (f" [port {want}]" if want else ""))
    else:
        report.append(f"{name}: NO ROOM for a pin-1 dot")


# ---------------------------------------------------------------- logo + info block
def logo_paths(x0, y0, size, layer, w=SILK_W, pitch=0.1):
    """Logo with its lower-left corner at (x0, y0), `size` mm square. Bottom side is mirrored so it reads
    correctly when the board is turned over."""
    ext = logo_unit["exterior"]; holes = logo_unit["holes"]
    mir = layer == "bottom"
    def tf(pts):
        return [((1 - u if mir else u) * size + x0, v * size + y0) for u, v in pts]
    ink = Polygon(tf(ext), [tf(h) for h in holes]).buffer(0)
    inner = ink.buffer(-w / 2, join_style=1)
    paths = []
    geoms = list(inner.geoms) if isinstance(inner, MultiPolygon) else [inner]
    for g in geoms:
        for ring in [g.exterior] + list(g.interiors):
            pts = list(ring.coords)
            paths.append({"layer": layer, "w": w, "route": [[round(a, 4), round(b, 4)] for a, b in pts]})
    miny, maxy = inner.bounds[1], inner.bounds[3]
    yy = miny + pitch / 2
    while yy < maxy:
        line = LineString([(x0 - 1, yy), (x0 + size + 1, yy)]).intersection(inner)
        segs = [line] if line.geom_type == "LineString" else list(getattr(line, "geoms", []))
        for s in segs:
            if s.geom_type == "LineString" and s.length > 0.01:
                (a, b), (c, e) = s.coords[0], s.coords[-1]
                paths.append({"layer": layer, "w": w, "route": [[round(a, 4), round(b, 4)], [round(c, 4), round(e, 4)]]})
        yy += pitch
    return paths, ink


CHAR_W = 0.68   # tscircuit silkscreen font: advance per mm of font size (measured from exported gerbers)
CAP_H = 0.5     # cap height per mm of font size; stroke width is 0.09 x font size


def text_box(x, y, s, size):
    w = len(s) * size * CHAR_W
    return box(x - w / 2, y - size * CAP_H / 2 - 0.1, x + w / 2, y + size * CAP_H / 2 + 0.1)


def block_geometry(blk):
    """Size of a block and the offsets of its parts from the block centre (as read by a viewer of that side)."""
    L = blk.get("logo_size", 0)
    lines = blk.get("lines", [])
    widths = [len(t["text"]) * t["size"] * CHAR_W for t in lines]
    tw = max(widths) if widths else 0
    th = sum(t["size"] * 0.85 for t in lines)
    gap = 0.8 if (L and lines) else 0
    if blk.get("layout", "side") == "stack":
        W, H = max(L, tw), L + gap + th
        logo = (-L / 2, H / 2 - L) if L else None                   # lower-left of logo, rel. centre
        ytop = H / 2 - L - gap
        text = []
        for t, w_ in zip(lines, widths):
            ytop -= t["size"] * 0.85 / 2
            text.append((0.0, ytop, t, w_))
            ytop -= t["size"] * 0.85 / 2
    else:
        W, H = L + gap + tw, max(L, th)
        logo = (-W / 2, -L / 2) if L else None
        x_left = -W / 2 + L + gap
        ytop = th / 2
        text = []
        for t, w_ in zip(lines, widths):
            ytop -= t["size"] * 0.85 / 2
            text.append((x_left + w_ / 2, ytop, t, w_))
            ytop -= t["size"] * 0.85 / 2
    return W, H, L, logo, text


for blk in cfg["blocks"]:
    layer = blk["layer"]
    W, H, L, logo, text = block_geometry(blk)
    if "at" in blk:
        cands = [tuple(blk["at"])]
    else:
        cands = []
        x = BOARD.bounds[0]
        while x < BOARD.bounds[2]:
            y = BOARD.bounds[1]
            while y < BOARD.bounds[3]:
                cands.append((x, y)); y += 0.25
            x += 0.25
    best = None
    for (bx, by_) in cands:
        r = box(bx - W / 2, by_ - H / 2, bx + W / 2, by_ + H / 2)
        if not BOARD.buffer(-0.8).contains(r):
            continue
        if not copper_dist(r, layer, 0.25) or r.intersects(FP_SILK[layer]):
            continue
        if any(r.distance(g) < 1.0 for g in added[layer]):      # keep blocks visibly apart
            continue
        cost = via_area(r)
        if "prefer" in blk:
            px, py = blk["prefer"]
            cost += blk.get("prefer_weight", 0.02) * math.hypot(bx - px, by_ - py)
        if best is None or cost < best[0]:
            best = (cost, bx, by_)
    if not best:
        report.append(f"block on {layer} ({W:.1f} x {H:.1f} mm): NO ROOM")
        continue
    _, bx, by_ = best
    sx = -1 if layer == "bottom" else 1        # bottom side reads mirrored: flip x offsets
    if logo:
        lx, ly = logo
        x0 = bx + lx if sx > 0 else bx - lx - L
        paths, ink = logo_paths(x0, by_ + ly, L, layer)
        out["paths"] += paths
        added[layer].append(ink.buffer(0.1))
    for ox, oy, t, w_ in text:
        cxt, cyt = bx + sx * ox, by_ + oy
        out["texts"].append({"layer": layer, "x": round(cxt, 3), "y": round(cyt, 3), "size": t["size"], "text": t["text"]})
        added[layer].append(text_box(cxt, cyt, t["text"], t["size"]))
    report.append(f"block on {layer}: {W:.1f} x {H:.1f} mm at ({bx:.2f}, {by_:.2f}), via overlap {best[0]:.2f}")

json.dump(out, open(os.path.join(ROOT, "board-data/silkscreen.json"), "w"), indent=1)
print(f"silkscreen.json: {len(out['circles'])} dots, {len(out['paths'])} paths, {len(out['texts'])} texts")
if REPORT:
    print("\n".join(report))
