"""Deterministic pre-routing for RP2350 Duo, run before the autorouter.

1. CM4 connectors (DF40, 0.4 mm pitch, bottom side): every connected pad gets a
   stub + via.  Each pad row has two via lanes: one in the 2 mm channel between
   the rows (under the plug body, tented) and one outside the row.
2. GND: every other GND pad gets a stub + via down to the inner1 GND plane.
   RP2350 exposed pads (no via-in-pad) escape through the 4 package corners.
3. Rewrites the SimpleRouteJson: GND points that reached the plane are
   removed, connector pads are replaced by their vias, the new copper is added
   as obstacles, and inner1 becomes a GND pour.

Usage: python3 tools/fanout.py route/srj.json route/srj_fan.json route/fanout_paths.json
"""
import json, os, math, sys

VIA_D, VIA_HOLE = 0.45, 0.3
VIA_R = VIA_D / 2
CLR = 0.10          # copper clearance to other nets (JLC minimum, same as the router)
EDGE = 0.25         # copper to board edge
STUB_W = 0.127
GND_STUB_W = 0.2
LAYERS = ['top', 'inner1', 'inner2', 'bottom']
ROUTE_LAYERS = ['top', 'inner2', 'bottom']

srj = json.load(open(sys.argv[1]))
B = srj['bounds']

# ------------------------------------------------------------ nets
conn_of_port = {}
for c in srj['connections']:
    for p in c['pointsToConnect']:
        conn_of_port[p.get('pcb_port_id')] = c['name']
gnd_conn = max(srj['connections'], key=lambda c: len(c['pointsToConnect']))['name']   # GND has the most points
assert len([p for p in srj['connections'] if p['name'] == gnd_conn][0]['pointsToConnect']) > 150


class Shape:
    """Axis-aligned rect, circle or thick segment on a set of layers, owned by a net."""
    def __init__(self, kind, layers, net, **g):
        self.kind, self.layers, self.net = kind, set(layers), net
        self.__dict__.update(g)

    def bbox(self):
        if self.kind == 'rect':
            return (self.x - self.w / 2, self.x + self.w / 2, self.y - self.h / 2, self.y + self.h / 2)
        if self.kind == 'circle':
            return (self.x - self.r, self.x + self.r, self.y - self.r, self.y + self.r)
        return (min(self.x1, self.x2) - self.r, max(self.x1, self.x2) + self.r,
                min(self.y1, self.y2) - self.r, max(self.y1, self.y2) + self.r)


def d_point_rect(px, py, s):
    dx = max(s.x - s.w / 2 - px, 0, px - (s.x + s.w / 2))
    dy = max(s.y - s.h / 2 - py, 0, py - (s.y + s.h / 2))
    return math.hypot(dx, dy)


def d_point_seg(px, py, x1, y1, x2, y2):
    vx, vy = x2 - x1, y2 - y1
    L = vx * vx + vy * vy
    t = 0 if L == 0 else max(0, min(1, ((px - x1) * vx + (py - y1) * vy) / L))
    return math.hypot(px - (x1 + t * vx), py - (y1 + t * vy))


def dist(a, b):
    """Edge-to-edge distance between two shapes (approximate for seg-rect)."""
    if a.kind == 'rect' and b.kind == 'rect':
        dx = max(a.x - a.w / 2 - (b.x + b.w / 2), b.x - b.w / 2 - (a.x + a.w / 2), 0)
        dy = max(a.y - a.h / 2 - (b.y + b.h / 2), b.y - b.h / 2 - (a.y + a.h / 2), 0)
        return math.hypot(dx, dy)
    if a.kind == 'rect':
        a, b = b, a
    if a.kind == 'circle':
        if b.kind == 'rect':
            return d_point_rect(a.x, a.y, b) - a.r
        if b.kind == 'circle':
            return math.hypot(a.x - b.x, a.y - b.y) - a.r - b.r
        return d_point_seg(a.x, a.y, b.x1, b.y1, b.x2, b.y2) - a.r - b.r
    # a is a segment
    if b.kind == 'circle':
        return dist(b, a)
    n = max(2, int(math.hypot(a.x2 - a.x1, a.y2 - a.y1) / 0.05) + 1)
    best = 1e9
    for i in range(n):
        t = i / (n - 1)
        px, py = a.x1 + t * (a.x2 - a.x1), a.y1 + t * (a.y2 - a.y1)
        if b.kind == 'rect':
            d = d_point_rect(px, py, b) - a.r
        else:
            d = d_point_seg(px, py, b.x1, b.y1, b.x2, b.y2) - a.r - b.r
        best = min(best, d)
    return best


# ------------------------------------------------------------ obstacles
shapes = []
pad_of_port = {}
for o in srj['obstacles']:
    if o.get('isCopperPour'):
        continue
    meta = o.get('circuitJsonMetadata') or {}
    port = meta.get('pcb_port_id')
    net = conn_of_port.get(port) or ('port:' + str(port) if port else 'obs:' + str(id(o)))
    w, h = o['width'], o['height']
    if (o.get('ccwRotationDegrees') or 0) % 180 == 90:
        w, h = h, w
    s = Shape('rect', o['layers'], net, x=o['center']['x'], y=o['center']['y'], w=w, h=h)
    s.meta = meta
    shapes.append(s)
    if port:
        pad_of_port[port] = s

GRID = 1.0
grid = {}


def cells(bb):
    for gx in range(int(math.floor(bb[0] / GRID)), int(math.floor(bb[1] / GRID)) + 1):
        for gy in range(int(math.floor(bb[2] / GRID)), int(math.floor(bb[3] / GRID)) + 1):
            yield (gx, gy)


def index(s):
    bb = s.bbox()
    for c in cells((bb[0] - 0.5, bb[1] + 0.5, bb[2] - 0.5, bb[3] + 0.5)):
        grid.setdefault(c, []).append(s)


for s in shapes:
    index(s)

# Escape corridors in front of every RP2350 pin: vias placed by this tool must stay out
# of other pins' corridors, so no pin gets boxed in before the router runs.
QFNS = {}
for s in shapes:
    comp = s.meta.get('source_component_name')
    if comp in ('U1', 'U_GPU', 'U_ETH') and min(s.w, s.h) <= 0.25 and len(s.layers) == 1:
        QFNS.setdefault(comp, []).append(s)
corridors = []
for comp, pads in QFNS.items():
    cx = sum(p.x for p in pads) / len(pads); cy = sum(p.y for p in pads) / len(pads)
    for p in pads:
        horiz = p.w > p.h                       # pad long axis along x
        if horiz:
            d = 1 if p.x > cx else -1
            x0 = p.x + d * p.w / 2
            c = Shape('rect', LAYERS, 'corridor:' + str(p.meta.get('pcb_port_id')), x=x0 + d * 0.6, y=p.y, w=1.2, h=0.34)
        else:
            d = 1 if p.y > cy else -1
            y0 = p.y + d * p.h / 2
            c = Shape('rect', LAYERS, 'corridor:' + str(p.meta.get('pcb_port_id')), x=p.x, y=y0 + d * 0.6, w=0.34, h=1.2)
        c.pad = p
        c.axis = (horiz, d)
        corridors.append(c)
corr_grid = {}
for c in corridors:
    bb = c.bbox()
    for k in cells(bb):
        corr_grid.setdefault(k, []).append(c)


def via_in_corridor(x, y, own_port=None):
    for c in corr_grid.get((int(math.floor(x / GRID)), int(math.floor(y / GRID))), ()):
        if c.net == 'corridor:' + str(own_port):
            continue
        if abs(x - c.x) < c.w / 2 + VIA_R and abs(y - c.y) < c.h / 2 + VIA_R:
            return True
    return False


def is_via(s):
    return s.kind == 'circle' and len(s.layers) == 4


def is_pad(s):
    m = getattr(s, 'meta', None) or {}
    return 'pcb_smtpad_id' in m or 'pcb_plated_hole_id' in m


def free(s, ignore=()):
    bb = s.bbox()
    if bb[0] < B['minX'] + EDGE or bb[1] > B['maxX'] - EDGE or bb[2] < B['minY'] + EDGE or bb[3] > B['maxY'] - EDGE:
        return False
    seen = set()
    for c in cells(bb):
        for o in grid.get(c, ()):
            if id(o) in seen:
                continue
            seen.add(id(o))
            if o in ignore or not (o.layers & s.layers):
                continue
            if o.net == s.net:
                # same net is fine for copper, but a via must not sit on (or touch) a pad
                # (no via-in-pad) and must keep its hole clear of other vias
                if not is_via(s):
                    continue
                if is_pad(o) and dist(s, o) < CLR:
                    return False
                if is_via(o) and dist(s, o) < CLR:
                    return False
                continue
            if dist(s, o) < CLR:
                return False
    return True


new_shapes, paths = [], []


def commit(net, pts, layer, via_xy, width, port=None):
    """Wire from the pad along pts on `layer`, then a through via at via_xy."""
    segs = []
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        segs.append(Shape('seg', [layer], net, x1=x1, y1=y1, x2=x2, y2=y2, r=width / 2))
    via = Shape('circle', LAYERS, net, x=via_xy[0], y=via_xy[1], r=VIA_R)
    for s in segs + [via]:
        index(s)
        new_shapes.append(s)
    route = [dict(route_type='wire', x=round(x, 4), y=round(y, 4), width=width, layer=layer) for x, y in pts]
    other = 'top' if layer == 'bottom' else 'bottom'
    route.append(dict(route_type='via', x=round(via_xy[0], 4), y=round(via_xy[1], 4), from_layer=layer, to_layer=other))
    paths.append(dict(connection=net, port=port, route=route))
    return via


def try_stub(pad, net, pts, via_xy, layer, width):
    segs = [Shape('seg', [layer], net, x1=a[0], y1=a[1], x2=b[0], y2=b[1], r=width / 2) for a, b in zip(pts, pts[1:])]
    via = Shape('circle', LAYERS, net, x=via_xy[0], y=via_xy[1], r=VIA_R)
    if not free(via) or via_in_corridor(via_xy[0], via_xy[1], (pad.meta or {}).get('pcb_port_id') if hasattr(pad, 'meta') else None):
        return False
    for s in segs:
        if not free(s, ignore=(pad,)):
            return False
    return True


def conn_with(selector):
    for c in srj['connections']:
        if any(p.get('port_selector') == selector for p in c['pointsToConnect']):
            return c['name']
    raise KeyError(selector)


v3v3_conn = conn_with('J1.CM4_84')
gpu3_conn = conn_with('U_GPU.IOVDD1')
RAIL_NETS = {gnd_conn, v3v3_conn}
vin5_conn = conn_with('J1.CM4_77')

# ------------------------------------------------------------ 1. CM4 connectors
# Three via lanes per connector: channel-outer and channel-inner (between the pad rows,
# under the plug body, tented) and behind the outer row.  Outer-row signals take the
# channel-outer lane first, GND/power the behind lane first.  Inner-row GND/V3V3 use the
# channel-inner lane; inner-row signals get no via and escape inward on the bottom layer.
via_of_port = {}
conn_pads = [s for s in shapes if s.meta.get('source_component_name') in ('J1', 'J2')]
unplaced = []
LANE_PITCH = VIA_D + 0.10
TIP = 0.33
for jname in ('J1', 'J2'):
    pads = [s for s in conn_pads if s.meta['source_component_name'] == jname and s.w < 0.25 and not s.net.startswith(('port:', 'obs:'))]
    rows = sorted({round(s.y, 3) for s in pads})
    cy = sum(rows) / len(rows)
    outer_y = max(rows, key=lambda r: abs(r)); inner_y = min(rows, key=lambda r: abs(r))
    so = 1 if outer_y > cy else -1
    lane_y = {'c_out': cy + so * 0.42, 'c_in': cy - so * 0.42, 'behind': outer_y + so * (TIP + CLR + VIA_R + 0.06)}
    used = {k: [] for k in lane_y}

    # lanes ordered from the board edge inward; a signal via needs a clear escape
    # corridor through every lane between it and the board centre
    order = ['behind', 'c_out', 'c_in']
    corridors = {k: [] for k in lane_y}          # x positions that must stay clear in each lane
    ESC = VIA_R + CLR + STUB_W / 2 + 0.02

    def place(s, ry, lanes, signal):
        for lane in lanes:
            vy = lane_y[lane]
            toward = 1 if vy > ry else -1
            inward = order[order.index(lane) + 1:]
            for dxs in [0] + [sg * k * 0.05 for k in range(1, 12) for sg in (1, -1)]:
                vx = s.x + dxs
                if any(abs(vx - u) < LANE_PITCH for u in used[lane]):
                    continue
                if any(abs(vx - c) < ESC for c in corridors[lane]):
                    continue
                if signal and any(abs(vx - u) < ESC for l in inward for u in used[l]):
                    continue
                start = (s.x, ry + toward * TIP * 0.6)
                pts = [start, (vx, vy)] if abs(dxs) < 1e-9 else [start, (s.x, ry + toward * (TIP + 0.1)), (vx, vy)]
                width = GND_STUB_W if s.net == gnd_conn else STUB_W
                if try_stub(s, s.net, pts, (vx, vy), 'bottom', width):
                    commit(s.net, pts, 'bottom', (vx, vy), width, s.meta.get('pcb_port_id'))
                    used[lane].append(vx)
                    if signal:
                        for l in inward:
                            corridors[l].append(vx)
                    return (vx, vy)
        return None

    outer = sorted([s for s in pads if abs(s.y - outer_y) < 0.01], key=lambda s: s.x, reverse=bool(int(__import__('os').environ.get('REV', '0'))))
    inner = sorted([s for s in pads if abs(s.y - inner_y) < 0.01], key=lambda s: s.x)
    is_rail = lambda s: s.net in RAIL_NETS or s.net == vin5_conn
    for s in outer:                       # rails claim the behind lane first (they need no escape)
        if is_rail(s):
            v = place(s, outer_y, ['behind'], False)
            if v: via_of_port[s.meta['pcb_port_id']] = v
    def channel_run(s):
        # pad tip -> short stub -> run along the channel just below the pad tips -> lane via
        y_run = outer_y - so * (TIP + CLR + STUB_W / 2 + 0.01)
        for lane in ('c_out', 'c_in'):
            vy = lane_y[lane]
            inward = order[order.index(lane) + 1:]
            for k in range(1, 80):
                for sg in (1, -1):
                    vx = s.x + sg * k * 0.05
                    if any(abs(vx - u) < LANE_PITCH for u in used[lane]) or any(abs(vx - c) < ESC for c in corridors[lane]):
                        continue
                    if any(abs(vx - u) < ESC for l in inward for u in used[l]):
                        continue
                    pts = [(s.x, outer_y - so * TIP * 0.6), (s.x, y_run), (vx, y_run), (vx, vy)]
                    if try_stub(s, s.net, pts, (vx, vy), 'bottom', STUB_W):
                        commit(s.net, pts, 'bottom', (vx, vy), STUB_W, s.meta.get('pcb_port_id'))
                        used[lane].append(vx)
                        for l in inward:
                            corridors[l].append(vx)
                        return (vx, vy)
        return None

    sig_outer = [s for s in outer if not is_rail(s)]
    if __import__('os').environ.get('SEED'):
        import random
        random.Random(int(__import__('os').environ['SEED'])).shuffle(sig_outer)
    for s in sig_outer:                   # then signals, which need escape corridors
        if True:
            v = place(s, outer_y, ['c_out', 'behind', 'c_in'], True) or channel_run(s)
            if not v:
                # last resort: ignore other pads' escape corridors (the router can still use
                # the top-layer track along the board edge beside the connector)
                saved = {k: list(c) for k, c in corridors.items()}
                for k in corridors:
                    corridors[k].clear()
                v = place(s, outer_y, ['behind', 'c_out', 'c_in'], False)
                for k in corridors:
                    corridors[k][:] = saved[k]
                if v:
                    print('corridor rule relaxed for', jname, s.meta.get('source_port_name'))
            if v: via_of_port[s.meta['pcb_port_id']] = v
            else: unplaced.append(f"{jname}.{s.meta.get('source_port_name')}")
    for s in outer:
        if is_rail(s) and s.meta['pcb_port_id'] not in via_of_port:
            v = place(s, outer_y, ['behind', 'c_out', 'c_in'], False)
            if not v:
                # join the nearest same-net via on the behind lane with an L-shaped stub
                vy = lane_y['behind']
                cands = sorted([sh for sh in new_shapes if sh.kind == 'circle' and sh.net == s.net and abs(sh.y - vy) < 0.01],
                               key=lambda sh: abs(sh.x - s.x))
                for sh in cands[:4]:
                    pts = [(s.x, outer_y + so * TIP * 0.6), (s.x, vy), (sh.x, vy)]
                    segs = [Shape('seg', ['bottom'], s.net, x1=a[0], y1=a[1], x2=b[0], y2=b[1], r=STUB_W / 2) for a, b in zip(pts, pts[1:])]
                    if all(free(g, ignore=(s,)) for g in segs):
                        for g in segs:
                            index(g); new_shapes.append(g)
                        paths.append(dict(connection=s.net, port=s.meta.get('pcb_port_id'), route=[dict(route_type='wire', x=round(x, 4), y=round(y, 4), width=STUB_W, layer='bottom') for x, y in pts]))
                        v = (sh.x, sh.y)
                        break
            if v: via_of_port[s.meta['pcb_port_id']] = v
            else: unplaced.append(f"{jname}.{s.meta.get('source_port_name')}")
    for s in inner:
        if s.net in RAIL_NETS:
            v = place(s, inner_y, ['c_in'], False)
            if not v:
                # straight in front of the pad, toward the board centre (its own column)
                d = -so
                for k in range(0, 12):
                    vy = inner_y + d * (TIP + CLR + VIA_R + 0.02 + k * 0.1)
                    pts = [(s.x, inner_y + d * TIP * 0.6), (s.x, vy)]
                    if try_stub(s, s.net, pts, (s.x, vy), 'bottom', STUB_W):
                        commit(s.net, pts, 'bottom', (s.x, vy), STUB_W, s.meta.get('pcb_port_id'))
                        v = (s.x, vy)
                        break
            if v: via_of_port[s.meta['pcb_port_id']] = v
            else: unplaced.append(f"{jname}.{s.meta.get('source_port_name')}")
print('connector pads without a via:', unplaced)

# ------------------------------------------------------------ 2. plane drops (GND -> inner1, 3.3 V rails -> inner2)
# inner2: GPU_3V3 island under the GPU and its memories, V3V3 elsewhere except the connector bands
BAND = 12.8
GPU_ISLAND_DEF = (-27.2, -7.3, -12.4, 9.2)
GPU_ISLAND = GPU_ISLAND_DEF
gx0_, gx1_, gy0_, gy1_ = GPU_ISLAND
V3V3_RECTS = [(B['minX'] + 0.3, B['maxX'] - 0.3, gy1_ + 0.3, BAND),            # above the island
              (gx1_ + 0.3, B['maxX'] - 0.3, -BAND, gy1_ + 0.3),                  # right of the island
              (B['minX'] + 0.3, gx1_ + 0.3, -BAND, gy0_ - 0.3)]                  # below the island


def in_rect(x, y, r, m=0.4):
    return r[0] + m <= x <= r[1] - m and r[2] + m <= y <= r[3] - m


def region_ok(net, v):
    if net == gnd_conn:
        return True
    if net == gpu3_conn:
        return in_rect(v[0], v[1], GPU_ISLAND, 0.5)
    return any(in_rect(v[0], v[1], r, 0.5) for r in V3V3_RECTS)


done_ports = {p for p, v in via_of_port.items() if conn_of_port.get(p) == gnd_conn}
failed = []
# TIE="R51.pin2:R52.pin2,...": join a pad to an adjacent same-net pad with a short trace
# (the second pad gets the plane via); used where a pad's own drop keeps getting boxed in
for spec in [t for t in os.environ.get('TIE', '').split(',') if t]:
    an, bn = spec.split(':')
    def find(nm):
        c, pn = nm.split('.')
        return next(x for x in shapes if x.meta.get('source_component_name') == c and x.meta.get('source_port_name') == pn)
    A, Bp = find(an), find(bn)
    lay = 'bottom' if 'bottom' in A.layers else 'top'
    net = conn_of_port.get(A.meta.get('pcb_port_id'))
    seg = Shape('seg', [lay], net, x1=A.x, y1=A.y, x2=Bp.x, y2=Bp.y, r=0.1)
    if free(seg, ignore=(A, Bp)):
        index(seg); new_shapes.append(seg)
        paths.append(dict(connection=net, port=A.meta.get('pcb_port_id'), route=[
            dict(route_type='wire', x=round(A.x, 4), y=round(A.y, 4), width=0.2, layer=lay),
            dict(route_type='wire', x=round(Bp.x, 4), y=round(Bp.y, 4), width=0.2, layer=lay)]))
        done_ports.add(A.meta.get('pcb_port_id'))
        print('tie', spec)
    else:
        print('tie blocked', spec)
for s in shapes:
    port = s.meta.get('pcb_port_id')
    net = conn_of_port.get(port)
    if net not in (gnd_conn, v3v3_conn, gpu3_conn) or port in done_ports:
        continue
    if s.meta.get('source_component_name') in ('J1', 'J2') and not str(s.meta.get('source_port_name', '')).startswith('HOLD'):
        continue
    layer = 'bottom' if 'bottom' in s.layers and len(s.layers) == 1 else 'top'
    if len(s.layers) > 1:      # plated hole: already through all layers
        if net == gnd_conn:
            done_ports.add(port)
        continue
    if not region_ok(net, (s.x, s.y)) and net != gnd_conn:
        continue           # pad outside its plane region: leave it to the router
    w_wide = 0.3 if net != gnd_conn else GND_STUB_W
    big = s.w > 1.2 and s.h > 1.2
    ok = False
    if net == gnd_conn and big and s.meta.get('source_port_name') == 'GND' and abs(s.w - s.h) < 0.5:
        # exposed pad under a QFN: escape through the four corners at 45 degrees
        n = 0
        for sx in (-1, 1):
            for sy in (-1, 1):
                c0 = (s.x + sx * (s.w / 2 - 0.15), s.y + sy * (s.h / 2 - 0.15))
                for k in range(0, 40):
                    dd = s.w / 2 + 0.9 + k * 0.1
                    v = (s.x + sx * dd, s.y + sy * dd)
                    if try_stub(s, net, [c0, v], v, layer, 0.3):
                        commit(net, [c0, v], layer, v, 0.3, s.meta.get('pcb_port_id'))
                        n += 1
                        break
        if n == 0 and os.environ.get('ALLOW_EP_VIA'):
            # corners too tight (small QFN): one unfilled, tented via inside the exposed pad
            v = (s.x, s.y)
            if free(Shape('circle', LAYERS, net, x=v[0], y=v[1], r=VIA_R), ignore=(s,)):
                commit(net, [v, v], layer, v, 0.3, s.meta.get('pcb_port_id'))
                n = 1
                print('via in exposed pad:', s.meta.get('source_component_name'))
        ok = n > 0
    elif s.meta.get('source_component_name') in ('U1', 'U_GPU', 'U_ETH') and min(s.w, s.h) <= 0.25:
        horiz = s.w > s.h
        comp_pads = QFNS[s.meta['source_component_name']]
        cx = sum(p.x for p in comp_pads) / len(comp_pads); cy = sum(p.y for p in comp_pads) / len(comp_pads)
        d = (1 if s.x > cx else -1) if horiz else (1 if s.y > cy else -1)
        half = (s.w if horiz else s.h) / 2
        for k in range(0, 12):
            off = half + 0.15 + VIA_R + k * 0.2
            v = (s.x + d * off, s.y) if horiz else (s.x, s.y + d * off)
            tip = (s.x + d * half, s.y) if horiz else (s.x, s.y + d * half)
            if region_ok(net, v) and try_stub(s, net, [tip, v], v, layer, 0.15):
                commit(net, [tip, v], layer, v, 0.15, s.meta.get('pcb_port_id'))
                ok = True
                break
    else:
        best = None
        for k in range(0, 70):
            rad = max(s.w, s.h) / 2 + CLR + VIA_R + k * 0.06
            for ang in range(0, 360, 15):
                v = (s.x + rad * math.cos(math.radians(ang)), s.y + rad * math.sin(math.radians(ang)))
                if not region_ok(net, v):
                    continue
                if try_stub(s, net, [(s.x, s.y), v], v, layer, w_wide if k < 30 else STUB_W):
                    best = (v, w_wide if k < 30 else STUB_W)
                    break
            if best:
                break
        if best:
            commit(net, [(s.x, s.y), best[0]], layer, best[0], best[1], s.meta.get('pcb_port_id'))
            ok = True
    if ok:
        done_ports.add(port)
    else:
        failed.append(f"{s.meta.get('source_component_name')}.{s.meta.get('source_port_name')}")
print('pads dropped to planes:', len(done_ports), ' failed:', failed)

# ------------------------------------------------------------ 3. rewrite SRJ
out = dict(srj)
conns = []
for c in srj['connections']:
    pts = []
    for p in c['pointsToConnect']:
        port = p.get('pcb_port_id')
        if c['name'] in (gnd_conn, v3v3_conn, gpu3_conn) and port in done_ports:
            continue
        if port in via_of_port:
            x, y = via_of_port[port]
            pts.append(dict(x=x, y=y, layers=ROUTE_LAYERS, pointId=p.get('pointId'), pcb_port_id=port))
        else:
            pts.append(p)
    if c['name'] in (v3v3_conn, gpu3_conn, gnd_conn) and pts:
        # leftover rail pads (outside their plane region) connect to the nearest plane via
        vias = [(sh.x, sh.y) for sh in new_shapes if sh.kind == 'circle' and sh.net == c['name']]
        if vias:
            p0 = pts[0]
            vx, vy = min(vias, key=lambda v: math.hypot(v[0] - p0['x'], v[1] - p0['y']))
            pts.append(dict(x=vx, y=vy, layers=ROUTE_LAYERS, pointId=f"{c['name']}_plane"))
    if len(pts) >= 2:
        conns.append(dict(c, pointsToConnect=pts))
out['connections'] = conns
obs = [o for o in srj['obstacles'] if not o.get('isCopperPour')]
for s in new_shapes:
    bb = s.bbox()
    if s.kind == 'circle':
        obs.append(dict(type='rect', layers=sorted(s.layers), center=dict(x=s.x, y=s.y), width=VIA_D, height=VIA_D, connectedTo=[s.net]))
    else:
        obs.append(dict(type='rect', layers=sorted(s.layers), center=dict(x=(bb[0] + bb[1]) / 2, y=(bb[2] + bb[3]) / 2),
                        width=bb[1] - bb[0], height=bb[3] - bb[2], connectedTo=[s.net]))
obs.append(dict(type='rect', layers=['inner1'], center=dict(x=(B['minX'] + B['maxX']) / 2, y=(B['minY'] + B['maxY']) / 2),
                width=B['maxX'] - B['minX'] - 0.6, height=B['maxY'] - B['minY'] - 0.6, connectedTo=[gnd_conn], isCopperPour=True))
gx0, gx1, gy0, gy1 = GPU_ISLAND
obs.append(dict(type='rect', layers=['inner2'], center=dict(x=(gx0 + gx1) / 2, y=(gy0 + gy1) / 2), width=gx1 - gx0, height=gy1 - gy0,
                connectedTo=[gpu3_conn], isCopperPour=True))
# V3V3 pour = board minus island, as three rectangles
for r in V3V3_RECTS:
    obs.append(dict(type='rect', layers=['inner2'], center=dict(x=(r[0] + r[1]) / 2, y=(r[2] + r[3]) / 2), width=r[1] - r[0],
                    height=r[3] - r[2], connectedTo=[v3v3_conn], isCopperPour=True))
out['planes'] = dict(gnd=gnd_conn, v3v3=v3v3_conn, gpu3=gpu3_conn, gpu_island=GPU_ISLAND, v3v3_rects=V3V3_RECTS)
out['obstacles'] = obs
json.dump(out, open(sys.argv[2], 'w'))
json.dump(paths, open(sys.argv[3], 'w'))
print(f'fanout paths: {len(paths)}, connections left: {len(conns)} (was {len(srj["connections"])}), '
      f'points left: {sum(len(c["pointsToConnect"]) for c in conns)}')
