#!/usr/bin/env python3
"""Re-place a part (new footprint/position) and locally re-route around it.
(Derived from ko_repair.py; usage: esp_repair.py NEW.circuit.json OLD.circuit.json board-data REF)

Removes the copper that served the part's old pads and anything that now clashes with its
new pads, re-connects every new pad to its net (signals to where their old traces went, GND pads
to a new stitching via or the GND pour), re-joins cut traces, then re-cuts the pours.
--- original ko_repair docstring follows ---
Clear a copper keep-out and locally re-route what it cuts.

Reads board-data/ (saved copper) and a built circuit.json (pads with nets), then:
  1. drops trace segments and vias inside the keep-out (KO), trimming segments that leave it;
  2. re-connects every cut net with a small 4-layer grid A* router: 0.05 mm grid, JLC 0.1 mm
     clearance to every other net, through vias only (0.3/0.45 mm, never in a pad), KO forbidden
     on all layers; a GND end that lost its stitching via gets a new via on the inner1 GND plane;
  3. clips every pour by the KO and around the new copper, drops pour islands that no longer
     touch their net, and writes board-data/ back (keyholed outlines as before).

usage: python3 tools/ko_repair.py dist/index/circuit.json board-data x0 y0 x1 y1
"""
import heapq, json, math, os, re, sys
import numpy as np
import shapely
from shapely.geometry import box, LineString, Point, Polygon, MultiPolygon
from shapely.ops import unary_union

CJ, OLD, BD, REF = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
KO = box(0, 0, 0, 0)   # no keep-out (kept for the shared helpers)
CLR = 0.11           # copper-copper clearance: JLC economy is 0.1, +0.01 headroom for the 0.05 grid
VIA_D, VIA_H = 0.45, 0.3
STEP = 0.05
WIN = box(8.0, -15.0, 27.5, 12.0)   # routing window around the ESP32 module
BOARD = box(-27.5, -20, 27.5, 20)
EDGE_CLR = 0.3
LAYERS = ['top', 'inner1', 'inner2', 'bottom']
LCOST = {'top': 1.0, 'inner1': 3.0, 'inner2': 2.0, 'bottom': 1.0}   # keep the GND plane whole if possible
VIA_COST = 1.5


def load_ts(fn):
    s = open(fn).read()
    m = re.match(r'export default JSON.parse\((.*)\)\n?$', s, re.S)
    return json.loads(json.loads(m.group(1)))


def bd_files(prefix):
    return sorted((f for f in os.listdir(BD) if f.startswith(prefix + '-')), key=lambda f: int(f.split('-')[1].split('.')[0]))


traces = [t for f in bd_files('traces') for t in load_ts(os.path.join(BD, f))]
vias = [v for f in bd_files('vias') for v in load_ts(os.path.join(BD, f))]
pours = [p for f in bd_files('pours') for p in load_ts(os.path.join(BD, f))]

# ---------------------------------------------------------------- pads with nets
cj = json.load(open(CJ))
net_name = {e['source_net_id']: e['name'] for e in cj if e['type'] == 'source_net'}
parent = {}
def find(x):
    while parent.setdefault(x, x) != x:
        parent[x] = parent[parent[x]]; x = parent[x]
    return x
for e in cj:
    if e['type'] == 'source_trace':
        ids = e.get('connected_source_port_ids', []) + e.get('connected_source_net_ids', [])
        for i in ids[1:]:
            parent[find(ids[0])] = find(i)
root_net = {}
for nid, nm in net_name.items():
    root_net.setdefault(find(nid), nm)
pcb_port_net = {}
for e in cj:
    if e['type'] == 'pcb_port':
        pcb_port_net[e['pcb_port_id']] = root_net.get(find(e['source_port_id']))
# internal sub-pads ("pin49_internal_N") take the net of the port whose hints name their parent pin
_sp = {e['source_port_id']: e for e in cj if e['type'] == 'source_port'}
_pp = {e['pcb_port_id']: e['source_port_id'] for e in cj if e['type'] == 'pcb_port'}
_net_by_hint = {}
for pid, sid in _pp.items():
    n = pcb_port_net.get(pid)
    if n:
        for h in (_sp[sid].get('port_hints') or []) + [_sp[sid].get('name')]:
            _net_by_hint[(_sp[sid].get('source_component_id'), h)] = n
def port_net(pid):
    n = pcb_port_net.get(pid)
    if n or pid not in _pp:
        return n
    sp_ = _sp[_pp[pid]]
    nm = sp_.get('name') or ''
    if '_internal' in nm:
        return _net_by_hint.get((sp_.get('source_component_id'), nm.split('_internal')[0]))
    return None
pads = []   # (layer, net, geom)
for e in cj:
    if e['type'] == 'pcb_smtpad':
        net = port_net(e.get('pcb_port_id'))
        if e.get('shape') == 'polygon':
            g = Polygon([(p['x'], p['y']) for p in e['points']])
        elif e.get('shape') == 'circle':
            g = Point(e['x'], e['y']).buffer(e['radius'])
        else:
            w, h = e['width'], e['height']
            g = box(e['x'] - w / 2, e['y'] - h / 2, e['x'] + w / 2, e['y'] + h / 2)
            if e.get('ccw_rotation'):
                from shapely import affinity
                g = affinity.rotate(g, e['ccw_rotation'], origin=(e['x'], e['y']))
        pads.append((e['layer'], net, g))
    elif e['type'] == 'pcb_plated_hole':
        net = pcb_port_net.get(e.get('pcb_port_id')) if e.get('pcb_port_id') else 'GND'
        g = Point(e['x'], e['y']).buffer(e.get('outer_diameter', 1) / 2)
        for L in LAYERS:
            pads.append((L, net, g))
    elif e['type'] == 'pcb_hole':
        g = Point(e['x'], e['y']).buffer(e.get('hole_diameter', 1) / 2)
        for L in LAYERS:
            pads.append((L, '__hole__', g))

def seg_geom(a, b, w):
    return LineString([(a['x'], a['y']), (b['x'], b['y'])]).buffer(w / 2)

# ---------------------------------------------------------------- 1. rip up around the part
def ref_pads(path):
    c = json.load(open(path))
    s = {e['source_component_id']: e['name'] for e in c if e['type'] == 'source_component'}
    comp = {e['pcb_component_id']: s.get(e['source_component_id']) for e in c if e['type'] == 'pcb_component'}
    out = []
    for e in c:
        if e['type'] == 'pcb_smtpad' and comp.get(e.get('pcb_component_id')) == REF:
            if e.get('shape') == 'polygon':
                out.append((e, Polygon([(p['x'], p['y']) for p in e['points']])))
            else:
                out.append((e, box(e['x'] - e['width'] / 2, e['y'] - e['height'] / 2, e['x'] + e['width'] / 2, e['y'] + e['height'] / 2)))
    return out, c
old_pads, _ = ref_pads(OLD)
new_pads_raw, _ = ref_pads(CJ)
dnc = {e['source_port_id'] for e in cj if e['type'] == 'source_port' and e.get('do_not_connect')}
pp_src = {e['pcb_port_id']: e['source_port_id'] for e in cj if e['type'] == 'pcb_port'}
sp_name = {e['source_port_id']: e.get('name', '') for e in cj if e['type'] == 'source_port'}
sp_hints = {e['source_port_id']: e.get('port_hints') or [] for e in cj if e['type'] == 'source_port'}
def pad_net(e):
    n = pcb_port_net.get(e.get('pcb_port_id'))
    if n:
        return n
    # internal sub-pads (e.g. "pin49_internal_1") carry the net of their parent pin
    nm = sp_name.get(pp_src.get(e.get('pcb_port_id')), '')
    if '_internal' in nm:
        base = nm.split('_internal')[0]
        for e2, g2 in new_pads_raw:
            sid = pp_src.get(e2.get('pcb_port_id'))
            if (sp_name.get(sid) == base or base in sp_hints.get(sid, [])) and pcb_port_net.get(e2.get('pcb_port_id')):
                return pcb_port_net.get(e2.get('pcb_port_id'))
    return None
new_pads = [(pad_net(e), g) for e, g in new_pads_raw if pp_src.get(e.get('pcb_port_id')) not in dnc]
port_xy = {e['pcb_port_id']: (e['x'], e['y']) for e in cj if e['type'] == 'pcb_port'}
pad_port = {id(g): port_xy.get(e.get('pcb_port_id')) for e, g in new_pads_raw}
old_union = unary_union([g for e, g in old_pads])
old_by_layer = {}
for e, g in old_pads:
    old_by_layer.setdefault(e['layer'], []).append(g)
old_by_layer = {L: unary_union(gs).buffer(1e-3) for L, gs in old_by_layer.items()}
pad_layer = {id(g): e['layer'] for e, g in new_pads_raw}
# routing window: env WIN=x0,y0,x1,y1, else 5 mm around the part's old and new pads
if os.environ.get('WIN'):
    WIN = box(*map(float, os.environ['WIN'].split(',')))
elif REF != 'U_WIFI':
    WIN = unary_union([g for e, g in old_pads + new_pads_raw]).envelope.buffer(5.0, join_style=2).intersection(BOARD)
    WIN = box(*WIN.bounds)
print('window', [round(v, 2) for v in WIN.bounds])
new_by_net = {}
for n, g in new_pads:
    new_by_net.setdefault(n, []).append(g)

terms = {}
pairs = []            # cut runs: (net, end_a, end_b) to re-join
pad_goals = {}        # net -> far ends of removed pad runs
kept_traces = []
def pt(q):
    return Point(q['x'], q['y'])
for t in traces:
    r, net = t['route'], t['net']
    w = max(q.get('width', 0.1) for q in r)
    L = r[-1]['layer']
    a, b = r[0], r[-1]
    on_old_a = a.get('layer', L) in old_by_layer and old_by_layer[a.get('layer', L)].contains(pt(a))
    on_old_b = b.get('layer', L) in old_by_layer and old_by_layer[b.get('layer', L)].contains(pt(b))
    if on_old_a or on_old_b:
        if not (on_old_a and on_old_b):
            far = b if on_old_a else a
            pad_goals.setdefault(net, []).append((far['x'], far['y'], far['layer']))
        continue
    # clash with a new pad of another net?
    if True:
        clash = {}
        for n, gs in new_by_net.items():
            if n != net:
                for g in gs:
                    clash.setdefault(pad_layer[id(g)], []).append(g)
        clash = {LL: unary_union(gs).buffer(CLR + w / 2) for LL, gs in clash.items()}
        segs = list(zip(r, r[1:]))
        if any(q.get('layer') in clash and LineString([(p['x'], p['y']), (q['x'], q['y'])]).intersects(clash[q['layer']]) for p, q in segs):
            pairs.append((net, (a['x'], a['y'], a['layer']), (b['x'], b['y'], b['layer'])))
            continue
    kept_traces.append(t)
# vias that now sit on or too close to a new pad (any net: no via in pad)
pad_zone = unary_union([g for e, g in new_pads_raw])
removed_vias = [v for v in vias if Point(v['x'], v['y']).buffer(v['d'] / 2 + CLR).intersects(pad_zone)]
vias = [v for v in vias if v not in removed_vias]
def attached(v):
    """ends (x, y, layer) of kept runs that stopped on via v"""
    out = []
    for t in kept_traces:
        if t['net'] != v['net']:
            continue
        for q in (t['route'][0], t['route'][-1]):
            if abs(q['x'] - v['x']) < 1e-3 and abs(q['y'] - v['y']) < 1e-3:
                out.append((q['x'], q['y'], q['layer']))
    return out
def is_removed_via(x, y):
    return next((v for v in removed_vias if abs(v['x'] - x) < 1e-3 and abs(v['y'] - y) < 1e-3), None)
# pad goals that pointed at a removed via now point at the runs that met there
used = set()
for net in list(pad_goals):
    g2 = []
    for x, y, L in pad_goals[net]:
        v = is_removed_via(x, y)
        if v is None:
            g2.append((x, y, L))
        else:
            used.add(id(v)); g2 += attached(v)
    pad_goals[net] = g2
# cut runs that ended on a removed via: aim at the runs that met there instead
pairs2 = []
for net, a, b in pairs:
    ends_a = attached(is_removed_via(a[0], a[1])) if is_removed_via(a[0], a[1]) else [a]
    ends_b = attached(is_removed_via(b[0], b[1])) if is_removed_via(b[0], b[1]) else [b]
    for v in (is_removed_via(a[0], a[1]), is_removed_via(b[0], b[1])):
        if v is not None:
            used.add(id(v))
    if ends_a and ends_b:
        pairs2.append((net, ends_a[0], ends_b[0]))
        for e in ends_b[1:] + ends_a[1:]:
            pairs2.append((net, ends_a[0], e))
pairs = pairs2
# every other removed via: re-join the runs that met there (GND ends go to the plane instead)
for v in removed_vias:
    if id(v) in used:
        continue
    ends = attached(v)
    if v['net'] == 'GND':
        terms.setdefault('GND', []).extend(ends)
    elif len(ends) >= 2:
        for e in ends[1:]:
            pairs.append((v['net'], ends[0], e))
print('old pad runs removed ->', {n: len(v) for n, v in pad_goals.items()})
print('clashing runs ->', [(n, a[:2], b[:2]) for n, a, b in pairs])
print('removed vias ->', [(v['net'], v['x'], v['y']) for v in removed_vias])
print('extra dangling ends ->', terms)
# grow the window to take in every far end we must reach
_pts = [q for gs in pad_goals.values() for q in gs] + [q for n, a, b in pairs for q in (a, b)] + [q for es in terms.values() for q in es]
if _pts and not os.environ.get('WIN'):
    x0, y0, x1, y1 = WIN.bounds
    WIN = box(min([x0] + [q[0] - 2 for q in _pts]), min([y0] + [q[1] - 2 for q in _pts]), max([x1] + [q[0] + 2 for q in _pts]), max([y1] + [q[1] + 2 for q in _pts])).intersection(BOARD)
    print('window grown to', [round(v, 2) for v in WIN.bounds])
widths = {}
for t in traces:
    widths[t['net']] = max(widths.get(t['net'], 0), *(p.get('width', 0.1) for p in t['route']))

# ---------------------------------------------------------------- copper index
def copper(net_filter=None):
    """[(layer or None for all layers, net, geom)] of current copper"""
    out = [(L, n, g) for L, n, g in pads]
    for t in kept_traces:
        r = t['route']
        for a, b in zip(r, r[1:]):
            out.append((b['layer'], t['net'], seg_geom(a, b, b.get('width', 0.1))))
    for v in vias:
        out.append((None, v['net'], Point(v['x'], v['y']).buffer(v['d'] / 2)))
    return out

xs = np.arange(WIN.bounds[0], WIN.bounds[2] + 1e-9, STEP)
ys = np.arange(WIN.bounds[1], WIN.bounds[3] + 1e-9, STEP)
GX, GY = np.meshgrid(xs, ys)          # [iy, ix]
NX, NY = len(xs), len(ys)


def raster(geom):
    if geom is None or geom.is_empty:
        return np.zeros((NY, NX), bool)
    shapely.prepare(geom)
    return shapely.contains_xy(geom, GX, GY)


def blocked_for(net, w):
    """per-layer blocked grid for a trace of width w on net, and the via-allowed grid"""
    cu = copper()
    lay_geoms = {L: [] for L in LAYERS}
    via_geoms = []
    for L, n, g in cu:
        if not g.intersects(WIN.buffer(1)):
            continue
        if n != net:
            for LL in ([L] if L else LAYERS):
                lay_geoms[LL].append(g.buffer(CLR + w / 2))
            via_geoms.append((L, g.buffer(CLR + VIA_D / 2)))
    blocked = {}
    edge = BOARD.exterior.buffer(EDGE_CLR + w / 2)
    for L in LAYERS:
        geom = unary_union(lay_geoms[L] + [KO.buffer(w / 2), edge]) if lay_geoms[L] else KO.buffer(w / 2)
        blocked[L] = raster(geom)
    # vias: clear of other-net copper on every layer, of every pad (no via in pad), of the KO and edge
    vg = [g for L, g in via_geoms] + [g.buffer(VIA_D / 2) for L, n, g in pads if n != '__hole__'] + [KO.buffer(VIA_D / 2), BOARD.exterior.buffer(EDGE_CLR + VIA_D / 2)]
    vg += [Point(v['x'], v['y']).buffer(VIA_D + 0.05) for v in vias if v['net'] == net]   # no stacked same-net vias
    via_ok = ~raster(unary_union(vg))
    return blocked, via_ok


def gnd_plane_ok(net='GND', layers=('inner1',)):
    """cells where a new via lands on an inner pour of `net` (after KO clipping); None if the net has no inner pour"""
    gs = [Polygon([(p['x'], p['y']) for p in q['outline']]).buffer(0) for q in pours if q['net'] == net and q['layer'] in layers]
    if not gs:
        return None
    return raster(unary_union(gs).difference(KO).buffer(-(VIA_D / 2 + 0.05)))


def idx(x, y):
    return int(round((y - ys[0]) / STEP)), int(round((x - xs[0]) / STEP))


def astar(starts, goal_cells, goal_any_via, blocked, via_ok, w):
    """starts/goals: lists of (iy, ix, li). goal_any_via: grid where reaching + dropping a via ends."""
    goal = set(goal_cells)
    gl = np.array([[iy, ix] for iy, ix, li in goal_cells]) if goal_cells and len(goal_cells) <= 200 else None
    def h(iy, ix):
        if gl is None:
            return 0
        d = np.abs(gl - [iy, ix]).max(1).min() * STEP
        return d
    dist = {}
    prev = {}
    pq = []
    for s in starts:
        dist[s] = 0
        heapq.heappush(pq, (h(s[0], s[1]), 0, s))
    moves = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)]
    while pq:
        f, d, cur = heapq.heappop(pq)
        if d > dist.get(cur, 1e9) + 1e-9:
            continue
        iy, ix, li = cur
        if cur in goal:
            return cur, prev
        if goal_any_via is not None and goal_any_via[iy, ix] and via_ok[iy, ix]:
            prev[('VIA', iy, ix)] = cur
            return ('VIA', iy, ix), prev
        L = LAYERS[li]
        for dy, dx in moves:
            ny, nx = iy + dy, ix + dx
            if not (0 <= ny < NY and 0 <= nx < NX) or blocked[L][ny, nx]:
                continue
            nd = d + STEP * (1.4142 if dx and dy else 1.0) * LCOST[L]
            nxt = (ny, nx, li)
            if nd < dist.get(nxt, 1e9):
                dist[nxt] = nd; prev[nxt] = cur
                heapq.heappush(pq, (nd + h(ny, nx), nd, nxt))
        if via_ok[iy, ix]:
            for lj in range(4):
                if lj != li and not blocked[LAYERS[lj]][iy, ix]:
                    nxt = (iy, ix, lj)
                    nd = d + VIA_COST
                    if nd < dist.get(nxt, 1e9):
                        dist[nxt] = nd; prev[nxt] = cur
                        heapq.heappush(pq, (nd + h(iy, ix), nd, nxt))
    return None, prev


def emit(end, prev, net, w, start_xy, end_xy):
    """turn a grid path into trace runs + vias; snap first/last point to the exact terminals"""
    path = []
    node = end
    if node[0] == 'VIA':
        new_vias = [(xs[node[2]], ys[node[1]])]
        node = prev[node]
    else:
        new_vias = []
    while node in prev:
        path.append(node); node = prev[node]
    path.append(node)
    path.reverse()
    runs, cur = [], []
    for k, (iy, ix, li) in enumerate(path):
        p = dict(route_type='wire', x=round(float(xs[ix]), 4), y=round(float(ys[iy]), 4), width=w, layer=LAYERS[li])
        if cur and cur[-1]['layer'] != p['layer']:
            runs.append(cur); new_vias.append((cur[-1]['x'], cur[-1]['y'])); cur = []
        cur.append(p)
    runs.append(cur)
    runs[0][0] = dict(runs[0][0], x=start_xy[0], y=start_xy[1], route_type='wire')
    runs[0].insert(1, dict(runs[0][0], x=round(float(xs[path[0][1]]), 4), y=round(float(ys[path[0][0]]), 4)))
    if end_xy is not None:
        runs[-1].append(dict(runs[-1][-1], x=end_xy[0], y=end_xy[1]))
    out = []
    for r in runs:
        # drop collinear points
        q = [r[0]]
        for p in r[1:]:
            if len(q) >= 2:
                a, b = q[-2], q[-1]
                if abs((b['x'] - a['x']) * (p['y'] - b['y']) - (b['y'] - a['y']) * (p['x'] - b['x'])) < 1e-9:
                    q[-1] = p; continue
            if abs(p['x'] - q[-1]['x']) > 1e-9 or abs(p['y'] - q[-1]['y']) > 1e-9:
                q.append(p)
        if len(q) >= 2:
            out.append(dict(net=net, route=q))
    for t in out:
        kept_traces.append(t)
    for x, y in new_vias:
        vias.append(dict(net=net, x=round(float(x), 4), y=round(float(y), 4), d=VIA_D, hole=VIA_H, _added=True))
    return out, new_vias


new_copper = []
gnd_ok = gnd_plane_ok()
# top-layer GND pour (shrunk) also counts as a GND goal
top_gnd = unary_union([Polygon([(p['x'], p['y']) for p in q['outline']]).buffer(0) for q in pours if q['net'] == 'GND' and q['layer'] == 'top'])
gvias = [Point(v['x'], v['y']) for v in vias if v['net'] == 'GND']
_tops = [Polygon([(p['x'], p['y']) for p in q['outline']]).buffer(0) for q in pours if q['net'] == 'GND' and q['layer'] == 'top']
_main = unary_union([pc for P in _tops for pc in getattr(P, 'geoms', [P]) if any(pc.contains(v) for v in gvias)])
top_gnd_main = raster(_main.difference(unary_union([g for n, g in new_pads if n != 'GND']).buffer(0.4)).buffer(-0.2))
top_gnd_ok = raster(top_gnd.difference(unary_union([g for n, g in new_pads if n != 'GND']).buffer(0.4)).buffer(-0.2))


def route_pair(net, start, goal_pts, w_list, any_via=None, goal_raster=None, goal_layer='top'):
    for tw in w_list:
        blocked, via_ok = blocked_for(net, tw)
        s = idx(start[0], start[1])
        blocked[start[2]][max(0, s[0] - 2):s[0] + 3, max(0, s[1] - 2):s[1] + 3] = False
        goals = []
        for gx, gy, gL in goal_pts:
            g = idx(gx, gy)
            blocked[gL][max(0, g[0] - 1):g[0] + 2, max(0, g[1] - 1):g[1] + 2] = False
            goals.append((g[0], g[1], LAYERS.index(gL)))
        if goal_raster is not None:
            ys_, xs_ = np.nonzero(goal_raster & ~blocked[goal_layer])
            goals += [(int(a), int(b), LAYERS.index(goal_layer)) for a, b in zip(ys_, xs_)]
        end, prev = astar([(s[0], s[1], LAYERS.index(start[2]))], goals, any_via, blocked, via_ok, tw)
        if end:
            end_xy = None
            if end[0] != 'VIA':
                for gx, gy, gL in goal_pts:
                    g = idx(gx, gy)
                    if (g[0], g[1]) == (end[0], end[1]):
                        end_xy = (gx, gy)
            out, nv = emit(end, prev, net, tw, (start[0], start[1]), end_xy)
            return out, nv, tw
    return None


def pad_center(g):
    """start at the pad's port position when it lies on this pad, else inside the pad"""
    xy = pad_port.get(id(g))
    if xy and g.buffer(1e-6).contains(Point(xy)):
        return (round(xy[0], 4), round(xy[1], 4), pad_layer[id(g)])
    c = g.representative_point()
    return (round(c.x, 4), round(c.y, 4), pad_layer[id(g)])


# 1) every new pad gets connected
PRIO = [x for x in os.environ.get('PRIORITY', '').split(',') if x]


def sample(traces_):
    tgt = []
    for t in traces_:
        r = t['route']
        for a, b in zip(r, r[1:]):
            ln = LineString([(a['x'], a['y']), (b['x'], b['y'])])
            for k in range(int(ln.length / STEP) + 1):
                p_ = ln.interpolate(k * STEP)
                tgt.append((p_.x, p_.y, b['layer']))
    return tgt[::2]


for net in sorted({n for n, g in new_pads if n}, key=lambda n: (n != 'GND', PRIO.index(n) if n in PRIO else len(PRIO), n)):   # GND pads first: short hops to plane vias
    pads_n = [g for n, g in new_pads if n == net]
    if net == 'GND':
        # pass 1: a plane via for every GND pad; pass 2: pads with no via spot join GND copper laid in pass 1
        deferred, done = [], []
        for g in pads_n:
            res = route_pair(net, pad_center(g), [], [0.3, 0.2, 0.15, 0.1], any_via=gnd_ok)
            if not res:
                deferred.append(g); print(f'  defer GND pad {pad_center(g)[:2]}'); continue
            done.append(g)
            new_copper += res[0]
            print(f'pad GND {pad_center(g)[:2]} -> w={res[2]} vias={len(res[1])}')
        for g in deferred:
            tgt = sample([t for t in new_copper if t['net'] == 'GND']) + [pad_center(d) for d in done]
            res = route_pair(net, pad_center(g), tgt, [0.2, 0.15, 0.1], any_via=gnd_ok)
            if res:
                done.append(g)
            if not res:
                sys.exit(f'FAILED GND pad {pad_center(g)}')
            new_copper += res[0]
            print(f'pad GND {pad_center(g)[:2]} -> (joined GND copper) w={res[2]} vias={len(res[1])}')
        continue
    goals = list(pad_goals.get(net, []))
    for g in pads_n:
        if not goals:
            # no removed run to re-attach to (net changed on this pad): drop a via onto the net's inner plane
            pok = gnd_plane_ok(net, ('inner1', 'inner2'))
            if pok is None:
                sys.exit(f'{net}: pad at {pad_center(g)} has nothing to connect to')
            # also accept any existing copper of the net inside the window (nearest wins in A*)
            wb = WIN.buffer(-0.5)
            near = [q for q in sample([t for t in kept_traces if t['net'] == net]) if wb.contains(Point(q[0], q[1]))]
            near += [(v['x'], v['y'], L) for v in vias if v['net'] == net and wb.contains(Point(v['x'], v['y'])) for L in ('top', 'bottom')]
            res = route_pair(net, pad_center(g), near, [0.3, 0.2, 0.15, 0.1], any_via=pok)
            if not res:
                sys.exit(f'FAILED plane via {net} at {pad_center(g)}')
            new_copper += res[0]
            print(f'pad {net} {pad_center(g)[:2]} -> plane via w={res[2]} vias={len(res[1])}')
            goals = sample(res[0])
            continue
        w0 = widths.get(net, 0.1)
        res = route_pair(net, pad_center(g), goals, [w for w in (w0, 0.25, 0.2, 0.15, 0.1) if w <= w0] or [w0])
        if not res:
            sys.exit(f'FAILED pad {net} at {pad_center(g)}')
        out, nv, tw = res
        new_copper += out
        print(f'pad {net} {pad_center(g)[:2]} -> w={tw} vias={len(nv)}')
        if len(goals) > 1:
            last = out[-1]['route'][-1]
            reached = min(goals, key=lambda q: (q[0] - last['x']) ** 2 + (q[1] - last['y']) ** 2)
            for q in goals:
                if q is reached:
                    continue
                res2 = route_pair(net, q, sample(out) or [pad_center(g)], [widths.get(net, 0.1), 0.15, 0.1])
                if not res2:
                    sys.exit(f'FAILED second end {net} {q}')
                new_copper += res2[0]
                print(f'  + far end {net} {q[:2]} -> pad w={res2[2]} vias={len(res2[1])}')
        goals = sample(out)      # any further pad of this net joins the copper just laid
# 2) re-join cut runs and dangling via feeds
for net, a, b in pairs:
    w0 = widths.get(net, 0.1)
    res = route_pair(net, a, [b], [w for w in (w0, 0.25, 0.2, 0.15, 0.1) if w <= w0] or [w0])
    if not res:
        sys.exit(f'FAILED rejoin {net} {a} {b}')
    new_copper += res[0]
    print(f'rejoin {net} {a[:2]} -> {b[:2]} w={res[2]} vias={len(res[1])}')
for net, ends in terms.items():
    for e in ends:
        if net == 'GND':
            lay_gnd = unary_union([Polygon([(p['x'], p['y']) for p in q['outline']]).buffer(0) for q in pours if q['net'] == 'GND' and q['layer'] == e[2]])
            res = route_pair(net, e, [], [0.3, 0.2, 0.1], any_via=gnd_ok, goal_raster=raster(lay_gnd.buffer(-0.2)), goal_layer=e[2])
        else:
            sys.exit(f'unhandled dangling {net} {e}')
        if not res:
            sys.exit(f'FAILED dangling {net} {e}')
        new_copper += res[0]

# ---------------------------------------------------------------- 3. pours
keepout_cut = KO
new_cu_by_layer = {L: [] for L in LAYERS}
for t in new_copper:
    r = t['route']
    for a, b in zip(r, r[1:]):
        new_cu_by_layer[b['layer']].append((t['net'], seg_geom(a, b, b['width'])))
new_vias_geo = [(v['net'], Point(v['x'], v['y']).buffer(v['d'] / 2)) for v in vias if v.get('_new', True)]
cu_all = copper()


def keyhole(outer, holes):
    """Merge holes into the outer ring with zero-width bridges. Each hole is bridged from one of
    its vertices to a nearby ring vertex whose bridge stays inside the copper (O(ring) per hole)."""
    from shapely.prepared import prep
    poly = Polygon(outer, holes)
    inside = prep(poly.buffer(1e-6))
    ring = list(outer)
    # bridge holes from the top down so each bridge reaches already-merged copper quickly
    pending = sorted((list(h) for h in holes), key=lambda h: -max(p[1] for p in h))
    for hh in pending:
        R_ = np.asarray(ring)
        H = np.asarray(hh)
        order = np.argsort(-H[:, 1])[:8]          # try the hole's top vertices first
        chosen = None
        for a_i in order:
            d = ((R_ - H[a_i]) ** 2).sum(1)
            cand = np.argpartition(d, min(60, len(d) - 1))[:60]
            for b_i in cand[np.argsort(d[cand])]:
                seg = LineString([tuple(H[a_i]), tuple(R_[b_i])])
                if seg.length < 1e-9 or inside.contains(seg):
                    chosen = (int(a_i), int(b_i)); break
            if chosen:
                break
        if chosen is None:
            d = ((R_ - H[order[0]]) ** 2).sum(1)
            chosen = (int(order[0]), int(np.argmin(d)))
        a_i, b_i = chosen
        h_rot = hh[a_i:] + hh[:a_i]
        ring = ring[:b_i + 1] + h_rot + [h_rot[0], ring[b_i]] + ring[b_i + 1:]
    return ring


new_pours = []
# what may cut a pour on each layer: the keep-out, plus new copper of other nets (+ clearance)
cut_items = {L: [] for L in LAYERS}
for e, g in new_pads_raw:
    cut_items[e['layer']].append((pad_net(e) or '__nc__', g.buffer(CLR)))
for L in LAYERS:
    for n, g in new_cu_by_layer[L]:
        cut_items[L].append((n, g.buffer(CLR)))
new_via_keys = set()
for t in new_copper:
    pass
for v in vias:
    if v.get('_added'):
        for L in LAYERS:
            cut_items[L].append((v['net'], Point(v['x'], v['y']).buffer(v['d'] / 2 + CLR)))
# same-net copper index for the island check
by_net_layer = {}
for LL, n, g in cu_all:
    for L in ([LL] if LL else LAYERS):
        by_net_layer.setdefault((n, L), []).append(g)
trees = {}
def touches_net(part, net, L):
    k = (net, L)
    if k not in trees:
        gs = by_net_layer.get(k, [])
        trees[k] = (shapely.STRtree(gs), gs) if gs else None
    if trees[k] is None:
        return False
    tree, gs = trees[k]
    return len(tree.query(part, predicate='intersects')) > 0
changed = 0
for q in pours:
    L, net = q['layer'], q['net']
    ring = [(p['x'], p['y']) for p in q['outline']]
    bb = shapely.box(*Polygon(ring).bounds)
    cut = [g for n, g in cut_items[L] if n != net and g.intersects(bb)]
    if not cut:
        new_pours.append(q); continue
    poly = Polygon(ring).buffer(0)
    cutg = unary_union(cut)
    if not poly.intersects(cutg):
        new_pours.append(q); continue
    changed += 1
    res = poly.difference(cutg)
    parts = [p for p in getattr(res, 'geoms', [res]) if not p.is_empty and p.area > 0.02]
    for p in parts:
        if not touches_net(p, net, L):
            print(f'  drop isolated {net}/{L} pour piece area={p.area:.2f}')
            continue
        p = shapely.set_precision(p, 1e-4)
        for pp in getattr(p, 'geoms', [p]):
            if pp.is_empty or pp.geom_type != 'Polygon':
                continue
            outer = list(pp.exterior.coords)[:-1]
            holes = [list(i.coords)[:-1] for i in pp.interiors]
            ring2 = keyhole(outer, holes) if holes else outer
            new_pours.append(dict(net=net, layer=L, outline=[dict(x=round(x, 4), y=round(y, 4)) for x, y in ring2]))
print(f'pours changed: {changed}')

# ---------------------------------------------------------------- write board-data
for f in os.listdir(BD):
    if re.match(r'(traces|vias|pours)-\d+\.ts$', f) or f == 'index.ts':
        os.remove(os.path.join(BD, f))
def chunks(name, items, per):
    names = []
    for k in range(0, max(len(items), 1), per):
        fn = f'{name}-{k // per}'
        open(os.path.join(BD, fn + '.ts'), 'w').write('export default JSON.parse(' + json.dumps(json.dumps(items[k:k + per])) + ')\n')
        names.append(fn)
    return names
for v in vias:
    v.pop('_added', None)
tn, vn, pn = chunks('traces', kept_traces, 120), chunks('vias', vias, 1000), chunks('pours', new_pours, 20)
idxs = [f'import {n.replace("-", "_")} from "./{n}"' for n in tn + vn + pn]
idxs.append(f'const traces = [{", ".join("..." + n.replace("-", "_") for n in tn)}]')
idxs.append(f'const vias = [{", ".join("..." + n.replace("-", "_") for n in vn)}]')
idxs.append(f'const pours = [{", ".join("..." + n.replace("-", "_") for n in pn)}]')
idxs.append('export default { traces, vias, pours }')
open(os.path.join(BD, 'index.ts'), 'w').write('\n'.join(idxs) + '\n')
print(f'wrote {len(kept_traces)} traces, {len(vias)} vias, {len(new_pours)} pours')
