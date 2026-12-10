#!/usr/bin/env python3
"""Nudge vias so every drilled hole keeps >= 0.20 mm to other-net copper on the inner layers
(JLCPCB multilayer drill-to-copper rule), without making any other clearance worse.

Each offending via is moved (with the ends of its own traces) by the smallest displacement, up to
--max mm, that
  * gives its hole >= 0.20 mm to all other-net copper on inner1/inner2 (traces, via pads, pours),
  * keeps its pad >= min(0.10, current) from other-net copper and pads on every layer,
  * keeps every moved trace segment >= min(0.10, current) from other-net copper on its layer and,
    on inner layers, >= min(0.20, current) from other-net via holes,
  * stays inside the antenna keep-out rule (no copper inside --keepout x0,y0,x1,y1 if given).
Foreign traces that pass too close to a via on an inner layer are fixed by moving the via away from
them. Passes repeat until nothing improves.

  python3 tools/via_nudge.py [--max 0.12] [--keepout x0,y0,x1,y1] [--dry]
"""
import json, re, sys, os, glob, math
import numpy as np
from shapely.geometry import Point, LineString, Polygon, box
import shapely

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
arg = lambda k, d: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
MAXD = float(arg("--max", "0.12"))
KO = [float(v) for v in arg("--keepout", "").split(",")] if "--keepout" in sys.argv else None
DRY = "--dry" in sys.argv
HOLE_CLR = 0.2
CU_CLR = 0.1
INNER = ("inner1", "inner2")
LAYERS = ("top", "inner1", "inner2", "bottom")


def files(prefix):
    return sorted(glob.glob(os.path.join(ROOT, "board-data", prefix + "-*.ts")), key=lambda p: int(re.findall(r"-(\d+)\.ts$", p)[0]))


def load(prefix):
    chunks = []
    for f in files(prefix):
        s = open(f).read()
        m = re.search(r'JSON\.parse\((".*")\)', s, re.S)
        chunks.append((f, json.loads(json.loads(m.group(1)))))
    return chunks


def save(chunks):
    for f, data in chunks:
        open(f, "w").write("export default JSON.parse(" + json.dumps(json.dumps(data)) + ")\n")


tchunks, vchunks, pchunks = load("traces"), load("vias"), load("pours")
traces = [t for _, c in tchunks for t in c]
vias = [v for _, c in vchunks for v in c]
pours = [p for _, c in pchunks for p in c]

# static obstacles: pours (with net) and pads (net unknown -> "never worse" only)
pour_geo = {L: [] for L in LAYERS}
for p in pours:
    pour_geo[p["layer"]].append((Polygon([(q["x"], q["y"]) for q in p["outline"]]).buffer(0), p["net"]))
pad_geo = {"top": [], "bottom": []}
cj = os.path.join(ROOT, "dist/index/circuit.json")
for e in json.load(open(cj)):
    if e["type"] == "pcb_smtpad":
        if e["shape"] in ("rect", "rotated_rect", "pill"):
            g = box(e["x"] - e["width"] / 2, e["y"] - e["height"] / 2, e["x"] + e["width"] / 2, e["y"] + e["height"] / 2)
        elif e["shape"] == "circle":
            g = Point(e["x"], e["y"]).buffer(e["radius"])
        else:
            continue
        pad_geo[e["layer"]].append(g)
    elif e["type"] == "pcb_plated_hole":
        r = (e.get("outer_diameter") or 1) / 2
        for L in ("top", "bottom"):
            pad_geo[L].append(Point(e["x"], e["y"]).buffer(r))

# segments as arrays (rebuilt from `traces` whenever needed)
def seg_arrays():
    rows = []
    for ti, t in enumerate(traces):
        r = t["route"]
        for pi in range(len(r) - 1):
            a, b = r[pi], r[pi + 1]
            rows.append((a["x"], a["y"], b["x"], b["y"], max(a.get("width", 0.1), b.get("width", 0.1)) / 2,
                         LAYERS.index(a["layer"]), ti, pi))
    return np.array(rows, dtype=float)


def pt_seg_dist(px, py, x1, y1, x2, y2):
    """distance from points (px,py arrays, shape [N,1]) to segments (shape [M]) -> [N,M]"""
    dx, dy = x2 - x1, y2 - y1
    L2 = dx * dx + dy * dy
    t = np.where(L2 > 0, ((px - x1) * dx + (py - y1) * dy) / np.where(L2 > 0, L2, 1), 0)
    t = np.clip(t, 0, 1)
    cx, cy = x1 + t * dx, y1 + t * dy
    return np.hypot(px - cx, py - cy)


net_id = {}
def nid(n):
    return net_id.setdefault(n, len(net_id))


def violations(S, vi):
    """inner-layer hole clearance deficits for via vi: list of (layer, kind, dist)."""
    v = vias[vi]
    out = []
    c = Point(v["x"], v["y"])
    hr = v["hole"] / 2
    for L in INNER:
        li = LAYERS.index(L)
        m = (S[:, 5] == li)
        segs = S[m]
        nets = np.array([traces[int(ti)]["net"] for ti in segs[:, 6]])
        sel = nets != v["net"]
        if sel.any():
            d = pt_seg_dist(np.array([[v["x"]]]), np.array([[v["y"]]]), segs[sel, 0], segs[sel, 1], segs[sel, 2], segs[sel, 3])[0] - segs[sel, 4] - hr
            for x in d[d < HOLE_CLR - 1e-4]:
                out.append((L, "trace", x))
    for vj, w in enumerate(vias):
        if vj != vi and w["net"] != v["net"]:
            dd = math.hypot(w["x"] - v["x"], w["y"] - v["y"]) - w["d"] / 2 - hr
            if dd < HOLE_CLR - 1e-4:
                out.append(("inner", "via", dd))
    return out


def try_move(S, vi):
    v = vias[vi]
    vx, vy, pr, hr = v["x"], v["y"], v["d"] / 2, v["hole"] / 2
    # candidate grid
    step = 0.005
    rng = np.arange(-MAXD, MAXD + 1e-9, step)
    gx, gy = np.meshgrid(rng, rng)
    msk = np.hypot(gx, gy) <= MAXD + 1e-9
    cx, cy = (vx + gx[msk])[:, None], (vy + gy[msk])[:, None]
    ok = np.ones(cx.shape[0], bool)
    R = 1.2
    # segments of other nets nearby
    near = (np.minimum(S[:, 0], S[:, 2]) < vx + R) & (np.maximum(S[:, 0], S[:, 2]) > vx - R) & \
           (np.minimum(S[:, 1], S[:, 3]) < vy + R) & (np.maximum(S[:, 1], S[:, 3]) > vy - R)
    segs = S[near]
    seg_net = np.array([traces[int(ti)]["net"] for ti in segs[:, 6]]) if len(segs) else np.array([])
    foreign = seg_net != v["net"] if len(segs) else np.array([], bool)
    fs = segs[foreign]
    if len(fs):
        d0 = pt_seg_dist(np.array([[vx]]), np.array([[vy]]), fs[:, 0], fs[:, 1], fs[:, 2], fs[:, 3])[0] - fs[:, 4]
        d = pt_seg_dist(cx, cy, fs[:, 0], fs[:, 1], fs[:, 2], fs[:, 3]) - fs[:, 4]
        inner = np.isin(fs[:, 5], [1, 2])
        need = np.where(inner, hr + HOLE_CLR, pr + np.minimum(CU_CLR, d0 - pr))   # inner: hole rule; outer: never worse than 0.1
        need = np.where(inner, np.maximum(need, pr + np.minimum(CU_CLR, d0 - pr)), need)
        ok &= (d >= need - 1e-6).all(axis=1)
    # other-net vias (pads on all layers; their hole vs our pad and our hole vs their pad)
    ov = [(w["x"], w["y"], w["d"] / 2, w["hole"] / 2) for j, w in enumerate(vias)
          if j != vi and w["net"] != v["net"] and abs(w["x"] - vx) < R and abs(w["y"] - vy) < R]
    if ov:
        ov = np.array(ov)
        d = np.hypot(cx - ov[:, 0], cy - ov[:, 1])
        need = np.maximum(hr + HOLE_CLR + ov[:, 2], pr + HOLE_CLR + ov[:, 3])
        ok &= (d >= need - 1e-6).all(axis=1)
    # pours of other nets are not obstacles: they are trimmed back around moved copper afterwards
    pts = shapely.points(cx[:, 0], cy[:, 0])
    # pads: never closer than now, and >= 0.1 unless already closer
    for L in ("top", "bottom"):
        for g in pad_geo[L]:
            d0 = g.distance(Point(vx, vy))
            if d0 > R:
                continue
            d = shapely.distance(g, pts)
            ok &= d >= min(d0, pr + CU_CLR) - 1e-6
    if KO:
        x0, y0, x1, y1 = KO
        inside = (cx[:, 0] > x0 - pr - 0.05) & (cx[:, 0] < x1 + pr + 0.05) & (cy[:, 0] > y0 - pr - 0.05) & (cy[:, 0] < y1 + pr + 0.05)
        was_in = (vx > x0 - pr - 0.05) and (vx < x1 + pr + 0.05) and (vy > y0 - pr - 0.05) and (vy < y1 + pr + 0.05)
        if not was_in:
            ok &= ~inside
    idx = np.where(ok)[0]
    if not len(idx):
        return None
    order = idx[np.argsort(np.hypot(cx[idx, 0] - vx, cy[idx, 0] - vy))]
    # own trace points attached to this via
    att = []
    for ti, t in enumerate(traces):
        if t["net"] != v["net"]:
            continue
        r = t["route"]
        for pi, p in enumerate(r):
            if math.hypot(p["x"] - vx, p["y"] - vy) < 0.06:
                att.append((ti, pi))
    for k in order[:400]:
        nx, ny = float(cx[k, 0]), float(cy[k, 0])
        dx, dy = nx - vx, ny - vy
        good = True
        for ti, pi in att:
            r = traces[ti]["route"]
            P = r[pi]
            npx, npy = P["x"] + dx, P["y"] + dy
            for qi in (pi - 1, pi + 1):
                if qi < 0 or qi >= len(r):
                    continue
                Q = r[qi]
                if (ti, qi) in att:
                    continue
                L = P["layer"]; li = LAYERS.index(L)
                hw = max(P.get("width", 0.1), Q.get("width", 0.1)) / 2
                new = LineString([(npx, npy), (Q["x"], Q["y"])]) if (npx, npy) != (Q["x"], Q["y"]) else Point(npx, npy)
                old = LineString([(P["x"], P["y"]), (Q["x"], Q["y"])]) if (P["x"], P["y"]) != (Q["x"], Q["y"]) else Point(P["x"], P["y"])
                # other-net segments on this layer
                m = (fs[:, 5] == li) if len(fs) else np.array([], bool)
                for s in fs[m] if len(fs) else []:
                    sg = LineString([(s[0], s[1]), (s[2], s[3])]) if (s[0], s[1]) != (s[2], s[3]) else Point(s[0], s[1])
                    dn = new.distance(sg) - hw - s[4]
                    if dn < CU_CLR - 1e-6 and dn < old.distance(sg) - hw - s[4] - 1e-6:
                        good = False; break
                if not good:
                    break
                # other-net vias: pad clearance and (inner) hole clearance
                for w in vias:
                    if w["net"] == v["net"] or abs(w["x"] - nx) > R or abs(w["y"] - ny) > R:
                        continue
                    c = Point(w["x"], w["y"])
                    dn, do = new.distance(c) - hw, old.distance(c) - hw
                    req = (w["hole"] / 2 + HOLE_CLR) if L in INNER else (w["d"] / 2 + CU_CLR)
                    if dn < req - 1e-6 and dn < do - 1e-6:
                        good = False; break
                if not good:
                    break
                if L in ("top", "bottom"):
                    for g in pad_geo[L]:
                        if g.distance(c := Point(nx, ny)) > R:
                            continue
                        dn, do = new.distance(g) - hw, old.distance(g) - hw
                        if dn < min(do, CU_CLR) - 1e-6:
                            good = False; break
                if not good:
                    break
            if not good:
                break
        if good:
            return nx, ny, att
    return None


NARROW_W = 0.1
SKIP_NARROW = ("_TX", "_CLK_P", "_CLK_N", "USB_P", "USB_N", "_DP", "_DM")   # keep diff pairs at their width


def narrow_pass(S):
    """On inner layers, narrow a foreign trace to 0.1 mm over the stretch where it passes a via too
    closely, when that alone restores the 0.2 mm hole clearance. Four points are inserted so the
    narrowed stretch is 0.1 mm whether a tool takes a segment's width from its start or end point."""
    edits = {}
    for vi, v in enumerate(vias):
        hr = v["hole"] / 2
        for row in S:
            x1, y1, x2, y2, hw, li, ti, pi = row
            if li not in (1, 2):
                continue
            t = traces[int(ti)]
            if t["net"] == v["net"] or hw <= NARROW_W / 2 + 1e-6 or any(k in t["net"] for k in SKIP_NARROW):
                continue
            d = pt_seg_dist(np.array([[v["x"]]]), np.array([[v["y"]]]), np.array([x1]), np.array([y1]), np.array([x2]), np.array([y2]))[0][0]
            if d - hw - hr >= HOLE_CLR - 1e-4:
                continue
            if d - NARROW_W / 2 - hr < HOLE_CLR - 1e-4:
                continue                      # narrowing alone is not enough here
            L = math.hypot(x2 - x1, y2 - y1)
            if L < 1e-6:
                continue
            u = ((v["x"] - x1) * (x2 - x1) + (v["y"] - y1) * (y2 - y1)) / L
            edits.setdefault((int(ti), int(pi)), []).append((max(0.0, u - 0.45), min(L, u + 0.45)))
    n = 0
    for (ti, pi) in sorted(edits, key=lambda k: (k[0], -k[1])):
        r = traces[ti]["route"]
        a, b = r[pi], r[pi + 1]
        L = math.hypot(b["x"] - a["x"], b["y"] - a["y"])
        lo = min(s for s, _ in edits[(ti, pi)]); hi = max(e for _, e in edits[(ti, pi)])
        w = a.get("width", 0.1)
        def at(s, width):
            f = s / L
            return {"route_type": "wire", "x": round(a["x"] + f * (b["x"] - a["x"]), 4), "y": round(a["y"] + f * (b["y"] - a["y"]), 4),
                    "width": width, "layer": a["layer"]}
        lo, hi = max(lo, 0.02), min(hi, L - 0.02)
        if hi - lo < 0.05:
            continue
        # q1 (w) q2 (0.1) q3 (0.1) q4 (w): the stretch q2..q3 is 0.1 mm under start- or end-width rules
        pts = [at(lo, w), at(lo + 0.01, NARROW_W), at(hi - 0.01, NARROW_W), at(hi, w)]
        r[pi + 1:pi + 1] = pts
        n += 1
    return n


def jog_pass(S):
    """Offset a foreign inner-layer trace away from a via over the stretch where it passes too close:
    q1 (on line) -> q2, q3 (offset by delta, 45 degree ramps) -> q4 (on line). Only applied when the new
    pieces keep >= min(0.1, before) to other-net copper and >= min(0.2, before) to other-net via holes."""
    n = 0
    done = set()
    for vi, v in enumerate(vias):
        hr = v["hole"] / 2
        c = Point(v["x"], v["y"])
        for row in S:
            x1, y1, x2, y2, hw, li, ti, pi = row
            ti, pi = int(ti), int(pi)
            if li not in (1, 2) or (ti, pi) in done:
                continue
            t = traces[ti]
            if t["net"] == v["net"]:
                continue
            pair = any(k in t["net"] for k in SKIP_NARROW)     # diff-pair member: tiny offsets only
            seg = LineString([(x1, y1), (x2, y2)]) if (x1, y1) != (x2, y2) else None
            if seg is None:
                continue
            d = seg.distance(c) - hw - hr
            if d >= HOLE_CLR - 1e-4:
                continue
            L = seg.length
            ux, uy = (x2 - x1) / L, (y2 - y1) / L
            u = (v["x"] - x1) * ux + (v["y"] - y1) * uy
            px, py = x1 + u * ux, y1 + u * uy
            nx, ny = px - v["x"], py - v["y"]
            nn = math.hypot(nx, ny)
            if nn < 1e-6:
                continue
            nx, ny = nx / nn, ny / nn
            layer = LAYERS[int(li)]
            fixed = None
            for delta, sp in [(dl, spn) for dl in (0.012, 0.02, 0.03, 0.04, 0.05, 0.06, 0.08) for spn in (0.45, 0.3, 0.6, 0.8)]:
                if d + delta < HOLE_CLR - 1e-4 or (pair and delta > 0.03):
                    continue
                a_ = max(0.03, u - sp); b_ = min(L - 0.03, u + sp)
                if b_ - a_ < 2 * delta + 0.05:
                    continue
                q1 = (x1 + a_ * ux, y1 + a_ * uy)
                q2 = (x1 + (a_ + delta) * ux + delta * nx, y1 + (a_ + delta) * uy + delta * ny)
                q3 = (x1 + (b_ - delta) * ux + delta * nx, y1 + (b_ - delta) * uy + delta * ny)
                q4 = (x1 + b_ * ux, y1 + b_ * uy)
                new = LineString([q1, q2, q3, q4])
                old = LineString([q1, q4])
                ok = new.distance(c) - hw - hr >= HOLE_CLR - 1e-4
                if not ok:
                    continue
                # other copper on this layer
                for row2 in S:
                    if int(row2[5]) != li or traces[int(row2[6])]["net"] == t["net"]:
                        continue
                    if abs(row2[0] - px) > 1.5 and abs(row2[2] - px) > 1.5:
                        continue
                    sg = LineString([(row2[0], row2[1]), (row2[2], row2[3])]) if (row2[0], row2[1]) != (row2[2], row2[3]) else Point(row2[0], row2[1])
                    dn = new.distance(sg) - hw - row2[4]; do = old.distance(sg) - hw - row2[4]
                    if dn < CU_CLR - 1e-6 and dn < do - 1e-6:
                        ok = False; break
                if not ok:
                    continue
                for w in vias:
                    if w["net"] == t["net"] or abs(w["x"] - px) > 1.5 or abs(w["y"] - py) > 1.5:
                        continue
                    cw = Point(w["x"], w["y"])
                    dn = new.distance(cw) - hw - w["hole"] / 2; do = old.distance(cw) - hw - w["hole"] / 2
                    if dn < HOLE_CLR - 1e-4 and dn < do - 1e-6:
                        ok = False; break
                if not ok:
                    continue
                if ok:
                    fixed = (q1, q2, q3, q4)
                    break
            if fixed:
                r = t["route"]
                a = r[pi]
                w_ = a.get("width", 0.1)
                pts = [{"route_type": "wire", "x": round(q[0], 4), "y": round(q[1], 4), "width": w_, "layer": a["layer"]} for q in fixed]
                r[pi + 1:pi + 1] = pts
                changed[a["layer"]].append((LineString([(x1, y1)] + list(fixed) + [(x2, y2)]).buffer(w_ / 2), t["net"]))
                done.add((ti, pi))
                n += 1
                return n          # indices shifted: caller rebuilds S and calls again
    return n


def reroute_pass(S, window=1.3, grid=0.025, skip=None):
    """Rip up the stretch of a foreign inner-layer trace that passes a via too closely (about `window`
    mm either side) and route it again with A* on a fine grid, keeping >= 0.1 mm to other-net traces,
    >= 0.2 mm to other-net via holes (0.1 mm to their pads) and away from the board edge / keep-out."""
    import heapq
    for vi, v in enumerate(vias):
        hr = v["hole"] / 2
        c = Point(v["x"], v["y"])
        for row in S:
            x1, y1, x2, y2, hw, li, ti, pi = row
            ti, pi, li = int(ti), int(pi), int(li)
            if li not in (1, 2):
                continue
            t = traces[ti]
            if t["net"] == v["net"] or any(k in t["net"] for k in SKIP_NARROW):
                continue
            if (x1, y1) == (x2, y2) or LineString([(x1, y1), (x2, y2)]).distance(c) - hw - hr >= HOLE_CLR - 1e-4:
                continue
            r = t["route"]
            line = LineString([(p["x"], p["y"]) for p in r])
            if line.length < 1e-6:
                continue
            s0 = line.project(c)
            sa, sb = max(0.0, s0 - window), min(line.length, s0 + window)
            A, B = line.interpolate(sa), line.interpolate(sb)
            layer = LAYERS[li]
            W = hw
            # obstacles on this layer
            obs_lines = []
            for k, t2 in enumerate(traces):
                if t2["net"] == t["net"]:
                    continue
                rr = t2["route"]
                for a_, b_ in zip(rr, rr[1:]):
                    if a_["layer"] != layer:
                        continue
                    if min(a_["x"], b_["x"]) > max(A.x, B.x) + 2 or max(a_["x"], b_["x"]) < min(A.x, B.x) - 2:
                        continue
                    if min(a_["y"], b_["y"]) > max(A.y, B.y) + 2 or max(a_["y"], b_["y"]) < min(A.y, B.y) - 2:
                        continue
                    hw2 = max(a_.get("width", 0.1), b_.get("width", 0.1)) / 2
                    g = LineString([(a_["x"], a_["y"]), (b_["x"], b_["y"])]) if (a_["x"], a_["y"]) != (b_["x"], b_["y"]) else Point(a_["x"], a_["y"])
                    obs_lines.append(g.buffer(hw2 + CU_CLR + W + 0.004))
            for w in vias:
                if w["net"] == t["net"]:
                    continue
                if abs(w["x"] - (A.x + B.x) / 2) > window + 2 or abs(w["y"] - (A.y + B.y) / 2) > window + 2:
                    continue
                obs_lines.append(Point(w["x"], w["y"]).buffer(max(w["hole"] / 2 + HOLE_CLR, w["d"] / 2 + CU_CLR) + W + 0.004))
            from shapely.ops import unary_union
            OB = unary_union(obs_lines) if obs_lines else Polygon()
            x0, x1_ = min(A.x, B.x) - 1.0, max(A.x, B.x) + 1.0
            y0, y1_ = min(A.y, B.y) - 1.0, max(A.y, B.y) + 1.0
            nx_, ny_ = int((x1_ - x0) / grid) + 1, int((y1_ - y0) / grid) + 1
            gx = x0 + np.arange(nx_) * grid
            gy = y0 + np.arange(ny_) * grid
            XX, YY = np.meshgrid(gx, gy, indexing="ij")
            pts = shapely.points(XX.ravel(), YY.ravel())
            free = ~shapely.contains(OB, pts).reshape(nx_, ny_) if not OB.is_empty else np.ones((nx_, ny_), bool)
            if KO:
                kx0, ky0, kx1, ky1 = KO
                free &= ~((XX > kx0 - W - 0.05) & (XX < kx1 + W + 0.05) & (YY > ky0 - W - 0.05) & (YY < ky1 + W + 0.05))
            def cell(P):
                return int(round((P.x - x0) / grid)), int(round((P.y - y0) / grid))
            sA, sB = cell(A), cell(B)
            if not (0 <= sA[0] < nx_ and 0 <= sA[1] < ny_ and 0 <= sB[0] < nx_ and 0 <= sB[1] < ny_):
                continue
            free[sA] = free[sB] = True
            # A*
            moves = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)]
            dist = {sA: 0.0}
            prev = {}
            pq = [(0.0, sA, None)]
            found = False
            while pq:
                f, u_, d_in = heapq.heappop(pq)
                if u_ == sB:
                    found = True
                    break
                g0 = dist[u_]
                for di, (mx, my) in enumerate(moves):
                    nb = (u_[0] + mx, u_[1] + my)
                    if not (0 <= nb[0] < nx_ and 0 <= nb[1] < ny_) or not free[nb]:
                        continue
                    step = grid * (1.4142 if mx and my else 1.0)
                    cost = g0 + step + (0.05 if d_in is not None and d_in != di else 0.0)
                    if cost < dist.get(nb, 1e9):
                        dist[nb] = cost
                        prev[nb] = (u_, di)
                        h = math.hypot(nb[0] - sB[0], nb[1] - sB[1]) * grid
                        heapq.heappush(pq, (cost + h, nb, di))
            if not found:
                continue
            path = [sB]
            while path[-1] != sA:
                path.append(prev[path[-1]][0])
            path.reverse()
            xy = [(x0 + i * grid, y0 + j * grid) for i, j in path]
            # merge collinear runs
            simp = [xy[0]]
            for k in range(1, len(xy) - 1):
                ax_, ay_ = simp[-1]; bx_, by_ = xy[k]; cx_, cy_ = xy[k + 1]
                if abs((bx_ - ax_) * (cy_ - by_) - (by_ - ay_) * (cx_ - bx_)) > 1e-9:
                    simp.append(xy[k])
            simp.append(xy[-1])
            newpath = [(A.x, A.y)] + simp[1:-1] + [(B.x, B.y)]
            newline = LineString(newpath)
            # validate exactly: the new path must clear every obstacle (grid snapping of the ends)
            if not OB.is_empty and newline.intersects(OB.buffer(-0.003)):
                continue
            if newline.length > (sb - sa) * 2.5 + 0.5:
                continue
            # splice into the route: keep points before sa and after sb
            cum = [0.0]
            for a_, b_ in zip(r, r[1:]):
                cum.append(cum[-1] + math.hypot(b_["x"] - a_["x"], b_["y"] - a_["y"]))
            wid = r[pi].get("width", 0.1)
            before = [p for p, s_ in zip(r, cum) if s_ < sa - 1e-6]
            after = [p for p, s_ in zip(r, cum) if s_ > sb + 1e-6]
            mid = [{"route_type": "wire", "x": round(x, 4), "y": round(y, 4), "width": wid, "layer": layer} for x, y in newpath]
            t["route"] = before + mid + after
            changed[layer].append((newline.buffer(W), t["net"]))
            return 1
    return 0


changed = {L: [] for L in LAYERS}   # (geometry, net) of copper that moved
moved = 0
for rnd in range(3):
  for it in range(6):
      S = seg_arrays()
      bad = [vi for vi in range(len(vias)) if violations(S, vi)]
      print(f"pass {it}: {len(bad)} vias with inner hole clearance < {HOLE_CLR} mm")
      if not bad:
          break
      progress = 0
      for vi in bad:
          S = seg_arrays()
          if not violations(S, vi):
              continue
          res = try_move(S, vi)
          if not res:
              continue
          nx, ny, att = res
          v = vias[vi]
          dx, dy = nx - v["x"], ny - v["y"]
          for ti, pi in att:
              p = traces[ti]["route"][pi]
              p["x"] = round(p["x"] + dx, 4); p["y"] = round(p["y"] + dy, 4)
          v["x"], v["y"] = round(nx, 4), round(ny, 4)
          for L in LAYERS:
              changed[L].append((Point(v["x"], v["y"]).buffer(v["d"] / 2), v["net"]))
          for ti, pi in att:
              r = traces[ti]["route"]
              for qi in (pi - 1, pi + 1):
                  if 0 <= qi < len(r):
                      a_, b_ = r[min(pi, qi)], r[max(pi, qi)]
                      hw_ = max(a_.get("width", 0.1), b_.get("width", 0.1)) / 2
                      changed[a_["layer"]].append((LineString([(a_["x"], a_["y"]), (b_["x"], b_["y"])]).buffer(hw_), traces[ti]["net"]))
          progress += 1
          moved += 1
      print(f"  moved {progress}")
      if not progress:
          break
  if rnd == 1:
    nr = 0
    tried = 0
    for wnd in (1.3, 2.0, 3.0):
        while tried < 300 and reroute_pass(seg_arrays(), window=wnd):
            nr += 1; tried += 1
    nj2 = 0
    while jog_pass(seg_arrays()):
        nj2 += 1
    print(f"jogged {nj2} more (diff pairs: <= 0.03 mm)")
    print(f"rerouted {nr} inner-layer trace stretches")
  if rnd == 0:
    nn = narrow_pass(seg_arrays())
    print(f"narrowed {nn} inner-layer trace stretches to {NARROW_W} mm")
    nj = 0
    while jog_pass(seg_arrays()):
        nj += 1
    print(f"jogged {nj} inner-layer trace stretches away from vias")
S = seg_arrays()
left = [(vi, violations(S, vi)) for vi in range(len(vias))]
left = [(vi, x) for vi, x in left if x]
print(f"moved {moved} vias; still short: {len(left)}")
for vi, x in left[:40]:
    v = vias[vi]
    print(f"  {v['net']} ({v['x']}, {v['y']}): " + ", ".join(f"{L} {k} {d:.3f}" for L, k, d in x))
POUR_CLR = 0.2


def keyhole(poly):
    """Polygon with holes -> single outline joining each hole to the boundary with a zero-width slit."""
    from shapely.geometry.polygon import orient
    poly = orient(poly, 1.0)
    outline = list(poly.exterior.coords)[:-1]
    for hole in sorted(poly.interiors, key=lambda h: h.bounds[0]):
        hc = list(hole.coords)[:-1]
        best = None
        for i, (ax, ay) in enumerate(outline):
            for j, (bx, by) in enumerate(hc):
                dd = (ax - bx) ** 2 + (ay - by) ** 2
                if best is None or dd < best[0]:
                    best = (dd, i, j)
        _, i, j = best
        ring = hc[j:] + hc[:j] + [hc[j]]
        outline = outline[:i + 1] + ring + [outline[i]] + outline[i + 1:]
    return [{"x": round(x, 4), "y": round(y, 4)} for x, y in outline]


trimmed = 0
for f, chunk in pchunks:
    newchunk = []
    for p in chunk:
        L = p["layer"]
        foreign = [g for g, n in changed[L] if n != p["net"]]
        P = Polygon([(q["x"], q["y"]) for q in p["outline"]]).buffer(0)
        hit = [g for g in foreign if g.distance(P) < POUR_CLR - 1e-4]
        if not hit:
            newchunk.append(p); continue
        from shapely.ops import unary_union
        P2 = P.difference(unary_union([g.buffer(POUR_CLR) for g in hit]))
        parts = [g for g in getattr(P2, "geoms", [P2]) if g.geom_type == "Polygon" and g.area > 0.02]
        for g in parts:
            newchunk.append({**p, "outline": keyhole(g)})
        trimmed += 1
    chunk[:] = newchunk
print(f"pours trimmed around moved copper: {trimmed}")
if not DRY:
    save(tchunks); save(vchunks); save(pchunks)
    print("board-data traces/vias/pours updated")
